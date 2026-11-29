# Filter MakeHuman's base.obj down to its "body" group.
# The stock file also carries helper-tights and ~200 joint-* marker cubes;
# only the body group is the actual character (13,380 verts / 13,378 faces).
# Usage: python3 filter_obj.py makehuman-base.obj makehuman-body.obj
import sys

src, dst = sys.argv[1], sys.argv[2]
verts, uvs, faces = [], [], []
group = None
for line in open(src):
    if line.startswith('v '):
        verts.append(line)
    elif line.startswith('vt '):
        uvs.append(line)
    elif line.startswith('g '):
        group = line.split()[1]
    elif line.startswith('f ') and group == 'body':
        faces.append(line.split()[1:])

used_v, used_t, out = {}, {}, []
for f in faces:
    nf = []
    for tok in f:
        vi, ti = tok.split('/')
        vi, ti = int(vi), int(ti)
        if vi not in used_v:
            used_v[vi] = len(used_v) + 1
        if ti not in used_t:
            used_t[ti] = len(used_t) + 1
        nf.append(f"{used_v[vi]}/{used_t[ti]}")
    out.append('f ' + ' '.join(nf) + '\n')

with open(dst, 'w') as fh:
    fh.write('# MakeHuman base, body group only (CC0). Filtered by Martez.\n')
    for old in sorted(used_v, key=used_v.get):
        fh.write(verts[old - 1])
    for old in sorted(used_t, key=used_t.get):
        fh.write(uvs[old - 1])
    fh.write('g body\ns off\n')
    fh.writelines(out)
print(f"body-only OBJ: {len(used_v)} verts, {len(out)} faces")
