# Phase 1 STYLE VARIANT — Q's character in My Hero Academia art style.
# Same locked proportions (5'11" = 1.803 m, faces -Y, beige hoodie /
# black cargos / sneakers, warm brown skin, salt & pepper beard).
# Anime treatment: cel/toon shading (Toon BSDF, hard light bands),
# inverted-hull ink outlines on the major forms, big expressive eyes
# with highlight, thick lash lines and heroic brows, minimal nose,
# chunky hair clumps instead of a smooth cap, clean graphic beard
# with gray chin clumps, flat pale studio backdrop.

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)

OUT_DIR = "/home/hatch/workspace/rigging-phase1"
HEIGHT = 1.803
OUTLINE = []  # objects that get the ink shell

# ---------------------------------------------------------------- materials
def toon_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    toon = nt.nodes.new("ShaderNodeBsdfToon")
    toon.component = 'DIFFUSE'
    toon.inputs["Color"].default_value = (*rgb, 1.0)
    toon.inputs["Size"].default_value = 0.55
    toon.inputs["Smooth"].default_value = 0.03
    nt.links.new(toon.outputs["BSDF"], out.inputs["Surface"])
    return m

def gloss_mat(name, rgb, roughness=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return m

SKIN        = toon_mat("Skin", (0.52, 0.30, 0.17))
SKIN_SHADE  = toon_mat("SkinShade", (0.44, 0.24, 0.13))
HOODIE      = toon_mat("Hoodie", (0.80, 0.68, 0.53))
HOODIE_DARK = toon_mat("HoodieDark", (0.66, 0.54, 0.40))
PANTS       = toon_mat("Pants", (0.10, 0.10, 0.13))
PANTS_DARK  = toon_mat("PantsDark", (0.06, 0.06, 0.08))
SOLE_DARK   = toon_mat("Outsole", (0.08, 0.08, 0.09))
MIDSOLE     = toon_mat("Midsole", (0.92, 0.90, 0.86))
UPPER       = toon_mat("ShoeUpper", (0.70, 0.67, 0.62))
LACE        = toon_mat("Laces", (0.90, 0.88, 0.84))
HAIR        = toon_mat("Hair", (0.03, 0.028, 0.028))
BEARD       = toon_mat("Beard", (0.05, 0.045, 0.045))
BEARD_GRAY  = toon_mat("BeardGray", (0.62, 0.60, 0.57))
EYE_WHITE   = gloss_mat("EyeWhite", (0.96, 0.95, 0.93), 0.12)
IRIS        = gloss_mat("Iris", (0.13, 0.06, 0.025), 0.1)
PUPIL       = gloss_mat("Pupil", (0.01, 0.01, 0.01), 0.1)
HIGHLIGHT   = gloss_mat("Highlight", (1.0, 1.0, 1.0), 0.05)
LASH        = gloss_mat("Lash", (0.02, 0.02, 0.02), 0.5)
LIPS        = toon_mat("Lips", (0.38, 0.17, 0.13))
GROUND      = toon_mat("Ground", (0.60, 0.63, 0.68))

def ink_mat():
    """Cycles-safe inverted-hull ink: front faces transparent, back faces
    flat black (Geometry Backfacing -> Mix). Plain black would swallow
    the whole model in Cycles, which has no backface culling."""
    m = bpy.data.materials.new("Ink")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (0.008, 0.008, 0.01, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    # flipped shell normals: near side reads Backfacing -> must be the
    # transparent slot; the far inner wall reads frontfacing -> ink.
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(emit.outputs["Emission"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

INK = ink_mat()
AGLET       = gloss_mat("Aglet", (0.15, 0.15, 0.16), 0.35)

# ---------------------------------------------------------------- helpers
def finish(ob, mat, smooth=True, outline=False):
    if mat:
        ob.data.materials.append(mat)
    if smooth and ob.type == 'MESH':
        for p in ob.data.polygons:
            p.use_smooth = True
    if outline:
        OUTLINE.append(ob)
    return ob

def ball(name, loc, scale, mat, seg=28, rings=18, outline=False, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings,
                                         location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    ob.rotation_euler = rot
    return finish(ob, mat, outline=outline)

def limb(name, p1, p2, r, mat):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(
        radius=r, depth=d.length, vertices=22, location=(p1 + p2) / 2)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(ob, mat, outline=True)
    cap = r * 1.06
    ball(name + "_capA", p1, (cap, cap, cap), mat, outline=True)
    ball(name + "_capB", p2, (cap, cap, cap), mat, outline=True)
    return ob

def rbox(name, loc, size, bevel, mat, outline=False):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = ob.modifiers.new("round", 'BEVEL')
    mod.width = bevel
    mod.segments = 3
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return finish(ob, mat, smooth=False, outline=outline)

def raw_cyl(name, loc, radius, depth, mat, scale=(1, 1, 1), outline=False):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        vertices=28, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    return finish(ob, mat, outline=outline)

# ---------------------------------------------------------------- ground
bpy.ops.mesh.primitive_circle_add(radius=6, vertices=48, location=(0, 0, 0),
                                  fill_type='NGON')
finish(bpy.context.active_object, GROUND, smooth=False)
bpy.context.active_object.name = "Ground"

# ---------------------------------------------------------------- legs
for side, sx in (("L", 1), ("R", -1)):
    hip   = (0.105 * sx, 0, 0.97)
    knee  = (0.112 * sx, -0.012, 0.50)
    ankle = (0.118 * sx, -0.005, 0.13)
    limb(f"Thigh.{side}", hip, knee, 0.098, PANTS)
    limb(f"Shin.{side}", knee, ankle, 0.078, PANTS)
    raw_cyl(f"AnkleCuff.{side}", (0.118 * sx, -0.005, 0.155), 0.081, 0.055,
            PANTS_DARK)
    rbox(f"CargoPocket.{side}", (0.175 * sx, -0.01, 0.70),
         (0.045, 0.14, 0.17), 0.015, PANTS, outline=True)
    rbox(f"CargoFlap.{side}", (0.177 * sx, -0.01, 0.795),
         (0.048, 0.145, 0.035), 0.012, PANTS_DARK)
    rbox(f"Outsole.{side}", (0.118 * sx, -0.065, 0.011),
         (0.12, 0.34, 0.022), 0.009, SOLE_DARK, outline=True)
    rbox(f"Midsole.{side}", (0.118 * sx, -0.065, 0.036),
         (0.118, 0.335, 0.028), 0.011, MIDSOLE)
    rbox(f"Shoe.{side}", (0.118 * sx, -0.058, 0.082),
         (0.11, 0.315, 0.075), 0.03, UPPER, outline=True)
    ball(f"ToeCap.{side}", (0.118 * sx, -0.185, 0.058),
         (0.052, 0.045, 0.030), MIDSOLE)
    for i in range(4):
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.007, depth=0.078, vertices=10,
            location=(0.118 * sx, -0.108 - i * 0.026, 0.121 - i * 0.005),
            rotation=(1.35, 0, 1.5708))
        finish(bpy.context.active_object, LACE)
        bpy.context.active_object.name = f"Lace.{side}.{i}"

ball("Pelvis", (0, 0, 0.99), (0.205, 0.155, 0.115), PANTS, outline=True)
raw_cyl("Waistband", (0, 0, 1.045), 1, 0.05, PANTS_DARK, scale=(0.208, 0.158, 1.0))

# ---------------------------------------------------------------- torso
raw_cyl("Torso", (0, 0, 1.235), 1, 0.50, HOODIE, scale=(0.222, 0.170, 1.0),
        outline=True)
ball("Belly", (0, -0.012, 1.13), (0.226, 0.177, 0.165), HOODIE, outline=True)
ball("Shoulders", (0, 0, 1.462), (0.250, 0.152, 0.088), HOODIE, outline=True)
raw_cyl("HoodieHem", (0, 0, 1.008), 1, 0.055, HOODIE_DARK,
        scale=(0.224, 0.172, 1.0))
rbox("HoodiePocket", (0, -0.167, 1.13), (0.25, 0.055, 0.15), 0.02, HOODIE,
     outline=True)
ball("Hood", (0, 0.085, 1.50), (0.115, 0.070, 0.060), HOODIE, outline=True)
for sx in (1, -1):
    tag = 'L' if sx > 0 else 'R'
    limb(f"Drawstring.{tag}", (0.035 * sx, -0.165, 1.415),
         (0.042 * sx, -0.174, 1.265), 0.006, HOODIE_DARK)
    OUTLINE.pop(); OUTLINE.pop(); OUTLINE.pop()  # strings too thin to ink
    ball(f"Aglet.{tag}", (0.043 * sx, -0.175, 1.252), (0.007, 0.007, 0.016),
         AGLET)

# ---------------------------------------------------------------- arms + hands
for side, sx in (("L", 1), ("R", -1)):
    sho = (0.242 * sx, 0, 1.452)
    elb = (0.316 * sx, -0.006, 1.172)
    wri = (0.346 * sx, -0.012, 0.918)
    limb(f"UpperArm.{side}", sho, elb, 0.069, HOODIE)
    limb(f"Forearm.{side}", elb, wri, 0.057, HOODIE)
    bpy.ops.mesh.primitive_torus_add(
        major_segments=26, minor_segments=10, major_radius=0.058,
        minor_radius=0.011, location=wri)
    finish(bpy.context.active_object, HOODIE_DARK)
    bpy.context.active_object.name = f"Cuff.{side}"
    ball(f"Palm.{side}", (0.352 * sx, -0.014, 0.862),
         (0.044, 0.034, 0.052), SKIN, outline=True)
    ball(f"Fingers.{side}", (0.354 * sx, -0.016, 0.792),
         (0.040, 0.030, 0.048), SKIN, outline=True)
    ball(f"Thumb.{side}", (0.322 * sx, -0.030, 0.845),
         (0.016, 0.020, 0.034), SKIN)

# ---------------------------------------------------------------- head
limb("Neck", (0, 0, 1.44), (0, 0, 1.575), 0.053, SKIN)
OUTLINE.pop(); OUTLINE.pop(); OUTLINE.pop()  # neck stays clean
ball("Head", (0, -0.004, 1.662), (0.100, 0.110, 0.124), SKIN, outline=True)
ball("Nose", (0, -0.108, 1.640), (0.011, 0.009, 0.013), SKIN)
ball("Ear.L", (0.095, 0.0, 1.655), (0.013, 0.021, 0.029), SKIN)
ball("Ear.R", (-0.095, 0.0, 1.655), (0.013, 0.021, 0.029), SKIN)

# anime eyes: tall white, big iris, pupil, highlight, thick lash line
for side, sx in (("L", 1), ("R", -1)):
    ball(f"Eye.{side}", (0.037 * sx, -0.096, 1.692), (0.0195, 0.013, 0.024),
         EYE_WHITE, seg=24, rings=16)
    ball(f"Iris.{side}", (0.037 * sx, -0.106, 1.694), (0.0105, 0.0105, 0.0105),
         IRIS, seg=20, rings=14)
    ball(f"Pupil.{side}", (0.037 * sx, -0.1115, 1.694), (0.0052, 0.0052, 0.0052),
         PUPIL, seg=14, rings=10)
    ball(f"Highlight.{side}", (0.031 * sx, -0.113, 1.702),
         (0.0034, 0.0034, 0.0034), HIGHLIGHT, seg=10, rings=8)
    ball(f"Lash.{side}", (0.037 * sx, -0.103, 1.713), (0.0235, 0.0055, 0.005),
         LASH, seg=16, rings=10, rot=(0, 0, -0.10 * sx))
    ball(f"Brow.{side}", (0.038 * sx, -0.098, 1.724), (0.030, 0.0075, 0.006),
         BEARD, seg=16, rings=10, rot=(0, 0, -0.12 * sx))

ball("Mouth", (0, -0.1045, 1.604), (0.033, 0.0045, 0.0035), LIPS,
     seg=16, rings=10)
ball("Mustache", (0, -0.098, 1.621), (0.032, 0.011, 0.009), BEARD,
     seg=16, rings=10)

# beard: clean graphic jaw shape, wrapped forward + gray clumps on its face
ball("Beard", (0, -0.030, 1.560), (0.096, 0.082, 0.088), BEARD, outline=True)
ball("Sideburn.L", (0.085, -0.010, 1.615), (0.019, 0.028, 0.043), BEARD)
ball("Sideburn.R", (-0.085, -0.010, 1.615), (0.019, 0.028, 0.043), BEARD)
ball("BeardGray.0", (0, -0.090, 1.515), (0.026, 0.024, 0.024), BEARD_GRAY)
ball("BeardGray.1", (0.028, -0.086, 1.525), (0.018, 0.017, 0.017), BEARD_GRAY)
ball("BeardGray.2", (-0.028, -0.086, 1.525), (0.018, 0.017, 0.017), BEARD_GRAY)

# hair: fitted cap + chunky clumps (MHA silhouette). Top clump crowns at 1.803.
ball("HairCap", (0, 0.018, 1.674), (0.108, 0.115, 0.112), HAIR, outline=True)
CLUMPS = [
    (0.000, 0.010, 1.762, 0.039), (0.045, 0.010, 1.752, 0.037),
    (-0.045, 0.010, 1.752, 0.037),
    (0.062, -0.045, 1.728, 0.032), (-0.062, -0.045, 1.728, 0.032),
    (0.078, 0.020, 1.718, 0.034), (-0.078, 0.020, 1.718, 0.034),
    (0.090, -0.030, 1.700, 0.031), (-0.090, -0.030, 1.700, 0.031),
    (0.000, 0.085, 1.722, 0.034), (0.055, 0.082, 1.702, 0.031),
    (-0.055, 0.082, 1.702, 0.031), (0.095, 0.032, 1.688, 0.029),
    (-0.095, 0.032, 1.688, 0.029),
    (0.028, 0.045, 1.748, 0.034), (-0.028, 0.045, 1.748, 0.034),
]
for i, (x, y, z, s) in enumerate(CLUMPS):
    ball(f"HairClump.{i}", (x, y, z), (s, s, s * 1.05), HAIR, seg=18, rings=12,
         outline=True)

# ---------------------------------------------------------------- apply scales
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.select_all(action='DESELECT')

# (ink outlines are drawn by Freestyle at render time — inverted-hull
# shells swallow the model under Cycles, proven in testing)

# ---------------------------------------------------------------- verify
deps = bpy.context.evaluated_depsgraph_get()
zmin, zmax = 1e9, -1e9
for ob in bpy.context.scene.objects:
    if ob.type != 'MESH' or ob.name == "Ground":
        continue
    ev = ob.evaluated_get(deps)
    for c in ev.bound_box:
        z = (ev.matrix_world @ Vector(c)).z
        zmin, zmax = min(zmin, z), max(zmax, z)
print(f"VERIFY height = {zmax - zmin:.3f} m (target {HEIGHT}), "
      f"zmin = {zmin:.3f}, zmax = {zmax:.3f}")

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT_DIR}/character_mha.blend")
print("SAVED", f"{OUT_DIR}/character_mha.blend")

# ---------------------------------------------------------------- cameras + lights
def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat(
        '-Z', 'Y').to_euler()

def add_cam(name, loc, target, ortho):
    data = bpy.data.cameras.new(name)
    data.type = 'ORTHO'
    data.ortho_scale = ortho
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob

def add_sun(name, loc, energy, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = energy
    data.color = color
    data.angle = 0.35
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, (0, 0, 0.95))
    return ob

add_sun("Key",  (2.6, -3.2, 3.4), 3.4)
add_sun("Fill", (-3.2, -2.0, 1.6), 0.8, color=(0.9, 0.95, 1.0))
add_sun("Rim",  (0.6, 3.2, 3.2), 1.4, color=(0.95, 0.98, 1.0))

world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.81, 0.86, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.35

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 40
scene.cycles.use_denoising = False

# Freestyle ink lines (silhouette + border + crease), MHA line-art look
vl = bpy.context.view_layer
vl.use_freestyle = True
fs = vl.freestyle_settings
if len(fs.linesets) == 0:
    bpy.ops.scene.freestyle_lineset_add()
ls = fs.linesets.active
style = bpy.data.linestyles.new("InkStyle")
style.color = (0.02, 0.02, 0.03)
style.thickness = 2.2
if hasattr(scene.render, "use_freestyle"):
    scene.render.use_freestyle = True
ls.linestyle = style
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True

views = [
    ("front", add_cam("CamFront", (0, -5, 0.95), (0, 0, 0.92), 2.25), (760, 1013)),
    ("side",  add_cam("CamSide",  (5, 0, 0.95), (0, 0, 0.92), 2.25), (760, 1013)),
    ("face",  add_cam("CamFace",  (0, -1.6, 1.66), (0, 0, 1.64), 0.52), (720, 720)),
]
for view, cam, res in views:
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = f"{OUT_DIR}/mha_{view}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", view)

print("DONE")
