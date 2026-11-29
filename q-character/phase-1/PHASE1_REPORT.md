# Q Character — Phase 1 Submission (built by Martez)

**What this is:** the Phase 1 blockout of Q's character, built in Blender 4.2
from Q's 12-panel design sheet. This is the blockout stage (panel 7 of the
sheet): real-world scale, proportions and outfit locked. Facial features,
curl texture, beard shape and clothing folds come in the sculpt pass —
blockouts don't carry them, by design.

**Built by:** Martez, with `build_character.py` (in this folder). The script
is the source of truth — run it in Blender 4.x and it rebuilds the model,
verifies the height, saves `character_phase1.blend`, and renders the three
approval views. The .blend itself was delivered to Q in chat (binary files
don't go through this repo push route).

## Verification (from the build run, not eyeballed)

- **Height: 1.803 m — exactly 5'11"**, measured from the built mesh bounding
  box (zmin −0.001, zmax 1.803).
- Model faces −Y (same convention as Chat's test rig).
- Scale applied on all parts; feet planted on the ground plane.
- Renders checked by Martez before delivery: front, side, back.

## What's in the model

- Beige hoodie: torso, belly, shoulders, kangaroo pocket, hood at the neck,
  full sleeves with cuffs.
- Black cargo pants: thighs, shins, cargo pocket on each outer thigh.
- Sneakers: dark sole + light upper, toe forward.
- Head: warm brown skin, ears, nose; dark hair cap (curls land in sculpt);
  beard under the chin line, dark with the gray chin patch (salt & pepper).

## Known blockout limits (honest list)

- Beard currently reads as a band under the chin — sculpt pass shapes it.
- Hair is a smooth cap — the tight-curl texture is sculpt-pass work.
- No eyes/facial features yet — standard for a blockout.
- Joint seams are visible where limb segments meet — the rigging phase
  (Phase 2) replaces segments with a skinned mesh.

## Gate

Phase 2 (rigging) does not start until Q approves the look and proportions
from the front/side/back renders.
