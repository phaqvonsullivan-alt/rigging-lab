# Q character — Phase 1, v6: built on the real MakeHuman CC0 body.
#
# Why v6 exists: v2-v5 heads were stacked primitives and kept reading as
# dolls (Q: "thats wrong"). This build starts from the anatomical base in
# makehuman-body.obj (body group only, CC0), then:
#   - bulks the body to Q's solid build (head/face untouched),
#   - flattens the base's chest (the stock base is female-proportioned),
#   - grows the beard + hair as shells copied off the real jaw/scalp
#     (faces selected by zone, pushed out along their normals),
#   - sets eyeballs into the real sockets, adds anime brows + silver
#     spike clumps, and dresses him per the locked anime sheet:
#     cream hoodie, dark gray cargos, black sneakers, cream soles.
# Body (scalp) height 1.786 m; spike tips reported separately.
import bpy
import math
import random
from mathutils import Vector, Matrix

random.seed(11)
OUT_DIR = "/home/hatch/workspace/rigging-phase1"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=f"{OUT_DIR}/makehuman-body.obj")
body = bpy.context.selected_objects[0]
body.name = "Body"
bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# ---- scale to final size: feet at 0, scalp at 1.786 ----
raw = [v.co for v in body.data.vertices]
rz = (min(v.z for v in raw), max(v.z for v in raw))
S = 1.786 / (rz[1] - rz[0])
body.matrix_world = Matrix.Translation((0, 0, -rz[0] * S)) @ Matrix.Scale(S, 4)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.shade_smooth()

# ---- reshape: flatten chest, widen jaw, bulk the body (not the head) ----
def bulk_f(z):
    # (x factor, y factor) — full bulk on torso, less at hips/legs,
    # ramping to 1.0 at the neck so the head stays exactly as measured
    if z >= 1.47:
        return 1.0, 1.0
    if z >= 1.40:
        t = (1.47 - z) / 0.07
        return 1.0 + 0.22 * t, 1.0 + 0.15 * t
    if z >= 1.05:
        return 1.22, 1.15
    if z >= 0.85:
        t = (z - 0.85) / 0.20
        return 1.10 + 0.12 * t, 1.10 + 0.05 * t
    return 1.10, 1.10

for v in body.data.vertices:
    x, y, z = v.co
    if 1.20 <= z <= 1.46 and y < -0.105 and 0.02 <= abs(x) <= 0.16:
        # v8 still showed soft mounds + the sternum crease through the
        # hoodie shell — take the protrusion down to almost nothing
        v.co.y = -0.105 + (y + 0.105) * 0.08      # flatten chest mounds
    if 1.495 <= z <= 1.565:
        v.co.x = x * 1.05                          # squarer jaw
        x = v.co.x
    if 0.88 <= z <= 1.03 and y > 0.055:
        v.co.y = 0.055 + (y - 0.055) * 0.55        # trim the base's butt curve
    fx, fy = bulk_f(z)
    v.co.x = x * fx
    v.co.y = -0.02 + (v.co.y + 0.02) * fy
body.data.update()

# ---- materials ----
def make_mat(name, rgb, rough, fabric=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if fabric:
        tex = m.node_tree.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 60.0
        tex.inputs["Detail"].default_value = 4.0
        bump = m.node_tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        m.node_tree.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m

SKIN    = make_mat("Skin",       (0.20, 0.095, 0.048), 0.58)
HOODIE  = make_mat("Hoodie",     (0.83, 0.73, 0.59), 0.95, fabric=True)
HOODIE_D= make_mat("HoodieDark", (0.73, 0.63, 0.49), 0.95, fabric=True)
PANTS   = make_mat("Pants",      (0.09, 0.09, 0.10), 0.95, fabric=True)
PANTS_D = make_mat("PantsDark",  (0.06, 0.06, 0.07), 0.95, fabric=True)
SOLE    = make_mat("ShoeSole",   (0.72, 0.64, 0.52), 0.7)
MIDSOLE = make_mat("ShoeMid",    (0.84, 0.77, 0.65), 0.6)
UPPER   = make_mat("ShoeUpper",  (0.06, 0.06, 0.07), 0.8)
UPPER_D = make_mat("ShoeDark",   (0.16, 0.15, 0.15), 0.8)
CAP_MAT = make_mat("HairBase",   (0.24, 0.25, 0.28), 0.9)
SPIKE_MATS = [make_mat("SpikeA", (0.42, 0.44, 0.48), 0.6),
              make_mat("SpikeB", (0.30, 0.32, 0.35), 0.65)]
GRAY    = make_mat("BeardGray",  (0.22, 0.23, 0.26), 1.0)
BROW    = make_mat("Brow",       (0.03, 0.025, 0.025), 0.9)
EYE_W   = make_mat("EyeWhite",   (0.92, 0.90, 0.88), 0.25)
IRIS    = make_mat("Iris",       (0.10, 0.05, 0.02), 0.3)
PUPIL   = make_mat("Pupil",      (0.01, 0.01, 0.01), 0.3)
GRAY_D  = make_mat("Ground",     (0.16, 0.15, 0.20), 0.95)

body.data.materials.clear()
body.data.materials.append(SKIN)

# ---- helpers (same kit as v5) ----
def finish(ob, mat):
    if mat:
        ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if ob.type == 'MESH':
        for mod_name in [m.name for m in ob.modifiers]:
            pass
    return ob

def ball(name, loc, scale, mat, seg=28, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings,
                                         location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    sub = ob.modifiers.new("soft", 'SUBSURF')
    sub.levels = 1
    bpy.ops.object.modifier_apply(modifier=sub.name)
    return finish(ob, mat)

def limb(name, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14,
                                         location=mid)
    ob = bpy.context.active_object
    ob.name = name
    d = b - a
    ob.scale = (r, r, d.length / 2 + r * 0.7)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    bpy.ops.object.transform_apply(scale=True)
    sub = ob.modifiers.new("soft", 'SUBSURF')
    sub.levels = 1
    bpy.ops.object.modifier_apply(modifier=sub.name)
    return finish(ob, mat)

def box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    ob.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    bev = ob.modifiers.new("soft", 'BEVEL')
    bev.width = min(scale) * 0.45
    bev.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return finish(ob, mat)

def join_named(names, out):
    bpy.ops.object.select_all(action='DESELECT')
    objs = []
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            o.select_set(True)
            objs.append(o)
    if not objs:
        return None
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = out
    return ob

# ---- beard + hair shells grown off the real head ----
me = body.data
me.calc_loop_triangles()

def in_beard(v):
    x, y, z = v.co
    if z < 1.492 or z > 1.645 or abs(x) > 0.098:
        return False
    if z > 1.606 and abs(x) < 0.030 and y < -0.148:
        return False  # nose
    if 1.578 <= z <= 1.606 and abs(x) <= 0.036 and y <= -0.150:
        return False  # mouth
    if z <= 1.578:
        return y <= -0.088
    if abs(x) >= 0.048:
        return y <= -0.095  # cheek straps
    return 1.594 <= z <= 1.610 and abs(x) >= 0.010 and y <= -0.160  # mustache

def in_hair(v):
    x, y, z = v.co
    if z < 1.655:
        return False
    if y <= -0.120 and z < 1.718:
        return False  # forehead stays skin — that's the hairline
    return True

def grow_shell(zone_fn, offset, mat, name, smooth=0):
    keep = [i for i, v in enumerate(me.vertices) if zone_fn(v)]
    keep_set = set(keep)
    faces = []
    for p in me.polygons:
        if all(i in keep_set for i in p.vertices):
            faces.append(p.vertices[:])
    remap = {}
    verts = []
    for i in keep:
        v = me.vertices[i]
        remap[i] = len(verts)
        verts.append(v.co + v.normal * offset)
    new_faces = [[remap[i] for i in f] for f in faces]
    if smooth:
        # Laplacian relaxation — v6's beard edge was sawtooth at vertex
        # resolution; a few passes soften the boundary without shrinking
        # the shape (offset along normals is reapplied implicitly since
        # neighbours sit on the same shell surface)
        nbrs = {}
        for f in new_faces:
            for a, b in zip(f, f[1:] + f[:1]):
                nbrs.setdefault(a, set()).add(b)
                nbrs.setdefault(b, set()).add(a)
        for _ in range(smooth):
            moved = []
            for i, co in enumerate(verts):
                ns = nbrs.get(i, set())
                if not ns:
                    moved.append(co)
                    continue
                avg = sum((verts[j] for j in ns), Vector()) / len(ns)
                f = 0.5 if len(ns) >= 5 else 0.3
                moved.append(co + (avg - co) * f)
            verts = moved
    new_me = bpy.data.meshes.new(name)
    new_me.from_pydata([tuple(c) for c in verts], [], new_faces)
    new_me.materials.append(mat)
    for p in new_me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, new_me)
    bpy.context.collection.objects.link(ob)
    print(f"SHELL {name}: {len(verts)} verts, {len(new_faces)} faces")
    return ob

beard = grow_shell(in_beard, 0.0055, GRAY, "BeardShell", smooth=3)
hair = grow_shell(in_hair, 0.0065, CAP_MAT, "HairShell")

def in_hoodie(v):
    return 0.94 <= v.co.z <= 1.475 and abs(v.co.x) <= 0.315

def in_pants(v):
    return 0.06 <= v.co.z <= 1.02 and abs(v.co.x) <= 0.30

hoodie_shell = grow_shell(in_hoodie, 0.020, HOODIE, "HoodieShell", smooth=4)
pants_shell = grow_shell(in_pants, 0.016, PANTS, "PantsShell")

# ---- silver spikes sampled off the hair shell ----
def spike(name, base, d, length, r, mat):
    # cone origin sits at its BASE in Blender 4.2 (learned on v4)
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.004, depth=length,
                                    vertices=10, location=base - d * 0.012)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return finish(ob, mat)

cands = []
for v in hair.data.vertices:
    if v.co.z > 1.685:
        n = v.normal
        d = (n * 0.25 + Vector((0, 0, 1)) * 1.0 +
             Vector((0, 0.30, 0))).normalized()
        if d.y < -0.05:
            d.y = -0.05  # spikes never droop forward over the face (v6 bug)
            d = d.normalized()
        # no spikes rooted on the forehead/temples — v7's hung over the
        # face like blades. Only short fringe at the hairline is allowed.
        fringe = (v.co.y < -0.125 and v.co.z >= 1.735
                  and abs(v.co.x) >= 0.022)  # no dead-center nub (v8)
        if v.co.y < -0.10 and not fringe:
            continue
        if abs(v.co.x) > 0.06 and v.co.y < -0.08 and v.co.z < 1.74:
            continue
        cands.append((v.co.copy(), d, fringe))
cands.sort(key=lambda c: -c[0].z)
picked = []
n_fringe = 0
for co, d, fringe in cands:
    if fringe:
        if n_fringe >= 3:
            continue
        n_fringe += 1
    if all((co - p).length > 0.048 for p, _d, _f in picked):
        picked.append((co, d, fringe))
    if len(picked) >= 20:
        break
spike_names = []
for i, (co, d, fringe) in enumerate(picked):
    L = 0.070 + 0.025 * max(0.0, (co.z - 1.70) / 0.08)
    if fringe:
        L = 0.045
    spike(f"Spike{i}", co, d, L, 0.027, SPIKE_MATS[i % 2])
    spike_names.append(f"Spike{i}")
# back sweep — spikes off the back of the shell, tilted rearward
back = [v for v in hair.data.vertices if v.co.y > 0.005 and v.co.z > 1.70]
back.sort(key=lambda v: -v.co.z)
bp = []
for v in back:
    if all((v.co - p).length > 0.055 for p in bp):
        bp.append(v.co.copy())
    if len(bp) >= 5:
        break
for i, co in enumerate(bp):
    d = (Vector((co.x, 0, 0)) * 1.5 + Vector((0, 0.75, 0.55))).normalized()
    spike(f"SpikeB{i}", co, d, 0.085, 0.030, SPIKE_MATS[(i + 1) % 2])
    spike_names.append(f"SpikeB{i}")
join_named(spike_names, "HairSpikes")
print(f"SPIKES placed: {len(spike_names)}")

# ---- eyes in the real sockets + anime brows ----
for side, sx in (("L", 1), ("R", -1)):
    ball(f"Eye.{side}", (0.0335 * sx, -0.147, 1.665), (0.0138, 0.011, 0.0095),
         EYE_W, seg=20, rings=14)
    ball(f"Iris.{side}", (0.0335 * sx, -0.1585, 1.665), (0.0072, 0.0034, 0.0072),
         IRIS, seg=16, rings=12)
    ball(f"Pupil.{side}", (0.0335 * sx, -0.1612, 1.665), (0.0030, 0.002, 0.0030),
         PUPIL, seg=12, rings=8)
    ball(f"Highlight.{side}", (0.0305 * sx, -0.1605, 1.671),
         (0.0021, 0.0018, 0.0021), EYE_W, seg=10, rings=8)
    # skin lid cap over the top of the eyeball — v8's eyes read googly
    # because the whole round ball showed; the sheet's eyes are hooded
    ball(f"LidCap.{side}", (0.0335 * sx, -0.1475, 1.6735),
         (0.0145, 0.012, 0.0062), SKIN, seg=20, rings=14)
    limb(f"Brow.{side}", (0.015 * sx, -0.166, 1.698),
         (0.057 * sx, -0.162, 1.708), 0.0065, BROW)

# ---- hoodie: shell off the real torso (v7) + trim pieces ----
ball("ShoulderCap.L", (0.185, -0.045, 1.44), (0.10, 0.095, 0.085), HOODIE)
ball("ShoulderCap.R", (-0.185, -0.045, 1.44), (0.10, 0.095, 0.085), HOODIE)
box("Hem", (0, -0.03, 0.955), (0.225, 0.150, 0.035), HOODIE_D)
box("Pocket", (0, -0.200, 1.075), (0.105, 0.030, 0.070), HOODIE)
box("PocketLip", (0, -0.204, 1.138), (0.105, 0.028, 0.012), HOODIE_D)
bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.036,
                                 major_segments=24, minor_segments=12,
                                 location=(0, 0.005, 1.455),
                                 rotation=(math.radians(90), 0, 0))
hood_ring = bpy.context.active_object
hood_ring.name = "HoodRing"
hood_ring.scale = (1.0, 1.0, 0.82)
bpy.ops.object.transform_apply(scale=True)
finish(hood_ring, HOODIE_D)
ball("HoodBack", (0, 0.055, 1.43), (0.105, 0.055, 0.085), HOODIE_D)
for side, sx in (("L", 1), ("R", -1)):
    limb(f"String.{side}", (0.026 * sx, -0.198, 1.330),
         (0.028 * sx, -0.190, 1.245), 0.0062, HOODIE)
    ball(f"StringTip.{side}", (0.028 * sx, -0.190, 1.238), (0.007, 0.007, 0.010),
         HOODIE_D, seg=12, rings=10)
    # sleeves follow the MEASURED arm centerline (v9's straight line cut
    # forward through air and left the real upper arm bare — the arm
    # stays back at y~-0.02 until the elbow at z~1.20, then swings out)
    path = [(0.240, -0.020, 1.435), (0.300, -0.010, 1.320),
            (0.445, -0.065, 1.205), (0.540, -0.240, 1.115),
            (0.610, -0.312, 1.045)]
    path = [(px * sx, py, pz) for px, py, pz in path]
    radii = [0.085, 0.082, 0.076, 0.070]
    for j in range(len(path) - 1):
        limb(f"Sleeve{side}{j}", path[j], path[j + 1], radii[j], HOODIE)
        if 0 < j < len(path) - 1:
            r = radii[j]
            ball(f"SleeveJ{side}{j}", path[j], (r, r, r), HOODIE)
    C = path[-1]
    D = (C[0] + 0.030 * sx, C[1] - 0.013, C[2] - 0.050)
    limb(f"Cuff.{side}", C, D, 0.064, HOODIE_D)

# ---- cargo pants: shell off the real legs (v7) + pockets/cuffs ----
box("Waistband", (0, -0.03, 1.005), (0.222, 0.148, 0.028), PANTS_D)
for side, sx in (("L", 1), ("R", -1)):
    box(f"Cargo.{side}", (0.235 * sx, -0.030, 0.650), (0.040, 0.095, 0.105),
        PANTS_D)
    box(f"CargoFlap.{side}", (0.239 * sx, -0.034, 0.708), (0.042, 0.097, 0.020),
        PANTS)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.014,
                                     major_segments=20, minor_segments=10,
                                     location=(0.252 * sx, 0.002, 0.150),
                                     rotation=(math.radians(90), 0, 0))
    cuff = bpy.context.active_object
    cuff.name = f"PantCuff.{side}"
    finish(cuff, PANTS_D)

# ---- sneakers at the MEASURED feet (centers x +-0.269, toes y -0.223) ----
for side, sx in (("L", 1), ("R", -1)):
    cx = 0.262 * sx
    box(f"Outsole.{side}", (cx, -0.078, 0.024), (0.056, 0.150, 0.024), SOLE)
    box(f"Midsole.{side}", (cx, -0.078, 0.056), (0.057, 0.148, 0.014), MIDSOLE)
    ball(f"ShoeUpper.{side}", (cx, -0.070, 0.098), (0.058, 0.140, 0.054), UPPER)
    ball(f"ToeCap.{side}", (cx, -0.180, 0.076), (0.054, 0.052, 0.035), UPPER)
    ball(f"Heel.{side}", (cx, 0.048, 0.102), (0.056, 0.042, 0.052), UPPER_D)
    ball(f"Collar.{side}", (cx, -0.020, 0.148), (0.058, 0.056, 0.036), UPPER_D)
    for k in range(3):
        box(f"Lace{side}{k}", (cx, -0.158 - k * 0.027, 0.114 + k * 0.017),
            (0.044, 0.009, 0.011), MIDSOLE,
            rot=(math.radians(-10), 0, 0))

# ---- ground + studio ----
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gnd = bpy.context.active_object
gnd.name = "Ground"
gnd.data.materials.append(GRAY_D)

def look_at(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()

def cam(name, loc, scale, target):
    d = bpy.data.cameras.new(name)
    d.type = 'ORTHO'; d.ortho_scale = scale
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc; look_at(o, target)
    return o

def light(name, loc, e, s=3.0):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = e; d.shape = 'DISK'; d.size = s
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc; look_at(o, (0, -0.03, 0.95))
    return o

light("Key", (2.6, -3.2, 3.1), 250)
light("Fill", (-3.2, -2.0, 1.4), 90)
light("Rim", (0.6, 3.2, 3.3), 230)
w = bpy.data.worlds.new("W")
bpy.context.scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.09, 0.14, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.22

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True

deps = bpy.context.evaluated_depsgraph_get()
zmin, zmax = 1e9, -1e9
for ob in scene.objects:
    if ob.type != 'MESH' or ob.name == "Ground":
        continue
    ev = ob.evaluated_get(deps)
    for c in ev.bound_box:
        wz = (ev.matrix_world @ Vector(c)).z
        zmin = min(zmin, wz); zmax = max(zmax, wz)
print(f"TOTAL height (incl. spikes) = {zmax - zmin:.3f} m "
      f"(body/scalp = 1.786)")

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT_DIR}/character_phase1_v10.blend")
print("SAVED", f"{OUT_DIR}/character_phase1_v10.blend")

views = {
    "front": ((0, -5.2, 0.95), 2.15, (0, -0.03, 0.92), (900, 1125)),
    "side": ((5.2, -0.03, 0.95), 2.15, (0, -0.03, 0.92), (900, 1125)),
    "back": ((0, 5.2, 0.95), 2.15, (0, -0.03, 0.92), (900, 1125)),
    "face": ((0, -1.25, 1.66), 0.46, (0, -0.07, 1.635), (800, 800)),
}
for view, (loc, scale, target, res) in views.items():
    scene.camera = cam(f"Cam_{view}", loc, scale, target)
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = f"{OUT_DIR}/v10_{view}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", view)
print("DONE")
