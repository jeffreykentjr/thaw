"""Install the expedition's pressure shells on the four-bay survey bench.

Run from the repository root with .venv/bin/python tools/viewer/build_nansen_bench.py.
The four work surfaces and service anchors are the measured apron meshes.
"""
from pathlib import Path

import numpy as np

from finish_expedition_kit import Scene, material_map
import polar_station as kit

HERE = Path(__file__).resolve().parent
TARGET = HERE.parents[1] / "thaw-viewer/assets/mesh/nansen_bench.glb"


def workbench(shell, windows, index, x, z):
    """Keep the touch screen exposed. Put the feed and vents behind it."""
    trim = (kit.VERMILION, kit.BRASS, kit.TEAL, kit.ALLOY)[index]
    def panel(dx, h, dz, width, height, depth, paint, finish=kit.COAT):
        shell.box(np.array((x+dx, h, z+dz)), (width, height, depth), paint, slot=finish)

    panel(0, 1.3, 0, 12.3, 1.4, 5.8, kit.NIGHT)
    panel(0, 8.75, 0.25, 12, 0.56, 6, trim)
    panel(0, 9.95, 0.1, 12.45, 0.63, 6.7, kit.STEEL)
    panel(0, 5.53, 2.7, 10.9, 6.23, 0.51, kit.SEAL)
    panel(0, 6.6, 3.02, 9.3, 3.23, 0.22, kit.ALLOY, kit.GRILLE)
    panel(0, 3.61, 3.02, 9.3, 1.1, 0.24, kit.BRASS, kit.HAZARD)
    for sign in (-1, 1):
        panel(sign*5.5, 5.12, 0, 1.03, 6.9, 5.17, kit.ALLOY, kit.SHEET)
        panel(sign*6.07, 5.2, 0, 0.19, 6.34, 4.6, trim)
        panel(sign*6.23, 5.2, 0, 0.18, 4.47, 3.8, kit.STEEL, kit.GRILLE)
        panel(sign*5.28, 5.23, -2.69, 0.38, 7.51, 0.45, kit.COPPER)
        panel(sign*3.7, 5.12, -2.54, 2.4, 2.08, 0.11, kit.TEAL, kit.DIAL)
        panel(sign*7.52, 0.77, 0.0, 0.55, 0.23, 15.27, kit.VERMILION)
        windows.box(np.array((x+sign*5.16, 10.3, z-2.2)), (1.56,0.28,0.3),kit.AMBER)
    panel(0, 11., 0.0, 4.4, 2.24, 1.15, kit.NIGHT)
    panel(0, 11., 0.64, 4.02, 1.89, 0.21, kit.WHITE, (kit.HEAT,kit.POWER,kit.LAB,kit.HAB)[index])


def build():
    scene = Scene(HERE / "spacious_station/candidate/assets/mesh/station-ice-six-console-aprons.glb")
    doc = scene.doc
    nodes = [node for node in doc["nodes"]
             if "mesh" not in node or node["name"].startswith("service_bay_")
             or node.get("translation", [0, None, 0])[1] == 1]
    doc["nodes"] = nodes
    painted, masks = kit.chart()
    opaque = len(doc["materials"])
    albedo = material_map(scene, "Expedition enamel", painted)
    roughness = material_map(scene, "Blown metal", masks)
    albedo["texCoord"] = roughness["texCoord"] = 0
    doc["materials"].extend([
        dict(name="Nansen enamel and spun brass", pbrMetallicRoughness=dict(
            baseColorTexture=albedo, metallicRoughnessTexture=roughness), occlusionTexture=roughness),
        dict(name="station_windows", emissiveFactor=[1.0, 0.65, 0.29],
             pbrMetallicRoughness=dict(metallicFactor=0.2, roughnessFactor=0.3)),
    ])
    pads = [(-70, 45), (-25, 60), (25, 60), (70, 45)]
    for name, make, shift, args in [
        *((f"service_bay_{i}", workbench, (0, 0, 0), (i, x, z))
          for i, (x,z) in enumerate(pads)),
        ("habitat", kit.pressure_dome, (0, 0, 0), ()),
        ("west_hut", kit.hut, (0, 0, 0), (-85, -55, False)),
        ("east_hut", kit.hut, (0, 0, 0), (90, -75, True)),
        ("storage", kit.condensers, (25, 0, 0), ()),
        ("utilities", kit.boiler, (50, 0, 25), ()),
        ("communications", kit.aerial, (4, 0, -51.53), ()),
    ]:
        shell, windows = kit.Fabrication(), kit.Fabrication()
        make(shell, windows, *args)
        for suffix, model, mat in [("hull", shell, opaque), ("windows", windows, opaque+1)]:
            if len(model.points) == 0:
                continue
            model.points = np.asarray(model.points) + np.asarray(shift)
            label = f"{name}_{suffix}"
            prim = []
            model.install(scene, mat, prim, shade=suffix == "hull")
            nodes.append(dict(name=label, mesh=len(doc["meshes"])))
            doc["meshes"].append(dict(name=label, primitives=prim))
    meshes = doc["meshes"]
    doc["meshes"] = []
    for node in nodes:
        if "mesh" in node:
            mesh = meshes[node["mesh"]]
            node["mesh"] = len(doc["meshes"])
            doc["meshes"].append(mesh)
    # The power and survey consoles move with their aprons, standing poses
    # and action contact points. Leave a clear exit on either side of the dome.
    roots = set(range(len(nodes)))
    for i, shift in enumerate([(-5, 0, 2), (-20, 0, -89), (12, 0, 14), (17, 0, -16)]):
        assembly = [j for j, part in enumerate(nodes)
                    if part["name"].startswith(f"service_bay_{i}_") or
                    part["name"] in (f"fx_service_approach_{i}", f"fx_service_contact_{i}")]
        roots.difference_update(assembly)
        roots.add(len(nodes))
        nodes.append(dict(name=f"Survey bay {i}", children=assembly, translation=shift))
    doc["scenes"][0]["nodes"] = sorted(roots)
    doc["asset"]["generator"] = "Thaw survey bench"
    scene.save(TARGET)


if __name__ == "__main__":
    build()
