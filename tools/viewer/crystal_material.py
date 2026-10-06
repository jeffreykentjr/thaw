"""Physical growth fields for authored crystal prism charts, baked offline."""
from __future__ import annotations

import math


def validate(recipe):
    """Refuse undefined wavelengths and invalid physical material values."""
    for name, value in recipe.items():
        if not isinstance(value, (float, int)) or not math.isfinite(value):
            raise ValueError(f"crystal field {name} must be finite")
        if value < 0:
            raise ValueError(f"crystal field {name} must not be negative")
    for family in ("striation", "inclusion"):
        spacing, width = recipe[f"{family}_spacing_m"], recipe[f"{family}_width_m"]
        if not 0 < width < spacing:
            raise ValueError(f"crystal {family} width must be positive and below its spacing")
        if not 0 <= recipe[f"{family}_contrast"] <= 1:
            raise ValueError(f"crystal {family} contrast must be between zero and one")
    if not 0 <= recipe["roughness"] <= 1:
        raise ValueError("crystal roughness must be between zero and one")
    if recipe["roughness"] + recipe["striation_roughness"] + recipe["inclusion_roughness"] > 1:
        raise ValueError("crystal field roughness exceeds one")


def nodes_for_fields(nodes, links, metric, color, recipe):
    """Build coherent fields from U around a prism and V along its axis."""
    validate(recipe)
    def math_node(operation, a, b=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for index, value in enumerate((a, b)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            else:
                links.new(value, node.inputs[index])
        return node.outputs[0]
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(metric, split.inputs[0])
    u = math_node("MULTIPLY", split.outputs["X"], .1)
    v = math_node("MULTIPLY", split.outputs["Y"], .1)
    def band(coordinate, family, drift=0):
        phase = math_node("MULTIPLY", coordinate, math.tau / recipe[f"{family}_spacing_m"])
        phase = math_node("ADD", phase, drift)
        wave = math_node("ADD", math_node("MULTIPLY", math_node("COSINE", phase), .5), .5)
        width = recipe[f"{family}_width_m"] / recipe[f"{family}_spacing_m"]
        power = math.log(.5) / math.log(.5 + .5 * math.cos(math.pi * width))
        return math_node("POWER", wave, power)
    striation = band(u, "striation")
    drift = math_node("MULTIPLY", math_node("SINE", math_node("MULTIPLY", u, math.tau / .6)), .8)
    inclusion = band(v, "inclusion", drift)
    darkness = math_node("ADD", math_node("MULTIPLY", striation, recipe["striation_contrast"]),
                         math_node("MULTIPLY", inclusion, recipe["inclusion_contrast"]))
    factor = math_node("SUBTRACT", 1, darkness)
    albedo = nodes.new("ShaderNodeMixRGB")
    albedo.blend_type = "MULTIPLY"
    albedo.inputs[0].default_value = 1
    albedo.inputs[1].default_value = tuple(color)
    links.new(factor, albedo.inputs[2])
    roughness = math_node("ADD", recipe["roughness"],
                         math_node("ADD", math_node("MULTIPLY", striation, recipe["striation_roughness"]),
                                   math_node("MULTIPLY", inclusion, recipe["inclusion_roughness"])))
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1
    # Material coordinates and Blender geometry use ten asset units per meter.
    bump.inputs["Distance"].default_value = recipe["striation_depth_m"] * 10
    links.new(striation, bump.inputs["Height"])
    return albedo.outputs["Color"], roughness, bump.outputs["Normal"]


def validate_baked_frames(data):
    """Reject a baked chart that cannot carry a tangent-space normal map."""
    import numpy as np
    from equipment_surfaces import accessor
    from optimize_glb_png import unpack_glb
    document, binary = unpack_glb(data)
    triangles = 0
    for mesh in document.get("meshes", []):
        for primitive in mesh["primitives"]:
            attributes = primitive["attributes"]
            if any(name not in attributes for name in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT")):
                raise ValueError("baked normal map requires spatial UVs and explicit tangent frames")
            uv = accessor(document, binary, attributes["TEXCOORD_0"])
            normal = accessor(document, binary, attributes["NORMAL"])
            tangent = accessor(document, binary, attributes["TANGENT"])
            position = accessor(document, binary, attributes["POSITION"])
            if not all(np.isfinite(values).all() for values in (position, uv, normal, tangent)):
                raise ValueError("baked chart contains nonfinite coordinates or frames")
            if np.any(uv < 0) or np.any(uv > 1):
                raise ValueError("baked UV charts must fit the packed atlas")
            # Blender's float tangent normalization has about 1e-4 error.
            if (not np.allclose(np.linalg.norm(normal, axis=1), 1, atol=2e-4, rtol=0)
                    or not np.allclose(np.linalg.norm(tangent[:, :3], axis=1), 1, atol=2e-4, rtol=0)
                    or np.any(abs((normal * tangent[:, :3]).sum(axis=1)) > 2e-4)
                    or np.any(abs(tangent[:, 3]) != 1)):
                raise ValueError("baked tangent frames must be unit, orthogonal, and handed")
            indices = accessor(document, binary, primitive["indices"]).reshape(-1, 3)
            edges = uv[indices][:, 1:] - uv[indices][:, :1]
            areas = abs(edges[:, 0, 0] * edges[:, 1, 1] - edges[:, 0, 1] * edges[:, 1, 0])
            if np.any(areas < 1e-12):
                raise ValueError("baked normal map has a collapsed UV triangle")
            triangles += len(indices)
    if not triangles:
        raise ValueError("baked asset contains no drawable triangles")
