"""Run in a disposable Blender background session from the film folder."""

import math
from pathlib import Path

import bpy
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError("Use background mode in a fresh Blender process")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
out = Path("qa/turntable")
out.mkdir(parents=True, exist_ok=True)
model = Path("models/apricot.glb").resolve()
model.parent.mkdir(exist_ok=True)
root = bpy.data.objects.new("Apricot", None)
scene.collection.objects.link(root)


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def part(name, position, radii, surface, tilt=0, pivot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.scale = radii
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(surface)
    obj.rotation_euler.y = tilt
    if pivot:
        scene.cursor.location = pivot
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    obj.parent = root


skin = material("Stone fruit", (0.99, 0.245, 0.038), 0.54)
eye = material("Pip", (0.019, 0.008, 0.024), 0.19)
leaf = material("Leaf", (0.018, 0.24, 0.12), 0.42)
part("Fruit", (0, 0, 1), (1, 0.94, 1), skin)
for side in (-1, 1):
    part(f"Eye{side}", (0.325 * side, -0.88, 1.06), (0.073, 0.06, 0.137), eye)
    length = 0.32 if side == 1 else 0.23
    part(
        f"Leaf{side}",
        (side * length * 0.85, 0, 1.96 + length * 0.46),
        (length, 0.118, 0.105),
        leaf,
        -side * 0.53,
        (0, 0, 1.96),
    )

scene.world = bpy.data.worlds.new("Paper")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.28,
    0.49,
    0.55,
    1,
)
focus = Vector((0, 0, 1.13))


def aim(obj, point):
    obj.location = point
    obj.rotation_euler = (focus - obj.location).to_track_quat("-Z", "Y").to_euler()


for name, point, power, color in [
    ("Key", (-3, -4, 5), 540, (1, 0.8, 0.62)),
    ("Fill", (3, -3, 3), 90, (0.71, 0.82, 1)),
    ("Edge", (2, 2, 4), 380, (1, 1, 0.88)),
]:
    bpy.ops.object.light_add(type="AREA")
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy, lamp.data.color, lamp.data.size = power, color, 3
    aim(lamp, point)

bpy.ops.object.camera_add()
scene.camera = bpy.context.object
scene.camera.data.lens = 85
aim(scene.camera, (0, -7.4, 1.85))
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.render.resolution_x = scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
for degrees in (0, 35, 90, 180):
    root.rotation_euler.z = math.radians(degrees)
    scene.render.filepath = str((out / f"{degrees:03}.png").resolve())
    bpy.ops.render.render(write_still=True)

root.rotation_euler.z = 0
bpy.ops.object.select_all(action="DESELECT")
for obj in (root, *root.children):
    obj.select_set(True)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(model), export_format="GLB", use_selection=True)
print(model, model.stat().st_size, "bytes")
