# Phase One technical verification

## Scale and pose

- **Standing character height 180.34 cm** measured from outsole to highest crown curl. Measurement tolerance is 0.002 mm.
- Width 105.97208 cm and depth 39.78491 cm. Minimum world Z 0.00000 cm to five decimal places.
- Evaluated anatomical base, with shoes and hair excluded, spans 174.72081 cm vertically.
- Blender 4.3.2. Metric with one scene unit per meter. Z-up and front facing −Y.
- Evaluated character vertices supply the bounds. Cameras, lights and backdrop are excluded.
- All character objects have zero location and rotation and unit scale. World origin sits between the feet at ground level.
- Standing A-pose is baked into the editable meshes. No armatures, vertex groups or actions are present.
- Unreal Engine import and animated deformation have not been tested.

## Topology and mesh integrity

The anatomical base retains the MakeHuman joint, face and digit loops with a subdivision modifier. Hoodie and trousers derive from the same topology. Cloth cages with open hems use Solidify to create finished shell edges. The oversized outfit is built in layers, with accessories, eyes and mesh hair separate.

Nonadjacent triangle pairs flagged by the body cage BVH overlap query: **0**. This counts overlapping triangles with disjoint vertex indices. It is a diagnostic for the cage, with no claim of whole-scene intersection clearance. Hair accents and layered accessories may intentionally overlap.

Evaluated cross-mesh triangle overlap counts against skin are 708 for the hoodie torso and sleeves, 0 for the trousers, 968 for the hood, and 1133 for the left sneaker upper. These counts include contacts and internal overlap in layered areas. They record residual intersections and do not establish deformation clearance.

| Editable mesh cage | Vertices | Faces | Quads | Triangles | N-gons | Boundary edges | Edges shared by >2 faces | Loose verts | Faces below 1e-12 m² | Inconsistent manifold edge winding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q • Complete anatomical mesh | 13380 | 13378 | 13378 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Torso and sleeves | 2430 | 2366 | 2366 | 0 | 0 | 132 | 0 | 0 | 0 | 0 |
| Cargo trousers • Waist and legs | 1596 | 1540 | 1540 | 0 | 0 | 114 | 0 | 0 | 0 | 0 |
| Hoodie • Folded hood | 504 | 432 | 432 | 0 | 0 | 144 | 0 | 0 | 0 | 0 |
| Hoodie • Hood opening stitch | 365 | 362 | 360 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Fitted kangaroo pocket | 90 | 72 | 72 | 0 | 0 | 36 | 0 | 0 | 0 | 0 |
| Hoodie • Pocket edge stitch | 95 | 92 | 90 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Hem coverstitch | 155 | 152 | 150 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Drawcord | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Aglet | 10 | 7 | 5 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Drawcord.001 | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Aglet.001 | 10 | 7 | 5 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Bellows pocket R | 12 | 8 | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Bellows pocket topstitch R | 35 | 32 | 30 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Pocket flap R | 10 | 7 | 5 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Pocket flap topstitch R | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Outsole R | 224 | 170 | 168 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Midsole R | 224 | 170 | 168 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Upper R | 392 | 338 | 336 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Midsole welt R | 285 | 282 | 280 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Toe trim R | 105 | 102 | 100 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Laces R | 150 | 132 | 120 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Lace eyelets R | 390 | 372 | 360 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Lace eyelets R.001 | 390 | 372 | 360 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Suede panel trim R | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Suede panel trim R.001 | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Bellows pocket L | 12 | 8 | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Bellows pocket topstitch L | 35 | 32 | 30 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Pocket flap L | 10 | 7 | 5 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Cargo • Pocket flap topstitch L | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Outsole L | 224 | 170 | 168 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Midsole L | 224 | 170 | 168 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Upper L | 392 | 338 | 336 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Midsole welt L | 285 | 282 | 280 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Toe trim L | 105 | 102 | 100 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Laces L | 150 | 132 | 120 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Lace eyelets L | 390 | 372 | 360 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Lace eyelets L.001 | 390 | 372 | 360 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Suede panel trim L | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Sneaker • Suede panel trim L.001 | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Eye • R | 3608 | 3522 | 3520 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Eye • L | 3608 | 3522 | 3520 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Sculpted crown | 215 | 181 | 181 | 0 | 0 | 66 | 0 | 0 | 0 | 0 |
| Hair • Shaped beard and moustache | 1072 | 918 | 918 | 0 | 0 | 308 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 01 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 02 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 03 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 04 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 05 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 06 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 07 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 08 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 09 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 10 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 11 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 12 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 13 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 14 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 15 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 16 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 17 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 18 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 19 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 20 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 21 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 22 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 23 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 24 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 25 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 26 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 27 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 28 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 29 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 30 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 31 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 32 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 33 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 34 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 35 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 36 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 37 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 38 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 39 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 40 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 41 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 42 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 43 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 44 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 45 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 46 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 47 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 48 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 49 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 50 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 51 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept curl 52 | 40 | 34 | 32 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Silver chin strokes | 210 | 168 | 140 | 0 | 28 | 0 | 0 | 0 | 0 | 0 |
| Face • Inked brow | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Lid accent | 15 | 12 | 10 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Inked brow.001 | 30 | 27 | 25 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Lid accent.001 | 15 | 12 | 10 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |

## Review and reproduction

The supplied portrait and turnaround guided the cheeks and nose, warm brown skin, short tight curls, salt-and-pepper beard, oatmeal hoodie, dark cargos and sand-trimmed sneakers. Facial likeness was modeled by eye and awaits Q’s approval. Martez’s technical approval is pending.

The anime art pass uses three hard color bands and Freestyle contour lines in Blender. The fitted crown and beard use sculpted volumes, layered swept curls, cool specular-color accents and a silver chin. Larger eye openings and inked lids informed the eye pass. Portrait, front, and side are views of the editable scene.

Open Q-phase-01.blend in Blender 4.3.2. The front and side PNGs are orthographic Blender renders of the same model. From this directory run:

    blender -b -t 8 --python-exit-code 1 --python build_character.py

The bundled MakeHuman hm08 OBJ is CC0 and is the input to the build. See CC0.md and the [upstream source](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj).
