"""Build the basin leviathan from original lofts, skin markings and motion.

    .venv/bin/python tools/viewer/build_leviathan.py [--out FILE] [--preview DIR] \
        [--portrait thaw-viewer/assets/ui/fauna_leviathan_close.png]

The mesh and textures need NumPy and Pillow. Only the optional portrait and
review views use Blender (set THAW_BLENDER to override the executable).
Author in Blender coordinates with the nose at -Y. The viewer expects +Z
forward, a span of about 138 units and an uninterrupted glide in Animation 0.
The viewer supplies the path, whole-body roll, pitch and buoyant rise.
"""

from __future__ import annotations

import argparse
from io import BytesIO
import os
from pathlib import Path
import subprocess

import numpy as np
from numpy import cos, pi, sin
from PIL import Image

from optimize_glb_png import pack_glb

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer/assets/mesh/thaw_leviathan.glb"


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)


def mix(a, b, weight):
    return np.asarray(a) + (np.asarray(b) - a) * np.asarray(weight)[..., None]


def soft(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def profile(t, controls):
    """Cubic interpolation along longitudinal cross sections."""
    keys = np.array(controls, dtype=float)
    x, y = keys[:, 0], keys[:, 1:]
    slopes = np.diff(y, axis=0) / np.diff(x)[:, None]
    d = np.vstack([slopes[0], (slopes[:-1] + slopes[1:]) / 2, slopes[-1]])
    i = np.searchsorted(x, t).clip(1, len(x) - 1) - 1
    h = x[i + 1] - x[i]
    f = np.clip((t - x[i]) / h, 0, 1)
    result = mix(y[i], y[i + 1], soft(f))
    result += mix(d[i], -d[i + 1], f) * (h * f * (1 - f))[..., None]
    return np.moveaxis(result, -1, 0)


def native(v):
    return v[..., [0, 2, 1]] * [1, 1, -1]


def grid(n, m):
    return np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None, :]


# Linear pigment. The field renderer applies the rest of the fauna's gain.
INK = np.array([.012, .008, .029])
WINE = np.array([.085, .035, .088])
VIOLET = np.array([.063, .044, .114])
SHELL = np.array([.124, .103, .181])
MIST = np.array([.275, .295, .390])
TIDE = np.array([.054, .172, .216])
PEARL = np.array([.34, .58, .66])
GOLD = np.array([.95, .405, .10])
SIDES = (-1, 1)


class Rig:
    """Bind the fins on a lattice. The front spar leads the softer web.

    Integrate flex along each row to keep the span nearly inextensible.
    Write joint poses relative to the trunk so interpolated weights across
    the chord can fold the trailing edge independently of the spar.
    """

    def __init__(self):
        self.names = []
        self.bind = []
        self.poses = []
        self.t = np.linspace(0, 2.5, 61)
        th = self.t * (2 * pi / self.t[-1])
        self.trunk = self.add("Body", np.zeros(3), np.zeros((len(th), 3)))
        self.jaw = self.add("Throat", xyz(0, -35, -3), 0,
                            .087 * sin(th - .8) + .018 * sin(2 * th - .3))
        self.palate = self.add("Palate", xyz(0, -37, 2), 0, -.028*sin(th-.42))
        self.fins = {}
        self.palps = {}
        self.streamers = {}
        self.spans = np.array([11., 19, 29, 39, 49, 59, 69])
        for sign, side in zip(SIDES, ("L", "R")):
            self.palps[sign] = self.add(
                "Scoop_" + side, xyz(sign * 14, -37, -1), 0,
                .054 * sin(th - .75), 0, sign * .047 * sin(th - 1.3))
            self.streamers[sign] = []
            for i in range(3):
                # The flexible fronds sit on the fixed thorax. Their holdfasts
                # stay put while the free ends trail the lobe's downstroke.
                anchor = mantle(-17 + 5.7*i, sign*(pi - .67))
                self.streamers[sign].append(self.add(
                    f"Frond_{side}_{i}", anchor, 0,
                    .17*sin(th - i*.58 + sign*.62), .18*cos(th - i*.58), .056*sin(2*th)))
            joints = np.zeros((len(self.spans), 3), int)
            for row in range(3):
                chord = row / 2
                offset = np.zeros((len(th), 3))
                a = np.zeros_like(th)
                for k in range(1, len(self.spans)):
                    u = k / (len(self.spans) - 1)
                    # The last rays share a single narrow tip. Converge
                    # their displacement before binding both skin faces.
                    phase = th + 1.12 - 2.94 * u - 1.42 * chord + .07 * sign
                    last = a
                    a = (.16 + .47 * u) * (sin(phase) + .10 * sin(2 * phase - .45))
                    step = self.spans[k] - self.spans[k - 1]
                    offset += step * xyz(sign * (cos((last + a) / 2) - 1), 0,
                                         sin((last + a) / 2))
                    base = xyz(sign * self.spans[k], -15 + 20 * u + 17 * (chord - .5) * soft((1-u)*3.2), 2)
                    name = ("FinTip" if k == len(self.spans) - 1 else "Fin" + str(k))
                    joints[k, row] = self.add(
                        f"{name}_{side}_{row}", base, offset,
                        -.115 * u * cos(phase + 1), -sign * a)
            for k in range(1, len(self.spans)):
                middle = self.poses[joints[k, 1]]
                lock = soft((self.spans[k] - 39) / 28)
                for r in (0, 2):
                    outer = self.poses[joints[k, r]]
                    for key in outer:
                        # Keep the bind pivot adjustment when a feather
                        # shares the rotation of its neighbors.
                        base = self.bind[joints[k, r]] - self.bind[joints[k, 1]]
                        target = middle[key]
                        if key == "translation":
                            target = target + base
                        outer[key] = mix(outer[key], target, lock)
                    outer["rotation"] = unit(outer["rotation"])
            self.fins[sign] = joints

        self.tail_y = np.array([3, 14, 24, 33, 42, 51, 59, 67])
        self.tail = [self.trunk]
        offset = np.zeros((len(th), 3))
        pitch = yaw = 0
        for k in range(1, len(self.tail_y)):
            u = k / (len(self.tail_y) - 1)
            phase = th - 3.65 * u
            p = .33 * u * sin(phase + .5)
            h = .24 * u * sin(phase - .95)
            step = self.tail_y[k] - self.tail_y[k - 1]
            pm, hm = (p + pitch) / 2, (h + yaw) / 2
            offset += step * xyz(-sin(hm) * cos(pm), cos(pm) * cos(hm) - 1, sin(pm))
            pitch, yaw = p, h
            name = ("Fluke" if k > 5 else "Tail") + str(k)
            self.tail.append(self.add(name, xyz(0, self.tail_y[k], 2), offset,
                                      p, .19 * u * sin(phase - .25), h))

    def add(self, name, bind, offset, pitch=0, bank=0, yaw=0):
        x, y, z = pitch / 2, bank / 2, yaw / 2
        q = xyz(sin(x)*cos(y)*cos(z) - cos(x)*sin(y)*sin(z),
                cos(x)*sin(y)*cos(z) + sin(x)*cos(y)*sin(z),
                cos(x)*cos(y)*sin(z) - sin(x)*sin(y)*cos(z))
        w = cos(x)*cos(y)*cos(z) + sin(x)*sin(y)*sin(z)
        q = np.broadcast_to(native(q), (len(self.t), 3))
        rotation = np.column_stack([q, np.broadcast_to(w, len(self.t))])
        pos = native(bind)
        translation = np.broadcast_to(pos + native(np.broadcast_to(offset, q.shape)),
                                      q.shape).copy()
        rotation[-1], translation[-1] = rotation[0], translation[0]
        self.names.append(name)
        self.bind.append(pos)
        self.poses.append({"translation": translation, "rotation": rotation})
        return len(self.names) - 1

    def skin(self, coords, part, chord):
        x, y = coords[:, 0], coords[:, 1]
        joints = np.zeros((len(x), 4), np.uint8)
        weights = np.zeros((len(x), 4), float)
        weights[:, 0] = 1
        if part == "tail":
            k = np.interp(y, self.tail_y, np.arange(len(self.tail)))
            i = np.minimum(k.astype(int), len(self.tail) - 2)
            joints[:, :2] = np.asarray(self.tail)[np.column_stack([i, i + 1])]
            weights[:, 0], weights[:, 1] = 1 - (k - i), k - i
        elif part == "breath":
            # The opening changes shape with pressure. Lock the seam and
            # grade both valves through the hinge to keep the cheeks intact.
            hinge = soft((CHEEK-y) / 6.6)
            throat = soft((-37-y) / 6.6) * soft((y-CHEEK)/5) * .42
            bend = hinge + throat
            lower = soft((1.88 - coords[:, 2]) / 6.3)
            joints[:, 1:3] = [self.jaw, self.palate]
            weights[:, 0] = 1 - bend
            weights[:, 1] = bend*lower
            weights[:, 2] = bend*(1-lower)
        elif part in ("L", "R"):
            lut = self.fins[-1 if part == "L" else 1]
            k = np.interp(abs(x), self.spans, np.arange(len(self.spans)))
            i, j = np.minimum(k.astype(int), len(lut) - 2), (chord >= .5).astype(int)
            f, g = k - i, 2 * chord - j
            for col, (a, b) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
                joints[:, col] = lut[i + a, j + b]
                weights[:, col] = (f if a else 1 - f) * (g if b else 1 - g)
            weights[i == 0, 0] += weights[i == 0, 1]
            weights[i == 0, 1] = 0
        elif part:
            joints[:, 0] = part
        # Quantize the cumulative weights to preserve exactly 255 units
        # per vertex, including the four-way blends in the trailing web.
        weights = np.diff(np.rint(weights.cumsum(axis=1) * 255), prepend=0, axis=1)
        joints[weights == 0] = 0
        return joints, weights


class Surface:
    def __init__(self):
        self.rig = Rig()
        self.data = []
        self.indices = []
        self.size = 0

    def patch(self, pos, color, outside, part="tail", chart=None, loop=True):
        n, m, _ = pos.shape
        du, dv = np.gradient(pos, axis=(0, 1))
        normal = np.cross(du, dv)
        idx = np.arange(n * m).reshape(n, m)[:-1, :-1].reshape(-1, 1)
        faces = (idx + [0, m, 1, 1, m, m + 1]).reshape(-1, 3)
        if np.sum(normal * outside) < 0:
            normal, faces = -normal, faces[:, ::-1]
        if loop:
            normal[:, 0] = normal[:, -1] = (normal[:, 0] + normal[:, -1]) / 2
        # Derive the tangent frame while the two loft directions are
        # still known. The underside mirrors the lobe chart along V.
        normal = unit(normal)
        tangent = unit(du - normal * np.sum(normal * du, axis=-1, keepdims=True))
        handed = np.sign(np.sum(np.cross(normal, tangent) * dv, axis=-1))
        if chart is not None:
            handed[:, m//2 + 1:] *= -1
        tangent = np.column_stack([native(tangent.reshape(-1, 3)), handed.ravel()])
        u, v = grid(n, m) if chart is None else chart
        chord = v if chart is not None else 0
        uv = xyz(u * .99 + .005, v * .48 + (.01 if chart is not None else .51), 0)[..., :2]
        color = np.broadcast_to(color, pos.shape)
        pos = pos.reshape(-1, 3)
        joints, weights = self.rig.skin(pos, part, np.broadcast_to(chord, (n, m)).ravel())
        self.indices.append(faces + self.size)
        self.size += len(pos)
        self.data.append(dict(POSITION=native(pos), NORMAL=native(normal.reshape(-1, 3)),
                              TANGENT=tangent,
                              TEXCOORD_0=uv.reshape(-1, 2), JOINTS_0=joints,
                              WEIGHTS_0=weights, COLOR_0=color.reshape(-1, 3)))

    def tube(self, path, radius, color, part="tail", aspect=1, sides=9, up=(0, 0, 1)):
        """Loft a narrow rib or curling lip in a moving elliptical frame."""
        tangent = unit(np.gradient(path, axis=0))
        across = unit(np.cross(tangent, up))
        out = np.cross(across, tangent)
        angle = np.linspace(0, 2 * pi, sides + 1)[None, :, None]
        r = np.broadcast_to(radius, len(path))
        ring = r[:, None, None] * (across[:, None] * cos(angle) +
                                    out[:, None] * sin(angle) * aspect)
        if np.ndim(color) == 2:
            color = color[:, None]
        self.patch(path[:, None] + ring, color, ring, part)

    def oval(self, center, radii, color, part="tail", axis=(1, 0, 0), steps=9, sides=14):
        x = unit(np.asarray(axis))
        y = unit(np.cross([0, 0, 1], x))
        z = np.cross(x, y)
        a, b = grid(steps, sides + 1)
        a, b = (a - .5) * (pi - .006), b * 2 * pi
        local = xyz(sin(a), cos(a)*cos(b), cos(a)*sin(b)) * radii
        ring = local @ np.array([x, y, z])
        self.patch(center + ring, color, ring, part)


# Y, half breadth, half depth and elevation. A broad forehead tapers to a
# narrow tail stock. Shallow lengthwise folds divide the inflated mantle.
HULL = [
    (-49.8, .1, .08, 1.3), (-49, 6.5, 2, 1.5), (-46, 12.7, 4.3, 1.3),
    (-41, 16.2, 6.4, .8), (-32, 18.0, 9.4, .5), (-22, 18.9, 11.1, .8),
    (-13, 18.2, 11.9, 1.2), (-1, 16, 11.1, 1.0), (11, 12.3, 9.0, .5),
    (24, 7.5, 6.4, .0), (34, 4.5, 4.2, -.2), (44, 3.0, 2.7, .1),
    (56, 2.1, 1.8, 1.5), (60, .1, .15, 2.4)
]


def mantle(y, a):
    rx, rz, z = profile(y, HULL)
    x = rx * sin(a)
    strength = soft((y + 43) / 18) * soft((38 - y) / 23)
    ribs = (.5 + .5 * cos(18*a + .8*sin(y*.14))) ** 2
    ridges = strength * (.55 * ribs + .65 * cos(a * 5)) * cos(a) ** 2
    # Leave depth for the pharynx behind the brow and under the eye.
    head = soft((-34.6 - y) / 10)
    cushion = head * (1.9*soft((cos(a)-.32)*1.9) - 4.25*soft((-cos(a)-.30)*2.0))
    height = z + rz * cos(a) + ridges + cushion
    socket = ((y + 43.28) / 3.65)**2 + ((height - 1.53) / 1.66)**2
    x -= np.sign(x) * .83 * soft(1.35 - socket)
    return xyz(x, y, height)


def build_trunk(s):
    t, v = grid(88, 121)
    y = CHEEK + (60 - CHEEK) * (.62 * t + .38 * soft(t))
    a = 2*pi * (v - .5)
    body = mantle(y, a)
    color = mix(INK, VIOLET, .62 + .3 * cos(16*a + y*.14))
    color = mix(color, SHELL, .48 * soft((cos(a) - .4) * 2))
    color = mix(color, MIST, .67 * soft((-cos(a) - .25) * 1.75))
    color = mix(color, TIDE, .72 * np.exp(-((cos(a) + .33 + .05*cos(y*.33))/.063)**2))
    s.patch(body, color, body - body.mean(axis=1, keepdims=True))

    # The external keels run with the flow. Each overhang shelters the next
    # chamber beneath it, leaving a dark crease below a nacreous edge.
    for sign in SIDES:
        for k, (start, stop, start_angle, end_angle) in enumerate([
                (-45.8, 51, .27, .17), (-44, 33, .53, .78), (-39, 19, .80, 1.04)]):
            u, v = grid(36, 13)
            y = start + (stop - start) * u
            a = sign * (start_angle + (end_angle - start_angle) * u
                        - (.17 + k*.085)*sin(u*pi) + .06*sin(2*pi*u))
            anchor = mantle(y, a)
            up = xyz(sin(a), 0, cos(a))
            transverse = xyz(cos(a), 0, -sin(a))
            angle = v * 2 * pi
            breadth = .04 + (2.8 - k*.33) * sin(pi*u)**.65
            ring = (transverse * cos(angle)[..., None] +
                    up * (.84 * sin(angle))[..., None]) * breadth[..., None]
            crest = mix(VIOLET, SHELL, .95 * soft(sin(angle)))
            crest = mix(crest, TIDE, .95 * soft((sign*cos(angle) - .4) * 2))
            crest = mix(crest, PEARL, .57 * np.exp(-((sign*cos(angle) - .66)/.14)**2))
            s.patch(anchor + ring, crest, ring)

    # Pleated, pale throat. Leave the long central fold deeper and allow the
    # shorter outer ones to converge into the belly below the paired vents.
    for k in range(-6, 7):
        u = np.linspace(0, 1, 25)
        y = -39 + 2.5*abs(k) + (69 - abs(k)*5.3)*u
        path = mantle(y, pi + k * (.096 + .032 * sin(u * pi)))
        rad = .025 + (.89 - .04 * abs(k)) * sin(pi*u)**.72
        s.tube(path, rad, mix(SHELL, MIST, .5 + .25*cos(2*pi*u)), aspect=.63, sides=7)
    for sign in SIDES:
        for k in range(6):
            u = np.linspace(0, 1, 17)
            a = sign * (1.57 + .71*u)
            y = -28 + 5.65*k + 7.2*u - 3.4*sin(pi*u)
            path = mantle(y, a)
            r = .025 + (1.53 - .064*k)*sin(pi*u)**.65
            # Submerged roots at each end keep the gill folds separate
            # from the longitudinal throat pleats at grazing camera angles.
            scale = xyz(sin(a), 0, cos(a))
            path -= scale * (.08 + .21*cos(pi*u)**2)[:, None]
            s.tube(path, r, mix(INK, WINE, .64*u), aspect=.42, up=(sign, 0, -1))
            path[:, 1] -= r * .92
            ridge = mix(TIDE*.71, MIST, .23 + .4*u + .23*cos(13*u + k*.33))
            s.tube(path, r*.80, ridge, aspect=.91, up=(sign, 0, -1))


# Cut the trunk at a real cross section. A continuous skin turns over
# the rim and back down the throat. Station zero is the seam, 4 the
# leading edge and 11 the closed end of the recessed lumen.
CHEEK = -46.25
MUCOSA = np.array([.34, .066, .102])
CARMINE = np.array([.138, .022, .053])
COPPER = np.array([.67, .236, .125])
NACRE = np.array([.59, .43, .395])


def pharynx(t, a):
    """A flattened, double-arched scoop. The tissue folds into a deep valve."""
    u, v = sin(a), cos(a)
    width, height, center, depth, slope = profile(t, [
        (0, 12.4, 4.2, 1.3, CHEEK, 0.),
        (1, 14.25, 8.36, .11, -48.6, 1.36),
        (2, 15.78, 9.24, -.45, -52., 3.14),
        (3, 15.48, 9.62, -1.05, -55.37, 4.36),
        (4, 14.09, 8.22, -1.55, -56.42, 4.94),
        (5, 13.30, 6.74, -1.49, -55.14, 4.60),
        (6, 12.76, 6.52, -1.25, -52.34, 4.16),
        (7, 10.36, 5.51, -.94, -50.11, 3.2),
        (8, 8.69, 4.4, -.48, -47.1, 2.4),
        (9, 6.22, 3.42, -.36, -43.09, 1.5),
        (10, 3.1, 1.74, -.3, -39.82, .55),
        (11, .02, .02, -.14, -37.43, 0.)])
    inside = soft((t - 4.1)*1.45)
    moisture = .19*cos(22*a + .55*sin(5*a) + .43*t)
    floor = (1 - v)*.5
    # Central notch in the roof, wide floor, commissures swept upward.
    r = 1 + .087*u*u + .019*sin(5*a-.41*t) + .016*cos(8*a-.83)
    channels = (.067*sin(14*a + 1.3*sin(t) + .56*sin(5*a))
                + .027*cos(25*a - .68*t) + .062*cos(5.71*t + 1.1*sin(3*a)))
    r += inside * channels
    height *= 1 - .23 * soft((t-5.15)/2)
    center += .73*soft((t-5.45)/2)
    x = u * width * (1 + .085*v - .13*floor*floor + .45*(r-1))
    y = depth + slope*u**2 + .75*v + moisture*.47
    z = center + height * (v*r - .137*soft(v*2)*np.exp(-11*u*u) + .095*u*u)
    return mix(mantle(CHEEK + np.zeros_like(a), a), xyz(x, y, z), soft(t))


def mouth(s):
    # Color by depth and angular exposure. Wet folds turn from cool mineral
    # enamel to rose and plum, then into the shadow of the central valve.
    t, a = grid(82, 121)
    t, a = t*11, (2*a - 1)*pi
    tissue = pharynx(t, a)
    cells = sin(21*a + .54*sin(9*a) + .68*t)
    grain = .5 + .35*sin(6*a + t*.43) + .15*cells
    skin = mix(SHELL, TIDE*.7, .8*grain)
    skin = mix(skin, MIST, .63*soft(-cos(a)*2))
    skin = mix(skin, INK, .73*soft((t - 2.6)*1.6))
    skin = mix(skin, PEARL, (.36+.24*grain)*np.exp(-((t-3.28)/.19)**2))
    skin = mix(skin, NACRE, (.36+.31*grain)*np.exp(-((t-4.06)/.43)**2))
    lining = mix(CARMINE, MUCOSA, grain)
    lining = mix(lining, COPPER, .5*soft(cells)*soft((6.21-t)*1.4))
    lining *= (.43 + .49*soft(7.8-t) + .20*sin(5.6*t+1.16*sin(3*a)))[..., None]
    color = mix(skin, lining, soft((t-4.03)*1.31))
    color = mix(color, WINE*.11, soft(.41*(t-8)))
    s.patch(tissue, color, [0, -1, 0], "breath")

    # A pair of folded muscular valves closes the lumen well behind the
    # gills. Stagger the lobes instead of pinching all the rows to a pole.
    for sign in SIDES:
        u, v = grid(31, 17)
        t = pi*(2*u-1)
        k = (1+cos(t*.5))*.5
        x = 6.14*sin(.49*t)
        y = -43.18 + .57*cos(t*1.6) + .42*sign
        z = sign*(1.33+.26*cos(t)) + .42*sin(1.26*t)
        a = 2*pi*v
        yoke = xyz(0, 1.91*cos(a)*k, (1.51+.21*cos(3.3*t))*sin(a)*k)
        throat = xyz(x, y, z) + yoke
        tint = mix(CARMINE, INK, .64+.19*cos(9*t + sin(a)))
        tint = mix(tint, MUCOSA*.86, .53*soft(-sign*sin(a)*2-.81)*soft(-cos(a)*2))
        s.patch(throat, tint, yoke, "breath")

        # Throat drums: pleated lips that continue around both cheeks.
        for row, depth in enumerate((2.12, 2.73, 3.31, 3.94, 4.64, 5.76, 7.22, 8.49)):
            u = np.linspace(0, 1, 61)
            a = sign*(.075 + (pi-.16)*u)
            t = depth + .15*sin(a*3 + row*.73) + .055*cos(13*a + row*.6)
            center = pharynx(t, a)
            color = (VIOLET, SHELL, MIST, TIDE, COPPER, CARMINE, MUCOSA, WINE)[row]
            edge = (TIDE, TIDE, PEARL, MIST, NACRE, MUCOSA, COPPER, MUCOSA)[row]
            r = (.25 + .08*sin(6*a + row*1.4)) * (.06 + sin(pi*u)**.58)
            col = mix(color, edge, .26 + .25*cos(9*a + t))
            s.tube(center, r, col, "breath", aspect=1.12, up=(0, -1, 0))
        # Two banks of backward-curving filter leaves. Each buried root
        # runs along the inner cheek, each tapered web twists into the flow.
        for k in range(10):
            u, v = grid(16, 11)
            a0 = .34 + .239*k + .027*sin(k*2.71 + sign*.81)
            a = sign*(a0 - .39*sin(u*pi*.8) + .11*u)
            depth = 5.26 + .12*cos(k*1.9) + 2.88*u
            root = pharynx(depth, a)
            # Keep the folded section open even at a buried end. A pinched
            # ring collapses its tangents and turns black in the PBR shader.
            reach = .048 + (2.19 + 1.34*sin(a0) + .63*cos(3.8*k + sign)) * sin(pi*u)**.83
            radial = xyz(sin(a), 0, cos(a))
            side = xyz(cos(a), 0, -sin(a))
            # Slide the free lip down and under its neighbor. A narrow
            # translucent-looking edge catches the cold sky at grazing angles.
            a1 = 2*pi*v
            lip = .5 - .5*cos(a1)
            fall = reach * (.28 - 1.28*lip) + .24*cos(pi*u)**8
            twist = reach * (.36*lip*sin(3.3*u + .58) + .11*sin(a1))
            ring = (radial * fall[..., None] + side * twist[..., None])
            pos = root + ring + xyz(0, -.24*reach*lip, -(lip*reach)**1.08*.24)
            col = mix(WINE, MUCOSA, .19+.66*lip+.10*sin(k*1.8))
            col = mix(col, COPPER, .68*soft(3.8*(lip-.6)))
            col = mix(col, NACRE, .69*soft((lip-.92)*15))
            col = col * (.65 + .32*cos(4*u-1.37) + .12*sin(28*u+k))[..., None]
            s.patch(pos, col, ring, "breath")

        # A soft, branching throat floor, seen through the two filter fans.
        for k in range(3):
            u = np.linspace(0, 1, 28)
            a = sign*(3.095 - k*.16 - .168*sin(u*pi) - .061*cos(k+u*5))
            path = pharynx(4.86 + .32*k + 4.63*u, a)
            width = .074 + (.49 - k*.068)*sin(pi*u)**.78
            path[:, 2] += .03*width
            s.tube(path, width, mix(MUCOSA, CARMINE, u), "breath", aspect=1.42)
            path[:, 2] += width*1.20
            s.tube(path, width*.3, mix(COPPER, MUCOSA, u), "breath", sides=6)

        # Paired arches over the intake. Fluted leading edges disappear
        # under the forehead keels and shelter small sensory pits.
        for k in range(3):
            u = np.linspace(0, 1, 30)
            arc = sign*(.11 + .24*k + .11*sin(3.3*u))
            t = 3.73*(1-u)
            head = pharynx(t, arc)
            back = mantle(CHEEK + (u-.5)*19, arc)
            anchor = mix(head, back, soft((u-.47)*5))
            r = .028 + (1.28-.16*k)*sin(pi*u)**.78
            col = mix(SHELL, TIDE, .39 + .36*sin(6*u + .86*k))
            s.tube(anchor, r, col, "breath")
            anchor[:, 2] += r*.76
            s.tube(anchor, r*.2, mix(MIST, SHELL, u), "breath", sides=7)
        for k in range(13):
            a = sign*(.33 + .158*k + .035*sin(k*2.31))
            p = pharynx(3.66+.067*sin(4*k), a)
            r = .16 + .12*cos(k*2.33 + .62*sign)
            s.oval(p, (r, .75*r, r), mix(PEARL, COPPER, .33*(1+sin(k))),
                   "breath", steps=6, sides=7)


def build_face(s):
    mouth(s)

    # Paired, rolled feeding lobes unfold from the cheeks. A thick leading
    # lip and shaded inner groove make their curl visible from below as well.
    for sign in SIDES:
        u, v = grid(31, 19)
        x, y, z, width, depth = profile(u, [
            (0, 12.1, -35, -2, 1, 1), (.25, 15.1, -42, -3.3, 3.6, 2.9),
            (.56, 18.4, -49.4, -3.6, 3.33, 3.8), (.78, 19, -54.1, -1.9, 2.75, 2.2),
            (.94, 17.8, -57.1, .31, 1.19, .9), (1, 17.1, -57.9, .77, .045, .04)])
        a = 2*pi*v
        curl = soft((u - .17)*2)
        ring = xyz(sign*width * (cos(a) + .81*curl*sin(a)**2),
                   depth * .46*curl*sin(a), depth*sin(a))
        col = mix(INK, TIDE, soft(sin(a) + .2) * (.72 + .17*cos(11*a+9*u)))
        col = mix(col, INK, .90*soft(-cos(a)*2) * curl)
        col = mix(col, PEARL, .78*soft((abs(sin(a)) - .78)*5) * curl)
        s.patch(xyz(sign*x, y, z) + ring, col, ring, s.rig.palps[sign])
        for k in range(3):
            t = np.linspace(0, 1, 18)
            px, py, pz, r = profile(t, [
                (0, 14.4, -40, -3.49, .1), (.20, 17, -46, -5.4, .68),
                (.48, 17.1, -51.27, -8.51, .42), (.81, 15.8, -54.2, -8.62, .24),
                (1, 14.16, -55.2, -7.14, .035)])
            path = xyz(sign*(px - k*1.42*sin(pi*.81*t)), py + k*1.44*t, pz - k*1.03*t)
            s.tube(path, r, mix(TIDE*.5, MIST, t), s.rig.palps[sign], aspect=.64)

        # The aperture follows the curvature of the cheek. Hood, iris
        # and catchlight share one surface inside the mantle recess.
        u, v = grid(59, 33)
        u, v = 2*u - 1, 2*v - 1
        u, v = .60*u + .40*u**3, .73*v + .27*v**3
        y = -43.28 + 3.64*u
        z = 1.53 - .24*u + 1.67*v
        rx, rz, center = profile(y, HULL)
        cheek = rx * np.sqrt(1 - ((z - center) / rz)**2)
        aperture = (.82 - .12*u) * np.maximum(0, 1 - (1.19*u)**2)
        edge = abs(1.67*v) - aperture
        lid = np.exp(-((edge - .34)/.33)**2) * soft(3.6*(1 - abs(u)))
        fade = soft(2.4*(1 - u*u - v*v))
        depth = -.28 - .05*v + .62*lid + .10*soft(1 - (u*3)**2)
        x = cheek + fade * (depth + .19) - .19
        skin = mix(VIOLET, SHELL, .5*lid)
        skin = mix(skin, INK, soft((.47 - edge)*3))
        axis = u + .064 - .176*v
        iris = np.hypot(axis*3.62, (v + .035)*2.79)
        amber = soft((1.10 - iris)*12) * soft((iris - .62)*11)
        eye = mix(INK*.12, mix(GOLD, MIST, .46)*.42, amber * (.77 - .51*v))
        eye = mix(eye, TIDE*.56, .54*soft((edge + .26)*8)*soft(-v*6))
        glint = np.hypot((axis + .092)*17, (v - .082)*18)
        eye = mix(eye, PEARL*1.28, soft(1.54 - glint))
        pigment = mix(skin, eye, soft((.06 - edge)*8))
        s.patch(xyz(sign*x, y, z), pigment, [sign, 0, 0], loop=False)

        u = np.linspace(0, 1, 25)
        x, y, z, radius = profile(u, [
            (0, 2.5, -50.42, 2.73, .16), (.23, 10, -46.4, 3.33, 2.15),
            (.47, 15.6, -42, 3.89, 1.78), (.76, 18.3, -33.8, 3.63, 1.29),
            (1, 17.6, -23.7, 2.95, .04)])
        s.tube(xyz(sign*x, y, z), radius, mix(SHELL, VIOLET, u), aspect=.84)
        # A band of small pale organs runs up each orbital plate.
        for k in range(7):
            f = .21 + k*.061
            point = np.array([np.interp(f, u, axis) for axis in (x, y, z)])
            r = np.interp(f, u, radius)
            point += xyz(.41*r, -.36*r, .68*r)
            point[0] *= sign
            size = .31 + .30*sin(pi*k/7)
            s.oval(point, [size, size*.72, size*.42], PEARL*.79, steps=6, sides=8)
        for k in range(3):
            arc = np.linspace(0, 1, 19)
            x0, y0, z0, r = profile(arc, [
                (0, 6, -49, .57, .08), (.27, 11.8, -46.2, .11, .74),
                (.52, 15.54, -42.55, -.14, .68), (.76, 17.88, -37, .38, .62),
                (1, 18.25, -25, 1.04, .05)])
            path = xyz(sign * (x0 - .17*k), y0 + .22*k, z0 - .68*k)
            s.tube(path, r * (1 - .11*k), [VIOLET, TIDE, INK][k], sides=7)
        s.tube(xyz(sign*(x + .65*radius), y - .6*radius, z + .16*radius),
               radius*.171, mix(PEARL*.48, TIDE, u))


def build_lobes(s):
    for sign, side in zip(SIDES, ("L", "R")):
        # Thick leading spar, then thin web. Cosine sampling concentrates
        # loops at both edges without creating a seam along the tip.
        u, v = grid(65, 61)
        a = 2*pi*v
        chord = .5 - .5*cos(a)
        x, lead, trail, z, thickness = profile(u, [
            (0, 3.8, -38, 19, 0, .13), (.12, 16, -38, 24, 2, 4.15),
            (.29, 26.5, -34, 19, 3.9, 3.9), (.48, 38, -27, 15.2, 4.4, 2.8),
            (.67, 49.5, -17, 15, 3.5, 1.89), (.84, 60, -6, 15, 2.65, 1.2),
            (.95, 66, 1.9, 12.6, 4.65, .69), (1, 69, 9.1, 9.6, 7.9, .09)])
        ribs = .5 + .5 * cos(2*pi*(12*u + 1.37*chord - .7*chord**2))
        rays = ribs**4 * sin(pi*u)
        y = lead + chord * (trail - lead + (1.47*ribs - 1.0)*chord**7*sin(pi*u))
        sheet = 1.48*sin(2*pi*chord) + .87*rays*chord
        sheet += 2.6 * chord**3 * sin(3*pi*u + .7) - 2.4*chord
        sheet *= soft((1-u)*10)
        h = thickness * sin(a) * (1.48 - 1.24*chord + .24*rays)
        mid = z + sheet
        pos = xyz(sign*x, y, mid + h)
        outward = xyz(0, -cos(a), sin(a))
        col = mix([.18, .13, .244], [.24, .222, .335], soft(-sin(a)*5))
        col = mix(col, [.26, .36, .45], .87*soft((.058 - chord)*19))
        col = mix(col, [.32, .47, .55], .8*soft((chord - .935)*16))
        col = col * (1 + .20 * rays)[..., None]
        s.patch(pos, col, outward, side, chart=(u, chord))

        # Swept pelvic fins and a crescent fluke, both bound to the spine.
        u, v = grid(28, 21)
        a = 2*pi*v
        c = .5 - .5*cos(a)
        for x, y, z, breadth, depth in [
                (3.4 + 20.6*u, 6 + 26*u**1.4, -1.5 - 4.0*sin(pi*u),
                 16*(1-u)**.63, 2.3*(1-u)**.68),
                (-.4 + 19*u, 47.2 + 18.2*u**1.7, 1.5 + 3.3*u - 1.1*sin(pi*u),
                 10.9*(1-u)**.54 + 4.5*sin(pi*u),
                 (.67 + 1.68*soft(u*4))*(1-u)**.73)]:
            ring = xyz(0, (breadth + .09)*(c-.5), (depth+.04)*sin(a)*(1.3-c))
            pos = xyz(sign*x, y + .5*breadth, z + sin(2*pi*c)*(1-u)) + ring
            col = mix(INK, SHELL, .58 + .29*sin(25*u + 7*c))
            col = mix(col, TIDE, soft(6*(u - .78)))
            col = mix(col, PEARL, .57*soft(10*(abs(c-.5) - .39)))
            col = mix(col, TIDE, .85*soft(1 - 9*abs(c - .5 - .11*sin(13*u))))
            s.patch(pos, col, ring)


def build_colony(s):
    """Attached life finds purchase in the seams of the gill folds and keels."""
    for sign in SIDES:
        for k, joint in enumerate(s.rig.streamers[sign]):
            anchor = mantle(-17 + 5.7*k, sign*(pi - .67))
            u = np.linspace(0, 1, 26)
            length = 13 + 1.7*k + 1.2*cos(4*k + sign)
            t = u*length
            x = sign*(.25*t + u*sin(t*.66 + 2*k))
            y = t*(.41 + .6*u)
            z = .96 - .56*t - (3.5 + k)*sin(3.51*u) + u*sin(t*.89)
            arm = anchor + xyz(x, y, z)
            radius = .52*(1-u)**1.45 + .14 + .14*sin(3*pi*u)**2
            col = mix(INK, TIDE, soft(1.6*u))
            col = mix(col, PEARL, soft((u-.75)*4)*.67)
            s.tube(arm, radius, col, joint, aspect=.62, sides=7, up=(sign, 0, 0))
            for i in range(7, 25, 4):
                bud = arm[i]
                scale = .31+.31*abs(sin(i+.3*k))
                s.oval(bud, [scale, scale*.63, scale*.74], mix(TIDE, PEARL, u[i]*.75),
                       joint, steps=5, sides=7)
                along = np.linspace(0, 1, 10)
                branch = bud + xyz(sign*along*(1.4+.8*cos(i)), 3.62*along,
                                   -1.6*sin(2.3*along))
                width = .034 + scale*.74*sin(pi*along)**.72
                s.tube(branch, width, mix(TIDE, MIST, along), joint, aspect=.41, sides=5)

    rng = np.random.default_rng(613)
    _, v = grid(7, 8)
    radii = np.asarray([.69, .98, .8, .82, .64, .52, .14])[:, None]
    depth = np.asarray([-.62, .22, .82, 1.10, 1.18, .97, .5])[:, None]
    color = np.asarray([INK, WINE, SHELL, TIDE, PEARL, WINE, INK])[:, None]
    for sign in SIDES:
        for y0, a0, count in [(-24, .52, 7), (-9, .85, 12), (6, .64, 5), (18, .1, 3)]:
            for _ in range(count):
                y = y0 + rng.normal(0, 2.05)
                a = sign * (a0 + rng.normal(0, .066))
                r = rng.uniform(.44, 1.24)
                origin = mantle(y, a)
                up = xyz(sin(a), .26, cos(a))
                local = xyz(radii*cos(2*pi*v), radii*sin(2*pi*v), 0)
                ring = local @ np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [0, 0, 1]])
                s.patch(origin + r*(ring + depth[..., None]*up), color, ring)


def skin_maps():
    """Paint the two halves of one atlas. The fin chart follows its rays.

    The lower chart wraps lofts and smaller volumes. A shallow, broken
    reticulum and striae perturb the coat normal without adding silhouettes.
    """
    n = 1024
    rng = np.random.default_rng(77)

    def noise(size):
        data = rng.standard_normal((size//2, size)).astype(np.float32)
        return np.array(Image.fromarray(data).resize((n, n//2), Image.Resampling.BICUBIC))

    v, u = grid(n//2, n)
    u = (u - .005) / .99
    v = (v - .02) / .96
    broad = noise(14)*.55 + noise(31)*.25 + noise(80)*.12
    fine = noise(195)*.36 + noise(434)*.22 + noise(803)*.1
    t = u + .005*broad + .0012*fine
    c = v + .018*broad + .005*fine
    rib = 12*t + 1.37*c - .7*c*c
    fold = abs(sin(pi * rib))
    branch = abs(sin(pi*(rib*3 - .34*sin(17*c) + 2*c)))
    wave = abs(sin(12*t + 9*c + 2*sin(2*pi*t) + 3*fine*.12))
    veins = np.exp(-11*fold) + .33*np.exp(-8*branch)
    satin = .5 + .5*cos(pi*2*rib)
    field = mix([.28, .25, .43], [.69, .56, .84], satin + .05*broad)
    field *= (.95 - .27*wave + .18*broad + .1*fine)[..., None]

    # A pair of broken crescents run along each lobe. Secondary crescents
    # around dark ocelli are interrupted at the fine branching rays.
    arch = c + .46*(t-.52)**2 + .04*cos(2*pi*rib)
    field = mix(field, [.62, .91, .97], soft((.093 - abs(arch - .28))*13)*.9)
    field = mix(field, [.82, .59, .78], soft((.15 - abs(arch - .64))*6)*.65)
    field = mix(field, [.33, .68, .78], soft((c-.73)*5))
    field = mix(field, [.92, .98, 1], soft((v-.94)*18) + soft((.1-v)*10))
    field = mix(field, [.18, .21, .34], np.minimum(1, veins)*.69)
    markings = np.zeros_like(broad)
    for k in range(8):
        center = .438 - .096*sin(k*.55)
        span = (.5 + k + 2 - 1.37*center + .7*center**2) / 12
        r = np.hypot((t-span)/(.026 + .009*sin(k*.47)),
                     (c-center + (t-span)*.72)/(.073 + .026*sin(k*.61)))
        field = mix(field, [.112, .111, .20], soft((1.46-r)*4))
        markings += .95*soft((.35 - abs(r-.86))*4)*soft(2.8*(c-center)+.62)
    petrol = soft(.5 + .42*broad + .24*fine + .18*wave)
    field = mix(field, [.099, .36, .46], soft((.26-abs(c-.65))*4.8) * petrol)
    field = mix(field, [.37, .92, .91], markings)
    bone = soft(2.8*(broad + .42*fine - .3))
    field = mix(field, [.99, .86, .632], .85*bone*soft(16*(.068-abs(arch-.28))))
    field = mix(field, [.13, .37, .48], soft((v-.085)*30) * soft((.24-c)*17)*.78)
    for _ in range(445):
        x = rng.uniform(.11, .96)
        y = rng.choice([.22, .54, .75]) + rng.normal(0, .047)
        rad = rng.uniform(1.2, 7.1)
        i, j = int((.005+x*.99)*n), int((.02+y*.96)*n/2)
        region = np.s_[max(0, j-10):j+10, max(0, i-10):i+10]
        r = np.hypot((t[region]-x)*n, (c[region]-y)*n/2)
        field[region] = mix(field[region], [.98, .84, .67] if y < .62 else [.51, .95, .83], soft(rad+1-r))
    skin = .86 + .12*broad + .115*fine + .05*sin(135*v + 10*t + 4*broad)
    body = xyz(skin, skin, skin)
    body = mix(body, [.23, .42, .64], soft((.03 - broad + .32*fine)*.84)*.57)
    pigment = np.concatenate([field, body])
    color = np.clip(pigment, .05, 1.) ** (1/2.2)

    cells = abs(sin(345*t + 7*broad + 1.1*cos(250*c)) * sin(211*c + 4*broad))
    height = .26*cells + .18*fine + .25*broad
    relief = np.concatenate([height + .65*veins + .4*markings, height])
    # Filter the height field before taking derivatives. A normal map
    # half the pigment resolution keeps the film from sparkling at range.
    relief = relief.reshape(n//2, 2, n//2, 2).mean(axis=(1, 3))
    dy, dx = np.gradient(relief)
    normals = unit(xyz(-dx, dy, 1.0)) * .5 + .5
    return [np.rint(layer * 255).astype(np.uint8) for layer in (color, normals)]


def export(surface, path):
    rig = surface.rig
    binary = bytearray()
    views, accessors, textures, images = [], [], [], []

    def view(data):
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
        binary.extend(data)
        binary.extend(bytes(-len(binary) % 4))
        return len(views) - 1

    def accessor(values, dtype="f4", bounds=False, normalized=False):
        values = np.asarray(values, dtype=dtype)
        components = {"f4": 5126, "u1": 5121, "u2": 5123, "u4": 5125}
        shape = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}
        size = values.size // len(values)
        acc = dict(bufferView=view(values.tobytes()), componentType=components[dtype],
                   count=len(values), type=shape[size])
        if bounds:
            acc.update(min=np.atleast_1d(values.min(axis=0)).tolist(),
                       max=np.atleast_1d(values.max(axis=0)).tolist())
        if normalized:
            acc.update(normalized=True)
        accessors.append(acc)
        return len(accessors) - 1

    attrs = {}
    for key in surface.data[0]:
        vals = np.concatenate([chunk[key] for chunk in surface.data])
        if not np.isfinite(vals).all():
            raise ValueError(key)
        if key in ("NORMAL", "TANGENT"):
            if np.max(abs(np.linalg.norm(vals[:, :3], axis=1) - 1)) > 1e-5:
                raise ValueError(f"Degenerate {key} at a loft boundary")
            if key == "TANGENT" and np.any(abs(vals[:, 3]) != 1):
                raise ValueError("Missing tangent handedness")
        if key == "COLOR_0":
            rgba = np.column_stack([vals, np.ones(len(vals))])
            attrs[key] = accessor(np.rint(rgba.clip(0, 1)*255), "u1", normalized=True)
        elif key == "JOINTS_0":
            attrs[key] = accessor(vals, "u1")
        elif key == "WEIGHTS_0":
            attrs[key] = accessor(vals, "u1", normalized=True)
        elif key == "TEXCOORD_0":
            attrs[key] = accessor(np.rint(vals*65535), "u2", normalized=True)
        else:
            attrs[key] = accessor(vals, bounds=key == "POSITION")
    indices = np.concatenate(surface.indices).ravel()
    index = accessor(indices, "u2" if surface.size < 65536 else "u4")
    mesh = dict(name="Leviathan_Hull", primitives=[dict(attributes=attrs, indices=index, material=0)])
    for bitmap in skin_maps():
        png = BytesIO()
        Image.fromarray(bitmap).save(png, format="PNG", compress_level=8)
        textures.append(dict(source=len(images)))
        images.append(dict(bufferView=view(png.getvalue()), mimeType="image/png"))
    pbr = dict(baseColorTexture=dict(index=0), roughnessFactor=.53, metallicFactor=0.)
    material = dict(name="Leviathan_Mantle", pbrMetallicRoughness=pbr,
                    normalTexture=dict(index=1, scale=.74))
    joints = list(range(2, 2 + len(rig.names)))
    nodes = [dict(name="LeviathanRig", children=[1, 2]),
             dict(name="Leviathan_Hull", mesh=0, skin=0)]
    ibm = np.tile(np.eye(4), (len(joints), 1, 1))
    ibm[:, 3, :3] = -np.array(rig.bind)
    skin = dict(name="LeviathanRig", skeleton=2, joints=joints,
                inverseBindMatrices=accessor(ibm.reshape(-1, 16)))
    time = accessor(rig.t, bounds=True)
    clips, channels = [], []
    for n, name, bind, poses in zip(joints, rig.names, rig.bind, rig.poses):
        nodes.append(dict(name=name, translation=bind.tolist()))
        for key, values in poses.items():
            if np.ptp(values, axis=0).max() < 1.e-8:
                continue
            channels.append(dict(sampler=len(clips), target=dict(node=n, path=key)))
            clips.append(dict(input=time, output=accessor(values)))
    nodes[2]["children"] = joints[1:]
    animation = dict(name="Animation", samplers=clips, channels=channels)
    document = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])],
                    nodes=nodes, meshes=[mesh], materials=[material], skins=[skin],
                    animations=[animation], textures=textures, images=images,
                    buffers=[dict(byteLength=len(binary))], bufferViews=views, accessors=accessors)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pack_glb(document, binary))
    print(f"{path}: {surface.size} vertices, {len(indices)//3} triangles, "
          f"{len(joints)} joints, {path.stat().st_size} bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--portrait", type=Path)
    args = parser.parse_args()
    s = Surface()
    build_trunk(s)
    build_face(s)
    build_lobes(s)
    build_colony(s)
    export(s, args.out)
    if args.preview or args.portrait:
        cmd = [os.environ.get("THAW_BLENDER", "blender"), "-b", "--factory-startup",
               "-t", "2", "--python-exit-code", "1", "--python",
               str(Path(__file__).with_name("render_leviathan.py")), "--",
               str(args.out.resolve())]
        for flag, path in [("--preview", args.preview), ("--portrait", args.portrait)]:
            if path:
                cmd.extend([flag, str(path.resolve())])
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
