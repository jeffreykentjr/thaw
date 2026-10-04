#!/usr/bin/env python3
"""Add offline material tiles while preserving a GLB's rig and animation bytes.

Use authored untextured materials with real UVs. This complements the static
Blender unwrap/baker; it never round-trips a scientist skin through Blender.
Existing spatial color textures and emissions are preserved.
"""

from __future__ import annotations

import argparse
import copy
from io import BytesIO
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_materials import PROFILES
from optimize_glb_png import unpack_glb, pack_glb


def tiles(profile, size=256, normal_strength=1.):
    """Seamless small-scale variation shared by a physical material family."""
    p = PROFILES[profile]
    y, x = np.mgrid[:size, :size].astype(float) / size * np.pi * 2
    # Integer harmonics make wrap seams continuous and are reproducible.
    fine = .5 * np.sin(7*x + 5*y) + .25 * np.cos(13*x - 9*y) + .125 * np.sin(31*x + 23*y)
    if profile == "fabric":
        height = .4 * np.sin(x*48) * np.sin(y*48) + .08*fine
    elif profile == "fungus":
        height = .35 * np.sin(x*12 + np.sin(y*3)) + .1*fine
    elif profile in ("mineral", "ice"):
        height = .3 * np.minimum(np.abs(np.sin(x*5+y*3)), np.abs(np.sin(x*3-y*7))) + .05*fine
    else:
        height = .15*fine
    dx = (np.roll(height,-1,1)-np.roll(height,1,1)) * .5
    dy = (np.roll(height,-1,0)-np.roll(height,1,0)) * .5
    normal = np.dstack((-dx*size*p["bump"]*normal_strength,
                        -dy*size*p["bump"]*normal_strength, np.ones_like(height)))
    normal /= np.linalg.norm(normal, axis=2)[...,None]
    rough = np.clip(p["roughness"] + fine*.025, .04, 1.)
    color = np.clip(.98 + fine*.02, 0., 1.)
    return {
        "base": np.repeat((color[...,None]*255).round().astype(np.uint8),3,axis=2),
        "normal": ((normal*.5+.5)*255).round().astype(np.uint8),
        "orm": np.dstack((np.full_like(rough,255),rough*255,np.full_like(rough,p["metallic"]*255))).round().astype(np.uint8),
    }


def profile_for(name):
    name = name.casefold()
    if any(k in name for k in ("fabric","canvas","insulat")): return "fabric"
    if any(k in name for k in ("rubber","graphite","deck")): return "rubber"
    if any(k in name for k in ("glass","visor","photovoltaic")): return "glass"
    if any(k in name for k in ("metal","steel","alloy","rust")): return "metal"
    return "ceramic"


def attach(data, *, size=256, overrides=None):
    original, old_binary = unpack_glb(data)
    document = copy.deepcopy(original)
    binary = bytearray(old_binary)
    overrides = overrides or {}
    cached = {}
    sampler = len(document.setdefault("samplers",[]))
    document["samplers"].append({"magFilter":9729,"minFilter":9987,"wrapS":10497,"wrapT":10497})
    def texture(profile, channel, normal_strength=1.):
        key = profile, channel, normal_strength if channel == "normal" else 1.
        if key in cached: return cached[key]
        pixels = tiles(profile,size,normal_strength)[channel]
        output = BytesIO(); Image.fromarray(pixels).save(output,format="PNG",optimize=True)
        binary.extend(b"\0" * (-len(binary)%4)); start=len(binary); binary.extend(output.getvalue())
        view = len(document["bufferViews"]); document["bufferViews"].append({"buffer":0,"byteOffset":start,"byteLength":len(output.getvalue())})
        image = len(document.setdefault("images",[])); document["images"].append({"bufferView":view,"mimeType":"image/png"})
        index = len(document.setdefault("textures",[])); document["textures"].append({"source":image,"sampler":sampler}); cached[key]=index
        return index
    for material in document.get("materials",[]):
        name=material.get("name","")
        pbr=material.setdefault("pbrMetallicRoughness",{})
        if "baseColorTexture" in pbr:
            continue
        recipe = overrides.get(name, profile_for(name))
        if isinstance(recipe, str):
            profile, normal_strength = recipe, 1.
        else:
            if not isinstance(recipe, dict) or set(recipe) - {"profile", "normal_strength"}:
                raise ValueError(f"Invalid material recipe for {name}")
            profile = recipe["profile"]
            normal_strength = float(recipe.get("normal_strength", 1.))
            if not math.isfinite(normal_strength) or not 0 <= normal_strength <= 2:
                raise ValueError(f"Invalid normal strength for {name}")
        p=PROFILES[profile]
        pbr["baseColorTexture"]={"index":texture(profile,"base")}
        pbr["metallicRoughnessTexture"]={"index":texture(profile,"orm")}
        pbr["metallicFactor"]=1.; pbr["roughnessFactor"]=1.
        # Bevy's glTF loader ignores normalTexture.scale. Bake relief into
        # the tangent normals so native and browser renders use the recipe.
        material["normalTexture"]={"index":texture(profile,"normal",normal_strength),
                                   "scale":.35 if isinstance(recipe, str) else 1.}
    document["buffers"][0]["byteLength"]=len(binary)
    # Every accessor, vertex, skin, bind pose, and animation remains byte-identical.
    assert binary[:len(old_binary)] == old_binary
    for key in ("meshes","accessors","skins","nodes","animations","scenes"):
        assert document.get(key) == original.get(key)
    return pack_glb(document, bytes(binary))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path);parser.add_argument("output",type=Path)
    parser.add_argument("--size",type=int,choices=(128,256,512),default=256)
    parser.add_argument("--materials",type=Path)
    args=parser.parse_args()
    output=attach(args.source.read_bytes(),size=args.size,overrides=json.loads(args.materials.read_text()) if args.materials else None)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_bytes(output)
    print(f"Wrote {args.output}; original geometry, skin, and animation bytes preserved.")


if __name__ == "__main__":main()
