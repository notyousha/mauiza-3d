# The Haram at night, modelled from scratch (metres). blender -b -P scene.py -- SHOT FRAME_FROM FRAME_TO [scale%] [samples]
# Sizes: Kaaba door wall 11.68 m, side 10.2 m, height 14 m; door 2.2 m above the floor, left of centre seen from the front, the Black Stone corner on the left, the Hijr on the right.
import bpy, sys, math, random, os
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; SHOT = A[0]; F0, F1 = int(A[1]), int(A[2]); PC = int(A[3]) if len(A) > 3 else 100; SPP = int(A[4]) if len(A) > 4 else 64
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(27)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection

def mat(name, col, rough=.5, metal=0, emit=None, bump=None, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 6; u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump[1]; u.inputs['Distance'].default_value = .02
        c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], t.inputs['Vector']); l.new(t.outputs['Fac'], u.inputs['Height']); l.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def marble():
    m = mat('marble', (.8, .77, .71), .13, coat=.4); n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord')
    k = n.new('ShaderNodeTexBrick'); k.offset = 0; k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value = 1.2; k.inputs['Row Height'].default_value = 1.2; k.inputs['Mortar Size'].default_value = .006
    k.inputs['Color1'].default_value = (.80, .77, .71, 1); k.inputs['Color2'].default_value = (.74, .71, .655, 1); k.inputs['Mortar'].default_value = (.4, .37, .32, 1)
    v = n.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = .9; v.inputs['Detail'].default_value = 9; v.inputs['Distortion'].default_value = 1.6
    r = n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .07; r.inputs['To Max'].default_value = .24
    l.new(c.outputs['Object'], k.inputs['Vector']); l.new(c.outputs['Object'], v.inputs['Vector']); l.new(k.outputs['Color'], b.inputs['Base Color']); l.new(v.outputs['Fac'], r.inputs['Value']); l.new(r.outputs['Result'], b.inputs['Roughness']); return m
M = dict(marble=marble(), stone=mat('stone', (.60, .44, .24), .55), pale=mat('pale', (.70, .68, .64), .5), stone2=mat('stone2', (.45, .39, .31), .6), cloth=mat('kiswah', (.0035, .0035, .004), .62, bump=(9, .5)),
         gold=mat('gold', (.78, .44, .13), .34, 1, bump=(40, .3)), lamp=mat('lamp', (1, .8, .55), emit=((1, .62, .28), 26)), soffit=mat('soffit', (.75, .62, .45), .6),
         white=mat('white', (.74, .72, .68), .85, bump=(26, .22)), white2=mat('white2', (.60, .57, .52), .88, bump=(22, .22)), dark=mat('dark', (.035, .03, .032), .8, bump=(20, .2)), red=mat('shemagh', (.36, .10, .09), .85, bump=(60, .4)),
         skin=mat('skin', (.36, .20, .13), .55), hair=mat('hair', (.012, .01, .009), .6), black=mat('black', (.012, .012, .014), .85, bump=(20, .3)))

def mesh(name, v, f, m, smooth=False, link=True):
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.materials.append(M[m]); d.update()
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    o = bpy.data.objects.new(name, d)
    if link: C.objects.link(o)
    return o
def box(v, f, x0, x1, y0, y1, z0, z1, T=None):
    i = len(v); p = [Vector(q) for q in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    v += [tuple(T @ q if T else q) for q in p]; f += [tuple(i + k for k in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]

# --- the Kaaba. The door wall faces -Y (towards the camera)
W, Dp, H = 11.68, 10.2, 14.0
def kaaba():
    nx = 150; v = []; f = []; per = [(-W/2, -Dp/2), (W/2, -Dp/2), (W/2, Dp/2), (-W/2, Dp/2)]; ring = []
    for a in range(4):
        p, q = Vector(per[a]), Vector(per[(a + 1) % 4]); nrm = Vector(((q - p).y, -(q - p).x)).normalized()
        for i in range(nx):
            t = i / nx; w = min(t, 1 - t) * 12; k = min(1, w); s = (p - q).length * t
            ring.append((p.lerp(q, t), nrm * k * (.035 * math.sin(s * 5.1) + .02 * math.sin(s * 11.3 + 1.3))))
    zs = [.55, 1.5, 3, 5, 7, 8.6, 9.2, 10.4, 11.2, 12.4, 13.4, 14]; N = len(ring)
    for z in zs: v += [(p.x + d.x * max(.1, 1 - z / 15), p.y + d.y * max(.1, 1 - z / 15), z) for p, d in ring]
    for j in range(len(zs) - 1): f += [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for i in range(N)]
    mesh('kiswah', v, f, 'cloth', True); mesh('roof', [(-W/2 + .02, -Dp/2 + .02, 13.9), (W/2 - .02, -Dp/2 + .02, 13.9), (W/2 - .02, Dp/2 - .02, 13.9), (-W/2 + .02, Dp/2 - .02, 13.9)], [(0, 1, 2, 3)], 'stone2')
    v = []; f = []                                     # the sloping marble footing
    b = .42; o = [(-W/2 - b, -Dp/2 - b), (W/2 + b, -Dp/2 - b), (W/2 + b, Dp/2 + b), (-W/2 - b, Dp/2 + b)]; v = [(*p, 0) for p in o] + [(p[0] * (W/2 + .06) / (W/2 + b), p[1] * (Dp/2 + .06) / (Dp/2 + b), .58) for p in o]
    f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)]; mesh('footing', v, f, 'marble')
    v = []; f = []; box(v, f, W/2, W/2 + 1.6, -.14, .14, 13.55, 13.8); mesh('spout', v, f, 'gold')
    def wall(name, img, a, b, out):                      # the real wall, from photographs (wall.py), hung just in front of the cloth and rippling with it
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, img + '.png')); t.extension = 'EXTEND'; g = n.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(os.path.join(HERE, img + '-gold.png')); g.image.colorspace_settings.name = 'Non-Color'
        h = n.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 1.5; l.new(t.outputs['Color'], h.inputs['Color']); l.new(h.outputs['Color'], p.inputs['Base Color']); q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .55; l.new(g.outputs['Color'], q.inputs[0]); l.new(q.outputs[0], p.inputs['Metallic']); u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .025; l.new(g.outputs['Color'], u.inputs['Height']); l.new(u.outputs['Normal'], p.inputs['Normal']); p.inputs['Roughness'].default_value = .46; p.inputs['Specular IOR Level'].default_value = .3; M[name] = m
        a, b, out = Vector(a), Vector(b), Vector(out); N = 90; v = []; f = []; L = (b - a).length
        for z in (2.1, 5, 8, 9.2, 10.4, 12, 13.98): v += [tuple(a.lerp(b, i / N).to_3d() + (out * (.062 + min(1, min(i, N - i) / 6) * .02 * math.sin(i / N * L * 5.1) * (1.1 - z / 15))).to_3d() + Vector((0, 0, z))) for i in range(N + 1)]
        f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(6) for i in range(N)]; o = mesh(name, v, f, name, True); uv = o.data.uv_layers.new()
        for lp in o.data.loops: i = lp.vertex_index % (N + 1); uv.data[lp.index].uv = (i / N, (v[lp.vertex_index][2] - 2.1) / 11.9)
    x, y = W/2 + .02, Dp/2 + .02; wall('w1', 'wall-door', (-x, -y), (x, -y), (0, -1)); wall('w2', 'wall-side', (-x, y), (-x, -y), (-1, 0)); wall('w3', 'wall-side', (x, -y), (x, y), (1, 0)); wall('w4', 'wall-side', (x, y), (-x, y), (0, 1))
    v = []; f = []; box(v, f, -W/2 + 1.75, -W/2 + 4.5, -Dp/2 - .16, -Dp/2, .55, 2.12); mesh('sill', v, f, 'stone2')
    v = []; f = []; R = 5.6; n = 40                     # the Hijr: a low half ring on the right side
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n; c, s = math.cos(a), math.sin(a); v += [(W/2 + 2.6 + c * R, s * R, 0), (W/2 + 2.6 + c * R, s * R, 1.31), (W/2 + 2.6 + c * (R + 1.5), s * (R + 1.5), 1.31), (W/2 + 2.6 + c * (R + 1.5), s * (R + 1.5), 0)]
    for i in range(n): f += [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for k in range(3)]
    mesh('hijr', v, f, 'marble')
    v = []; f = []; box(v, f, 1.2, 2.4, -17.6, -16.4, 0, .5); mesh('maqam-base', v, f, 'marble')   # the Station of Ibrahim, plain gilded casing
    v = []; f = []; n = 24
    for j, (r, z) in enumerate(((.55, .5), (.55, 2.1), (.6, 2.15), (.5, 2.5), (.28, 2.85), (.06, 3.0), (.03, 3.35))): v += [(1.8 + r * math.cos(6.2832 * i / n), -17 + r * math.sin(6.2832 * i / n), z) for i in range(n)]
    for j in range(6): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    mesh('maqam', v, f, 'gold', True)

# --- the arcades: one bay is modelled, then stands round the courtyard on three storeys
def bay(w=6.2, h=7.6, d=1.3):
    n = 18; r = w * .37; zc = h - r * 1.18 - .75; pts = [(-r, 0)] + [(-r * math.cos(math.pi * i / n), zc + r * 1.18 * math.sin(math.pi * i / n) ** .9) for i in range(n + 1)] + [(r, 0)]
    v = []; f = []
    for y in (0, d): v += [(x, y, z) for x, z in pts] + [(-w/2 if i <= len(pts) // 2 - 1 else w/2, y, 0 if i in (0, len(pts) - 1) else z if i in (1, len(pts) - 2) else h) if i in (0, 1, len(pts) - 2, len(pts) - 1) else (max(-w/2, min(w/2, x * w / 2 / r)), y, h) for i, (x, z) in enumerate(pts)]
    k = len(pts)
    for i in range(k - 1): f += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1), (i, 2 * k + i, 2 * k + i + 1, i + 1)]
    wall = mesh('bay', v, f, 'stone', link=False); v = []; f = []
    box(v, f, -w/2, w/2, -.28, d, h, h + .42); box(v, f, -w/2, w/2, -.14, 0, h - .32, h - .2); box(v, f, -r - .22, -r + .1, -.16, d, zc - .3, zc); box(v, f, r - .1, r + .22, -.16, d, zc - .3, zc)
    for s in range(9): box(v, f, -w/2 + s * w / 9 + .12, -w/2 + s * w / 9 + .42, -.2, -.05, h + .42, h + 1.25)
    box(v, f, -w/2, w/2, -.24, .0, h + 1.25, h + 1.36); trim = mesh('trim', v, f, 'soffit', link=False)
    v = []; f = []; box(v, f, -w/2, w/2, d, d + 9, h - .1, h + .1); box(v, f, -w/2, w/2, d + 9, d + 9.2, 0, h); box(v, f, -w/2 - .3, -w/2 + .3, d + 4, d + 4.6, 0, h); back = mesh('hall', v, f, 'soffit', link=False)
    v = []; f = []; box(v, f, -.45, .45, d + 2.4, d + 3.3, h - .55, h - .4); box(v, f, -.45, .45, d + 6.2, d + 7.1, h - .55, h - .4); lamp = mesh('lamp', v, f, 'lamp', link=False)
    return [wall, trim, back, lamp]
def place(objs, T):
    for o in objs: c = o.copy(); c.matrix_world = T; C.objects.link(c)
def arcades():
    b = bay(); up = []
    for o in b:
        c = o.copy(); c.data = o.data.copy(); up.append(c)
    up[0].data.materials[0] = up[1].data.materials[0] = M['pale']; R = 62; n = 62
    for i in range(n):
        a = 2 * math.pi * i / n
        for s in range(3): place(up if s else b, Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, R + s * 3.2, s * 8.05)) @ Matrix.Diagonal((6.2832 * (R + s * 3.2 + 1.3) / n / 6.2 * 1.004, 1, 1, 1)))
    v = []; f = []; k = 124
    for s in range(3):                                  # floors between the storeys
        j = len(v); r0, r1, z = R + s * 3.2 - .3, R + s * 3.2 + 14, s * 8.05 + 8.0
        v += [((r0 if q else r1) * math.cos(6.2832 * i / k), (r0 if q else r1) * math.sin(6.2832 * i / k), z) for i in range(k) for q in (0, 1)]; f += [(j + 2 * i, j + 2 * i + 1, j + 2 * ((i + 1) % k) + 1, j + 2 * ((i + 1) % k)) for i in range(k)]
    mesh('floors', v, f, 'stone2')
def minaret(x, y, h=92):
    v = []; f = []; n = 16; P = [(4.6, 0), (4.6, 26), (5.6, 27), (5.6, 28.4), (3.9, 28.6), (3.7, 52), (5.0, 53.6), (5.0, 55), (3.1, 55.2), (2.9, 70), (3.9, 71.2), (3.9, 72.2), (2.2, 72.4), (2.1, 79), (2.5, 80), (1.9, 83), (.8, 86), (.25, 88), (.12, h)]
    for r, z in P: v += [(x + r * math.cos(6.2832 * i / n), y + r * math.sin(6.2832 * i / n), z) for i in range(n)]
    for j in range(len(P) - 1): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    mesh('minaret', v, f, 'stone')
    for z, r in ((29, 6.3), (56, 5.6), (73, 4.4)):
        for a in range(4): L = bpy.data.lights.new('m', 'POINT'); L.energy = 2600; L.color = (1, .77, .5); L.shadow_soft_size = .6; o = bpy.data.objects.new('m', L); o.location = (x + r * math.cos(a * 1.5708 + .78), y + r * math.sin(a * 1.5708 + .78), z); C.objects.link(o)

# --- worshippers, standing with their hands raised: a robe with folds, shoulders, elbows, a covered head
def person(kind, seed, hi):
    r = random.Random(seed); n = 120 if hi else 20; V = []; F = []
    prof = [(0.02, .215, .165), (.25, .20, .155), (.55, .195, .15), (.85, .20, .155), (1.05, .205, .15), (1.22, .222, .145), (1.34, .236, .14), (1.42, .225, .125), (1.475, .165, .105), (1.51, .085, .085)]
    ph = [r.uniform(0, 6.28) for _ in range(5)]; steps = 10 if hi else 1; rows = []
    for a, b in zip(prof, prof[1:]):
        for q in range(steps): t = q / steps; rows.append([a[i] + (b[i] - a[i]) * t for i in range(3)])
    rows.append(list(prof[-1]))
    for z, rx, ry in rows:
        dn = max(0, 1 - z / 1.35)
        for i in range(n):
            a = 6.2832 * i / n; w = 1 + dn * (.075 * math.sin(7 * a + ph[0] + z * .7) + .05 * math.sin(12 * a + ph[1] - z) + .03 * math.sin(19 * a + ph[2])) + (.014 * math.sin(5 * a + 9 * z + ph[3]) + .010 * math.sin(3 * a - 17 * z + ph[4]) + .022 * max(0, math.sin(8 * a + 5 * z + ph[2])) ** 3 if hi else 0)
            V.append((rx * w * math.cos(a), ry * w * math.sin(a), z))
    for j in range(len(rows) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    def tube(P, m=14):
        k = len(V); m = m if hi else 7
        for j, (p, rad) in enumerate(P):
            p = Vector(p); d = (Vector(P[min(j + 1, len(P) - 1)][0]) - Vector(P[max(j - 1, 0)][0])).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); V.extend(tuple(p + (u * math.cos(6.2832 * i / m) + w * math.sin(6.2832 * i / m)) * rad * (1 + (.05 * math.sin(4 * 6.2832 * i / m + j * 2) if hi else 0))) for i in range(m))
        F.extend((k + j * m + i, k + j * m + (i + 1) % m, k + (j + 1) * m + (i + 1) % m, k + (j + 1) * m + i) for j in range(len(P) - 1) for i in range(m)); F.append(tuple(k + (len(P) - 1) * m + i for i in range(m)))
    for s in (-1, 1): tube([((s * .20, 0, 1.40), .075), ((s * .265, .03, 1.27), .078), ((s * .285, .07, 1.12), .076), ((s * .24, .19, 1.13), .072), ((s * .17, .30, 1.22), .066), ((s * .13, .345, 1.28), .058)])
    robe = 'black' if kind == 'w' else r.choice(['white', 'white', 'white', 'white2', 'white2', 'dark'] if kind != 'i' else ['white']); o = [mesh('robe', V, F, robe, True, False)]
    def ball(c, rx, ry, rz, m, drape=0):
        v = []; f = []; a = 28 if hi else 12; b = 20 if hi else 8
        for j in range(b + 1):
            t = math.pi * j / b
            for i in range(a):
                g = 6.2832 * i / a; x, y, z = rx * math.sin(t) * math.cos(g), ry * math.sin(t) * math.sin(g), rz * math.cos(t)
                if drape and z < 0: k = -z / rz; back = .5 - .5 * math.sin(g); x *= 1 + drape * k * 1.15; y = y * (1 + drape * k * .5) - .03 * k * back; z -= drape * k * .17; q = 1 + .04 * math.sin(9 * g + seed) * k; x *= q; y *= q
                v.append((c[0] + x, c[1] + y, c[2] + z))
        for j in range(b): f += [(j * a + i, (j + 1) * a + i, (j + 1) * a + (i + 1) % a, j * a + (i + 1) % a) for i in range(a)]
        o.append(mesh('p', v, f, m, True, False))
    ball((0, .015, 1.655), .078, .098, .118, 'skin'); V = []; F = []; tube([((0, 0, 1.48), .06), ((0, .005, 1.6), .055)]); o.append(mesh('neck', V, F, 'skin', True, False))
    for s in (-1, 1): ball((s * .095, .385, 1.345), .042, .02, .085, 'skin')
    if kind == 'g': ball((0, -.004, 1.665), .104, .122, .128, r.choice(['white', 'white', 'red']), 1)
    elif kind == 'w': ball((0, -.004, 1.66), .105, .122, .13, 'black', 1)
    elif kind == 'k': ball((0, -.012, 1.69), .083, .1, .1, 'hair'); ball((0, -.006, 1.722), .085, .1, .062, 'white')
    else: ball((0, -.012, 1.685), .083, .1, .105, 'hair')
    return o
def crowd():
    kinds = [('g', i, False) for i in range(4)] + [('k', 10 + i, False) for i in range(5)] + [('b', 20 + i, False) for i in range(4)] + [('w', 30, False)]; lo = []
    for k in kinds:
        o = person(*k); bpy.context.view_layer.update(); V = []; F = []; mi = []; ms = []   # one mesh each
        for q in o:
            b = len(V); V += [tuple(p.co) for p in q.data.vertices]; m = q.data.materials[0]
            if m not in ms: ms.append(m)
            for p in q.data.polygons: F.append(tuple(b + i for i in p.vertices)); mi.append(ms.index(m))
        d = bpy.data.meshes.new('man'); d.from_pydata(V, [], F); [d.materials.append(m) for m in ms]; d.polygons.foreach_set('material_index', mi); d.polygons.foreach_set('use_smooth', [True] * len(F)); d.update(); lo.append(d)
    n = 0; cam = Vector((.15, -27.0, 0)); rad = 14.6
    while rad < 60:
        k = int(6.2832 * rad / .66); off = random.random()
        for i in range(k):
            a = 6.2832 * (i + off) / k; p = Vector((rad * math.cos(a), rad * math.sin(a), 0))
            if abs(p.x) < 60 and ((p.xy - Vector((W/2 + 2.6, 0))).length < 9.5 or (p.xy - Vector((1.8, -17))).length < 1.5): continue
            if SHOT != 'top' and (p.y > 6 or abs(p.x) > 34 or p.y < -46): continue
            if SHOT != 'top' and (p - cam).length < 3.6: continue
            if random.random() < .015: continue
            j = random.choices(range(len(lo)), [3] * 4 + [3] * 5 + [3] * 4 + [0 if rad < 34 else 2])[0]
            o = bpy.data.objects.new('m', lo[j]); s = random.gauss(1.0, .038); o.scale = (s * random.uniform(.94, 1.1), s * random.uniform(.94, 1.1), s); o.location = p + Vector((random.uniform(-.05, .05), random.uniform(-.07, .07), 0)); o.rotation_euler = (random.uniform(-.02, .05), random.uniform(-.02, .02), a + math.pi / 2 + random.uniform(-.09, .09)); C.objects.link(o); n += 1
        rad += 1.22
    print('people', n)
    if SHOT != 'top':                                    # those next to us, modelled finely
        for x, y, k, sd in ((-.62, -25.75, 'g', 101), (.80, -25.6, 'k', 102), (.05, -23.9, 'g', 104), (-1.35, -25.6, 'k', 105), (1.55, -25.7, 'g', 106), (-.95, -24.4, 'k', 107), (1.1, -24.4, 'g', 108), (-2.0, -24.6, 'b', 110), (2.1, -24.5, 'k', 111)):
            for o in person(k, sd, True): o.location = (x, y, 0); o.rotation_euler = (.02, 0, math.atan2(-x, -y) * -1 + random.uniform(-.06, .06)); C.objects.link(o)

def lights():
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; b = n['Background']; g = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (.030, .022, .026, 1); r.color_ramp.elements[1].color = (.0022, .003, .0062, 1); r.color_ramp.elements[1].position = .42; l.new(g.outputs['Generated'], s.inputs[0]); l.new(s.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], b.inputs[0])
    def area(p, to, e, size, col):
        L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.size = size; L.color = col; o = bpy.data.objects.new('a', L); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(o)
    for i in range(8): a = 6.2832 * (i + .5) / 8; area((58 * math.cos(a), 58 * math.sin(a), 31), (0, 0, 1), 4200 if math.sin(a) > 0 else 1500, 4, (1, .83, .62))   # the floodlights on the roofs
    def spot(p, to, e, deg, col):
        L = bpy.data.lights.new('s', 'SPOT'); L.energy = e; L.spot_size = math.radians(deg); L.spot_blend = .7; L.shadow_soft_size = .5; L.color = col; o = bpy.data.objects.new('s', L); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(o)
    spot((-30, -48, 30), (-1, -5, 6.5), 52000, 24, (1, .80, .54)); spot((30, -48, 30), (2, -5, 6.5), 30000, 24, (1, .84, .62))   # the Kaaba is the brightest thing

def key(o, f, loc, rot=None, look=None):
    o.location = loc; o.keyframe_insert('location', frame=f)
    if look: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.keyframe_insert('rotation_euler', frame=f)
def camera():
    d = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', d); C.objects.link(c); S.camera = c; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.dof.use_dof = True
    if SHOT == 'top': d.lens = 30; d.dof.use_dof = False; key(c, 0, (6, -58, 47), look=(0, 0, 4)); key(c, 90, (1, -44, 19), look=(0, 0, 6))
    else:
        d.lens = 32; d.dof.aperture_fstop = .9; key(c, 0, (.15, -27.2, 1.66), look=(-.1, -5, 5.0)); key(c, 90, (.12, -26.8, 1.68), look=(-.1, -5, 5.3)); d.dof.focus_distance = 1.7; d.dof.keyframe_insert('focus_distance', frame=0); d.dof.focus_distance = 21; d.dof.keyframe_insert('focus_distance', frame=45)

mesh('floor', [(-130, -130, 0), (130, -130, 0), (130, 130, 0), (-130, 130, 0)], [(0, 1, 2, 3)], 'marble')
kaaba(); arcades(); crowd(); lights(); camera()
for a in (38, 62, 118, 142, 215, 325): minaret(88 * math.cos(math.radians(a)), 88 * math.sin(math.radians(a)))
R = S.render; R.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 3; S.cycles.sample_clamp_indirect = 4; S.cycles.use_light_tree = True
R.resolution_x, R.resolution_y, R.resolution_percentage, R.fps = 1080, 1920, PC, 30; R.use_persistent_data = True; R.use_motion_blur = SHOT == 'top'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = -.1; R.image_settings.file_format = 'PNG'
for fr in range(F0, F1 + 1): S.frame_set(fr); R.filepath = os.path.join(HERE, 'out', f'{SHOT}-{fr:04d}.png'); bpy.ops.render.render(write_still=True)
