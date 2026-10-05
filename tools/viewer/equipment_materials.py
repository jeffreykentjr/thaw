"""Resolve the field kit's physical materials by their authored names."""

MATERIAL_NAMES = (
    'insulated role enamel',
    'reinforced graphite fabric',
    'grip rubber',
    'woven seam binding',
    'ivory ceramic',
    'titanium alloy',
)


def build_materials(recipe, factory):
    """Create every required role in a stable order, independent of JSON order.

    The factory creates Blender materials in production. Tests can use real
    recipe values without importing Blender or duplicating its resolution.
    """
    definitions = recipe.get('materials', {})
    missing = [name for name in MATERIAL_NAMES if name not in definitions]
    if missing:
        raise ValueError('Missing required equipment materials: ' + ', '.join(missing))
    return {name: factory(name, definitions[name]) for name in MATERIAL_NAMES}
