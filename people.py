# Men in ihram, hands raised in dua: MakeHuman bodies (CC0) posed by bone, the two white sheets draped by cloth physics. blender -b -P people.py -- SEED
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
seed = int(sys.argv[sys.argv.index('--') + 1]); r = random.Random(seed); HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + '/out', exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene; C = S.collection
m = TargetService.get_default_macro_info_dict(); m.update(gender=1.0, age=r.uniform(.45, .8), muscle=r.uniform(.45, .65), weight=r.uniform(.45, .75), height=r.uniform(.45, .62), proportions=.6)
rc = [(.1, .2, .7), (.05, .55, .4), (.6, .1, .3), (.1, .1, .8)][seed % 4]; m['race'].update(african=rc[0], asian=rc[1], caucasian=rc[2])
b = HumanService.create_human(macro_detail_dict=m, scale=.1); rig = HumanService.add_builtin_rig(b, 'game_engine'); bpy.context.view_layer.update()
def aim(name, d, roll=None):                              # turn a bone so that it points along d; roll = where its palm side should look
    p = rig.pose.bones[name]; bpy.context.view_layer.update(); M = p.matrix.copy(); q = (p.tail - p.head).normalized().rotation_difference(Vector(d).normalized()); N = q.to_matrix().to_4x4() @ M.to_3x3().to_4x4(); N.translation = M.translation; p.matrix = N; bpy.context.view_layer.update()
j = lambda a: a + r.uniform(-.05, .05)
print('bones', [x.name for x in rig.pose.bones][:70])
hz = rig.pose.bones['head'].head.z; mid = rig.pose.bones['neck_01'].head.y; gap = r.uniform(.052, .07); lift = r.uniform(-.27, -.19); out = r.uniform(-.37, -.32); tilt = r.uniform(.55, .95); WR = []
for s, k in (('l', 1), ('r', -1)):
    aim(f'upperarm_{s}', (k * j(.20), j(-.24), -.95)); w = rig.pose.bones[f'lowerarm_{s}'].head; aim(f'lowerarm_{s}', Vector((k * gap, mid + out, hz + lift)) - w); U0 = Vector((-k * .05, -1, tilt)).normalized(); aim(f'hand_{s}', U0)   # the wrists meet in front of the chest, the hands stand up before the face
    h = rig.pose.bones[f'hand_{s}']; ax = (h.tail - h.head).normalized(); v = rig.pose.bones[f'index_01_{s}'].head - rig.pose.bones[f'pinky_01_{s}'].head; v = (v - ax * v.dot(ax)).normalized(); w = Vector((k, .1, .30)); w = (w - ax * w.dot(ax)).normalized(); a = math.atan2(v.cross(w).dot(ax), v.dot(w))   # palms to the face: little fingers together, thumbs outwards
    M = h.matrix.copy(); N = Matrix.Rotation(a, 4, ax) @ M.to_3x3().to_4x4(); N.translation = M.translation; h.matrix = N; bpy.context.view_layer.update()
    for q, f in enumerate(('index', 'middle', 'ring', 'pinky')):   # fingers closed and slightly cupped
        for i in (1, 2, 3): aim(f'{f}_0{i}_{s}', U0 + Vector((k * (.03 - .025 * q), 0, 0)) + Vector((0, tilt, 1)).normalized() * .13 * i)
    for i in (1, 2, 3): aim(f'thumb_0{i}_{s}', U0 + Vector((k * (.42 - .12 * i), 0, .30)))
WR = [(rig.pose.bones[f'hand_{q}'].head.copy(), U0y) for q, U0y in (('l', Vector((0, -1, tilt)).normalized()), ('r', Vector((0, -1, tilt)).normalized()))]
for n in ('neck_01', 'head'):
    q = rig.pose.bones[n]; aim(n, (r.uniform(-.03, .03), -.20 - r.uniform(0, .12), 1))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(b.evaluated_get(dg)); W = b.matrix_world.copy()
names = {g.index: g.name for g in b.vertex_groups}; body = bpy.data.objects.new('body', d); body.matrix_world = W; C.objects.link(body)
bi = [i for i, n in names.items() if n == 'body']
import bmesh
bm = bmesh.new(); bm.from_mesh(d); L = bm.verts.layers.deform.active
if bi and L: bmesh.ops.delete(bm, geom=[v for v in bm.verts if bi[0] not in v[L]], context='VERTS')
TG = {i for i, n in names.items() if n.startswith(('pelvis', 'spine', 'thigh', 'clavicle', 'breast'))}; BG = {i for i, n in names.items() if n.startswith(('pelvis', 'spine', 'thigh', 'clavicle', 'breast', 'upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'neck', 'head', 'calf', 'foot', 'ball'))}
tl = bm.verts.layers.float.new('torso')
for v in bm.verts:
    g = {i: x for i, x in v[L].items() if i in BG} if L else {}; v[tl] = 1.0 if g and max(g, key=g.get) in TG else 0.0
bm.transform(W); body.matrix_world = Matrix(); zz = min(v.co.z for v in bm.verts); WR = [((W @ p) - Vector((0, 0, zz)), q) for p, q in WR]; [setattr(v.co, 'z', v.co.z - zz) for v in bm.verts]; bm.to_mesh(d); bm.free(); body.vertex_groups.clear()
for o in (b, rig): bpy.data.objects.remove(o)
top = max(v.co.z for v in d.vertices); print('height', round(top, 3), len(d.vertices)); U = top / 1.75
def mat(n, c, rough, bump=None, sss=0):
    a = bpy.data.materials.new(n); a.use_nodes = True; p = a.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.012, .005, .003)
    if bump:
        q = a.node_tree.nodes; l = a.node_tree.links; t = q.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 3; u = q.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump[1]; u.inputs['Distance'].default_value = .004; g = q.new('ShaderNodeTexCoord'); l.new(g.outputs['Object'], t.inputs['Vector']); l.new(t.outputs['Fac'], u.inputs['Height']); l.new(u.outputs['Normal'], p.inputs['Normal'])
    return a
sk = [(.42, .25, .16), (.33, .19, .115), (.13, .07, .045), (.48, .31, .21)][seed % 4]; skin = mat('skin', sk, .48, (260, .25), .15); hair = mat('hair', tuple(.05 + .25 * c for c in sk) if seed % 3 else (.02, .017, .015), .7, (700, .9)); towel = mat('towel', (.80, .79, .77), .92, (520, .9))
d.materials.clear(); d.materials.append(skin); d.materials.append(hair)
hx = [v.co for v in d.vertices if v.co.z > top - .10 * U]; hy = sum(v.y for v in hx) / len(hx)
for p in d.polygons:
    p.use_smooth = True; p.material_index = 0
def hairy(c):                                            # above 0 inside the hair, below 0 on the skin; it fades over 1.5 cm
    x = abs(c.x); return min(c.z - top + .205 * U, .095 * U - x, max(c.y - hy - .012, c.z - top + .055 * U), (c.y - hy) * .9 + c.z - top + .15 * U, max(.068 * U - x, c.z - top + .10 * U))
if seed in (3, 5, 6, 8):
    from mathutils import noise
    N = [v.normal.copy() for v in d.vertices]
    for v, n in zip(d.vertices, N):
        m = max(0, min(1, .2 + hairy(v.co) / .02)); v.co += n * m * (.011 + .006 * noise.noise(v.co * 60)) if m > .2 else Vector()
q = d.attributes.new('hair', 'FLOAT', 'POINT'); q.data.foreach_set('value', [max(0, min(1, .5 + hairy(v.co) / .015)) for v in d.vertices])
nt = skin.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'hair'; mx = nt.nodes.new('ShaderNodeMixRGB'); b0 = bs.inputs['Base Color']
if b0.links: nt.links.new(b0.links[0].from_socket, mx.inputs[1])
else: mx.inputs[1].default_value = b0.default_value
mx.inputs[2].default_value = (*((.016, .013, .011) if seed in (3, 5, 6, 8) else tuple(.05 + .25 * c for c in sk)), 1); nt.links.new(at_.outputs['Fac'], mx.inputs[0]); nt.links.new(mx.outputs[0], b0)
sh = [v.co for v in d.vertices if 1.36 * U < v.co.z < 1.44 * U and abs(v.co.x) < .3]; nk = [v.co for v in d.vertices if 1.47 * U < v.co.z < 1.51 * U and abs(v.co.x) < .1]; ny = sum(v.y for v in nk) / max(1, len(nk)); print('neck y', ny)
body.modifiers.new('c', 'COLLISION'); body.collision.thickness_outer = .006; body.collision.cloth_friction = 25
def sheet(name, rows, cols, fn, pin, closed=False):
    V = [fn(i / (cols if closed else cols - 1), k / (rows - 1)) for k in range(rows) for i in range(cols)]; n = cols if closed else cols - 1
    F = [(k * cols + i, k * cols + (i + 1) % cols, (k + 1) * cols + (i + 1) % cols, (k + 1) * cols + i) for k in range(rows - 1) for i in range(n)]
    e = bpy.data.meshes.new(name); e.from_pydata(V, [], F); e.materials.append(towel); e.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new(name, e); C.objects.link(o); g = o.vertex_groups.new(name='pin'); g.add([k * cols + i for k in range(rows) for i in range(cols) if pin(i / cols, k / (rows - 1))], 1, 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 5; s.mass = .32; s.tension_stiffness = 18; s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .12; s.air_damping = 2; s.vertex_group_mass = 'pin'; c.collision_settings.distance_min = .006; c.collision_settings.use_self_collision = False; c.collision_settings.self_distance_min = .004; c.collision_settings.collision_quality = 3; return o
f = [r.uniform(0, 6.28) for _ in range(8)]
from mathutils.geometry import convex_hull_2d
from mathutils.bvhtree import BVHTree
P3 = [v.co.copy() for v in d.vertices]; ishand = [any((p - w).length < .26 and (p - w).dot(q) > .012 for w, q in WR) for p in P3]
T = BVHTree.FromPolygons(P3, [tuple(p.vertices) for p in d.polygons if not any(ishand[k] for k in p.vertices)]); PN = [p for p, h in zip(P3, ishand) if not h]   # the cloth lies on the arms to the wrist, never on the hands
def outline(pts, c):                                     # how far the body reaches from the middle, in every direction
    h = [pts[k] for k in convex_hull_2d(pts)]; R = []
    for q in range(180):
        e = Vector((math.cos(q * .0349066), math.sin(q * .0349066))); best = .02
        for a, b in zip(h, h[1:] + h[:1]):
            a, b = Vector(a) - c, Vector(b) - c; g = b - a; k = e.x * g.y - e.y * g.x
            if abs(k) > 1e-9:
                t = (a.x * g.y - a.y * g.x) / k; w = (a.x * e.y - a.y * e.x) / k
                if t > 0 and -1e-6 <= w <= 1 + 1e-6: best = max(best, t)
        R.append(best)
    return R
def at(R, a): q = (a / .0349066) % 180; k = int(q); return R[k % 180] + (R[(k + 1) % 180] - R[k % 180]) * (q - k)
hip = [p for p in P3 if .80 * U < p.z < 1.0 * U and abs(p.x) < .24]; ic = Vector((0, sum(p.y for p in hip) / len(hip)))
IZ = [1.06, .98, .9, .8, .65, .5, .35, .22, .12]; IR = []
for z in IZ:                                             # never narrower than the body above it: the sheet hangs from the hips to the ankles
    R = outline([(p.x, p.y) for p in P3 if abs(p.z - z * U) < .035 and abs(p.x) < .30 and (z < .75 or p.y > ic.y - .24)], ic); IR.append([max(x, y * .97) for x, y in zip(R, IR[-1])] if IR else R)
def izar(u, v):
    a = 6.2832 * u; z = 1.06 - .94 * v; k = next(q for q in range(len(IZ) - 1) if z >= IZ[q + 1] - 1e-6); t = (IZ[k] - z) / (IZ[k] - IZ[k + 1]); q = at(IR[k], a) * (1 - t) + at(IR[k + 1], a) * t; w = min(1, v * 2.2)
    q += .016 + w * (.012 + .016 * math.sin(9 * a + f[0]) + .012 * math.sin(15 * a + f[1] + v) + .02 * max(0, math.sin(5 * a + f[4])) ** 2); return (ic.x + q * math.cos(a), ic.y + q * math.sin(a), z * U)
sc = Vector((0, ny + .015)); RZ = [1.36, 1.28, 1.2, 1.12, 1.04, .95, .86, .78]; RR = []
for z in RZ:
    R = outline([(p.x, p.y) for p in PN if (abs(p.z - z * U) < (.17 if z > 1.3 else .10) if p.y < sc.y - .10 else abs(p.z - z * U) < .045) and abs(p.x) < .40], sc); RR.append([max(x, y * .985) for x, y in zip(R, RR[-1])] if RR else R)
def rida(u, v):                                          # round the back, over both shoulders and upper arms, open in front for the hands
    a = math.radians(-80 + 340 * u); fold = .017 * math.sin(9 * a + f[2] + 2.2 * v) + .011 * math.sin(16 * a + f[3] + 4 * v); e = Vector((math.cos(a), math.sin(a)))
    if v < .3:
        s = v / .3; q = .068 * U + (at(RR[0], a) + .014 - .068 * U) * s; p = sc + e * (q + fold * s); hit = T.ray_cast(Vector((p.x, p.y, 1.60 * U)), Vector((0, 0, -1)), .5)[0]; z = (1.50 - .14 * s * s) * U
        g = 0 if hit else max(0, (q - .16)) * .9; return (p.x, p.y, min(hit.z + .014, 1.51 * U) if hit else z - g)
    fr = max(0, -math.sin(a)) ** 2; z = 1.36 - .17 * fr - (.60 - .17 * fr) * (v - .3) / .7; k = next(q for q in range(len(RZ) - 1) if z >= RZ[q + 1] - 1e-6 or q == len(RZ) - 2); t = min(1, (RZ[k] - z) / (RZ[k] - RZ[k + 1])); q = at(RR[k], a) * (1 - t) + at(RR[k + 1], a) * t + .016 + fold * (1 + (v - .3) * 1.6); p = sc + e * q; return (p.x, p.y, (z + .03 * math.sin(a * 2 + f[5])) * U)
CZ = [1.44, 1.36, 1.28, 1.2, 1.1, 1.0, .9, .84]; CR = []
for z in CZ:                                             # the sheet's end, wrapped across the chest up to the neck: under the arms, so the hands stay free
    k = [p.y for p in P3 if abs(p.z - min(z, 1.30) * U) < .03 and abs(p.x) < .05]; y0, y1 = sc.y - min(k), max(k) - sc.y; wx = (.178 if z < 1.4 else .15) * U   # the chest itself, without the arms
    R = [1 / math.sqrt((math.cos(q * .0349066) / wx) ** 2 + (math.sin(q * .0349066) / max(.06, y0 if q > 90 else y1)) ** 2) for q in range(180)]; CR.append([max(x, y * .985) for x, y in zip(R, CR[-1])] if CR else R)
def chest(u, v):
    a = 6.2832 * u; e = Vector((math.cos(a), math.sin(a)))
    if v < .12: s = v / .12; q = (.064 + .012 * math.sin(3 * a)) * U * (1 - s) + (at(CR[0], a) + .012) * s; z = 1.505 - .065 * s - .02 * max(0, -math.sin(a)) * (1 - s)
    else:
        z = 1.44 - .60 * (v - .12) / .88; k = next(q for q in range(len(CZ) - 1) if z >= CZ[q + 1] - 1e-6 or q == len(CZ) - 2); t = min(1, (CZ[k] - z) / (CZ[k] - CZ[k + 1])); q = at(CR[k], a) * (1 - t) + at(CR[k + 1], a) * t + .013
    w = min(1, v * 4); g = a * 5 + (1.5 - z) * 16; q += w * (.010 * math.sin(g + f[6]) + .007 * math.sin(1.9 * g + f[7]) + .014 * max(0, math.sin(.5 * g + f[1])) ** 3); p = sc + e * q; return (p.x, p.y, z * U)   # the folds run slantwise, from the hip to the shoulder
inn = sheet('chest', 70, 160, chest, lambda u, v: False, True); inn.modifiers.clear()
lo = sheet('izar', 64, 150, izar, lambda u, v: v < .05, True); up = sheet('rida', 64, 130, rida, lambda u, v: v < .02)
S.frame_start, S.frame_end = 1, 40
for o in (lo, up): o.modifiers['cloth'].point_cache.frame_end = 40
for q in range(1, 41): S.frame_set(q)
dg = bpy.context.evaluated_depsgraph_get(); parts = [body]
for o in (lo, up, inn):
    e = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name + '-done', e); C.objects.link(n); w = n.modifiers.new('s', 'SMOOTH'); w.iterations = 5; w = n.modifiers.new('t', 'SOLIDIFY'); w.thickness = .006; w.offset = 1; w = n.modifiers.new('u', 'SUBSURF'); w.levels = w.render_levels = 1; parts.append(n)
vs, fs = [], []
for o in parts[1:]: k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [tuple(k + q for q in p.vertices) for p in o.data.polygons]
B = BVHTree.FromPolygons(vs, fs); rows, cols = 60, 34; V, F = [], []; side = 1; wd = r.uniform(.115, .145); ln = r.uniform(.42, .58)
def shoulder(x): h = B.ray_cast(Vector((x, sc.y + .01, 2)), Vector((0, 0, -1)), 1.2)[0]; return h.z if h else 1.4 * U
for k in range(rows):
    t = k / (rows - 1); last = .07 * U
    for q in range(cols):
        c = q / (cols - 1); x = side * (.055 + .012 * math.sin(t * 5 + f[0]) + c * wd * (.72 + .28 * t)) * U; pl = .013 + .013 * (.5 + .5 * math.sin(c * 17 + f[2] + t * 1.5)) + .008 * math.sin(c * 29 + f[3]); pl = .003 + pl * min(1, c * 7, (1 - c) * 7)   # the edges lie on the cloth below
        if t < .22: y = sc.y - .11 * U + t / .22 * .20 * U; h = B.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)), 1.4)[0]; p = Vector((x, y, (h.z if h else shoulder(x)) + pl))
        else:
            z = shoulder(x) - .035 * U - (t - .22) / .78 * ln * U; h = B.ray_cast(Vector((x, sc.y + 1, z)), Vector((0, -1, 0)), 1.2)[0]; y = (h.y if h else sc.y + .15) + pl; pv = V[(k - 1) * cols + q]; y = max(y, pv[1] - .004); p = Vector((x, y, z))
        V.append(tuple(p))
F = [(k * cols + q, k * cols + q + 1, (k + 1) * cols + q + 1, (k + 1) * cols + q) for k in range(rows - 1) for q in range(cols - 1)]; e = bpy.data.meshes.new('end'); e.from_pydata(V, [], F); e.materials.append(towel); e.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('end', e); C.objects.link(o)
w = o.modifiers.new('s', 'SMOOTH'); w.iterations = 5; w = o.modifiers.new('t', 'SOLIDIFY'); w.thickness = .005; w.offset = 1; w = o.modifiers.new('u', 'SUBSURF'); w.levels = w.render_levels = 1; parts.append(o)
bv, bf = [], []; E = [Vector(q) for q in V[-cols:]]
for q in range(110):
    t = q / 109 * (cols - 1); k = min(cols - 2, int(t))
    if (E[k] - E[k + 1]).length > .02: continue
    p = E[k].lerp(E[k + 1], t - k); L = r.uniform(.028, .042); dx = r.uniform(-.006, .006); k = len(bv); bv += [(p.x - .0011, p.y + .003, p.z + .004), (p.x + .0011, p.y + .003, p.z + .004), (p.x + dx + .0008, p.y + .004, p.z - L), (p.x + dx - .0008, p.y + .004, p.z - L)]; bf.append((k, k + 1, k + 2, k + 3))
e = bpy.data.meshes.new('fringe'); e.from_pydata(bv, [], bf); o = bpy.data.objects.new('fringe', e); C.objects.link(o); parts.append(o)
for o in (lo, up, inn): bpy.data.objects.remove(o)
body.modifiers.clear()
bm = bmesh.new(); bm.from_mesh(d); tl = bm.verts.layers.float['torso']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v[tl] > .5 and v.co.z < 1.26 * U for v in f.verts)], context='FACES'); print('faces left', len(bm.faces)); bm.to_mesh(d); bm.free()   # the trunk is under cloth: without it no skin can show through
def joined(name, ratio):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = [skin, hair, towel]
    for o in parts:
        e = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); base = 2 if o is not body else 0; k = len(bm.faces); bm.from_mesh(e); bm.faces.ensure_lookup_table()
        for q in bm.faces[k:]: q.material_index = base + (q.material_index if base == 0 else 0)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, -ny, 0)), verts=bm.verts); e = bpy.data.meshes.new(name); bm.to_mesh(e); bm.free(); [e.materials.append(x) for x in mats]
    if ratio < 1:
        t = bpy.data.objects.new('t', e); C.objects.link(t); w = t.modifiers.new('d', 'DECIMATE'); w.ratio = ratio; bpy.context.view_layer.update(); e2 = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); e2.name = name; e = e2
    print(name, len(e.polygons)); return e
hi, lod = joined(f'man{seed}-hi', 1), joined(f'man{seed}-lo', .06); hi.use_fake_user = lod.use_fake_user = True
bpy.data.libraries.write(f'{HERE}/out/man{seed}.blend', {hi, lod}, fake_user=True, compress=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for x, a, e in ((-.95, 0, hi), (0, math.pi, hi), (.95, 2.2, hi), (1.75, 0, lod)): o = bpy.data.objects.new('v', e); o.location.x = x; o.rotation_euler.z = a; C.objects.link(o)
def area(p, e, s):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = s; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector((0, 0, 1)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(o)
area((-4, -4, 4), 420, 1.5); area((4, -3, 3), 220, 1.5); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(c); S.camera = c; c.location = (.4, -5.6, 1.3); c.rotation_euler = (math.radians(86.5), 0, 0); c.data.lens = 50
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .02, .025, 1)
R = S.render; R.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; R.resolution_x, R.resolution_y = 1280, 800; S.view_settings.view_transform = 'AgX'; R.filepath = f'{HERE}/out/man{seed}.png'; bpy.ops.render.render(write_still=True)
c.location = (.0, -2.3, 1.42); c.rotation_euler = (math.radians(90), 0, 0); [setattr(o.location, 'x', x) for o, x in zip([o for o in bpy.data.objects if o.type == 'MESH'], (-.55, .0, .55, 9))]; R.filepath = f'{HERE}/out/man{seed}-near.png'; bpy.ops.render.render(write_still=True)
