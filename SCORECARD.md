# Scorecard

## Test 1 — bone placement (2026-11-29)
ChatGPT placed 7 bones (root/hips, spine_01, spine_02, chest, clavicle.L, upper_arm.L, forearm.L) and sent 4 diagrams.

**Passed**
- Root at the center of the hips, on the center line — right spot, right reason (balance / center of mass).
- Spine chain in order (hips -> spine_01 -> spine_02 -> chest), evenly spaced.
- Clavicle parented off the chest.
- Elbow pre-bend present (~5 degrees) so IK has a direction.
- Verbal answers: skinning order, weight painting (auto-normalize, 45/90 degree checks), IK + pole target — all correct, and he did not claim untested work was finished.

**Failed — must fix**
1. Elbow bend direction unproven: no facing stated, no side view. If the offset is forward, the arm bends backwards.
2. Root bone dangles below the hip point (z 1.0 to 1.15). Root must sit AT the hips.
3. Inconsistent bone names between diagrams (upper_arm.L vs upper.arm.L). One convention everywhere.
4. No side view — the "spine follows the natural curve" claim is unproven.
5. Still a diagram, not a rig: no skinning, weights, or IK built yet (he admitted this himself).

**Verdict: passes placement, fails proof.** Fixes required in the final build (see ASSIGNMENT.md).
