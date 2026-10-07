"""Resolve the field kit's physical materials and mating dimensions."""

import math

# The annular source meshes use an inscribed polygon, not a circular bore.
COLLAR_SIDES = 24

MATERIAL_NAMES = (
    'insulated role enamel',
    'reinforced graphite fabric',
    'grip rubber',
    'woven seam binding',
    'ivory ceramic',
    'titanium alloy',
)


def build_materials(recipe, factory, names=MATERIAL_NAMES):
    """Create every required role in a stable order, independent of JSON order.

    The factory creates Blender materials in production. Tests can use real
    recipe values without importing Blender or duplicating its resolution.
    """
    definitions = recipe.get('materials', {})
    missing = [name for name in names if name not in definitions]
    if missing:
        raise ValueError('Missing required equipment materials: ' + ', '.join(missing))
    return {name: factory(name, definitions[name]) for name in names}


def validate_transfer_fit(recipe):
    """Reject a closed or colliding vessel/socket pair before Blender exports.

    These are authoring dimensions in meters, consumed by the builder. They
    describe physical clearance, not simulated capacity or successful delivery.
    """
    sample, station = recipe['sample'], recipe['station_interface']
    for group in (sample, station):
        for name, value in group.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f'Invalid transfer dimension: {name}')
    if sample['body_radius_m'] >= sample['cap_radius_m']:
        raise ValueError('Sample caps must retain the body')
    if 2*sample['cap_depth_m'] >= sample['length_m']:
        raise ValueError('Sample caps leave no body')
    # Compare the whole passing envelope with the inner face clearance. A
    # radius-only test misses cap vertices meeting the middle of a bore face.
    bore_clearance = station['socket_radius_m']*math.cos(math.pi/COLLAR_SIDES)
    if bore_clearance <= sample['cap_radius_m']:
        raise ValueError('Station socket cannot admit the sample cap')
    latch_radius = math.hypot(sample['latch_width_m']/2, sample['latch_front_m'])
    if bore_clearance <= latch_radius:
        raise ValueError('Station socket cannot admit the sample latch')
    webbing_radius = math.hypot(sample['webbing_width_m']/2, sample['webbing_front_m'])
    if bore_clearance <= webbing_radius:
        raise ValueError('Station socket cannot admit the retaining webbing')
    if sample['body_length_m'] >= sample['length_m'] or sample['body_length_m'] < sample['length_m']-2*sample['cap_depth_m']:
        raise ValueError('Sample body must meet both pressure caps')
    if sample['webbing_length_m'] > sample['body_length_m']:
        raise ValueError('Retaining webbing overhangs the sample body')
    if station['socket_outer_radius_m'] <= station['socket_radius_m']:
        raise ValueError('Station socket needs a real wall')
    if station['housing_radius_m'] <= station['socket_outer_radius_m']:
        raise ValueError('Station housing must retain the socket rim')
    if station['port_spacing_m'] <= 2*station['housing_radius_m']:
        raise ValueError('Station input and output sockets collide')
    if station['panel_width_m'] <= station['port_spacing_m']+2*station['housing_radius_m']:
        raise ValueError('Station sockets overhang the panel width')
    if station['panel_height_m'] <= 2*station['housing_radius_m']:
        raise ValueError('Station sockets overhang the panel height')
    if station['socket_depth_m'] >= sample['length_m']:
        raise ValueError('Station socket hides the complete sample')
