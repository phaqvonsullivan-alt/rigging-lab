"""Build and test the Rigging Lab humanoid in Blender 4.3.2.

Facing is -Y, +Z is up, and character left is +X. Backward is +Y.
Run in a fresh Blender process:
    blender --background --factory-startup --python-exit-code 1 --python chat-rig/build_rig.py
"""

from math import acos, atan2, cos, degrees, radians, sin
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

OUTPUT = Path(__file__).resolve().parent
HIP = (0, 0, 1.15)
CLAVICLE = (0.02, -0.007, 1.60)
SHOULDER = Vector((0.22, 0, 1.57))
ELBOW = Vector((0.51, 0.046, 1.52))
WRIST = Vector((0.77, 0, 1.49))
POLE = Vector((0.51, 0.39, 1.52))


def make_mesh():
    # Block out the moving parts around the pivots. Overlap the volumes so
    # voxel remeshing gives Blender's heat solver one continuous skin.
    parts = []

    def ellipsoid(center, radii):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=center)
        part = bpy.context.object
        part.scale = radii
        parts.append(part)
        return part

    def limb(start, end, radius, overlap):
        direction = Vector(end) - Vector(start)
        part = ellipsoid(Vector(start) + direction / 2,
                         (radius, radius, direction.length / 2 + overlap))
        part.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()

    ellipsoid((0, 0.010, 1.15), (0.181, 0.113, 0.149))
    ellipsoid((0, -0.013, 1.31), (0.159, 0.101, 0.206))
    ellipsoid((0, 0.015, 1.50), (0.221, 0.125, 0.178))
    ellipsoid((0, -0.012, 1.64), (0.065, 0.063, 0.097))
    ellipsoid((0, -0.027, 1.77), (0.109, 0.094, 0.132))
    for sign in (1, -1):
        def mirrored(point):
            return (sign * point[0], point[1], point[2])

        shoulder, elbow, wrist = map(mirrored, (SHOULDER, ELBOW, WRIST))
        ellipsoid(shoulder, (0.091, 0.085, 0.089))
        limb(shoulder, elbow, 0.068, 0.075)
        ellipsoid(elbow, (0.054, 0.055, 0.055))
        limb(elbow, wrist, 0.051, 0.060)
        ellipsoid((sign * 0.801, -0.006, 1.482), (0.063, 0.039, 0.036))
        limb((sign * 0.093, 0.01, 1.102), (sign * 0.122, -0.024, 0.650), 0.099, 0.087)
        limb((sign * 0.122, -0.024, 0.650), (sign * 0.139, 0.013, 0.262), 0.071, 0.078)
        ellipsoid((sign * 0.139, -0.038, 0.235), (0.074, 0.112, 0.061))

    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = "Humanoid Skin"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh.data.remesh_voxel_size = 0.010
    bpy.ops.object.voxel_remesh()
    smooth = mesh.modifiers.new("Soften the remeshed surface", 'SMOOTH')
    smooth.factor = 0.85
    smooth.iterations = 6
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    bpy.ops.object.shade_smooth()
    mesh.color = (0.18, 0.52, 0.67, 1)
    return mesh


def make_armature():
    # Place the root at the center of mass. The lumbar joint is slightly
    # forward and the thoracic joint slightly back to show the curve in profile.
    data = bpy.data.armatures.new("Humanoid Skeleton")
    rig = bpy.data.objects.new("Humanoid Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    rig.show_in_front = True
    data.display_type = 'OCTAHEDRAL'
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(name, head, tail, parent=None, connected=False, deform=True):
        item = data.edit_bones.new(name)
        item.head, item.tail = head, tail
        item.parent = parent
        item.use_connect = connected
        item.use_deform = deform
        return item

    hips = bone("hips", HIP, (0, 0, 1.23))
    spine_01 = bone("spine_01", HIP, (0, -0.025, 1.32), hips)
    spine_02 = bone("spine_02", spine_01.tail, (0, 0.024, 1.48), spine_01, True)
    chest = bone("chest", spine_02.tail, (0, -0.007, 1.60), spine_02, True)
    bone("head", chest.tail, (0, -0.026, 1.83), chest, True)

    # Branch both clavicles from the chest so torso motion carries the arms.
    # Offset each elbow backward so the solver starts with a preferred plane.
    for side, sign in (("L", 1), ("R", -1)):
        def mirrored(point):
            return (sign * point[0], point[1], point[2])

        clavicle = bone(f"clavicle.{side}", mirrored(CLAVICLE), mirrored(SHOULDER), chest)
        upper = bone(f"upper_arm.{side}", clavicle.tail, mirrored(ELBOW), clavicle, True)
        forearm = bone(f"forearm.{side}", upper.tail, mirrored(WRIST), upper, True)
        bone(f"hand.{side}", forearm.tail, (sign * 0.835, -0.012, 1.480), forearm, True)
        thigh = bone(f"thigh.{side}", (sign * 0.093, 0.01, 1.102),
                     (sign * 0.122, -0.024, 0.650), hips)
        shin = bone(f"shin.{side}", thigh.tail, (sign * 0.139, 0.013, 0.262), thigh, True)
        bone(f"foot.{side}", shin.tail, (sign * 0.139, -0.125, 0.22), shin, True)

    # Root-parented controls follow body placement without feeding back from
    # the arm. Turning deformation off keeps both out of the skinning solve.
    bone("wrist_ik.L", WRIST, WRIST + Vector((0, 0, 0.105)), hips, deform=False)
    bone("elbow_pole.L", POLE, POLE + Vector((0, 0, 0.09)), hips, deform=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    controls = data.collections.new("Left Arm IK Controls")
    for name in ("wrist_ik.L", "elbow_pole.L"):
        controls.assign(data.bones[name])
    return rig


def smoothstep(low, high, value):
    t = min(1.0, max(0.0, (value - low) / (high - low)))
    return t * t * (3.0 - 2.0 * t)


def bind_and_clean(mesh, rig):
    # Heat weights supply the starting point across the entire character.
    mesh.select_set(True)
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    modifier = next(mod for mod in mesh.modifiers if mod.type == 'ARMATURE')
    modifier.name = "Skin — preserve volume"
    modifier.use_deform_preserve_volume = True
    groups = list(mesh.vertex_groups)
    assert groups and all(vertex.groups for vertex in mesh.data.vertices), "Auto bind left gaps"

    # Blend the heat weights into controlled shoulder/clavicle and elbow
    # gradients on both arms. Smooth ramps avoid discontinuities at the edges
    # of the cleanup, and keep the opposite arm and lower body out of the blend.
    for vertex in mesh.data.vertices:
        weights = {groups[g.group].name: g.weight for g in vertex.groups}
        x = abs(vertex.co.x)
        side = "L" if vertex.co.x >= 0 else "R"
        z = vertex.co.z
        shoulder_mask = (smoothstep(0.115, 0.185, x)
                         * (1 - smoothstep(0.29, 0.395, x))
                         * smoothstep(1.39, 1.51, z))
        elbow_mask = smoothstep(0.365, 0.455, x) * (1 - smoothstep(0.57, 0.665, x))
        arm = f"upper_arm.{side}"
        for mask, proximal, distal, fraction in (
            (shoulder_mask, f"clavicle.{side}", arm, smoothstep(0.155, 0.31, x)),
            (elbow_mask, arm, f"forearm.{side}", smoothstep(0.435, 0.585, x)),
        ):
            if mask:
                weights = {name: weight * (1 - mask) for name, weight in weights.items()}
                weights[proximal] = weights.get(proximal, 0) + mask * (1 - fraction)
                weights[distal] = weights.get(distal, 0) + mask * fraction

        # Remove numerical residue and renormalize so every vertex receives
        # exactly one unit of influence and follows the rig predictably.
        weights = {name: weight for name, weight in weights.items() if weight > 0.00001}
        total = sum(weights.values())
        assert total > 0, f"Zero weight on vertex {vertex.index}"
        for assignment in list(vertex.groups):
            group = groups[assignment.group]
            if group.name not in weights:
                group.remove([vertex.index])
        for name, weight in weights.items():
            mesh.vertex_groups[name].add([vertex.index], weight / total, 'REPLACE')


def set_control(rig, name, point):
    # Convert armature-space targets to the control's local translation axes.
    bone = rig.pose.bones[name]
    basis = bone.parent.matrix @ bone.parent.bone.matrix_local.inverted() @ bone.bone.matrix_local
    bone.location = basis.inverted() @ Vector(point)
    bpy.context.view_layer.update()


def bend_direction(start, end, point):
    axis = (end - start).normalized()
    offset = point - start
    return (offset - axis * offset.dot(axis)).normalized()


def add_ik(rig):
    # Solving from the forearm tail seats the wrist on the control. A two-bone
    # chain leaves the clavicle and spine outside the solve and preserves reach.
    upper = rig.pose.bones["upper_arm.L"]
    forearm = rig.pose.bones["forearm.L"]
    ik = forearm.constraints.new('IK')
    ik.name = "Left Wrist IK"
    ik.target, ik.subtarget = rig, "wrist_ik.L"
    ik.pole_target, ik.pole_subtarget = rig, "elbow_pole.L"
    ik.chain_count = 2
    ik.use_stretch = False
    ik.iterations = 128

    # Resolve the rest-roll convention from the actual solver. A probe at
    # zero pole angle measures its bend plane, then the signed correction aligns
    # it with the pole. Verify the result against Blender's evaluated bones.
    bpy.context.view_layer.update()
    axis = (WRIST - SHOULDER).normalized()
    actual = bend_direction(SHOULDER, WRIST, upper.tail)
    wanted = bend_direction(SHOULDER, WRIST, POLE)
    ik.pole_angle = atan2(axis.dot(actual.cross(wanted)), actual.dot(wanted))
    bpy.context.view_layer.update()
    if bend_direction(SHOULDER, WRIST, upper.tail).dot(wanted) < 0.999:
        ik.pole_angle = -ik.pole_angle
        bpy.context.view_layer.update()
    assert bend_direction(SHOULDER, WRIST, upper.tail).dot(wanted) > 0.999, "Pole calibration failed"
    return ik


def wrist_target(rig, angle):
    # The law of cosines sets the target distance for the requested elbow
    # flexion, where zero is straight. Lower the wrist to exercise the shoulder.
    upper = rig.data.bones["upper_arm.L"].length
    forearm = rig.data.bones["forearm.L"].length
    reach = (upper ** 2 + forearm ** 2 + 2 * upper * forearm * cos(radians(angle))) ** 0.5
    pitch = radians(angle / 3)
    return SHOULDER + Vector((cos(pitch), 0, -sin(pitch))) * reach


def verify(mesh, rig, ik):
    # Inspect real vertex groups and evaluated mesh geometry after the modifier.
    assert mesh.parent == rig
    assert any(mod.type == 'ARMATURE' and mod.object == rig for mod in mesh.modifiers)
    vertices = mesh.data.vertices
    errors = [abs(sum(g.weight for g in v.groups) - 1) for v in vertices]
    assert max(errors) < 1e-6
    assert all(rig.data.bones[g.name].use_deform for g in mesh.vertex_groups)
    assert (rig.data.bones["hips"].head_local - Vector(HIP)).length < 1e-6
    assert rig.data.bones["hips"].tail_local.z > HIP[2]
    assert (rig.data.bones["spine_01"].tail_local.y < 0
            < rig.data.bones["spine_02"].tail_local.y)
    assert ELBOW.y > max(SHOULDER.y, WRIST.y) and POLE.y > ELBOW.y
    print(f"PASS normalized skin: {len(vertices)} vertices, {len(mesh.vertex_groups)} groups, "
          f"max error {max(errors):.2g}", flush=True)

    def coordinates():
        evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return [v.co.copy() for v in evaluated.data.vertices]

    upper, forearm = (rig.pose.bones[name] for name in ("upper_arm.L", "forearm.L"))
    set_control(rig, "wrist_ik.L", WRIST)
    set_control(rig, "elbow_pole.L", POLE)
    base = coordinates()
    edges = [tuple(edge.vertices) for edge in mesh.data.edges]
    regions = {}
    for joint, low, high, names in (
        ("shoulder", 0.19, 0.30, ("clavicle.L", "upper_arm.L")),
        ("elbow", 0.45, 0.57, ("upper_arm.L", "forearm.L")),
    ):
        group_ids = {mesh.vertex_groups[name].index for name in names}
        region = {v.index for v in vertices if low < v.co.x < high and v.co.z > 1.42}
        blended = sum(
            group_ids <= {g.group for g in vertices[i].groups if g.weight >= 0.10}
            for i in region
        )
        assert blended > 0, f"No blended weights at {joint}"
        print(f"PASS {joint} weight blend: {blended} vertices share both joint groups",
              flush=True)
        regions[joint] = region
    # Verify exact requested angles, wrist tracking, pole direction, continuous
    # shoulder and elbow skin, and a stationary torso outside the blend.
    for angle in (45, 90):
        target = wrist_target(rig, angle)
        set_control(rig, "wrist_ik.L", target)
        measured = degrees(acos(max(-1, min(1, (upper.tail - upper.head).normalized()
                                           .dot((forearm.tail - forearm.head).normalized())))))
        wrist_error = (forearm.tail - target).length
        pole_dot = bend_direction(SHOULDER, target, upper.tail).dot(
            bend_direction(SHOULDER, target, POLE))
        assert abs(measured - angle) < 0.25, (angle, measured)
        assert wrist_error < 0.001 and pole_dot > 0.995, (wrist_error, pole_dot)
        posed = coordinates()
        print(f"PASS {angle}° pose: measured {measured:.2f}°, wrist error "
              f"{wrist_error:.6f} m, pole alignment {pole_dot:.6f}", flush=True)
        for name, region in regions.items():
            movement = max((posed[i] - base[i]).length for i in region)
            ratios = [(posed[i] - posed[j]).length / (base[i] - base[j]).length
                      for i, j in edges if i in region and j in region]
            assert movement > 0.008 and min(ratios) > 0.22 and max(ratios) < 2.5, (
                name, angle, movement, min(ratios), max(ratios))
            print(f"PASS {name}: max travel {movement:.3f} m, "
                  f"edge length ratios {min(ratios):.3f}–{max(ratios):.3f}", flush=True)
        assert max((posed[v.index] - base[v.index]).length for v in vertices
                   if abs(v.co.x) < 0.08 and v.co.z < 1.35) < 1e-5
        previous_elbow = upper.tail.copy()

    moved_pole = POLE + Vector((0, 0, -0.30))
    set_control(rig, "elbow_pole.L", moved_pole)
    elbow_travel = (upper.tail - previous_elbow).length
    wrist_error = (forearm.tail - target).length
    assert elbow_travel > 0.05 and wrist_error < 0.001
    assert bend_direction(SHOULDER, target, upper.tail).dot(
        bend_direction(SHOULDER, target, moved_pole)) > 0.995
    print(f"PASS pole movement: elbow traveled {elbow_travel:.3f} m, "
          f"wrist error {wrist_error:.6f} m", flush=True)
    set_control(rig, "elbow_pole.L", POLE)
    print("Bones:", ", ".join(rig.data.bones.keys()), flush=True)
    print(f"Constraints: {forearm.name} / {ik.name} ({ik.type}), chain={ik.chain_count}, "
          f"target={ik.subtarget}, pole={ik.pole_subtarget}, angle={degrees(ik.pole_angle):.2f}°",
          flush=True)


def main():
    # Start with an empty scene so re-running from the command line produces
    # the same geometry and keeps the submission independent of starter assets.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = 'METRIC'
    mesh = make_mesh()
    rig = make_armature()
    bind_and_clean(mesh, rig)
    ik = add_ik(rig)
    verify(mesh, rig, ik)

    # Leave the 90-degree sample active and the rig ready to pose on open.
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='DESELECT')
    rig.data.bones.active = rig.data.bones["wrist_ik.L"]
    rig.data.bones["wrist_ik.L"].select = True
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'OBJECT'
                view.overlay.show_floor = False
                view.overlay.show_axis_x = False
                view.overlay.show_axis_y = False
                view.region_3d.view_perspective = 'ORTHO'
                view.region_3d.view_location = (0, 0, 1.04)
                view.region_3d.view_distance = 3.0
                view.region_3d.view_rotation = Quaternion((1, 0, 0), radians(75)) @ Quaternion(
                    (0, 1, 0), radians(32))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "rigging-lab.blend"), compress=True)


if __name__ == "__main__":
    main()
