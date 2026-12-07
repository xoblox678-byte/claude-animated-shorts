import bpy
import math
from mathutils import Vector

# Reset to a clean scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.015, 0.035, 0.075)

def material(name, color, metallic=0.0, roughness=0.65):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    return m

wood = material("Dark aged ship timber", (0.16, 0.055, 0.025))
trim = material("Warm timber trim", (0.42, 0.19, 0.055))
sail = material("Weathered ivory canvas", (0.72, 0.66, 0.48))
ocean = material("Deep Atlantic water", (0.012, 0.075, 0.13), 0.15, 0.28)

def cube(name, loc, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft worn edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

# Stylized rolling ocean platform.
cube("Ocean surface", (0, 0, -1.4), (30, 30, 0.5), ocean, 0.2)

# Hull built from overlapping timber blocks, tapered visually by bow/stern wedges.
cube("Ship hull", (0, 0, 0), (10, 2.0, 1.45), wood, 0.28)
cube("Upper gunwale", (0, 0, 0.72), (9.7, 2.2, 0.22), trim, 0.08)
for x in range(-4, 5):
    cube("Deck plank", (x, 0, 0.88), (0.9, 1.85, 0.08), trim, 0.025)

# Masts and yards.
for x, height in [(-2.7, 8.0), (0.2, 9.5), (2.9, 7.4)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.13, depth=height, location=(x, 0, 0.9 + height/2))
    mast = bpy.context.object
    mast.name = "Wooden mast"
    mast.data.materials.append(wood)
    for z, width in [(0.45, 2.4), (0.68, 2.0)]:
        cube("Cross yard", (x, 0, 0.9 + height*z), (width, 0.12, 0.12), trim, 0.025)
    # Simple flat sail panels.
    for z, width, h in [(0.42, 1.9, 2.1), (0.66, 1.55, 1.6)]:
        cube("Canvas sail", (x, -0.04, 0.9 + height*z), (width, 0.08, h), sail, 0.035)

# Deck cabin and hatch.
cube("Captain cabin", (3.0, 0, 1.65), (1.8, 1.35, 1.25), wood, 0.12)
cube("Cabin roof", (3.0, 0, 2.32), (2.0, 1.55, 0.18), trim, 0.06)
cube("Deck hatch", (-1.5, 0, 1.0), (1.2, 1.0, 0.12), wood, 0.04)

# A few visible barrels.
for x, y in [(-3.4, -0.55), (-2.7, 0.55), (1.2, 0.55)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.32, depth=0.75, location=(x, y, 1.35))
    barrel = bpy.context.object
    barrel.name = "Cargo barrel"
    barrel.data.materials.append(trim)

# Camera: portrait, three-quarter view, ship fills the center.
bpy.ops.object.camera_add(location=(13, -19, 12))
camera = bpy.context.object
camera.name = "Portrait hero camera"
target = Vector((0, 0, 2.8))
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 19
scene.camera = camera

# Atmospheric key and rim lights.
bpy.ops.object.light_add(type="AREA", location=(1, -8, 13))
key = bpy.context.object
key.data.energy = 2200
key.data.shape = "DISK"
key.data.size = 9
bpy.ops.object.light_add(type="AREA", location=(-8, 4, 8))
rim = bpy.context.object
rim.data.energy = 1600
rim.data.size = 7

scene.view_settings.view_transform = "AgX"
scene.frame_start = 1
scene.frame_end = 90
scene.render.filepath = "//ship-frame-"
scene.camera.data.lens = 50

# Save beside the project output folder.
import os
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
out = os.path.join(root, "production", "blender")
os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "ship_scene.blend"))
print("Saved Blender starter scene:", os.path.join(out, "ship_scene.blend"))
