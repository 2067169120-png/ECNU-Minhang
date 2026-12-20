"""Rebuild the 42 procedural detail layers from the included 21 mesh inputs.

Run with blender -b --factory-startup --python-exit-code 1 --python model/details.py
Optional arguments following -- select groups and a new output file. The full
exterior model is available separately in Releases. Do not layer this export
on top of its existing detail objects without hiding the corresponding groups.
"""
import argparse
import importlib
import json
import math
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
available = sorted(p.stem[4:] for p in HERE.glob("r12_*.py"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--groups", nargs="+", choices=available, default=available)
parser.add_argument("--out", type=Path)
opt = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if not bpy.app.background or bpy.data.filepath:
    parser.error("Run in a new background session with --factory-startup.")
if opt.out and (opt.out.exists() or opt.out.suffix.lower() != ".blend"):
    parser.error("Use a new .blend filename.")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "沿着樱桃河 · 室外细节"
scene.unit_settings.system = "METRIC"
with bpy.data.libraries.load(str(HERE / "basis.blend"), link=False) as (source, target):
    if len(source.objects) != 21 or source.texts or getattr(source, "libraries", ()):
        raise ValueError("Unexpected geometry inputs")
    target.objects = list(source.objects)
collections = {}
for obj in target.objects:
    if obj is None or obj.type != "MESH":
        raise ValueError("Expected mesh")
    label = obj["source_collection"]
    if label not in collections:
        collections[label] = bpy.data.collections.new(label)
        scene.collection.children.link(collections[label])
    collections[label].objects.link(obj)
bpy.context.view_layer.update()
groups = list(dict.fromkeys(opt.groups))
for area in groups:
    before = set(scene.objects)
    module = importlib.import_module("r12_" + area)
    module.decorate(scene)
    bpy.context.view_layer.update()
    new = [o for o in scene.objects if o not in before and o.type == "MESH"]
    if not new:
        raise ValueError("No meshes in " + area)
    for obj in new:
        if not obj.data.polygons or not obj.data.materials or None in list(obj.data.materials):
            raise ValueError("Missing faces or materials in " + obj.name)
        if not all(math.isfinite(n) for corner in obj.bound_box for n in corner):
            raise ValueError("Invalid bounding box in " + obj.name)
        obj["增补索引"] = area
    print(area, len(new), "objects")
added = len(scene.objects) - len(target.objects)
print("Built", len(groups), "groups,", added, "new objects")
if len(groups) == 42:
    # There are 224 new meshes and one refitted mesh on the existing Xia Yu Hall.
    expected = json.loads((HERE / "batches.json").read_text("utf-8"))
    if added != 224 or len(expected) != 225:
        raise ValueError("Unexpected detail mesh count")
    mismatch = []
    for name, triangles in expected.items():
        obj = scene.objects.get(name)
        actual = len(obj.data.loop_triangles) if obj else None
        if actual != triangles:
            mismatch.append((name, actual, triangles))
    if mismatch:
        raise ValueError(("Mesh differs from R12", mismatch[:6]))
    print("Verified", len(expected), "mesh names and", sum(expected.values()), "triangles")
if opt.out:
    opt.out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(opt.out.resolve()), compress=True)
