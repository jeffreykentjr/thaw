"""Optional authored adult topology, retaining all three grown bush layouts.

This constructs fewer profile rings and angular samples before making faces.
It does not decimate an existing mesh or claim legacy rest-geometry identity.
The adult recipe, random draws, origins, palette and complete part roles remain.
"""

from __future__ import annotations


# Keep stalk endpoints, the full flared rim, all three bevel-lip rings and
# the deep throat. The primary grown bush gets an extra outer-profile ring.
OUTER_LARGE = (0, 2, 4, 6, 7, 9, 11, 13, 14)
OUTER_MEDIUM = (0, 2, 4, 6, 7, 9, 12, 14)
INNER = (0, 1, 2, 4, 7, 9, 11)
SOCKET_RESOLUTION = {
    'socket_stem_canopy': (12, 6),
    'socket_tendril': (10, 6),
    'socket_buttress': (8, 4),
}


def profile_samples(ring_count, *, primary, foot):
    if ring_count == 15:
        return OUTER_LARGE if primary and not foot else OUTER_MEDIUM
    if ring_count == 12:
        return INNER
    raise ValueError('budgeted adult requires the complete authored trumpet profile')


def make_part(materials, index):
    from build_fungus_family import Part

    if type(index) is not int or index not in range(3):
        raise ValueError('budgeted adult requires one of its three grown bushes')

    class AdultPart(Part):
        def __init__(self):
            super().__init__(materials, supported=True)
            self.socket_resolution = SOCKET_RESOLUTION

        def lathe(self, rings, sides, material_of, xform, shade=None):
            foot = self.section.startswith('foot_cup_')
            selected = profile_samples(len(rings), primary=index == 0, foot=foot)
            # Evaluate the existing anatomical curves at deliberate control
            # stations. Shade/material functions keep their original parameter
            # indices, so the shorter profile does not shift the throat mask.
            return super().lathe(
                [rings[i] for i in selected], 8 if foot else 20,
                lambda i, s:material_of(selected[i], s), xform,
                None if shade is None else lambda i, t:shade(selected[i], t))

    return AdultPart()
