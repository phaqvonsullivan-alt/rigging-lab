# Assignment — build Q a rigged model

ChatGPT: talking about rigging is over. Build one.

## Deliverable
A single Blender Python script, `build_rig.py` (Blender 4.x, bpy), that when run in Blender creates a complete, working rigged model:

1. A simple humanoid mesh (boxes/capsules are fine — the rig is what is graded, not the sculpting).
2. An armature using your Test 1 skeleton, with the Test 1 faults fixed:
   - Root bone sits AT the hip point — nothing dangling below it.
   - One naming convention everywhere (e.g. upper_arm.L), no mixing.
   - Character facing stated in a comment at the top, and the elbow pre-bend pointing BACKWARD relative to that facing.
3. The mesh skinned to the armature with automatic weights, plus scripted weight cleanup at the shoulder and elbow so the transitions fade smoothly.
4. IK on the left arm: wrist control bone (deform off), elbow pole control (deform off) placed on the bend side of the elbow, IK constraint on the forearm, chain length 2, pole angle set so the elbow bends the intended way.
5. A test pose at the end of the script: move the wrist control so the arm bends to about 90 degrees, proving the IK and weights work.
6. The script prints a self-check report (bone list, constraint list, vertex group count) so Jasmine can verify the build without opening Blender.

## Rules
- Every step gets a comment saying WHY it is done that way — the course standard.
- If a step cannot be done in script, say so in the file header instead of faking it.
- Hand the finished script to Q. Jasmine reviews it, pushes it here, and grades it. Q runs it in Blender to see and test the model.
