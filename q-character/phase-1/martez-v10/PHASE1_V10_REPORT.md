# Phase 1 — Martez's build, v10 (for Q's approval)

Built by Martez after Q rejected the v2–v5 primitive-doll faces and the
first anime attempt. This version starts from the same CC0 MakeHuman
base Chat used (his `phase-01/makehuman-base.obj`, filtered to the body
group by `filter_obj.py`) and applies Q's locked anime sheet
(`reference_anime_sheet.png`): silver spiky hair, short silver beard,
strong black brows, warm brown skin, cream hoodie, dark gray cargos,
black sneakers with cream soles.

## How it's built (`build_character_v10.py`, Blender 4.2, Cycles)

- Base scaled so the scalp sits at **1.786 m**; feet at 0; faces −Y.
- Body bulked to Q's solid build (torso ×1.22, legs ×1.10, ramped to
  ×1.0 at the neck so the head/face stay exact). The stock base is
  female-proportioned: chest mounds flattened to 8% and the butt curve
  trimmed to 55% before clothing is grown.
- **Beard, hair, hoodie and pants are shells** — faces copied off the
  real body by zone and pushed out along their normals (beard 5.5 mm,
  hair 6.5 mm, hoodie 20 mm, pants 16 mm), with Laplacian smoothing so
  the edges don't sawtooth. That's why the clothes hug the real
  wide-stance legs and the beard sits exactly on the jaw.
- Silver spikes (20) are sampled off the hair shell, swept up/back —
  none rooted on the forehead or temples.
- Eyeballs sit in the real sockets with iris/pupil/highlight and a skin
  lid cap for the hooded anime look; brows are capsules over the brow
  ridge.
- Sleeves follow the arm centerline measured off the mesh in z-bands
  (v9's straight-line sleeve floated off the arm; v10 traces it).

## Verified (from the build log + renders, checked by Martez)

- Total height incl. spikes: **1.848 m**; scalp 1.786 m.
- Shells: beard 414 v / 330 f, hair 413 v / 330 f, hoodie 1617 v /
  1530 f, pants 1490 v / 1430 f. Base body 13,380 v / 13,378 f.
- Front/side/back/face renders inspected by Martez against the sheet:
  outfit fits the body on all sides, flat male chest, sleeves on the
  arms, shoes on the measured feet, no floating pieces.

## Honest limits (Q's call on each)

- Scalp is 1.786 m ≈ 5'10.3" — 17 mm under 5'11". One-line fix
  (scale ×1.0095) if Q wants the scalp at exactly 5'11".
- Pose is the base's wide A-stance. Relaxing it is Phase 2 (rigging)
  work — the skeleton poses him like the sheet.
- Hair reads stylized (smooth shell + cone clumps), not sculpted
  organic clumps. The face is the base's face with anime treatment —
  strong likeness to the sheet's *design*, not a sculpt of Q.
- No armature yet — that's Phase 2 by design.
