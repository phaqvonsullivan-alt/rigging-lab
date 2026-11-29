# Phase 1 — Character blockout for Q (WarKing), built by Martez.
# Source blueprint: Q's 12-panel design sheet (reference photo, turnaround,
# expression sheet). This is the BLOCKOUT stage (panel 7 of the sheet):
# real-world scale, correct proportions, dressed per the sheet.
# Sculpt detail, facial features and clothing folds come in the sculpt pass.
#
# Character: 5'11" = 1.803 m. Faces -Y (same convention as Chat's rig).
# Outfit: beige hoodie, black cargo pants, white/black sneakers.
# Hair: short tight black curls. Beard: full, salt & pepper (gray at chin).

import bpy
import math
from mathutils import Vector

# clean slate FIRST — wipes factory data, so it must precede material creation
bpy.ops.wm.read_factory_settings(use_empty=True)

OUT_DIR = "/home/hatch/workspace/rigging-phase1"
HEIGHT = 1.803  # 5'11" in metres

# ---------------------------------------------------------------- materials
def make_mat(name, rgb, roughness=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return m

SKIN   = make_mat("Skin",        (0.32, 0.165, 0.085), 0.65)
HOODIE = make_mat("Hoodie",      (0.78, 0.66, 0.52), 0.95)
PANTS  = make_mat("Pants",       (0.07, 0.07, 0.08), 0.95)
SOLE   = make_mat("ShoeSole",    (0.10, 0.10, 0.11), 0.7)
UPPER  = make_mat("ShoeUpper",   (0.88, 0.86, 0.82), 0.8)
HAIR   = make_mat("Hair",        (0.03, 0.03, 0.03), 0.95)
BEARD  = make_mat("BeardDark",   (0.06, 0.05, 0.05), 0.95)
GRAY   = make_mat("BeardGray",   (0.52, 0.49, 0.46), 0.95)
GROUND = make_mat("Ground",      (0.11, 0.10, 0.14), 1.0)

# ---------------------------------------------------------------- helpers
def finish(ob, mat, smooth=True):
    if mat:
        ob.data.materials.append(mat)
    if smooth and ob.type == 'MESH':
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob

def ball(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    return finish(ob, mat)

def limb(name, p1, p2, r, mat):
    """Cylinder between two points with sphere caps — clean blockout limb."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(
        radius=r, depth=d.length, vertices=22, location=(p1 + p2) / 2)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(ob, mat)
    cap = r * 1.06  # slightly proud caps bury the cylinder rims at joints
    ball(name + "_capA", p1, (cap, cap, cap), mat)
    ball(name + "_capB", p2, (cap, cap, cap), mat)
    return ob

def rbox(name, loc, size, bevel, mat):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = ob.modifiers.new("round", 'BEVEL')
    mod.width = bevel
    mod.segments = 3
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return finish(ob, mat, smooth=False)

# ---------------------------------------------------------------- ground
bpy.ops.mesh.primitive_circle_add(radius=6, vertices=48, location=(0, 0, 0),
                                  fill_type='NGON')
finish(bpy.context.active_object, GROUND, smooth=False)
bpy.context.active_object.name = "Ground"

# ---------------------------------------------------------------- legs (pants)
for side, sx in (("L", 1), ("R", -1)):
    hip   = (0.105 * sx, 0, 0.97)
    knee  = (0.112 * sx, -0.012, 0.50)
    ankle = (0.118 * sx, -0.005, 0.13)
    limb(f"Thigh.{side}", hip, knee, 0.098, PANTS)       # baggy cargo thigh
    limb(f"Shin.{side}", knee, ankle, 0.078, PANTS)
    # cargo pocket on the outer thigh
    rbox(f"CargoPocket.{side}", (0.175 * sx, -0.01, 0.70),
         (0.045, 0.14, 0.17), 0.015, PANTS)
    # sneaker: sole + upper, toe pointing -Y
    rbox(f"Sole.{side}", (0.118 * sx, -0.065, 0.022),
         (0.12, 0.34, 0.045), 0.018, SOLE)
    rbox(f"Shoe.{side}", (0.118 * sx, -0.058, 0.078),
         (0.11, 0.315, 0.085), 0.03, UPPER)

# pelvis (pants)
ball("Pelvis", (0, 0, 0.99), (0.205, 0.155, 0.115), PANTS)

# ---------------------------------------------------------------- torso (hoodie)
bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=0.50, vertices=28,
                                    location=(0, 0, 1.235))
torso = bpy.context.active_object
torso.name = "Torso"
torso.scale = (0.218, 0.168, 1.0)
finish(torso, HOODIE)
ball("Belly", (0, -0.012, 1.13), (0.222, 0.175, 0.165), HOODIE)
ball("Shoulders", (0, 0, 1.462), (0.238, 0.150, 0.088), HOODIE)
# kangaroo pocket
rbox("HoodiePocket", (0, -0.165, 1.13), (0.25, 0.055, 0.15), 0.02, HOODIE)
# hood bunched behind the neck
ball("Hood", (0, 0.085, 1.50), (0.115, 0.070, 0.060), HOODIE)

# ---------------------------------------------------------------- arms (sleeves + hands)
for side, sx in (("L", 1), ("R", -1)):
    sho = (0.238 * sx, 0, 1.452)
    elb = (0.312 * sx, -0.006, 1.172)
    wri = (0.342 * sx, -0.012, 0.918)
    limb(f"UpperArm.{side}", sho, elb, 0.069, HOODIE)
    limb(f"Forearm.{side}", elb, wri, 0.057, HOODIE)
    ball(f"Hand.{side}", (0.348 * sx, -0.014, 0.845), (0.046, 0.052, 0.088), SKIN)

# ---------------------------------------------------------------- neck + head
limb("Neck", (0, 0, 1.44), (0, 0, 1.575), 0.053, SKIN)
ball("Head", (0, -0.004, 1.662), (0.104, 0.112, 0.124), SKIN)
ball("Nose", (0, -0.110, 1.638), (0.022, 0.020, 0.026), SKIN)
ball("Ear.L", (0.098, 0.0, 1.655), (0.014, 0.022, 0.030), SKIN)
ball("Ear.R", (-0.098, 0.0, 1.655), (0.014, 0.022, 0.030), SKIN)

# hair — short tight curls: bigger dark cap wrapping the top/back of the head
# top of hair = 1.682 + 0.121 = 1.803 = exactly 5'11"
ball("Hair", (0, 0.020, 1.682), (0.113, 0.120, 0.121), HAIR)
# beard — full, dark at the sides, salt & pepper gray at the chin;
# sits below the mouth line so the face stays open
ball("Beard", (0, -0.055, 1.552), (0.088, 0.072, 0.078), BEARD)
ball("BeardGray", (0, -0.070, 1.525), (0.055, 0.045, 0.045), GRAY)

# ---------------------------------------------------------------- apply scales
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.select_all(action='DESELECT')

# ---------------------------------------------------------------- verify height
deps = bpy.context.evaluated_depsgraph_get()
zmin, zmax = 1e9, -1e9
for ob in bpy.context.scene.objects:
    if ob.type != 'MESH' or ob.name == "Ground":
        continue
    for c in ob.bound_box:
        z = (ob.matrix_world @ Vector(c)).z
        zmin, zmax = min(zmin, z), max(zmax, z)
print(f"VERIFY height = {zmax - zmin:.3f} m (target {HEIGHT}), "
      f"zmin = {zmin:.3f}, zmax = {zmax:.3f}")

# ---------------------------------------------------------------- save
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT_DIR}/character_phase1.blend")
print("SAVED", f"{OUT_DIR}/character_phase1.blend")

# ---------------------------------------------------------------- cameras + lights
def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

def add_cam(name, loc):
    data = bpy.data.cameras.new(name)
    data.type = 'ORTHO'
    data.ortho_scale = 2.25
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, (0, 0, 0.92))
    return ob

def add_light(name, loc, energy, size=2.5):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK'
    data.size = size
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, (0, 0, 0.95))
    return ob

add_light("Key",  (2.6, -3.2, 3.2), 300)
add_light("Fill", (-3.2, -2.0, 1.4), 90)
add_light("Rim",  (0.6, 3.2, 3.4), 220)

cams = {
    "front": add_cam("CamFront", (0, -5, 0.95)),
    "side":  add_cam("CamSide",  (5, 0, 0.95)),
    "back":  add_cam("CamBack",  (0, 5, 0.95)),
}

world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.045, 0.075, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.3

scene = bpy.context.scene
# Cycles CPU: this VM has no GPU/EGL, so EEVEE cannot render here.
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.render.resolution_x = 720
scene.render.resolution_y = 960
scene.render.image_settings.file_format = 'PNG'

for view, cam in cams.items():
    scene.camera = cam
    scene.render.filepath = f"{OUT_DIR}/phase1_{view}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", view)

print("DONE")
