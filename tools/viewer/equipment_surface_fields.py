"""Physical construction fields for the field kit's three-map surface atlas.

Coordinates and relief heights are meters. Material pigment stays in the GLB
factor. Surface derivatives are evaluated in geometry space, never atlas space.
"""
from __future__ import annotations

import numpy as np

VIEWER_UNITS_PER_METER = 10.
ARM = np.array((1.1, -.45, .55), dtype=float)
ARM /= np.linalg.norm(ARM)
RIGHT = np.cross(ARM, (0., 0., 1.))
RIGHT /= np.linalg.norm(RIGHT)
UP = np.cross(RIGHT, ARM)


def validate_recipe(recipe):
    step = recipe.get('surface_derivative_step_m')
    if not isinstance(step, (int, float)) or not np.isfinite(step) or step <= 0:
        raise ValueError('Invalid equipment physical derivative step')
    fields = recipe.get('surfaces')
    if not isinstance(fields, dict):
        raise ValueError('Equipment requires physical surface fields')
    def check(values):
        for name, value in values.items():
            if isinstance(value, dict):
                check(value)
            elif name.endswith('_m'):
                numbers = np.asarray(value, dtype=float)
                if not np.all(np.isfinite(numbers)):
                    raise ValueError(f'Invalid equipment physical field: {name}')
                if name == 'center_m' or name == 'side_limit_m':
                    continue
                allow_zero = any(word in name for word in ('height', 'compression', 'thickness'))
                if np.any(numbers < 0) or (not allow_zero and np.any(numbers == 0)):
                    raise ValueError(f'Invalid equipment physical field: {name}')
    for values in fields.values():
        check(values)


def smoothstep(low, high, value):
    t = np.clip((value-low)/(high-low), 0., 1.)
    return t*t*(3-2*t)


def band(distance, width):
    return 1-smoothstep(width*.5, width, np.abs(distance))


def yarn(position, values, footprint):
    """Rounded warp/weft yarn, filtered when the source chart cannot resolve it."""
    pitch = values['grain_pitch_m']
    relief = values['grain_height_m']
    resolved = smoothstep(2*footprint, 4*footprint, pitch)
    x, z = position[:, 0], position[:, 2]
    phase_x = (x/pitch) % 1
    phase_z = (z/pitch) % 1
    warp = np.maximum(0, 1-((phase_x-.5)/.42)**2)**2
    weft = np.maximum(0, 1-((phase_z-.5)/.42)**2)**2
    # Interleaving changes which rounded thread passes over the other.
    over = ((np.floor(x/pitch)+np.floor(z/pitch)).astype(int) % 2).astype(float)
    return relief*resolved*((warp+weft)*.35+warp*weft*(over-.5)*.15)


def stitches(distance, along, values):
    seam = band(distance, values['stitch_width_m'])
    phase = (along/values['stitch_pitch_m']) % 1
    dash = smoothstep(.10, .23, phase)*(1-smoothstep(.68, .81, phase))
    return seam*dash


def part_frame(vertices):
    """A fixed physical frame from each authored part, including hinge offsets."""
    vertices = np.unique(vertices, axis=0).astype(float)
    center = (vertices.min(axis=0)+vertices.max(axis=0))*.5
    eigenvalues, vectors = np.linalg.eigh(np.cov((vertices-center).T))
    axes = vectors[:, ::-1].T
    if eigenvalues[1]-eigenvalues[0] <= eigenvalues[2]*1e-5:
        # Circular parts have no geometric minor-axis preference. Anchor their
        # radial orientation to source axes instead of floating-point PCA ties.
        major = axes[0]
        if major[np.argmax(np.abs(major))] < 0:
            major *= -1
        seed = np.eye(3)[np.argmin(np.abs(major))]
        minor = seed-major*np.dot(seed, major)
        minor /= np.linalg.norm(minor)
        axes[1], axes[2] = minor, np.cross(major, minor)
    for axis in axes:
        if axis[np.argmax(np.abs(axis))] < 0:
            axis *= -1
    local = (vertices-center) @ axes.T
    return center, axes, np.max(np.abs(local), axis=0)


def panel_distance(local, extent, inset):
    """Rounded physical panel border with a wide, continuous interior."""
    radii = np.maximum(extent[:2]-inset, inset)
    q = np.linalg.norm(local[:, :2]/radii, axis=1)
    return (q-1)*min(radii)


def construction(position, family, part, recipe, footprint, frame=None):
    """Return grayscale pigment modulation, roughness multiplier and relief."""
    if frame is None:
        raise ValueError('Equipment construction requires a fixed physical part frame')
    values = recipe['surfaces'][family]
    count = len(position)
    base = np.full(count, values['body_base'])
    rough = np.full(count, values['body_roughness'])
    height = np.zeros(count)
    # Every placement uses a fixed geometry-derived anchor. Source coordinate
    # axes retain semantic palm/cover orientation; no feature uses a hinge's
    # arbitrary local origin. PCA coordinates orient broad formed regions.
    anchored = position-frame[0]
    if family in ('fabric', 'binding'):
        height += yarn(anchored, values, footprint)
    if family == 'insulation':
        centered_along = anchored @ ARM
        along = centered_along+(recipe['sleeve']['stations'][0]+recipe['sleeve']['stations'][-1])/20
        radial = anchored-centered_along[:, None]*ARM
        radius = np.linalg.norm(radial, axis=1)
        theta = np.arctan2(radial @ UP, radial @ RIGHT)
        reference_radius = float(np.mean(recipe['sleeve']['radii']))/10
        thread_count = max(2, 2*round(np.pi*reference_radius/values['grain_pitch_m']))
        weave_arc = theta*thread_count*values['grain_pitch_m']/(2*np.pi)
        height += yarn(np.stack((along, np.zeros(count), weave_arc), axis=1), values, footprint)
        angular_distance = radius*np.abs((theta+np.pi/3) % (2*np.pi/3)-np.pi/3)
        transverse = np.min(np.abs(along[:, None]-np.array(recipe['sleeve']['panel_boundaries'])[None, :]/10), axis=1)
        distance = np.minimum(angular_distance, transverse)
        compressed = band(distance, values['reinforcement_width_m'])
        stitch_count = max(1, round(2*np.pi*reference_radius/values['stitch_pitch_m']))
        stitch_arc = theta*stitch_count*values['stitch_pitch_m']/(2*np.pi)
        seam_stitches = np.maximum(stitches(angular_distance, along, values),
                                   stitches(transverse, stitch_arc, values))
        base -= values['reinforcement_contrast']*compressed
        base += values['stitch_contrast']*seam_stitches
        rough -= values['reinforcement_polish']*compressed
        height -= values['seam_compression_m']*compressed
        height += values['stitch_height_m']*seam_stitches
    elif family == 'fabric' and part == 'glove palm':
        patch = values['palm_patch']
        center = np.array(patch['center_m'])
        radii = np.array(patch['radii_m'])
        xz = anchored[:, (0, 2)]-center[[0, 2]][None, :]
        q = np.linalg.norm(xz/radii, axis=1)
        distance = (q-1)*min(radii)
        # This patch is sewn to the palm side, clear of the backhand guards.
        side = 1-smoothstep(patch['side_limit_m'], patch['side_limit_m']+.004, anchored[:, 1])
        inset = (1-smoothstep(-patch['edge_width_m'], patch['edge_width_m'], distance))*side
        theta = np.arctan2(xz[:, 1]/radii[1], xz[:, 0]/radii[0])
        stitch_count = max(1, round(2*np.pi*float(np.mean(radii))/values['stitch_pitch_m']))
        stitch_arc = theta*stitch_count*values['stitch_pitch_m']/(2*np.pi)
        stitch = stitches(distance, stitch_arc, values)*side
        base -= patch['contrast']*inset
        base += values['stitch_contrast']*stitch
        rough -= patch['polish']*inset
        height += patch['thickness_m']*inset+values['stitch_height_m']*stitch
    elif family == 'fabric' and part.startswith('finger ') and part.endswith(' tip'):
        # The same soft grip treatment covers the distal contact surface.
        tip = smoothstep(.004, .010, anchored[:, 0])
        base -= values['fingertip_contrast']*tip
        rough -= values['fingertip_polish']*tip
    elif family == 'binding':
        # Dense tapes have visible selvedges and repeated physical stitches.
        along = anchored @ ARM if 'panel' in part else anchored[:, 0]
        stitch = stitches(np.zeros(count), along, values)
        base += values['stitch_contrast']*stitch
        height += values['stitch_height_m']*stitch
    if part == 'service cover':
        # Two fixed registration bars identify a removable cover, not status.
        width = values.get('mark_width_m', .0009)
        stripe = band(anchored[:, 1]-.003, width)+band(anchored[:, 1]+.003, width)
        length = 1-smoothstep(.006, .0075, np.abs(anchored[:, 2]))
        mark = np.clip(stripe*length, 0, 1)
        base = base*(1-mark)+values.get('mark_base', .43)*mark
    if frame is not None:
        center, axes, extent = frame
        local = (position-center) @ axes.T
        soft_panel = (part == 'glove palm' or part == 'opposing thumb' or
                      part == 'cuff closure strap' or
                      (part.startswith('finger ') and not part.startswith('finger joint')))
        if family == 'fabric' and soft_panel:
            panel = values['sewn_reinforcement']
            distance = panel_distance(local, extent, panel['inset_m'])
            inside = 1-smoothstep(-panel['edge_width_m'], panel['edge_width_m'], distance)
            # Both broad faces receive the same sewn construction. Finger
            # origins are local hinges, so world-side gates miss these faces.
            theta = np.arctan2(local[:, 1], local[:, 0])
            perimeter = 2*np.pi*float(np.mean(extent[:2]))
            count = max(1, round(perimeter/panel['stitch_pitch_m']))
            stitch = stitches(distance, theta*count*panel['stitch_pitch_m']/(2*np.pi), panel)
            base -= panel['contrast']*inside
            base += panel['stitch_contrast']*stitch
            rough -= panel['polish']*inside
            height += panel['thickness_m']*inside+panel['stitch_height_m']*stitch
        elif family == 'rubber' and ('protective panel' in part or part.startswith('knuckle pad')):
            molding = values['protective_molding']
            distance = panel_distance(local, extent, molding['rim_width_m'])
            inside = 1-smoothstep(-molding['edge_width_m'], molding['edge_width_m'], distance)
            base -= molding['contrast']*inside
            rough -= molding['polish']*inside
            height -= molding['recess_height_m']*inside
            # Parallel mold channels subdivide the actual protective insert.
            along = (local[:, 0]+molding['channel_pitch_m']*.5) % molding['channel_pitch_m']-molding['channel_pitch_m']*.5
            channel = band(along, molding['channel_width_m'])*inside
            height -= molding['channel_height_m']*channel
            rough += molding['channel_roughness']*channel
        elif family == 'rubber' and part == 'insulated hand grip':
            grip = values['hand_grip']
            theta = np.arctan2(local[:, 2], local[:, 1])
            radius = np.linalg.norm(local[:, 1:], axis=1)
            distance = radius*np.abs((theta+np.pi/6) % (np.pi/3)-np.pi/6)
            channel = band(distance, grip['channel_width_m'])
            base -= grip['contrast']*channel
            rough += grip['channel_roughness']*channel
            height -= grip['channel_height_m']*channel
        elif family == 'shell' and part == 'sampling instrument body':
            jacket = values['service_jacket']
            distance = local[:, 0]-jacket['center_m']
            coating = band(distance, jacket['width_m'])
            base -= jacket['contrast']*coating
            rough -= jacket['polish']*coating
            height += jacket['thickness_m']*coating
    return np.clip(base, .05, 1), np.clip(rough, .05, 1), height


def relief_gradient(position, family, part, recipe, footprint, frame=None):
    """Central physical derivative, with a step below each construction width."""
    epsilon = recipe['surface_derivative_step_m']
    gradient = np.empty_like(position)
    for axis in range(3):
        offset = np.zeros(3)
        offset[axis] = epsilon
        plus = construction(position+offset, family, part, recipe, footprint, frame)[2]
        minus = construction(position-offset, family, part, recipe, footprint, frame)[2]
        gradient[:, axis] = (plus-minus)/(2*epsilon)
    return gradient


def tangent_normals(gradient, normals, tangents):
    """Express physical relief in the source's authored glTF tangent frame."""
    normals = normals/np.linalg.norm(normals, axis=1)[:, None]
    tangent = tangents[:, :3]-normals*np.sum(tangents[:, :3]*normals, axis=1)[:, None]
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    bitangent = np.cross(normals, tangent)*np.where(tangents[:, 3:] < 0, -1., 1.)
    output = np.stack((-np.sum(gradient*tangent, axis=1),
                       -np.sum(gradient*bitangent, axis=1), np.ones(len(gradient))), axis=1)
    return output/np.linalg.norm(output, axis=1)[:, None]


def feature_edges(position, triangles, angle_degrees=28):
    """Find physical fitting edges by welded topology and geometric dihedral."""
    weld = np.round(position/1e-6).astype(np.int64)
    unique, inverse = np.unique(weld, axis=0, return_inverse=True)
    points = unique.astype(float)*1e-6
    edges = {}
    for triangle in triangles:
        a, b, c = position[triangle]
        normal = np.cross(b-a, c-a)
        length = np.linalg.norm(normal)
        if length < 1e-12:
            continue
        normal /= length
        indices = inverse[triangle]
        for first, second in ((0, 1), (1, 2), (2, 0)):
            key = tuple(sorted((int(indices[first]), int(indices[second]))))
            edges.setdefault(key, []).append(normal)
    limit = np.cos(np.deg2rad(angle_degrees))
    features = [points[list(key)] for key, normals in edges.items()
                if len(normals) > 1 and any(np.dot(normals[0], other) < limit for other in normals[1:])]
    return np.array(features).reshape(-1, 2, 3)


def fitting_wear(position, edges, width):
    """Physical distance to actual fitting edges, independent of UV islands."""
    if not len(edges):
        return np.zeros(len(position))
    distance = np.full(len(position), np.inf)
    for start in range(0, len(edges), 64):
        group = edges[start:start+64]
        delta = group[:, 1]-group[:, 0]
        squared = np.sum(delta*delta, axis=1)
        valid = squared > 1e-16
        group, delta, squared = group[valid], delta[valid], squared[valid]
        if not len(group):
            continue
        for point_start in range(0, len(position), 512):
            p = position[point_start:point_start+512]
            offset = p[:, None, :]-group[None, :, 0]
            along = np.clip(np.sum(offset*delta[None], axis=2)/squared[None], 0, 1)
            separation = offset-along[..., None]*delta[None]
            nearest = np.sqrt(np.min(np.sum(separation*separation, axis=2), axis=1))
            stop = point_start+len(p)
            distance[point_start:stop] = np.minimum(distance[point_start:stop], nearest)
    return band(distance, width)
