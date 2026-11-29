# Phase One technical verification

## Scale and pose

- **Standing character height 180.34 cm** measured from outsole to highest crown curl. Measurement tolerance is 0.002 mm.
- Width 104.15773 cm and depth 39.19911 cm. Minimum world Z 0.00000 cm to five decimal places.
- Evaluated anatomical base, with shoes and hair excluded, spans 171.72944 cm vertically.
- Blender 4.3.2. Metric with one scene unit per meter. Z-up and front facing −Y.
- Evaluated character vertices supply the bounds. Cameras, lights and backdrop are excluded.
- All character objects have zero location and rotation and unit scale. World origin sits between the feet at ground level.
- Standing A-pose is baked into the editable meshes. No armatures, vertex groups or actions are present.
- Unreal Engine import and animated deformation have not been tested.

## Topology and mesh integrity

The anatomical base retains the MakeHuman joint, face and digit loops with a subdivision modifier. Hoodie and trousers derive from the same topology. Cloth cages with open hems use Solidify to create finished shell edges. The oversized outfit is built in layers, with accessories, eyes and mesh hair separate.

Nonadjacent triangle pairs flagged by the body cage BVH overlap query: **10**. This counts overlapping triangles with disjoint vertex indices. It is a diagnostic for the cage, with no claim of whole-scene intersection clearance. Hair accents and layered accessories may intentionally overlap.

Evaluated cross-mesh triangle overlap counts against skin are 690 for the hoodie torso and sleeves, 0 for the trousers, 2025 for the hood, and 1133 for the left sneaker upper. These counts include contacts and internal overlap in layered areas. They record residual intersections and do not establish deformation clearance.

| Editable mesh cage | Vertices | Faces | Quads | Triangles | N-gons | Boundary edges | Edges shared by >2 faces | Loose verts | Faces below 1e-12 m² | Inconsistent manifold edge winding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q • Complete anatomical mesh | 13380 | 13378 | 13378 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Torso and sleeves | 2430 | 2366 | 2366 | 0 | 0 | 132 | 0 | 0 | 0 | 0 |
| Cargo trousers • Waist and legs | 1596 | 1540 | 1540 | 0 | 0 | 114 | 0 | 0 | 0 | 0 |
| Hoodie • Folded hood | 504 | 432 | 432 | 0 | 0 | 144 | 0 | 0 | 0 | 0 |
| Hoodie • Hood opening stitch | 365 | 362 | 360 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Folded neckline | 365 | 362 | 360 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Draped front collar roll | 96 | 86 | 84 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Collar roll topstitch | 25 | 22 | 20 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Draped front collar roll.001 | 96 | 86 | 84 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hoodie • Collar roll topstitch.001 | 25 | 22 | 20 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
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
| Hair • Sculpted crown | 331 | 271 | 271 | 0 | 0 | 118 | 0 | 0 | 0 | 0 |
| Hair • Fitted jawline trim | 336 | 266 | 184 | 46 | 36 | 146 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 01 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 02 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 03 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 04 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 05 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 06 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 07 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 08 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 09 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 10 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 11 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 12 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 13 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 14 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 15 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 16 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 17 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 18 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 19 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 20 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 21 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 22 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 23 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 24 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 25 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 26 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 27 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 28 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 29 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 30 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 31 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Swept lock 32 | 264 | 242 | 240 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Hair • Fitted silver moustache | 111 | 72 | 72 | 0 | 0 | 76 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes | 7540 | 5278 | 3770 | 0 | 1508 | 0 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes.001 | 7940 | 5558 | 3970 | 0 | 1588 | 0 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes.002 | 8030 | 5621 | 4015 | 0 | 1606 | 0 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes.003 | 290 | 203 | 145 | 0 | 58 | 0 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes.004 | 430 | 301 | 215 | 0 | 86 | 0 | 0 | 0 | 0 | 0 |
| Hair • Short silver strokes.005 | 250 | 175 | 125 | 0 | 50 | 0 | 0 | 0 | 0 | 0 |
| Face • Tapered brow | 16 | 7 | 7 | 0 | 0 | 16 | 0 | 0 | 0 | 0 |
| Face • Upper lid | 25 | 22 | 20 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Tapered brow.001 | 16 | 7 | 7 | 0 | 0 | 16 | 0 | 0 | 0 | 0 |
| Face • Upper lid.001 | 25 | 22 | 20 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Nostril accent | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Face • Nostril accent.001 | 20 | 17 | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |

## Review and reproduction

The approved sketch guided the facial proportions, warm brown skin, swept silver hair, trimmed silver beard, oatmeal hoodie, dark cargos and sand-trimmed sneakers. The 3D likeness awaits Q’s approval. Martez’s technical approval is pending.

The anime art pass uses three hard color bands and Freestyle contour lines in Blender. The fitted crown and beard use sculpted volumes, layered swept silver hair, a silver beard and moustache clipped to a fitted jawline, and silver-gray irises. The approved concept and uploaded turntable video guided the warm skin palette, layered silver hair, raised hoodie collar, wider fold shapes, and cargo silhouette. The likeness revision uses softer facial shading, almond-shaped eyes, fitted tapered brows, a thin cheek and jaw trim, and three staggered rows of swept silver locks with strand-aligned UV shading and short silver stubble sampled on the groom surfaces. The video-guided rebuild also reshapes the nose and brow arches, uses curved lock cross-sections, adds wrapped front collar rolls, and deepens cargo folds. The polygon-detail pass uses 24-point grooved cross-sections at 11 stations per hair lock. Clothing has localized crease valleys and raised collar stitching. Portrait, front, and side are views of the editable scene.

Open Q-phase-01.blend in Blender 4.3.2. The front and side PNGs are orthographic Blender renders of the same model. From this directory run:

    blender -b -t 8 --python-exit-code 1 --python build_character.py

The bundled MakeHuman hm08 OBJ is CC0 and is the input to the build. See CC0.md and the [upstream source](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj).
