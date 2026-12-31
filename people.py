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
for s, k in (('l', 1), ('r', -1)):
    aim(f'upperarm_{s}', (k * j(.24), j(-.36), -.9)); aim(f'lowerarm_{s}', (-k * j(.30), j(-.62), .72)); aim(f'hand_{s}', (-k * .06, j(-.5), .86))
    h = rig.pose.bones[f'hand_{s}']; ax = (h.tail - h.head).normalized()   # palm towards the face: the thumbs point outwards
    t = rig.pose.bones[f'thumb_01_{s}']; bpy.context.view_layer.update(); v = (t.head - h.head); v = (v - ax * v.dot(ax)).normalized(); w = Vector((k, .15, 0)); w = (w - ax * w.dot(ax)).normalized(); a = math.atan2(v.cross(w).dot(ax), v.dot(w))
    M = h.matrix.copy(); N = Matrix.Rotation(a, 4, ax) @ M.to_3x3().to_4x4(); N.translation = M.translation; h.matrix = N; bpy.context.view_layer.update()
    for f in ('index', 'middle', 'ring', 'pinky'):
        for i in (1, 2, 3):
            q = rig.pose.bones.get(f'{f}_0{i}_{s}')
            if q: q.rotation_mode = 'XYZ'; q.rotation_euler.x += r.uniform(.04, .12)
for n in ('neck_01', 'head'):
    q = rig.pose.bones[n]; aim(n, (r.uniform(-.03, .03), -.20 - r.uniform(0, .12), 1))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(b.evaluated_get(dg)); W = b.matrix_world.copy()
names = {g.index: g.name for g in b.vertex_groups}; body = bpy.data.objects.new('body', d); body.matrix_world = W; C.objects.link(body)
bi = [i for i, n in names.items() if n == 'body']
import bmesh
bm = bmesh.new(); bm.from_mesh(d); L = bm.verts.layers.deform.active
if bi and L: bmesh.ops.delete(bm, geom=[v for v in bm.verts if bi[0] not in v[L]], context='VERTS')
bm.transform(W); body.matrix_world = Matrix(); zz = min(v.co.z for v in bm.verts); [setattr(v.co, 'z', v.co.z - zz) for v in bm.verts]; bm.to_mesh(d); bm.free(); body.vertex_groups.clear()
for o in (b, rig): bpy.data.objects.remove(o)
top = max(v.co.z for v in d.vertices); print('height', round(top, 3), len(d.vertices)); U = top / 1.75
def mat(n, c, rough, bump=None, sss=0):
    a = bpy.data.materials.new(n); a.use_nodes = True; p = a.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.012, .005, .003)
    if bump:
        q = a.node_tree.nodes; l = a.node_tree.links; t = q.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 3; u = q.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump[1]; u.inputs['Distance'].default_value = .003; g = q.new('ShaderNodeTexCoord'); l.new(g.outputs['Object'], t.inputs['Vector']); l.new(t.outputs['Fac'], u.inputs['Height']); l.new(u.outputs['Normal'], p.inputs['Normal'])
    return a
sk = [(.42, .25, .16), (.33, .19, .115), (.13, .07, .045), (.48, .31, .21)][seed % 4]; skin = mat('skin', sk, .48, (260, .25), .15); hair = mat('hair', tuple(.05 + .25 * c for c in sk) if seed % 3 else (.02, .017, .015), .7, (700, .9)); towel = mat('towel', (.80, .79, .77), .92, (420, .55))
d.materials.clear(); d.materials.append(skin); d.materials.append(hair)
hx = [v.co for v in d.vertices if v.co.z > top - .10 * U]; hy = sum(v.y for v in hx) / len(hx)
for p in d.polygons:
    c = p.center; p.use_smooth = True; p.material_index = 1 if c.z > top - .205 * U and abs(c.x) < .095 * U and (c.y > hy + .012 or c.z > top - .055 * U) and (c.y - hy) * .9 + (c.z - top + .15 * U) > .0 and not (abs(c.x) > .068 * U and c.z < top - .10 * U) else 0
sh = [v.co for v in d.vertices if 1.36 * U < v.co.z < 1.44 * U and abs(v.co.x) < .3]; nk = [v.co for v in d.vertices if 1.47 * U < v.co.z < 1.51 * U and abs(v.co.x) < .1]; ny = sum(v.y for v in nk) / max(1, len(nk)); print('neck y', ny)
body.modifiers.new('c', 'COLLISION'); body.collision.thickness_outer = .006; body.collision.cloth_friction = 25
def sheet(name, rows, cols, fn, pin, closed=False):
    V = [fn(i / (cols if closed else cols - 1), k / (rows - 1)) for k in range(rows) for i in range(cols)]; n = cols if closed else cols - 1
    F = [(k * cols + i, k * cols + (i + 1) % cols, (k + 1) * cols + (i + 1) % cols, (k + 1) * cols + i) for k in range(rows - 1) for i in range(n)]
    e = bpy.data.meshes.new(name); e.from_pydata(V, [], F); e.materials.append(towel); e.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new(name, e); C.objects.link(o); g = o.vertex_groups.new(name='pin'); g.add([k * cols + i for k in range(rows) for i in range(cols) if pin(i / cols, k / (rows - 1))], 1, 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 9; s.mass = .32; s.tension_stiffness = 18; s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .35; s.air_damping = 2; s.vertex_group_mass = 'pin'; c.collision_settings.distance_min = .006; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .004; c.collision_settings.collision_quality = 4; return o
f = [r.uniform(0, 6.28) for _ in range(6)]
def izar(u, v):                                          # the lower sheet, tied at the waist
    a = 6.2832 * u; z = (1.08 - .93 * v) * U; g = 1 + min(1, v * 2.5) * (.05 * math.sin(9 * a + f[0]) + .035 * math.sin(14 * a + f[1])); rx, ry = (.178 + .045 * min(1, v * 4)) * U, (.135 + .05 * min(1, v * 4)) * U; return (rx * g * math.cos(a), ny - .01 + ry * g * math.sin(a), z)
def rida(u, v):                                          # the upper sheet, round the back and over both shoulders
    a = math.radians(-38 + 256 * u); s = min(1, v / .26); k = 1 + .035 * math.sin(11 * a + f[2]) * s + .02 * math.sin(19 * a + f[3]) * s
    rx, ry = (.075 + .235 * s ** .8) * U, (.07 + .15 * s ** .8) * U; z = (1.515 - .06 * s ** 2 - .72 * max(0, (v - .26) / .74)) * U; return (rx * k * math.cos(a), ny + .012 + ry * k * math.sin(a), z)
lo = sheet('izar', 90, 170, izar, lambda u, v: v < .035, True); up = sheet('rida', 100, 170, rida, lambda u, v: v < .012)
S.frame_start, S.frame_end = 1, 70
for o in (lo, up): o.modifiers['cloth'].point_cache.frame_end = 70
for q in range(1, 71): S.frame_set(q)
dg = bpy.context.evaluated_depsgraph_get(); parts = [body]
for o in (lo, up):
    e = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name + '-done', e); C.objects.link(n); w = n.modifiers.new('s', 'SMOOTH'); w.iterations = 2; w = n.modifiers.new('t', 'SOLIDIFY'); w.thickness = .006; w.offset = 1; w = n.modifiers.new('u', 'SUBSURF'); w.levels = w.render_levels = 1; parts.append(n)
for o in (lo, up): bpy.data.objects.remove(o)
body.modifiers.clear()
def joined(name, ratio):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = [skin, hair, towel]
    for o in parts:
        e = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); base = 2 if o is not body else 0; k = len(bm.faces); bm.from_mesh(e); bm.faces.ensure_lookup_table()
        for q in bm.faces[k:]: q.material_index = base + (q.material_index if base == 0 else 0)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, -ny, 0)), verts=bm.verts); e = bpy.data.meshes.new(name); bm.to_mesh(e); bm.free(); [e.materials.append(x) for x in mats]
    if ratio < 1:
        t = bpy.data.objects.new('t', e); C.objects.link(t); w = t.modifiers.new('d', 'DECIMATE'); w.ratio = ratio; bpy.context.view_layer.update(); e2 = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); e2.name = name; e = e2
    print(name, len(e.polygons)); return e
hi, lod = joined(f'man{seed}-hi', 1), joined(f'man{seed}-lo', .035); hi.use_fake_user = lod.use_fake_user = True
bpy.data.libraries.write(f'{HERE}/out/man{seed}.blend', {hi, lod}, fake_user=True, compress=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for x, a, e in ((-.95, 0, hi), (0, math.pi, hi), (.95, 2.2, hi), (1.75, 0, lod)): o = bpy.data.objects.new('v', e); o.location.x = x; o.rotation_euler.z = a; C.objects.link(o)
def area(p, e, s):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = s; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector((0, 0, 1)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(o)
area((-4, -3, 4), 260, 1.2); area((4, 2, 3), 160, 1); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(c); S.camera = c; c.location = (.4, -5.6, 1.3); c.rotation_euler = (math.radians(86.5), 0, 0); c.data.lens = 50
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .02, .025, 1)
R = S.render; R.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.use_denoising = True; R.resolution_x, R.resolution_y = 1280, 800; S.view_settings.view_transform = 'AgX'; R.filepath = f'{HERE}/out/man{seed}.png'; bpy.ops.render.render(write_still=True)
