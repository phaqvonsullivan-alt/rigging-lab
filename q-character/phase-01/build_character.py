"""Rebuild with Blender 4.3.2: blender -b -t 8 --python-exit-code 1 --python build_character.py."""
from pathlib import Path
from collections import defaultdict, Counter
import math
import random
import bpy
import bmesh
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
rng = random.Random(41)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'CENTIMETERS'
char = bpy.data.collections.new('Q • Character')
scene.collection.children.link(char)
studio = bpy.data.collections.new('Review cameras and lighting')
scene.collection.children.link(studio)


def mat(name, color, rough=.75):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = m.diffuse_color
    bsdf.inputs['Roughness'].default_value = rough
    return m


skin = mat('Warm umber skin', (.188,.062,.030), .49)
lips = mat('Muting at lips', (.17,.046,.037), .47)
tan = mat('Oatmeal fleece', (.46,.295,.185))
rib = mat('Ribbed fleece trim', (.365,.220,.131))
black = mat('Charcoal twill', (.023,.020,.028), .94)
pocket_mat = mat('Charcoal pocket twill', (.034,.028,.037))
sole = mat('Graphite rubber', (.022,.019,.021))
cream = mat('Sand suede and rubber', (.62,.49,.37))
shoe = mat('Dark sneaker textile', (.058,.049,.042))
white = mat('Sclera', (.39,.30,.25), .28)
iris = mat('Iris', (.060,.024,.012), .29)
pupil = mat('Pupil', (.006,.004,.003), .28)
hairs = [mat('Hair • '+name, col) for name,col in [
    ('espresso',(.018,.010,.008)), ('black',(.008,.005,.005)),
    ('umber',(.034,.024,.020)), ('pepper',(.097,.084,.076)), ('salt',(.32,.30,.285))]]


def cel_material(material, base, *, flat=False):
    """Use fixed studio directions and hard bands without renderer-specific nodes."""
    material.diffuse_color = (*base, 1)
    tree = material.node_tree
    tree.nodes.clear()
    emission = tree.nodes.new('ShaderNodeEmission')
    output = tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(emission.outputs['Emission'], output.inputs['Surface'])
    if flat:
        emission.inputs['Color'].default_value = (*base, 1)
        return

    geometry = tree.nodes.new('ShaderNodeNewGeometry')
    dot = tree.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((-.47,-.66,.72)).normalized()
    tree.links.new(geometry.outputs['Normal'], dot.inputs[0])

    # Map the signed cosine from [-1, 1] to [0, 1] for the ramp stops.
    remap = tree.nodes.new('ShaderNodeMath')
    remap.operation = 'MULTIPLY_ADD'
    remap.inputs[1].default_value = .5
    remap.inputs[2].default_value = .5
    tree.links.new(dot.outputs['Value'], remap.inputs[0])
    palette = tree.nodes.new('ShaderNodeValToRGB')
    palette.label = 'Ink shadow / halftone / light'
    ramp = palette.color_ramp
    ramp.interpolation = 'CONSTANT'
    ramp.elements.remove(ramp.elements[1])
    for i,(threshold,tint) in enumerate([
        (0,(.31,.35,.51)), (.54,(.61,.63,.74)), (.70,(1,1,1)),
    ]):
        stop = ramp.elements[0] if i == 0 else ramp.elements.new(threshold)
        stop.position = threshold
        stop.color = (*(v*m for v,m in zip(base,tint)), 1)
    tree.links.new(remap.outputs[0], palette.inputs['Fac'])
    tree.links.new(palette.outputs['Color'], emission.inputs['Color'])


def shading_grain(material, frequency, anisotropy, strength, coordinate='Object'):
    tree = material.node_tree
    coords = tree.nodes.new('ShaderNodeTexCoord')
    vector = tree.nodes.new('ShaderNodeVectorMath')
    vector.operation = 'MULTIPLY'
    vector.inputs[1].default_value = anisotropy
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = frequency
    noise.inputs['Detail'].default_value = 1.5
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (.47,.45,.43,1)
    ramp.color_ramp.elements[1].color = (1.12,1.11,1.10,1)
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = strength
    emission = next(n for n in tree.nodes if n.type=='EMISSION')
    shade = emission.inputs['Color'].links[0].from_socket
    tree.links.new(coords.outputs[coordinate],vector.inputs[0])
    tree.links.new(vector.outputs['Vector'],noise.inputs['Vector'])
    tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    tree.links.new(shade,mix.inputs[1])
    tree.links.new(ramp.outputs['Color'],mix.inputs[2])
    tree.links.new(mix.outputs[0],emission.inputs['Color'])


ink = mat('Line art • warm black', (.014,.008,.016))
glint = mat('Eye • painted catchlight', (.89,.91,.96))
cool_hair = mat('Hair • cool silver midtone', (.37,.43,.51))
hair_glint = mat('Hair • platinum highlight', (.84,.89,.95))
for material, color in [
    (skin,(.345,.132,.062)), (lips,(.263,.078,.059)),
    (tan,(.87,.644,.399)), (rib,(.64,.435,.253)),
    (black,(.131,.110,.123)), (pocket_mat,(.161,.137,.141)),
    (sole,(.028,.025,.044)), (cream,(.84,.638,.383)),
    (shoe,(.087,.066,.083)), (white,(.81,.74,.65)),
    (iris,(.33,.35,.39)), (pupil,(.016,.010,.015)),
    (hairs[0],(.024,.028,.043)), (hairs[1],(.014,.016,.030)),
    (hairs[2],(.087,.065,.081)), (hairs[3],(.168,.179,.218)),
    (hairs[4],(.37,.368,.394)), (cool_hair,(.37,.43,.51)), (hair_glint,(.68,.72,.77)),
]:
    cel_material(material, color)
cel_material(ink, (.014,.008,.016), flat=True)
cel_material(glint, (.89,.91,.96), flat=True)
shading_grain(skin,490,(.87,1,.83),.20)
shading_grain(tan,670,(.93,.62,1),.42)
shading_grain(black,610,(1,.67,.91),.40)
for cloth in (tan,rib,black,pocket_mat):
    next(n.color_ramp for n in cloth.node_tree.nodes if n.type=='VALTORGB').interpolation = 'EASE'



base, groups = [], defaultdict(list)
for line in (root/'makehuman-base.obj').read_text().splitlines():
    p = line.split()
    if not p:
        continue
    if p[0] == 'v':
        x,z,d = map(float,p[1:4])
        base.append(Vector((x,d,z)))
    elif p[0] == 'g':
        group = p[1]
    elif p[0] == 'f':
        groups[group].append(tuple(int(i.split('/')[0])-1 for i in p[1:]))


def clamp(t):
    return max(0,min(1,t))


def bell(x,c,w):
    return math.exp(-((x-c)/w)**2)


def shape(p):
    x,d,z = p
    a = abs(x)
    arm = clamp((a-1.72)/2.55)*clamp((z-.4)/1.1)*clamp((6.2-z)/.7)
    head = clamp((z-6.10)/.49)
    cheek = bell(z,6.91,.46)
    trunk = bell(z,2.5,3.05)*(1-arm)*(1-head)
    x *= 1 + .083*trunk + head*(.09+.132*cheek+.066*bell(z,6.53,.24))
    d -= .84*arm
    d += trunk*(.08+.18*math.tanh((d-.17)*4))
    d += head*clamp((d-.93)/.45)*(.175*cheek*bell(a,.50,.29) +
          .223*bell(z,6.99,.145)*bell(a,.12,.237) + .075*bell(z,6.53,.22))
    face = head*clamp((d-.96)/.47)
    eyelid = bell(a,.319,.20)*bell(z,7.285,.26)*clamp((d-1.15)/.18)
    eye_center_x = math.copysign(.346,x)
    x += .68*(x-eye_center_x)*eyelid
    z += .74*(z-7.285)*eyelid + .031*(a-.27)/.23*eyelid
    # Small differences between the two cheek and eye profiles soften the symmetry.
    d += face*(.036*bell(z,7.27,.105)*bell(a,.33,.21)
               + .018*bell(z,6.71,.10)*bell(a,.16,.21)
               + .018*bell(z,6.94,.27)*bell(x,.43,.24))
    return Vector((x,d,z))


def mesh(name, pts, faces, mats):
    data = bpy.data.meshes.new(name)
    data.from_pydata([(x,-d,z) for x,d,z in pts],[],faces)
    for m in mats:
        data.materials.append(m)
    for p in data.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj = bpy.data.objects.new(name,data)
    char.objects.link(obj)
    return obj


def center(points, face):
    return sum((points[i] for i in face),Vector())/len(face)


def extract(points, faces):
    used = sorted({i for f in faces for i in f})
    mapping = {old:new for new,old in enumerate(used)}
    return [points[i] for i in used], [tuple(mapping[i] for i in f) for f in faces]


def sub(o, level=1):
    m = o.modifiers.new('Surface subdivision','SUBSURF')
    m.levels = m.render_levels = level


body_faces = groups['body']
shaped = [shape(p) for p in base]
pts,faces = extract(shaped,body_faces)
body = mesh('Q • Complete anatomical mesh',pts,faces,[skin])
lip_color = body.data.color_attributes.new(name='Lip tint',type='FLOAT_COLOR',domain='POINT')
for vertex in body.data.vertices:
    x,y,z = vertex.co
    width = clamp(1-(abs(x)/.34)**2)
    lip_center = 6.704+.015*bell(abs(x),.14,.10)
    height = .052+.026*width
    outer_surface = clamp((-y-1.51)/.12)
    tint = width*outer_surface*clamp(1-abs(z-lip_center)/height)
    lip_color.data[vertex.index].color = (tint,tint,tint,1)
skin_tree = skin.node_tree
skin_ramp = next(node.color_ramp for node in skin_tree.nodes if node.type=='VALTORGB')
skin_ramp.interpolation = 'EASE'
for stop,position,color in zip(skin_ramp.elements,(.12,.47,.83),[
        (.075,.019,.010,1),(.266,.086,.037,1),(.522,.234,.105,1)]):
    stop.position = position
    stop.color = color
mask = skin_tree.nodes.new('ShaderNodeVertexColor')
mask.layer_name = lip_color.name
mix = skin_tree.nodes.new('ShaderNodeMixRGB')
mix.blend_type = 'MULTIPLY'
mix.inputs[2].default_value = (.61,.48,.46,1)
skin_emission = next(node for node in skin_tree.nodes if node.type=='EMISSION')
skin_shade = skin_emission.inputs['Color'].links[0].from_socket
skin_tree.links.new(mask.outputs['Color'],mix.inputs[0])
skin_tree.links.new(skin_shade,mix.inputs[1])
skin_tree.links.new(mix.outputs[0],skin_emission.inputs['Color'])
sub(body)
body_vertex_ids=sorted({i for f in body_faces for i in f})
body_normals={idx: body.data.vertices[j].normal.copy() for j,idx in enumerate(body_vertex_ids)}


def shell(obj, thickness):
    m = obj.modifiers.new('Cloth wall thickness','SOLIDIFY')
    m.thickness = thickness
    m.offset = -.5


def garment(name, material, select, expand):
    selected = [f for f in body_faces if select(center(base,f))]
    source_ids = sorted({i for f in selected for i in f})
    pts, faces = extract(shaped,selected)
    obj = mesh(name,pts,faces,[material])
    normals = [body_normals[i] for i in source_ids]
    if sum(v.normal.dot(n) for v,n in zip(obj.data.vertices,normals)) < 0:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
    m = obj.modifiers.new('Relax garment surface','SMOOTH')
    m.factor = .75
    m.iterations = 14
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    for v in obj.data.vertices:
        v.co = expand(v.co, normals[v.index], Vector((pts[v.index].x, -pts[v.index].y, pts[v.index].z)))
    obj.data.update()
    relax = obj.modifiers.new('Soften fabric folds','SMOOTH')
    relax.factor = .48
    relax.iterations = 3
    sub(obj,2)
    shell(obj,.041)
    return obj


def fleece(p, normal, source):
    x,y,z = p
    a = abs(x)
    arm = clamp((a-1.57)/1.10)
    cuff = clamp((4.17-a)/.67)
    wave = (.108*math.sin(15*z+6*a+5*y)+.071*math.sin(23*z-8*y))*arm*cuff
    bulk = .279+.16*bell(z,2.65,1.6)+.055*math.sin(10*z+3*x)*bell(z,1.6,1.2)
    # The sleeve offset follows the underlying arm normals, including the underside.
    result = p.lerp(source,.62*arm)
    result += normal * ((1-arm)*.078 + arm*(.125+.29*cuff+wave))
    result.x += math.tanh(x*1.7)*(1-arm)*bulk
    result.y += math.tanh((y+.17)*4)*(1-arm)*(bulk+.07)
    drape = .085*math.sin(11*z+3.8*x)*bell(z,1.52,.62)
    drape += .084*math.sin(8*z-4.4*a)*bell(z,2.28,.78)*bell(a,1.3,.56)
    drape += .077*math.sin(10*z+4.1*a)*bell(z,3.65,.74)*bell(a,1.43,.34)
    # Local crease valleys at the sides of the kangaroo pocket and under the arms.
    drape -= .101*bell(z,1.52+.66*a,.13)*bell(a,1.48,.52)
    drape -= .078*bell(z,4.38-.56*a,.14)*bell(a,1.49,.39)
    result.y += math.tanh((y+.12)*5)*(1-arm)*drape
    result.z -= (1-arm)*.10*bell(z,1.08,.55)
    return result


def trousers(p, normal, source):
    x,y,z = p
    leg = clamp((-z-.1)/1.8)
    taper = 1-.83*bell(z,-7.39,.37)
    fold = (.132*math.sin(z*12+abs(x)*10+y*7)+.096*math.sin(z*18-y*12))*bell(z,-6.66,1.22)
    volume = (.36+.10*bell(z,-2.7,2)+fold)*taper
    result = p.lerp(source,.43)
    knee = .142*math.sin(11*z+4.1*abs(x)+2.1*y)*bell(z,-3.9,.83)
    knee += .081*math.sin(15*z-5*abs(x))*bell(z,-2.3,.82)
    knee += .157*math.sin(11*z-8.2*abs(x)+4*y)*bell(z,-5.6,1.65)
    knee -= .107*bell(z,-3.93+.61*(abs(x)-1.45),.18)*bell(abs(x),1.50,.51)
    knee -= .095*bell(z,-6.40-.66*(abs(x)-1.72),.16)*bell(abs(x),1.78,.54)
    result += normal * (.205 + leg*(volume+knee))
    result.x += (1-leg)*.18*math.tanh(x*2)
    result.y += .15*math.tanh((y+.16)*4)
    result.z += fold*.93
    waistband = clamp((z-.52)/.65)
    result.x *= 1-.115*waistband
    result.y *= 1-.13*waistband
    return result


def sleeve_cut(p):
    x,d,z = p
    wrist_plane = .53*(abs(x)-4.19)+.71*(d-1.55)-.45*(z-2.56)
    return .92<z<(5.92+.32*clamp((abs(x)-.54)/.6)) and wrist_plane<0


hoodie = garment('Hoodie • Torso and sleeves',tan,sleeve_cut,fleece)
pants = garment('Cargo trousers • Waist and legs',black,
                lambda p: -7.52<p.z<1.72 and abs(p.x)<2.98,trousers)


def loft(name, rings, material, capped=True):
    n = len(rings[0])
    faces = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
             for j in range(len(rings)-1) for i in range(n)]
    if capped:
        faces += [tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    return mesh(name,[p for ring in rings for p in ring],faces,[material])


def oval(x,d,z,rx,ry,n=48):
    return [(x+rx*math.cos(i*math.tau/n),d+ry*math.sin(i*math.tau/n),z) for i in range(n)]


def tube(name, paths, material, r, tapered=False):
    points,faces = [],[]
    n = 5
    for path in paths:
        path = list(map(Vector,path))
        start = len(points)
        for j,p in enumerate(path):
            direction = (path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
            ref = Vector((0,0,1)) if abs(direction.z)<.91 else Vector((0,1,0))
            u = direction.cross(ref).normalized()
            v = direction.cross(u)
            radius = r*(1-.76*(j/(len(path)-1))**2) if tapered else r
            points.extend(p+radius*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)) for i in range(n))
            if j:
                a = start+(j-1)*n
                faces.extend((a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i) for i in range(n))
        faces.extend([tuple(reversed(range(start,start+n))),tuple(range(len(points)-n,len(points)))])
    return mesh(name,points,faces,[material])


def seam(name, points, m, r=.024):
    return tube(name,[points],m,r)


hoodie.data.materials.append(rib)
for face in hoodie.data.polygons:
    if face.center.z < 1.22 and abs(face.center.x)<2.5:
        face.material_index = 1


def hood_ring(rx,ry,z,rise,d):
    ring = []
    for i,(x,y,h) in enumerate(oval(0,d,z,rx,ry,72)):
        angle = i*math.tau/72
        front = max(0,math.sin(angle))
        reach = .67*bell(z,5.92,.32)*front
        ring.append((x,y+reach,h-rise*math.sin(angle)+.1*math.cos(2*angle)-.10*front))
    return ring


hood_rings = [hood_ring(*row) for row in [(1.14,.79,5.34,.35,.05),(1.34,1.01,5.50,.62,-.09),
    (1.18,.92,5.73,.70,-.12),(1.03,.89,5.94,.52,.07),(.98,.86,5.95,.50,.07),
    (.86,.73,5.91,.50,.03),(.93,.81,5.62,.46,-.03)]]
hood = loft('Hoodie • Folded hood',hood_rings,tan,False)
sub(hood,2)
shell(hood,.053)
seam('Hoodie • Hood opening stitch',hood_rings[3]+hood_rings[3][:1],rib,.018)
seam('Hoodie • Folded neckline',hood_rings[2]+hood_rings[2][:1],tan,.037)


def collar_fold(side):
    path = [
        (-.041,1.56,5.22,.076),(.30,1.57,5.28,.14),(.57,1.51,5.41,.18),
        (.78,1.31,5.62,.21),(.98,1.04,5.84,.22),(1.10,.69,6.04,.18),
        (1.04,.30,6.10,.12),(.91,.02,6.11,.057),
    ]
    rows = []
    for i,(x,d,z,radius) in enumerate(path):
        before = Vector(path[max(0,i-1)][:3])
        after = Vector(path[min(len(path)-1,i+1)][:3])
        direction = (after-before).normalized()
        axis = direction.cross(Vector((0,1,0))).normalized()
        normal = direction.cross(axis)
        ring = []
        for j in range(12):
            angle = j*math.tau/12
            v = Vector((x,d,z)) + radius*(axis*math.cos(angle)+normal*.62*math.sin(angle))
            ring.append((side*v.x,v.y,v.z))
        rows.append(ring)
    part = loft('Hoodie • Draped front collar roll',rows,tan)
    sub(part,2)
    stitch = [(side*x,d+.096,z-.071) for x,d,z,_ in path[1:6]]
    seam('Hoodie • Collar roll topstitch',stitch,rib,.011)


for side in (-1,1):
    collar_fold(side)



def patch(name, front, material, direction):
    rear = [tuple(Vector(p)-Vector(direction)) for p in front]
    obj = loft(name,[rear,front],material)
    m = obj.modifiers.new('Rounded seam allowance','BEVEL')
    m.width = .068
    m.segments = 3
    return obj


# Project appliques to the fitted front of the fleece.
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
hoodie_eval = hoodie.evaluated_get(deps)


def fleece_front(x, z, clearance):
    hit, position, _, _ = hoodie_eval.ray_cast(Vector((x,-5,z)), Vector((0,1,0)))
    if not hit:
        return (x,1.23,z)
    return (x,-position.y+clearance,z)


pouch_outline = [(-1.28,1.50),(-1.30,1.77),(-1.18,1.90),(-.95,2.16),
                 (-.88,2.35),(-.76,2.45),(0,2.45),(.76,2.45),(.88,2.35),
                 (.95,2.16),(1.18,1.90),(1.30,1.77),(1.28,1.50),
                 (.97,1.40),(.52,1.38),(0,1.37),(-.52,1.38),(-.97,1.40)]
pouch_rings=[]
for ratio,clearance in [(1,.026),(.92,.069),(.68,.135),(.28,.147),(.02,.149)]:
    ring=[fleece_front(x*ratio,1.88+(z-1.88)*ratio,clearance) for x,z in pouch_outline]
    pouch_rings.append(ring)
pouch = loft('Hoodie • Fitted kangaroo pocket',pouch_rings,tan,False)
sub(pouch,2)
shell(pouch,.039)
seam('Hoodie • Pocket edge stitch',pouch_rings[1]+pouch_rings[1][:1],rib,.016)

# Short lower-hem lines follow the shell so the rib knit reads as part of the garment.
hem_stitch = [fleece_front(i*.095,1.23,.020) for i in range(-15,16)]
seam('Hoodie • Hem coverstitch',hem_stitch,rib,.010)

for s in (-1,1):
    points=[fleece_front(s*x,z,.051) for x,z in
            [(.43,5.31),(.45,5.07),(.49,4.78),(.53,4.47),(.52,4.13),(.51,3.78+s*.12)]]
    x,d,z = points[0]
    points[0] = (x,max(d,1.491),z+.08)
    seam('Hoodie • Drawcord',points,rib,.035)
    x,d,z=points[-1]
    seam('Hoodie • Aglet',[points[-1],(x,d,z-.12)],sole,.037)

bpy.context.view_layer.update()
pants_eval=pants.evaluated_get(bpy.context.evaluated_depsgraph_get())
pocket_points={}
for side in (-1,1):
    def on_thigh(d,z,clearance):
        hit, position, _, _ = pants_eval.ray_cast(Vector((side*5,-d,z)),Vector((-side,0,0)))
        return (position.x + side*clearance if hit else side*2.66,d,z)
    pocket_points[side]=[
        [on_thigh(d,z,.115) for d,z in [(-.47,-1.15),(.68,-1.12),(.63,-2.38),
               (.48,-2.61),(-.35,-2.62),(-.47,-2.44)]],
        [on_thigh(d,z,.155) for d,z in [(-.47,-1.05),(.70,-1.03),(.70,-1.44),
               (.20,-1.56),(-.47,-1.46)]],
    ]

for s in (-1,1):
    label = 'L' if s==1 else 'R'
    for n, points, m in zip(('Bellows pocket','Pocket flap'),pocket_points[s],(pocket_mat,black)):
        patch('Cargo • '+n+' '+label,points,m,(s*.22,0,0))
        stitch_path = [(x+s*.015,d,z) for x,d,z in points]
        seam('Cargo • '+n+' topstitch '+label,stitch_path+stitch_path[:1],black,.012)


    def shoe_ring(z,width,front,back,heel_fit=0):
        return [(s*(2.20+width*math.cos(a:=i*math.tau/56)*(1+.13*math.sin(a)+heel_fit*max(0,-math.sin(a)))+.12*math.sin(a)),
                (front+back)/2+(front-back)/2*math.sin(a)-.35*heel_fit*max(0,-math.sin(a)),z) for i in range(56)]

    for n,m,rows in [
        ('Outsole',sole,[(-8.35,.63,2.06,-.66),(-8.29,.68,2.18,-.69),
                     (-8.16,.69,2.18,-.69),(-8.13,.66,2.16,-.67)]),
        ('Midsole',cream,[(-8.20,.66,2.14,-.67),(-8.14,.70,2.22,-.71),
                      (-8.01,.69,2.22,-.71),(-7.94,.64,2.14,-.68)]),
        ('Upper',shoe,[(-8.01,.64,2.15,-.64),(-7.92,.65,2.16,-.65),
          (-7.78,.62,2.07,-.63),(-7.67,.55,1.91,-.59),(-7.49,.46,1.07,-.56),
          (-7.29,.43,.72,-.50),(-7.21,.38,.62,-.45)])]:
        sub(loft('Sneaker • '+n+' '+label,[shoe_ring(*row,heel_fit=.43 if n=='Upper' else .08) for row in rows],m))
    welt = shoe_ring(-8.031,.678,2.19,-.70,.08)
    seam('Sneaker • Midsole welt '+label,welt+welt[:1],sole,.017)
    toe = [p for p in shoe_ring(-7.90,.64,2.16,-.61)[4:25]]
    seam('Sneaker • Toe trim '+label,toe,cream,.058)
    laces = []
    for j in range(6):
        laces.append([(s*(2.20+x),.62+.145*j+.10*x,-7.32-.077*j+.060*(1-(x/.38)**2))
                      for x in (-.37,-.22,0,.22,.37)])
    tube('Sneaker • Laces '+label,laces,cream,.021)
    for side in (-1,1):
        eyelets = []
        for lace in laces:
            x,d,z = lace[0] if side<0 else lace[-1]
            ring = oval(x,d,z+.005,.036,.031,12)
            eyelets.append(ring+ring[:1])
        tube('Sneaker • Lace eyelets '+label,eyelets,sole,.009)
    for side in (-1,1):
        seam('Sneaker • Suede panel trim '+label,
             [(s*(2.20+side*x),d,z) for x,d,z in
              [(.47,-.41,-7.63),(.54,-.08,-7.64),(.57,.19,-7.72),(.63,.63,-7.88)]],cream,.057)


def eye_color(polygon, x, d, z, width, height):
    c = polygon.center
    if c.y >= -d:
        return 0
    dx, dz = (c.x-x)/width, (c.z-z)/height
    if math.hypot(dx+.19,dz-.25)<.092:
        return 3
    r = math.hypot(dx,dz)
    return 2 if r<.26 else 1 if r<.64 else 0


for s in (-1,1):
    x,d,z = shape(Vector((s*.308,1.245,7.284)))
    d += .003
    width, height = .215, .182
    rows=[]
    for j in range(1,42):
        a=math.pi*j/42
        rows.append(oval(x,d,z-height*math.cos(a),width*math.sin(a),.155*math.sin(a),88))
    eye=loft('Eye • '+('L' if s==1 else 'R'),rows,white)
    for material in (iris,pupil,glint):
        eye.data.materials.append(material)
    for polygon in eye.data.polygons:
        polygon.material_index = eye_color(polygon,x,d,z,width,height)


def hairline(p):
    edge = .022*math.sin(21*p.x) + .011*math.sin(43*p.x+.7)
    return 7.15+.69*clamp((p.y-.34)/.96)+.17*bell(abs(p.x),.65,.21)-.20*bell(p.x,0,.31)*clamp((p.y-.75)/.51)+edge*.64


def connected_patches(faces):
    touching = defaultdict(list)
    for idx, face in enumerate(faces):
        for vertex in face:
            touching[vertex].append(idx)
    pending = set(range(len(faces)))
    while pending:
        start = min(pending)
        pending.remove(start)
        patch = [start]
        for idx in patch:
            for vertex in faces[idx]:
                for other in touching[vertex]:
                    if other in pending:
                        pending.remove(other)
                        patch.append(other)
        yield [faces[idx] for idx in sorted(patch)]


crown_candidates = [f for f in body_faces if all(shaped[i].z>hairline(shaped[i]) for i in f)]
crown_faces = max(connected_patches(crown_candidates),key=len)
scalp_pts,scalp_faces=extract(shaped,crown_faces)
crown_center = Vector((0,.42,7.47))


def crown_surface(p):
    phase = 29*p.x+7*p.z
    mass = .103 + .031*math.sin(phase)*math.sin(21*p.y-11*p.z)
    return p + (p-crown_center).normalized()*(mass*.44)


crown_ink = hairs[0].copy()
crown_ink.name = 'Hair • Swept silver'
cel_material(crown_ink, (.32,.34,.37))
crown_ramp = next(n for n in crown_ink.node_tree.nodes if n.type=='VALTORGB').color_ramp
crown_ramp.elements.new(.815).color = (.28,.30,.34,1)
crown_ramp.elements.new(.925).color = (.34,.36,.40,1)
scalp=mesh('Hair • Sculpted crown',[crown_surface(p) for p in scalp_pts],scalp_faces,[crown_ink])
sub(scalp)
shell(scalp,.050)


def beard_coverage(p):
    x,d,z = p
    x = abs(x)
    cheek = 6.53 + .21*clamp((x-.32)/.34) + .36*clamp((x-.66)/.18)
    neck = 6.34 + .28*(x/.84)**2
    jawline = min(d-.80, z-neck, cheek-z, max(d-1.00,x-.62))
    return jawline


def fitted_patch(faces, positions, coverage):
    """Clip each surface polygon at the groom boundary and share cut vertices."""
    points, polygons, indices = [], [], {}
    distances = {i: coverage(positions[i]) for f in faces for i in f}
    for face in faces:
        clipped = []
        for a,b in zip(face[-1:]+face[:-1],face):
            va,vb = distances[a],distances[b]
            if (va>=0) != (vb>=0):
                key = tuple(sorted((a,b)))
                if key not in indices:
                    indices[key] = len(points)
                    points.append(positions[a].lerp(positions[b],va/(va-vb)))
                clipped.append(indices[key])
            if vb>=0:
                if b not in indices:
                    indices[b] = len(points)
                    points.append(positions[b])
                clipped.append(indices[b])
        if len(clipped)>=3:
            polygons.append(tuple(clipped))
    return points, polygons


beard_faces = [f for f in body_faces if all(6.25<shaped[i].z<7.35 for i in f)]
beard_points, beard_polygons = fitted_patch(beard_faces,shaped,beard_coverage)
beard_center = Vector((0,.52,6.81))
beard_mat = mat('Hair • Close-trimmed silver beard',(.27,.265,.27))
cel_material(beard_mat,(.27,.265,.27))
beard_tree = beard_mat.node_tree
beard_ramp = next(node.color_ramp for node in beard_tree.nodes if node.type=='VALTORGB')
beard_ramp.interpolation = 'EASE'
for stop,color in zip(beard_ramp.elements,[(.061,.055,.055,1),(.129,.122,.125,1),(.285,.285,.29,1)]):
    stop.color = color
coords = beard_tree.nodes.new('ShaderNodeTexCoord')
stretch = beard_tree.nodes.new('ShaderNodeVectorMath')
stretch.operation = 'MULTIPLY'
stretch.inputs[1].default_value = (1,.85,.32)
grain = beard_tree.nodes.new('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value = 1500
grain.inputs['Detail'].default_value = 1
tones = beard_tree.nodes.new('ShaderNodeValToRGB')
tones.color_ramp.elements[0].color = (.48,.49,.51,1)
tones.color_ramp.elements[1].color = (1.25,1.24,1.23,1)
strands = beard_tree.nodes.new('ShaderNodeMixRGB')
strands.blend_type = 'MULTIPLY'
strands.inputs[0].default_value = .70
beard_emission = next(node for node in beard_tree.nodes if node.type=='EMISSION')
beard_shade = beard_emission.inputs['Color'].links[0].from_socket
beard_tree.links.new(coords.outputs['Object'],stretch.inputs[0])
beard_tree.links.new(stretch.outputs['Vector'],grain.inputs['Vector'])
beard_tree.links.new(grain.outputs['Fac'],tones.inputs['Fac'])
beard_tree.links.new(beard_shade,strands.inputs[1])
beard_tree.links.new(tones.outputs['Color'],strands.inputs[2])
beard_tree.links.new(strands.outputs[0],beard_emission.inputs['Color'])

beard = mesh('Hair • Fitted jawline trim',
             [p+(p-beard_center).normalized()*.022 for p in beard_points],
             beard_polygons,[beard_mat])
sub(beard,2)
shell(beard,.018)

# Place locks in staggered rows from the front hairline to the back of the crown.
# X is across the head, depth increases forward, and Z is up.
crown_direction = [(p,(p-crown_center).normalized()) for p in scalp_pts]
lock_materials = []
for i,tone in enumerate([(.24,.25,.28),(.43,.45,.48),(.73,.75,.78)]):
    material = mat(f'Hair • Silver strand band {i+1}',tone)
    cel_material(material,tone)
    ramp = next(n.color_ramp for n in material.node_tree.nodes if n.type=='VALTORGB')
    ramp.interpolation = 'EASE'
    shading_grain(material,38,(3.4,.47,1),.65,'UV')
    lock_materials.append(material)


def scalp_anchor(azimuth, elevation):
    a,e = map(math.radians,(azimuth,elevation))
    outward = Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
    return max(crown_direction,key=lambda item:item[1].dot(outward))[0]


HAIR_RING_VERTICES = 24


def lock_rings(point, length, width):
    normal = (point-crown_center).normalized()
    # Front locks lift high and flow back, with the sides splayed from the temple.
    guide = Vector((.40+.47*point.x,-.92,.57))
    tangent = (guide-normal*guide.dot(normal)).normalized()
    across = tangent.cross(normal).normalized()
    start = crown_surface(point)-normal*.063
    front = clamp((point.y-.65)/.60)
    start += Vector((0,.057,-.130))*front
    sections = [(0,0,.76),(.18,.10,.93),(.37,.23,1),(.52,.39,.98),(.65,.57,.89),
                (.75,.78,.77),(.80,1.02,.59),(.82,1.23,.40),(.81,1.40,.25),
                (.78,1.52,.115),(.73,1.61,.019)]
    centers = [start+length*(normal*lift+tangent*sweep) for lift,sweep,_ in sections]
    rings = []
    for i,(_,sweep,radius) in enumerate(sections):
        axis = (centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]).normalized()
        lateral = across-axis*across.dot(axis)
        lateral.normalize()
        raised = axis.cross(lateral).normalized()
        twist = .31*sweep
        turn = Quaternion(axis,twist)
        ring = []
        for j in range(HAIR_RING_VERTICES):
            angle = j*math.tau/HAIR_RING_VERTICES
            groove = 1 + .087*math.cos(6*angle)*math.sin(math.pi*(i+1)/(len(sections)+1))
            radial = lateral*math.cos(angle)+raised*.67*math.sin(angle)
            ring.append(centers[i]+width*radius*groove*(turn@radial))
        rings.append(ring)
    return rings


locks = [
    (-73,25,.42,.19),(-50,26,.48,.22),(-25,28,.55,.22),(1,29,.57,.24),
    (24,28,.53,.22),(49,24,.52,.22),(74,19,.48,.21),
    (-107,31,.47,.23),(-75,54,.46,.24),(-32,58,.54,.25),(15,59,.52,.24),
    (57,53,.49,.23),(99,39,.48,.22),(126,18,.42,.21),
    (-152,35,.41,.23),(-112,57,.42,.24),(-61,75,.43,.24),
    (49,77,.42,.23),(108,62,.44,.23),(150,47,.43,.22),(179,22,.38,.22),
    (-131,15,.36,.20),(133,23,.39,.21),(164,12,.36,.20),
    (-17,46,.44,.20),(34,44,.43,.19),(80,37,.41,.20),(115,51,.42,.19),
    (-93,20,.31,.17),(96,22,.34,.17),(-37,39,.41,.19),(51,39,.41,.19),
]
for i,(azimuth,elevation,length,width) in enumerate(locks):
    point = scalp_anchor(azimuth,elevation)
    rings = lock_rings(point,length,width)
    curl = loft(f'Hair • Swept lock {i+1:02d}',rings,lock_materials[0])
    for material in lock_materials[1:]:
        curl.data.materials.append(material)
    uv = curl.data.uv_layers.new(name='Root to tip')
    sides = (len(rings)-1)*HAIR_RING_VERTICES
    for j,polygon in enumerate(curl.data.polygons):
        for loop_idx in polygon.loop_indices:
            idx = curl.data.loops[loop_idx].vertex_index
            column = idx % HAIR_RING_VERTICES
            if j<sides and j%HAIR_RING_VERTICES==HAIR_RING_VERTICES-1 and column==0:
                column = HAIR_RING_VERTICES
            uv.data[loop_idx].uv = (column/HAIR_RING_VERTICES,
                                    (idx//HAIR_RING_VERTICES)/(len(rings)-1))
        if j < sides:
            band = (j%HAIR_RING_VERTICES)//2
            polygon.material_index = (0,1,2,2,1,0,0,1,2,2,1,0)[band]
    sub(curl,1)


# Project eyebrow and crease lines to the sculpt so they stay attached in profile.
bpy.context.view_layer.update()
face_eval = body.evaluated_get(bpy.context.evaluated_depsgraph_get())


def face_path(profile, side=1):
    result=[]
    for x,z in profile:
        hit,point,_,_=face_eval.ray_cast(Vector((side*x,-4,z)),Vector((0,1,0)))
        if hit:
            result.append((side*x,-point.y+.009,z))
    return result


# Fit the moustache to the same facial surface as the eyelid and brow accents.
moustache_points = []
moustache_faces = []
for i in range(37):
    x = -.365 + .730*i/36
    a = abs(x)
    arch = 6.838 + .023*bell(a,.145,.113) - .173*(a/.365)**3
    half_width = .039*max(.27,1-(a/.365)**2)
    row = []
    for z in (arch-half_width,arch,arch+half_width):
        hit,point,_,_ = face_eval.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
        if hit:
            row.append((x,-point.y+.009,z))
    if len(row)==3:
        index = len(moustache_points)
        moustache_points.extend(row)
        if index>=3:
            moustache_faces.extend([(index-3+j,index-2+j,index+1+j,index+j) for j in range(2)])
moustache_obj = mesh('Hair • Fitted silver moustache',moustache_points,moustache_faces,[beard_mat])
sub(moustache_obj)
shell(moustache_obj,.010)

# Sample the evaluated beard and mustache surfaces for short silver stubble.
# Keeping these strokes on the groom surface preserves the close-cropped profile.
stubble_materials = []
for i,shade in enumerate([(.23,.21,.21),(.39,.36,.34),(.57,.54,.51)]):
    material = mat(f'Hair • Stubble tone {i+1}',shade)
    cel_material(material,shade)
    stubble_materials.append(material)


def stubble_paths(obj, density):
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = evaluated.data
    data.calc_loop_triangles()
    paths = defaultdict(list)
    for tri in data.loop_triangles:
        if tri.normal.y > .28 or tri.normal.length < .5:
            continue
        a,b,c = (data.vertices[i].co for i in tri.vertices)
        area = (b-a).cross(c-a).length*.5
        count = area*density
        for _ in range(int(count)+(rng.random()<count%1)):
            u,v = rng.random(),rng.random()
            if u+v>1:
                u,v=1-u,1-v
            p=a+(b-a)*u+(c-a)*v
            n=tri.normal
            tangent=Vector((rng.uniform(-.44,.44),0,-1))
            tangent=(tangent-n*tangent.dot(n)).normalized()
            length=rng.uniform(.012,.026)
            start=p+.002*n
            end=p+length*tangent+.004*n
            paths[rng.randrange(len(stubble_materials))].append(
                [(start.x,-start.y,start.z),(end.x,-end.y,end.z)])
    return paths


for groom,density in ((beard,1080),(moustache_obj,950)):
    for i,paths in stubble_paths(groom,density).items():
        tube('Hair • Short silver strokes',paths,stubble_materials[i],.0021,tapered=True)



for s in (-1,1):
    # A filled, tapered shape follows the drawing's heavy inner brow and fine tail.
    brows = []
    for i,(x,z,half) in enumerate([
        (.137,7.463,.018),(.194,7.497,.049),(.276,7.540,.049),(.359,7.577,.039),
        (.424,7.591,.032),(.502,7.570,.027),(.584,7.529,.014),(.630,7.500,.003),
    ]):
        brows.extend(face_path([(x,z-half),(x,z+half)],s))
    if len(brows)==16:
        brow = mesh('Face • Tapered brow',brows,[(j,j+1,j+3,j+2) for j in range(0,14,2)],[ink])
        sub(brow)
        shell(brow,.008)
    crease = face_path([(.227,7.347),(.278,7.382),(.342,7.391),
                        (.411,7.376),(.485,7.343)],s)
    if len(crease)>1:
        tube('Face • Upper lid',[crease],ink,.012,tapered=True)


# Soft, short contour accents define the nostrils without outlining the entire face.
nose_ink = mat('Face • Warm nose crease',(.096,.032,.021))
cel_material(nose_ink,(.096,.032,.021),flat=True)
for side in (-1,1):
    nostril = face_path([(.061,6.878),(.094,6.867),(.125,6.867),(.158,6.88)],side)
    if len(nostril)>1:
        tube('Face • Nostril accent',[nostril],nose_ink,.010,tapered=True)


objects=list(char.objects)


def bounds(objects):
    deps=bpy.context.evaluated_depsgraph_get()
    low=[math.inf]*3
    high=[-math.inf]*3
    for o in objects:
        o=o.evaluated_get(deps)
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            for i in range(3):
                low[i]=min(low[i],p[i])
                high[i]=max(high[i],p[i])
    return low,high


low,high=bounds(objects)
target=1.8034
factor=target/(high[2]-low[2])
for o in objects:
    for v in o.data.vertices:
        v.co.x*=factor
        v.co.y*=factor
        v.co.z=(v.co.z-low[2])*factor
    for m in o.modifiers:
        if m.type=='SOLIDIFY':
            m.thickness*=factor
        if m.type=='BEVEL':
            m.width*=factor
    o.data.update()
bpy.context.view_layer.update()
lo,hi=bounds(objects)
# Subdivision and bevel use single precision. Remove any residual ground offset.
for o in objects:
    for v in o.data.vertices:
        v.co.z -= lo[2]
    o.data.update()
bpy.context.view_layer.update()
lo,hi=bounds(objects)
assert abs(lo[2])<1e-6 and abs(hi[2]-target)<2e-6, (lo,hi)

scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Charcoal turntable backdrop')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.090,.096,.107,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=1


def aim(o,point):
    o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()


# Use Freestyle on large forms only. The fine curl, stitch, and facial geometry
# already carries ink colors and would add broken lines if outlined individually.
outline = bpy.data.collections.new('Ink contours')
scene.collection.children.link(outline)
for obj in (hoodie,pants,hood):
    outline.objects.link(obj)
for obj in objects:
    if any(section in obj.name for section in ('Sneaker • Upper','Sneaker • Outsole','Cargo • Pocket flap')):
        outline.objects.link(obj)
scene.render.use_freestyle=True
scene.render.line_thickness_mode='ABSOLUTE'
settings = bpy.context.view_layer.freestyle_settings
lines = settings.linesets[0] if settings.linesets else settings.linesets.new('Character contours')
lines.select_by_collection = True
lines.collection = outline
lines.select_silhouette = True
lines.select_contour = True
lines.select_external_contour = True
lines.select_border = False
lines.select_crease = False
if lines.linestyle is None:
    lines.linestyle = bpy.data.linestyles.new('Clean ink contours')
style = lines.linestyle
style.thickness = 2.05
style.color = (.018,.011,.027)

cameras={}
for name,p in [('front',(0,-6,.90)),('side',(6,0,.90))]:
    cam=bpy.data.cameras.new(name +' orthographic')
    cam.type='ORTHO'
    cam.ortho_scale=2.06
    cam.clip_end=300
    o=bpy.data.objects.new(cam.name,cam)
    studio.objects.link(o)
    o.location=p
    aim(o,(0,0,.90))
    cameras[name]=o
portrait_data = bpy.data.cameras.new('Portrait three-quarter')
portrait_data.type = 'ORTHO'
portrait_data.ortho_scale = .52
portrait = bpy.data.objects.new(portrait_data.name, portrait_data)
studio.objects.link(portrait)
portrait.location = (1.94,-4,1.72)
aim(portrait,(0,-.02,1.606))
cameras['portrait'] = portrait
scene.camera=cameras['front']
scene.render.resolution_x=1000
scene.render.resolution_y=1250
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//front.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            view.region_3d.view_perspective='ORTHO'
            view.region_3d.view_distance=3.1
            view.region_3d.view_location=(0,0,.9)
            view.shading.color_type='MATERIAL'
            view.overlay.show_floor=False
            view.overlay.show_axis_x=False
            view.overlay.show_axis_y=False
            view.overlay.show_extras=False
bpy.context.view_layer.objects.active=body
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Q-phase-01.blend'),compress=True)


def integrity(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    types=Counter(len(f.verts) for f in bm.faces)
    row=[len(bm.verts),len(bm.faces),types[4],types[3],sum(v for k,v in types.items() if k>4),
         sum(e.is_boundary for e in bm.edges),sum(len(e.link_faces)>2 for e in bm.edges),
         sum(not v.link_edges for v in bm.verts),sum(f.calc_area()<1e-12 for f in bm.faces),
         sum(e.is_manifold and not e.is_contiguous for e in bm.edges)]
    bm.free()
    return row


def triangle_tree(obj):
    data=obj.data
    data.calc_loop_triangles()
    tris=[tuple(t.vertices) for t in data.loop_triangles]
    return BVHTree.FromPolygons([v.co for v in data.vertices],tris,all_triangles=True), tris


def overlaps(obj):
    tree,tris=triangle_tree(obj)
    return sum(i<j and set(tris[i]).isdisjoint(tris[j]) for i,j in tree.overlap(tree))


def clothing_overlaps(body, garments):
    deps=bpy.context.evaluated_depsgraph_get()
    body_tree,_=triangle_tree(body.evaluated_get(deps))
    counts=[]
    for obj in garments:
        tree,_=triangle_tree(obj.evaluated_get(deps))
        counts.append(len(body_tree.overlap(tree)))
    return counts


def cm(value):
    return f'{value*100:.5f}'


assert not bpy.data.armatures and not bpy.data.actions
assert all(not o.vertex_groups and tuple(o.scale)==(1,1,1) and not o.location.length
           and all(a==0 for a in o.rotation_euler) for o in objects)
dims=[hi[i]-lo[i] for i in range(3)]
bare_lo,bare_hi=bounds([body])
hoodie_pairs,pants_pairs,hood_pairs,shoe_pairs=clothing_overlaps(
    body,[hoodie,pants,hood,bpy.data.objects['Sneaker • Upper L']])
report=[
    '# Phase One technical verification', '',
    '## Scale and pose', '',
    f'- **Standing character height {dims[2]*100:.2f} cm** measured from outsole to highest crown curl. Measurement tolerance is 0.002 mm.',
    f'- Width {cm(dims[0])} cm and depth {cm(dims[1])} cm. Minimum world Z {cm(abs(lo[2]))} cm to five decimal places.',
    f'- Evaluated anatomical base, with shoes and hair excluded, spans {cm(bare_hi[2]-bare_lo[2])} cm vertically.',
    f'- Blender {bpy.app.version_string}. Metric with one scene unit per meter. Z-up and front facing −Y.',
    '- Evaluated character vertices supply the bounds. Cameras, lights and backdrop are excluded.',
    '- All character objects have zero location and rotation and unit scale. World origin sits between the feet at ground level.',
    '- Standing A-pose is baked into the editable meshes. No armatures, vertex groups or actions are present.',
    '- Unreal Engine import and animated deformation have not been tested.', '',
    '## Topology and mesh integrity', '',
    'The anatomical base retains the MakeHuman joint, face and digit loops with a subdivision modifier. Hoodie and trousers derive from the same topology. Cloth cages with open hems use Solidify to create finished shell edges. The oversized outfit is built in layers, with accessories, eyes and mesh hair separate.', '',
    f'Nonadjacent triangle pairs flagged by the body cage BVH overlap query: **{overlaps(body)}**. This counts overlapping triangles with disjoint vertex indices. It is a diagnostic for the cage, with no claim of whole-scene intersection clearance. Hair accents and layered accessories may intentionally overlap.', '',
    f'Evaluated cross-mesh triangle overlap counts against skin are {hoodie_pairs} for the hoodie torso and sleeves, {pants_pairs} for the trousers, {hood_pairs} for the hood, and {shoe_pairs} for the left sneaker upper. These counts include contacts and internal overlap in layered areas. They record residual intersections and do not establish deformation clearance.', '',
    '| Editable mesh cage | Vertices | Faces | Quads | Triangles | N-gons | Boundary edges | Edges shared by >2 faces | Loose verts | Faces below 1e-12 m² | Inconsistent manifold edge winding |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
]
report.extend('| '+o.name+' | '+' | '.join(map(str,integrity(o)))+' |' for o in objects)
report.extend(['','## Review and reproduction','',
    'The approved sketch guided the facial proportions, warm brown skin, swept silver hair, trimmed silver beard, oatmeal hoodie, dark cargos and sand-trimmed sneakers. The 3D likeness awaits Q’s approval. Martez’s technical approval is pending.','',
    'The anime art pass uses three hard color bands and Freestyle contour lines in Blender. The fitted crown and beard use sculpted volumes, layered swept silver hair, a silver beard and moustache clipped to a fitted jawline, and silver-gray irises. The approved concept and uploaded turntable video guided the warm skin palette, layered silver hair, raised hoodie collar, wider fold shapes, and cargo silhouette. The likeness revision uses softer facial shading, almond-shaped eyes, fitted tapered brows, a thin cheek and jaw trim, and three staggered rows of swept silver locks with strand-aligned UV shading and short silver stubble sampled on the groom surfaces. The video-guided rebuild also reshapes the nose and brow arches, uses curved lock cross-sections, adds wrapped front collar rolls, and deepens cargo folds. The polygon-detail pass uses 24-point grooved cross-sections at 11 stations per hair lock. Clothing has localized crease valleys and raised collar stitching. Portrait, front, and side are views of the editable scene.','',
    'Open Q-phase-01.blend in Blender 4.3.2. The front and side PNGs are orthographic Blender renders of the same model. From this directory run:','',
    '    blender -b -t 8 --python-exit-code 1 --python build_character.py','',
    'The bundled MakeHuman hm08 OBJ is CC0 and is the input to the build. See CC0.md and the [upstream source](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj).',
])
(root/'technical-verification.md').write_text('\n'.join(report)+'\n')
for name,o in cameras.items():
    scene.camera=o
    if name == 'portrait':
        scene.render.resolution_x = 1000
        scene.render.resolution_y = 1100
    scene.render.filepath=str(root/(name+'.png'))
    bpy.ops.render.render(write_still=True)
