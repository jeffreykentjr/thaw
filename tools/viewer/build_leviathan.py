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
        self.jaw = self.add("Throat", xyz(0, -34, -3), 0,
                            .031 * sin(th - .8) + .014 * sin(2 * th))
        self.fins = {}
        self.palps = {}
        self.spans = np.array([11., 19, 29, 39, 49, 59, 69])
        for sign, side in zip(SIDES, ("L", "R")):
            self.palps[sign] = self.add(
                "Scoop_" + side, xyz(sign * 14, -37, -1), 0,
                .054 * sin(th - .75), 0, sign * .047 * sin(th - 1.3))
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
    height = z + rz * cos(a) + ridges
    socket = ((y + 43.28) / 3.65)**2 + ((height - 1.53) / 1.66)**2
    x -= np.sign(x) * .83 * soft(1.35 - socket)
    return xyz(x, y, height)


def build_trunk(s):
    t, v = grid(84, 57)
    y = -49.8 + (60 + 49.8) * (.62 * t + .38 * soft(t))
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
                (-47, 51, .27, .17), (-44, 33, .53, .78), (-39, 19, .80, 1.04)]):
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


def build_face(s):
    # A ventral funnel rather than a hinged jaw. Each hemibranch has a
    # row of overlapping vanes running from the crown into the throat.
    jaw = s.rig.jaw
    s.oval([0, -38.4, -4.5], [14.6, 11.6, 3.5], MIST*.52, jaw, steps=14, sides=24)
    s.oval([0, -42.4, -1.34], [14.4, 8.4, 3.14], INK*.30, jaw, steps=12, sides=21)
    # A dark soft palate behind the aperture and a continuous bridge of
    # pale tissue where the two fans meet.
    s.oval([0, -49.66, -2.58], [6.14, 1.77, 3.75], INK*.16, jaw, steps=10, sides=18)
    s.oval([0, -48.26, -6.43], [7.22, 3.12, 2.03], MIST*.63, jaw, steps=11, sides=20)
    for sign in SIDES:
        t, v = grid(61, 8)
        x = 14.2*t + 2.64*v*(1-t) + .73*sin(pi*v)
        z = 2.49 - 3.05*t - (8.3 - 4.5*t)*v
        y = -51.55 + 6.34*(x/14.2)**2 + 1.64*v**2
        ridges = sin(2*pi*14*t)
        front = xyz(sign*x, y + .089*ridges, z)
        color = mix(INK*.11, [.066, .046, .071], soft(.51 - .5*ridges) * sin(pi*v))
        s.patch(front, color, [0, -1, 0], jaw, loop=False)
        for k in range(6):
            u = np.linspace(0, 1, 13)
            t = .016 + k * .149
            x = 14.2*t + 2.84*u*(1-t) + 1.05*sin(pi*u)
            z = 4.02 - 3.78*t - (10.17 - 5.18*t)*u
            y = (-51.88 + 6.34*(x/14.2)**2 + 1.41*u**2
                 + .40*cos(pi*u) + 1.79*(1-u)**5)
            r = (.46 + .058*cos(k))*(.095 + sin(pi*u)**.68)
            col = mix(TIDE*.37, MIST*.57, u)
            s.tube(xyz(sign*x, y, z), r, col, jaw, up=(0, -1, 0), aspect=1.4)
    # Pale throat ridges continue under both fans.
    u = np.linspace(-1, 1, 33)
    for k in range(4):
        x = u*(14 - k*1.48)
        y = -51.53 + 7.89*u**2 + .64*k + 2.15*k*u**2
        z = -5.69 + 1.13*u**2 - .74*k
        r = (.81 - .057*k)*(.07 + .87*cos(.5*pi*u)**.55)
        s.tube(xyz(x, y, z), r, mix(MIST*.84, TIDE, abs(u)), jaw, sides=8)
    # A bony forehead shield overlaps the bases of the filter fans.
    u, v = grid(26, 29)
    a = 2*pi*v
    y, z, width, depth = profile(u, [
        (0, -53.63, -.78, .004, .004), (.13, -52.41, .32, 2.53, 1.84),
        (.27, -51.4, 2.15, 5.94, 1.95), (.56, -47.0, 3.66, 8.26, 2.08),
        (.8, -41.3, 4.5, 8.46, 2.46), (1, -34, 6.45, .08, .08)])
    ring = xyz(width*cos(a), 1.15*cos(a)**2 * sin(pi*u), depth*sin(a))
    col = mix(INK, VIOLET, soft(.5 + .7*sin(a)))
    col = mix(col, TIDE, .84 * soft(12*(.083 - abs(sin(a) - .4))))
    col = mix(col, MIST, .57 * soft((.27-u)*5))
    s.patch(xyz(0, y, z) + ring, col, ring)
    for sign in SIDES:
        for k in range(2):
            t = np.linspace(0, 1, 22)
            x, y, z, r = profile(t, [
                (0, .4, -53.08, .43, .025), (.28, 2.15 + k*1.76, -50.75, 3.86, .78),
                (.55, 3.14 + k*3.02, -46.5, 5.66, 1.12), (.82, 3.82 + k*3.31, -40, 7.64, .94),
                (1, 3.7 + k*3.52, -34, 9.18, .02)])
            path = xyz(sign*x, y + .86*k, z - .41*k)
            s.tube(path, r, mix(SHELL, VIOLET, t), sides=11, aspect=.75)
            path[:, 2] += .57*r
            s.tube(path, .25*r, mix(MIST, TIDE, t), sides=7)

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

        # The ends of the filter vanes disappear under a fleshy overhang.
        t = np.linspace(0, 1, 24)
        x0, y0, z0, r = profile(t, [
            (0, 1, -51.56, .32, .06), (.33, 5.17, -50.37, 1.12, 1.1),
            (.72, 9.63, -47.19, .77, 1.13), (1, 14.26, -42.2, .24, .07)])
        s.tube(xyz(sign*x0, y0, z0), r, mix(INK, VIOLET, t), aspect=.87)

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
        eye = mix(INK*.12, GOLD*.55, amber * (.83 - .55*v))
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
    """Uneven clusters of cup-shaped epibionts settle in the mantle folds."""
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
                r = rng.uniform(.31, 1.05)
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
    pbr = dict(baseColorTexture=dict(index=0), roughnessFactor=.50, metallicFactor=0.)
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
