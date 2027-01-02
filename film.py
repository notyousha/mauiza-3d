# Al Mau'iza, the launch film: one studio, one camera, every thing turning into the next.
# blender -b -P film.py -- LANG FROM TO STEP SCALE SAMPLES      frames are 30ths of a second; 100 pixels of 1080 are one unit
import sys, os, json, math
ARG = sys.argv[sys.argv.index('--')+1:]; LANG = ARG[0]; F0, F1, STEP, SCALE, SPP = [int(x) for x in ARG[1:6]]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
AR = LANG == 'ar'; FPS = 30; POS = json.load(open(HERE+'/pos.json')); POS['line'] = POS['line'][LANG]; POS['wheel'][0] = 1-POS['wheel'][0] if AR else POS['wheel'][0]; LV = json.load(open(HERE+'/levels.json'))[LANG]
sin, cos, pi = math.sin, math.cos, math.pi

# ---------------------------------------------------------------- time
def ease(x, k):
    x = min(1, max(0, x))
    return {'s': x*x*x*(x*(6*x-15)+10), 'o': 1-(1-x)**4, 'i': x**3, 'e': x**5, 'l': x, 'b': 1+2.2*(x-1)**3+1.2*(x-1)**2}[k]
def K(t, *ks):
    """Value at t through (time, value[, how it is reached])."""
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            e = ease((t-a[0])/(b[0]-a[0]), b[2] if len(b) > 2 else 's'); u, v = a[1], b[1]
            return tuple(p+(q-p)*e for p, q in zip(u, v)) if isinstance(u, tuple) else u+(v-u)*e
    return ks[-1][1]
ANIM = {}; VAL = []; KIN = {}
def kin(o):
    if o.name not in KIN: KIN[o.name] = [x for x in [o, *o.children_recursive] if x.type != 'EMPTY']
    return KIN[o.name]
def put(o, loc=None, rot=None, s=None, on=True, c=None):
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = [math.radians(r) for r in rot]
    if s is not None: o.scale = s if isinstance(s, tuple) else (s,)*3
    if c is not None: o.color = (c, c, c, 1)
    for x in kin(o): x.hide_render = not on
    ANIM[o.name] = o

# ---------------------------------------------------------------- materials
def prin(name, c, rough, metal=0, coat=0, bump=0, scale=60):
    m = pbr(name, c, rough, metal, coat); t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    if bump:
        co = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
        b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .02
        t.links.new(co.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p.inputs['Normal'])
    return m
GOLD = prin('gold', '#E9C283', .16, 1); GOLD2 = prin('gold2', '#D9AC68', .30, 1); IVORY = prin('ivory', '#FBF1E1', .62, bump=.10, scale=9); BURG = prin('burg', '#64102B', .58, bump=.35, scale=26); BURG2 = prin('burg2', '#4A0A1E', .62, bump=.35, scale=26)
FRAME = prin('frame', '#C9A877', .24, 1); WINE = glass('wine', '#F3A9B4', milk=.035); CLEAR = glass('clear', '#FFF4E4', milk=.03); BLUE = glass('blue', '#7FA4FF', milk=.10)
def tinted(name, c, ior=1.46):
    """Glass whose colour and bending can change with time."""
    m, t, o = mat(name); col_ = t.nodes.new('ShaderNodeRGB'); col_.outputs[0].default_value = lin(c); i = t.nodes.new('ShaderNodeValue'); i.outputs[0].default_value = ior
    g = t.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Roughness'].default_value = .0; t.links.new(col_.outputs[0], g.inputs['Color']); t.links.new(i.outputs[0], g.inputs['IOR'])
    lp = t.nodes.new('ShaderNodeLightPath'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); tr.inputs[0].default_value = (.85, .85, .85, 1)
    t.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); t.links.new(g.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m, col_.outputs[0], i.outputs[0]
def petal_mat():
    """Clear glass until it has been heard, then gold: the object's own colour says how far."""
    m, t, o = mat('petal'); g = glass_nodes(t, lin('#F6DFC0'), milk=.10); au = gold_nodes(t); i = t.nodes.new('ShaderNodeObjectInfo'); mx = t.nodes.new('ShaderNodeMixShader')
    t.links.new(i.outputs['Color'], mx.inputs[0]); t.links.new(g, mx.inputs[1]); t.links.new(au, mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m
def art_mat(name, img, k, rough, gloss):
    """The logo's own picture on its own shape, with a little of the studio's light on top."""
    m, t, o = mat(name); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(A+img); e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = k
    g = t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (gloss, gloss*.9, gloss*.75, 1); g.inputs['Roughness'].default_value = rough; a = t.nodes.new('ShaderNodeAddShader')
    t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], a.inputs[0]); t.links.new(g.outputs[0], a.inputs[1]); t.links.new(a.outputs[0], o.inputs[0]); return m
def decal(img, h, parent, loc, k=1, w=None):
    im = bpy.data.images.load(A+'l/'+img+'.png', check_existing=True); x, y = im.size; W = h*x/y
    if w and W > w: h *= w/W; W = w
    o = sheet([(W/2, h/2), (-W/2, h/2), (-W/2, -h/2), (W/2, -h/2)], glow('d'+img+str(k), img=A+'l/'+img+'.png', k=k, alpha=True), parent, loc[2]); o.location = loc; o.visible_shadow = False; return o
def faded(name, img, k=1):
    m, t, o = mat(name); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(A+img); i.extension = 'EXTEND'; e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = k
    tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); v = t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 1
    t.links.new(i.outputs[0], e.inputs[0]); t.links.new(v.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m, v.outputs[0]

# ---------------------------------------------------------------- studio
cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); rig = group('rig'); cam.parent = rig; cam.location = (0, 0, 34); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.lens = 24*34/19.2; cam.data.clip_end = 400
def lamp(loc, size, power, c='#ffffff', sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = lin(c)[:3]
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new('l', l)); o.location = loc; o.rotation_euler = (Vector((0, -1, 0))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
lamp((-15, 15, 20), 12, 5200, '#FFF1DC'); lamp((17, 4, 12), 2.2, 3000, '#FFE3BE', 22); lamp((-18, -4, 6), 1.6, 1800, '#FFD9C8', 24); lamp((0, 22, 2), 16, 2600, '#FFF6EA', 3); lamp((3, -20, 16), 14, 900, '#FFD7B0', 3); lamp((-5, 9, 46), 26, 6000, '#FFEBD2', 16)
wm, wt, wo = mat('wall'); tc = wt.nodes.new('ShaderNodeTexCoord'); mp = wt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/19, 1/24, 1); gr = wt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
C1 = wt.nodes.new('ShaderNodeRGB'); C2 = wt.nodes.new('ShaderNodeRGB'); wx = wt.nodes.new('ShaderNodeMix'); wx.data_type = 'RGBA'; we = wt.nodes.new('ShaderNodeEmission')
wt.links.new(tc.outputs['Object'], mp.inputs[0]); wt.links.new(mp.outputs[0], gr.inputs[0]); wt.links.new(gr.outputs[1], wx.inputs[0]); wt.links.new(C2.outputs[0], wx.inputs[6]); wt.links.new(C1.outputs[0], wx.inputs[7]); wt.links.new(wx.outputs[2], we.inputs[0]); wt.links.new(we.outputs[0], wo.inputs[0])
sheet([(90, 90), (-90, 90), (-90, -90), (90, -90)], wm, None, -24)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; WB = wd.node_tree.nodes['Background']
VAL += [(C1.outputs[0], 'default_value'), (C2.outputs[0], 'default_value'), (WB.inputs[0], 'default_value')]

# ---------------------------------------------------------------- the phone
PW = 5.6; PH = PW*915/412
def handset(m, parent=None):
    g = group('phone', parent=parent); w, h = PW, PH; r = w*.115; b = w*.022
    solid(rr(w+2*b, h+2*b, r+b), .58, .15, FRAME, g, z=-.29); solid(rr(w+1.3*b, h+1.3*b, r+.65*b), .06, .025, BLACK, g, z=.005); sheet(rr(w, h, r), m, g, z=.045)
    sheet([(.13*cos(a*pi/20), .13*sin(a*pi/20)) for a in range(40)], BLACK, g, z=.05).location.y = h/2-.33
    for y, l in ((.16, .07), (.02, .13)): o = solid(rr(.10, l*h, .05), .2, .045, FRAME, g, z=-.29); o.location.x = w/2+b+.01; o.location.y = h*y
    return g
def scr(n): return f'{HERE}/scr/{LANG}/{n:04d}.jpg'
SCR = bpy.data.images.load(scr(max(F0, 140)) if os.path.exists(scr(max(F0, 140))) else A+'madinah.jpg'); sm, st, so = mat('screen'); si = st.nodes.new('ShaderNodeTexImage'); si.image = SCR; si.extension = 'EXTEND'; se = st.nodes.new('ShaderNodeEmission')
sg = st.nodes.new('ShaderNodeBsdfGlossy'); sg.inputs[0].default_value = (.0016,)*3+(1,); sg.inputs['Roughness'].default_value = .05; sa = st.nodes.new('ShaderNodeAddShader')
st.links.new(si.outputs[0], se.inputs[0]); st.links.new(se.outputs[0], sa.inputs[0]); st.links.new(sg.outputs[0], sa.inputs[1]); st.links.new(sa.outputs[0], so.inputs[0])
phone = handset(sm)
def on_screen(u, v): return ((u-.5)*PW, (.5-v)*PH)     # from a place on the screen, 0 to 1 across and down
ART = f'{HERE}/scr/{LANG}/art.jpg'; gate = group('gate'); (gx0, gy0), (gx1, gy1) = on_screen(0, POS['gate'][0]), on_screen(1, POS['gate'][1])   # the drawing alone, lying exactly over the phone's own picture of it
sheet([(gx1, gy0), (gx0, gy0), (gx0, gy1), (gx1, gy1)], glow('gate', img=ART if os.path.exists(ART) else A+'madinah.jpg'), gate, .07, uv=(-PW/2, PW/2, -PH/2, PH/2))

# ---------------------------------------------------------------- the logo, its own geometry (mauiza-reveal/geom.py)
GEO = json.load(open(A+'geom.json')); logo = group('logo'); RIB = art_mat('rib', 'gold.jpg', .78, .22, .30); PAP = art_mat('pap', 'paper.jpg', .86, .5, .05); CX, CY = 963, 925
ss = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(1, max(0, (x-a)/(b-a))))
def strip(P, m, parent, z, n=12, dx=0):
    V, U, Q = [], [], []
    for i, (a, b) in enumerate(P):
        for j in range(n+1):
            c = j/n; x, y = a[0]+(b[0]-a[0])*c, a[1]+(b[1]-a[1])*c; zz = z(i/(len(P)-1), c, y); k = (2600-zz)/2600; V.append(((x-CX)*k/100-dx, (CY-y)*k/100, zz/100)); U.append((x/1920, 1-y/1920))
            if i and j: q = i*(n+1)+j; Q.append((q-n-2, q-n-1, q, q-1))
    me = bpy.data.meshes.new('strip'); me.from_pydata(V, [], Q); uv = me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
    me.materials.append(m); o = link(bpy.data.objects.new('strip', me)); o.parent = parent
    for p in me.polygons: p.use_smooth = True
    return o
for k, S in enumerate(GEO['ribbon']):
    kind = [0, 1, 2, 2, 1, 0][k]; back = [-60, 95, 40][kind]
    strip(S, RIB, logo, lambda u, c, y, kind=kind, back=back: (40+70*ss(590, 850, y)-5 if kind == 1 else 110)*(1-c)+back*c)
HX = 6.55; door = {s: group('door'+s, ((-HX if s == 'L' else HX), 0, 0), parent=logo) for s in 'LR'}
for n in ('undL', 'undR', 'topL', 'topR'):
    s = n[-1]; strip(GEO['pages'][n], PAP, door[s], lambda u, c, y, b=(12 if n[0] == 't' else -14): b+34*sin(pi*min(1, u*1.15))+70*ss(.5, 1, u), dx=-HX if s == 'L' else HX)

# ---------------------------------------------------------------- 1 the questions, 2 the glass ball
bub = []
for i, (w, h, size) in enumerate(((9.7, 2.5, 1.12), (6.6, 2.1, .95), (7.4, 2.1, .92), (8.8, 2.1, .90), (5.9, 2.0, .90))):
    g = group(f'bub{i}'); solid(rr(w, h, h*.49, 24), 1.0, .46, WINE, g, res=14); tube(rr(w, h, h*.49, 24), .035, GOLD, g, .10, True); decal(f'{LANG}-q{i}', size*1.15, g, (0, 0, .56), 1.0, w*.80); bub.append(g)
BP = [(0, 3.3, 0), (-1.55, .55, .6), (1.4, -2.0, 1.2), (-.5, -4.6, .2), (1.8, -7.1, -.6)]; BT = [0, .16, .42, .68, .92]
DROP = tinted('drop', '#FBE3DA'); drops = []
for i in range(5):
    mb = bpy.data.metaballs.new('drop'); mb.resolution = .22; mb.render_resolution = .13; mb.threshold = .55; e = mb.elements.new(); e.radius = 2.5; mb.materials.append(DROP[0]); drops.append(link(bpy.data.objects.new('drop', mb)))
BALL = tinted('ball', '#FFF6EC'); VAL.append((BALL[2], 'default_value')); ball1 = ball(1, BALL[0], None, (0, 0, 0)); bpy.context.view_layer.objects.active = ball1; bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- 4 the flower: Al-Mulk as Sheikh Yasser recites it, one petal an ayah
ROSE = json.load(open(A+'rose.json'))['petals']; RS = .036; PET = petal_mat(); flower = group('flower'); petals = []
edge = lambda x: .66*x**.42+.34*x**3
for q in ROSE:
    gap = min(.045*(q['a1']-q['a0']), 1.1/q['r']); a0, a1 = q['a0']+gap, q['a1']-gap; P = []; n = 44
    for i in range(n+1):
        v = i/n; u = (2*v*v if v < .5 else 1-2*(1-v)**2)*.6+v*.4; a = pi/2+a0+(a1-a0)*u; r = (q['r']+q['h']*edge(1-abs(2*u-1)))*RS; P.append((cos(a)*r, sin(a)*r))
    for i in range(1, 12): a = pi/2+a1-(a1-a0)*i/12; P.append((cos(a)*q['r']*RS, sin(a)*q['r']*RS))
    am = pi/2+(a0+a1)/2; rm = (q['r']+q['h']*.4)*RS; cx, cy = cos(am)*rm, sin(am)*rm
    o = solid([(x-cx, y-cy) for x, y in P], .26, .07, PET, flower, res=5); z = (3-q['ring'])*.30; o.rotation_mode = 'XYZ'; petals.append((o, (cx, cy, z), am))
core = group('core', parent=flower); tube([(cos(a*pi/48)*1.24, sin(a*pi/48)*1.24) for a in range(96)], .05, GOLD, core, .9, True); decal('mulk', .95, core, (0, 0, .92), 1, 1.9)

# ---------------------------------------------------------------- 5 the years, 6 the voice, 7 the microphone
YEARS = [1447, 1441, 1435, 1433, 1427, 1422, 1418, 1414]; plates = []
for i, y in enumerate(YEARS):
    g = group(f'plate{i}'); solid(rr(6.4, 3.3, .7), .34, .12, CLEAR, g); decal(f'{LANG}-y{y}', 1.5, g, (0, 0, .22)); tube(rr(6.4, 3.3, .7), .03, GOLD, g, .17, True); plates.append(g)
goldwall = solid(rr(9, 15, 1.4), .4, .15, GOLD); bars = [solid(rr(.24, 1, .119, 8), .24, .11, GOLD) for _ in range(25)]
ORB = tinted('orb', '#FFE2B0'); VAL.append((ORB[1], 'default_value')); mic = group('mic')
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.7, rotation=(pi/2, 0, 0)); orb = bpy.context.object; bpy.ops.object.transform_apply(location=False, rotation=True, scale=False); bpy.ops.object.shade_smooth(); orb.parent = mic; orb.data.materials.append(ORB[0])
heart_ = ball(.56, GOLD, mic, (0, 0, 0)); orb.shape_key_add(name='b'); SK = orb.shape_key_add(name='mic')
for i, v in enumerate(orb.data.vertices): x, y, z = v.co; f = max(-1, min(1, y/.35)); SK.data[i].co = (x*.62, y*.62+f*1.05, z*.62)
VAL.append((SK, 'value')); stand = group('stand', parent=mic)
tube([(cos(pi+pi*i/40)*1.62, sin(pi+pi*i/40)*1.62-.55) for i in range(41)], .10, GOLD, stand); tube([(0, -2.17), (0, -3.2)], .10, GOLD, stand); solid(rr(2.1, .22, .1), .5, .09, GOLD, stand).location.y = -3.25
for k in range(4): o = tube([(cos(a*pi/40)*1.07, sin(a*pi/40)*1.07) for a in range(80)], .025, GOLD, stand); o.rotation_euler = (pi/2, 0, 0); o.location.y = 1.25-k*.42

# ---------------------------------------------------------------- 8 Fath's three prompts, 9 the lines kept hidden, the page that turns
pill = [group(f'pill{i}') for i in range(3)]; pill_l = []
for i, g in enumerate(pill): solid(rr(5.3, 1.55, .76, 24), .8, .36, BLUE, g, res=12); tube(rr(5.3, 1.55, .76, 24), .035, GOLD, g, .12, True); pill_l.append(decal(f'{LANG}-f{i}', .84, g, (0, 0, .46), 1, 4.4))
page = group('page'); pv = [(x/20*26-13, y*26-13, 2.2*sin(x/20*pi)) for x in range(21) for y in (0, 1)]; pm_ = bpy.data.meshes.new('page'); pm_.from_pydata(pv, [], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(20)]); pm_.materials.append(prin('leaf', '#A99C86', .8)); po = link(bpy.data.objects.new('page', pm_)); po.parent = page
for p in pm_.polygons: p.use_smooth = True

# ---------------------------------------------------------------- 10 the reader's own page, 11 offline
FAN = ['rose', 'tajweed', 'cream' if AR else 'words', 'black', 'dua']; fans = []
for n in FAN:
    f = f'{HERE}/scr/{LANG}/{n}.jpg'; m, t, o = mat('f'+n); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f if os.path.exists(f) else A+'madinah.jpg'); e = t.nodes.new('ShaderNodeEmission'); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); fans.append(handset(m))
HUES = ['#F4EFE6', '#dba93f', '#ee8a4a', '#e5738f', '#9b78e6', '#4c8ce8', '#2fb0b6', '#41ad74']; beads = []
for i, h in enumerate(HUES): b = ball(.46, glass('bead'+h, h, milk=.35), None, (0, 0, 0)); bpy.context.view_layer.objects.active = b; bpy.ops.object.shade_smooth(); tube([(cos(a*pi/24)*.5, sin(a*pi/24)*.5) for a in range(48)], .03, GOLD, b, 0, True); beads.append(b)
TRACK = tinted('track', '#FFFFFF'); VAL.append((TRACK[1], 'default_value')); switch = group('switch'); solid(rr(6.0, 3.0, 1.48, 30), .9, .42, TRACK[0], switch, res=12); tube(rr(6.0, 3.0, 1.48, 30), .05, GOLD, switch, .2, True)
knob = group('knob'); solid([(cos(a*pi/48)*1.22, sin(a*pi/48)*1.22) for a in range(96)], .6, .25, IVORY, knob, res=10)
PL = [(0, 1.5), (.13, 1.38), (.19, 1.1), (.20, .48), (1.42, -.28), (1.42, -.58), (.20, -.18), (.15, -.92), (.52, -1.2), (.52, -1.42), (0, -1.25)]; PL = PL+[(-x, y) for x, y in PL[-2:0:-1]]
plane = group('plane'); solid(smooth(PL, 2), .46, .12, prin('air', '#245BDB', .10, .35, 1), plane, res=8)

# ---------------------------------------------------------------- 12 the ribbon: a trail, a line under the words, then the nought
ZX, ZY = (1.45, .3); EA, EB = 2.35, 3.55
RP = [(-2.0, -5.0, 5), (-5.2, -3.4, 5.5), (-6.8, -3.0, 4), (-4.0, POS['line'], 2.6), (0, POS['line'], 2.4), (4.0, POS['line'], 2.6), (6.6, -3.2, 3.2), (6.4, 2.2, 2.0), (ZX+1.0, ZY+EB*1.02, .5)]
RP += [(ZX+EA*sin(-a*pi/8), ZY+EB*cos(a*pi/8), 0) for a in range(0, 17)]
rc = bpy.data.curves.new('ribbon', 'CURVE'); rc.dimensions = '3D'; sp = rc.splines.new('NURBS'); sp.points.add(len(RP)-1); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 24
for i, p in enumerate(RP): sp.points[i].co = (*p, 1)
rc.bevel_depth = .11; rc.bevel_resolution = 8; rc.use_fill_caps = True; rc.materials.append(GOLD); ribbon = link(bpy.data.objects.new('ribbon', rc)); VAL += [(rc, 'bevel_factor_start'), (rc, 'bevel_factor_end'), (rc, 'bevel_depth')]
zero = group('zero'); zc = tube([(EA*cos(a*pi/64), EB*sin(a*pi/64)) for a in range(128)], .80, GOLD, zero, 0, True)
dollar = group('dollar'); words('$', 'DMSerif.ttf', 9.2, GOLD, dollar, (0, -3.05, 0), extrude=.30, bevel=.12); dollar.children[0].scale = (.9, .9, .9)

# ---------------------------------------------------------------- 14 the invitation, the calendar, the seventh
EW, EH = 8.8, 6.2; env = group('env'); solid(rr(EW, EH, .18), .10, .04, BURG2, env, z=-.1)
solid([(EW/2, EH/2-.1), (EW/2, -EH/2), (-EW/2, -EH/2), (-EW/2, EH/2-.1), (0, -.55)], .07, .03, BURG, env, z=.32); tube([(EW/2-.1, EH/2-.2), (0, -.72), (-EW/2+.1, EH/2-.2)], .022, GOLD2, env, .40)
flap = group('flap', (0, EH/2, .42), parent=env); solid([(EW/2, 0), (-EW/2, 0), (-.5, -3.75), (0, -4.0), (.5, -3.75)], .07, .03, BURG, flap); tube([(EW/2-.3, -.1), (.46, -3.55), (0, -3.78), (-.46, -3.55), (-EW/2+.3, -.1)], .025, GOLD2, flap, .05)
seal = group('seal'); solid([(cos(a*pi/48)*(1.18+.04*sin(a*.9)), sin(a*pi/48)*(1.18+.04*cos(a*1.3))) for a in range(96)], .30, .12, GOLD2, seal, res=8); slogo = group('slogo', (0, 0, .22), parent=seal)
im = bpy.data.images.load(A+'mark.png'); sheet([(.78, .57), (-.78, .57), (-.78, -.57), (.78, -.57)], glow('smark', img=A+'mark.png', alpha=True), slogo, 0)
card = group('card'); solid(rr(7.2, 5.0, .2), .08, .03, IVORY, card)
LW, LH = 6.2, 6.6; cal = group('cal'); solid(rr(LW+1.1, LH+1.5, .7), .9, .3, CLEAR, cal, z=-.62); tube(rr(LW+1.1, LH+1.5, .7), .045, GOLD, cal, -.3, True); solid(rr(LW, LH, .3), .22, .06, IVORY, cal, z=-.2); leaves = []
for s in (-1, 1): tube([(s*1.7, LH/2+.55*cos(a*pi/12), .55*sin(a*pi/12)) for a in range(24)] if False else [(s*1.7-.14, LH/2+.42), (s*1.7-.14, LH/2-.42), (s*1.7+.14, LH/2-.42), (s*1.7+.14, LH/2+.42)], .07, GOLD, cal, .25, True)
for i, n in enumerate((3, 4, 5, 6, 7)):
    g = group(f'leaf{n}', (0, LH/2, .02+.03*(4-i)), parent=cal); o = solid(rr(LW, LH, .3), .02, .005, IVORY, g); o.location.y = -LH/2; decal(f'{LANG}-d{n}', 3.3, g, (0, -LH/2-.35, .03)); decal(f'{LANG}-jan', .52, g, (0, -1.0, .03)); leaves.append(g)
seven = group('seven'); words('٧' if AR else '7', 'cairo-full600.ttf' if AR else 'DMSerif.ttf', 11.5 if AR else 12.5, GOLD, seven, (0, -3.6 if AR else -4.2, 0), extrude=.55, bevel=.16)
end = group('end'); sheet([(1.15, .84), (-1.15, .84), (-1.15, -.84), (1.15, -.84)], glow('emark', img=A+'mark.png', alpha=True), end, 0)
VAL.append((DROP[2], 'default_value'))

# ---------------------------------------------------------------- what stands where, at t seconds
WALL = [(0, '#7E173C', '#1D030B'), (3.9, '#7E173C', '#1D030B'), (4.7, '#0B5A42', '#02150F'), (6.0, '#0B4A38', '#02120D'), (6.8, '#5A3312', '#0D0604'), (7.9, '#5A0F26', '#14020A'), (10.0, '#5A0F26', '#14020A'), (10.8, '#63300F', '#120705'), (13.6, '#63300F', '#120705'),
        (14.4, '#16367F', '#040817'), (18.6, '#1B44A6', '#060C22'), (19.4, '#571231', '#14030D'), (22.6, '#571231', '#14030D'), (23.0, '#FFF6E8', '#DCC6A4'), (25.1, '#FFF6E8', '#DCC6A4'), (25.7, '#1D4193', '#050A1B'), (27.5, '#1D4193', '#050A1B'), (28.3, '#0C4A38', '#02100C'), (30.9, '#0C4A38', '#02100C'), (31.9, '#7A163A', '#1F040D'), (60, '#7A163A', '#1F040D')]
MI = -1 if AR else 1
def turned(k, a): return max(0, min(1, k))*a
def state(t):
    rig.rotation_euler = (math.radians(1.1*sin(t*.53)), math.radians(1.6*sin(t*.41+.6)), 0); ANIM['rig'] = rig
    w1 = K(t, *[(a, lin(b)[:3]) for a, b, _ in WALL]); w2 = K(t, *[(a, lin(c)[:3]) for a, _, c in WALL]); C1.outputs[0].default_value = (*w1, 1); C2.outputs[0].default_value = (*w2, 1); WB.inputs[0].default_value = (*[.5*x+.02 for x in w1], 1)
    # 1 questions: the first is already here, close to the eye
    for i, g in enumerate(bub):
        x, y, z = BP[i]; d = BT[i]; side = -1 if i % 2 else 1; f = sin(t*1.7+i*2)*.12
        p = K(t, (d, (x*2.2, y-3*side, 17) if i else (0, -.4, 3.5)), (d+.75, (x, y+f, z), 'o'), (1.78+.03*i, (x, y+f, z), 'l'), (2.12, (0, -.6, 0), 'i'))
        q = 1 if i else .35; put(g, p, (K(t, (d, 16*side*q), (d+.9, -5*side+2*sin(t+i), 'o')), K(t, (d, 24*side*q), (d+.9, 7*side, 'o')), K(t, (d, -7*side*q), (d+.9, 1.5*side, 'o'))), K(t, (1.78+.03*i, 1.0), (2.06, .16, 'i')), d <= t < 2.05)
    for i, o in enumerate(drops):
        x, y, z = BP[i]; put(o, K(t, (1.9, (x*.62, y*.62-.3, z*.4)), (2.34, (x*.04, -.6+(y*.04), 0))), None, K(t, (1.86, .2), (2.05, 1.0), (2.4, 1.1)), 1.9 <= t < 2.34)
    # 2 the ball and the logo inside it
    r = K(t, (2.14, 1.3), (2.42, 2.75, 'b'), (2.66, 2.85), (3.25, 19, 'i')); put(ball1, (0, K(t, (2.4, -.6), (3, 0)), 0), None, r, 2.14 <= t < 3.25); BALL[2].default_value = K(t, (2.66, 1.46), (3.1, 1.06))
    s = K(t, (2.12, .03), (2.5, .20, 'b'), (2.66, .21), (3.25, .60, 'o'), (3.85, .63, 'l'), (4.75, 5.2, 'e')); ly = K(t, (2.4, -.6), (3, .2), (3.85, .2), (4.7, -1)); put(logo, (0, ly, K(t, (3.85, 0), (4.75, 9, 'i'))), (K(t, (2.2, 30), (3.2, 0, 'o')), K(t, (2.2, -150), (3.25, 0, 'o')), 0), s, 2.12 <= t < 4.75)
    o_ = K(t, (3.72, 0), (4.35, 1)); put(door['L'], None, (0, -118*o_, 0)); put(door['R'], None, (0, 118*o_, 0))
    for d in door.values():
        for x in kin(d): x.hide_render = not 2.12 <= t < 4.75
    # 3 the phone, for the whole journey: place, turn, size
    gy = on_screen(.5, POS['dome'])[1]; gs = 6.9/PW
    Y = lambda k, top=3.75: top-PH*k/2          # a phone of size k whose head stands at `top`
    P = K(t, (3.6, (0, .15-gy*gs, -1.6)), (3.9, (0, .15-gy*gs, -1.4)), (4.75, (0, -gy*5.2, -1), 'e'), (5.8, (0, Y(1.16), 0), 'o'), (7.5, (0, Y(1.16), 0)), (8.05, (0, -4, -7)), (8.6, (0, -30, -12), 'i'), (10.2, (0, -30, -12)), (10.24, (0, Y(1.1), -2), 'l'), (14.4, (0, Y(1.16), 0)), (16.3, (0, Y(1.16), 0)),
          (17.0, (0, Y(1.0), .8)), (17.75, (0, Y(1.62), .8)), (18.45, (0, Y(1.62), .8)), (19.2, (-1.75*MI, Y(1.05), -1.5)), (20.9, (-1.75*MI, Y(1.05), -1.5)), (21.4, (0, Y(1.16), 0)), (23.0, (0, Y(1.16), 0)), (23.05, (0, Y(.76), .8), 'l'), (25.2, (0, Y(.76), .8)), (25.7, (0, Y(.74), 0)), (27.4, (0, Y(.74), 0)), (28.0, (0, Y(1.2), .6), 'o'), (31.1, (0, Y(1.24), .6)), (31.9, (0, -24, -8), 'i'))
    R = K(t, (4.75, (0, 0, 0)), (5.5, (-6, 12, -2)), (6.4, (-2, 4, 0)), (7.5, (0, -5, 0)), (8.2, (-14, 0, 0)), (10.2, (-10, 0, 0)), (10.24, (-4, -9, 1), 'l'), (13.8, (-2, 7, 0)), (14.6, (-2, -6, 0)), (16.3, (-2, 5, 0)), (17.0, (-4, -4, 0)), (18.5, (0, 4, 0)), (19.2, (-3, 24*MI, MI)), (20.9, (-3, 19*MI, MI)), (21.4, (-3, 0, 0)), (22.6, (0, -5, 0)), (23.05, (0, 0, 0), 'l'), (25.2, (0, 0, 0)), (25.7, (-4, 9, 0)), (27.4, (-4, -6, 0)), (28.0, (-3, -6, 0), 'o'), (31.1, (0, 5, 0)), (31.9, (-50, 20, 0), 'i'))
    S = K(t, (3.6, gs), (3.9, gs*1.03), (4.75, 5.2, 'e'), (5.8, 1.16, 'o'), (7.5, 1.16), (8.2, 1.0), (10.2, 1.0), (10.24, 1.1, 'l'), (14.4, 1.16), (16.3, 1.16), (17.0, 1.0), (17.75, 1.62), (18.45, 1.62), (19.2, 1.05), (20.9, 1.05), (21.4, 1.16), (23.0, 1.16), (23.05, .76, 'l'), (25.2, .76), (25.7, .74), (27.4, .74), (28.0, 1.2, 'o'), (31.1, 1.24), (31.9, .5, 'i'))
    onph = lambda u, v, dz=1: (lambda q: (P[0]+q[0]*S, P[1]+q[1]*S, P[2]+dz))(on_screen(u, v))
    put(phone, P, R, S, 4.74 <= t < 31.9); put(gate, P, R, S, 3.75 <= t < 4.76)
    # 4 the flower grows out of the year markers
    fs = K(t, (7.5, 1), (9.75, 1.06, 'l'), (10.28, 30, 'e')); tgt = petals[17][1]; go = K(t, (9.6, 0), (10.1, 1)); fr = K(t, (7.5, -26), (8.8, 0, 'o'), (10.3, 16, 'l')); a = math.radians(fr)
    hx, hy = tgt[0]*cos(a)-tgt[1]*sin(a), tgt[0]*sin(a)+tgt[1]*cos(a)
    put(flower, (-hx*fs*go, -1.6*(1-go)-hy*fs*go, K(t, (7.5, 1), (8.6, 3))), (K(t, (7.5, 0), (8.4, -24), (9.6, -8), (10.1, 0)), K(t, (7.5, 0), (8.4, -18), (9.7, 14), (10.1, 0)), fr), fs, 7.25 <= t < 10.26)
    N = len(petals)
    for i, (o, c, am) in enumerate(petals):
        d = 7.25+.022*i; e = K(t, (d, 0), (d+.85, 1, 'o')); lift = K(t, (d, 0), (d+.35, 1), (d+.85, 0)); x0, y0, _ = onph(POS['wheel'][0], POS['wheel'][1]+(POS['wheel'][2]-POS['wheel'][1])*i/(N-1)) if t < 8.3 else (0, 0, 0); b = -.24*K(t, (d+.5, 0), (d+1.1, 1))
        o.location = (x0*(1-e)+c[0]*e, (y0+1.6)*(1-e)+c[1]*e, .4*(1-e)+c[2]*e+1.8*lift); o.scale = (max(.02, .10+.90*e),)*3; o.rotation_euler = (sin(am)*b, -cos(am)*b, 0); g = K(t, (8.45+i*.038, 0), (8.62+i*.038, 1)); o.color = (g, g, g, 1); ANIM[o.name] = o
    put(core, None, None, K(t, (8.1, .01), (8.6, 1, 'b')), 8.1 <= t < 10.26)
    # 5 back through the years
    put(goldwall, (0, 0, K(t, (9.95, 14), (10.42, 42, 'i'))), (K(t, (9.95, 34), (10.42, 20)), K(t, (9.95, 30), (10.42, 60)), 0), 1, 9.95 <= t < 10.42)
    for i, g in enumerate(plates):
        u = (t-10.2)/3.3; z = -44+i*-7+u*100; side = -1 if i % 2 else 1; near = max(0, min(1, (z+26)/26)); near = near*near*(3-2*near); put(g, (side*(1.4+4.7*near), (.9 if i % 4 < 2 else -4.6)*(1-.35*near), z), (0, -side*(6+24*near), side*2), 1, 10.2 <= t < 13.9 and z < 30)
    # 6 the voice itself, drawn from the recording that is heard; then a ring, then one ball
    lv = LV[max(0, min(len(LV)-1, int(t*30)))]; n = len(bars); w = K(t, (13.75, 0), (14.15, 1)); v = K(t, (14.1, 0), (14.42, 1))
    for i, o in enumerate(bars):
        a = 2*pi*i/n-pi/2+w*1.2; h = (.3+2.1*LV[max(0, min(len(LV)-1, int(t*30)-abs(i-12)))]*(.45+.55*cos((i-12)/12*pi/2)))*K(t, (12.5+abs(i-12)*.02, 0), (12.9+abs(i-12)*.02, 1, 'b')); x, y = (i-12)*.36, -3.4; q = 1.0*(1-v)
        put(o, (x*(1-w)+cos(a)*q*w, y*(1-w)+(-3.4+sin(a)*q)*w, 2.6), (0, 0, w*math.degrees(a-pi/2)), (1, max(.02, h*(1-w)+.9*w*(1-v)), 1), 12.5 <= t < 14.42)
    m = K(t, (16.0, 0), (16.45, 1)); SK.value = m; br = .10*lv*(1-m)+.05*sin(t*9)*(1-m)*(t > 14.5); px, py, pz = onph(*POS['pill'], 1.2)
    put(mic, K(t, (14.15, (0, -3.4, 2.6)), (14.9, (0, -5.4, 3.4)), (15.9, (0, -5.4, 3.4)), (16.45, (0, -5.8, 4)), (16.6, (0, -5.8, 4)), (17.0, (px, py, pz), 'i')), (0, K(t, (16.0, 0), (16.5, -24), (17.0, 30)), K(t, (16.4, 0), (16.7, 6), (17.1, 0))), K(t, (14.15, .05), (14.5, .74, 'b'), (15.9, .74), (16.45, .92), (16.6, .92), (17.0, .10, 'i'))*(1+br), 14.15 <= t < 17.0)
    put(heart_, None, None, K(t, (15.85, 1+.5*lv), (16.2, .01)), 14.3 <= t < 16.2)
    ORB[1].default_value = lin('#FFDFA6') if t < 15.9 else (*K(t, (15.9, lin('#FFDFA6')[:3]), (16.4, lin('#4F86FF')[:3])), 1); put(stand, None, None, K(t, (16.15, .01), (16.6, 1, 'b')), 16.15 <= t < 17.0)
    # 8 the pill gives three; then they lie down on the lines
    HL = POS['lines']
    for i, g in enumerate(pill):
        y = 1.5-2.5*i; d = 18.6+.1*i; lx, lyy, _ = onph(.5, HL[i]); hid = 22.05+.16*i
        p = K(t, (18.45, (px, py, pz)), (18.85, (px, -3.2, 5), 'o'), (d+.75, (2.0*MI, y, 3.2), 'o'), (20.9, (1.9*MI, y-.1, 3.2)), (21.45, (0, lyy, 1.5)), (hid, (0, lyy, 1.5)), (hid+.4, (9.5 if not AR else -9.5, lyy, 3), 'i'))
        put(g, p, K(t, (18.6, (0, 0, 0)), (d+.75, (-4, -14*MI, 0)), (20.9, (-4, -10*MI, 0)), (21.45, (0, 0, 0))), K(t, (18.45, (.3, .3, .3)), (18.85, (.9, .8, .8), 'o'), (20.9, (.94, .94, .94)), (21.45, (1.16, .44, .5))), 18.45 <= t < hid+.4)
        q = K(t, (21.0, 1), (21.25, .0)); pill_l[i].scale = (max(.001, q*K(t, (d+.35, 0), (d+.75, 1, 'b'))),)*3; ANIM[pill_l[i].name] = pill_l[i]
    sw = (1 if not AR else -1); put(page, (sw*K(t, (22.62, 24), (23.02, 0, 'l'), (23.42, -26, 'l')), 0, 9), (0, sw*K(t, (22.62, -38), (23.02, 0), (23.42, 34)), 0), 1, 22.62 <= t < 23.42)
    SY = -6.0   # the switch stands under the phone, off the page
    # 10 five pages, one reader's choice
    for i, g in enumerate(fans[:4]):
        k = (-2, -1, 1, 2)[i]; u = K(t, (23.1+.05*abs(k), 0), (23.85+.05*abs(k), 1, 'b')); u *= K(t, (25.0, 1), (25.45, 0)); put(g, (k*2.5*u, Y(.76)-.45*k*k*u, .6-1.5*abs(k)), (0, 0, -k*8.5*u), .76, 23.02 <= t < 25.45)
    put(fans[4], K(t, (28.2, (11 if not AR else -11, -6.5, -4)), (29.0, (3.9 if not AR else -3.9, -5.6, -5), 'o'), (31.0, (3.7 if not AR else -3.7, -5.6, -5)), (31.7, (13 if not AR else -13, -12, -6), 'i')), (0, -16 if not AR else 16, -5 if not AR else 5), 1.15, 28.2 <= t < 31.7)
    for i, o in enumerate(beads):
        d = 23.75+.05*i; x = (i-3.5)*1.13; put(o, K(t, (d, (x, -11, 1.4)), (d+.5, (x, -6.0, 1.4), 'b'), (24.95, (x, -6.0, 1.4)), (25.4, (-1.45, SY, 1.8))), (0, 0, 0), K(t, (25.1, 1), (25.45, .9)), d <= t < 25.42)
    lit = K(t, (26.62, 0), (26.9, 1)); put(switch, (0, SY, 1.0), (K(t, (25.3, -40), (25.8, -4)), K(t, (25.3, 30), (27.3, -4)), 0), K(t, (25.25, .05), (25.65, 1, 'b'), (27.5, 1), (27.9, .01, 'i')), 25.25 <= t < 27.9); TRACK[1].default_value = (*K(t, (26.6, lin('#F3ECE2')[:3]), (26.95, lin('#3D74F2')[:3])), 1)
    kx = -1.45+2.9*lit; put(knob, (kx, SY, 1.7), None, K(t, (25.35, .3), (25.6, 1, 'b'), (27.5, 1), (27.9, .01, 'i')), 25.35 <= t < 27.9)
    ap = K(t, (25.55, (-9, -14, 24)), (26.15, (3.6, 2.6, 13), 's'), (26.6, (-1.45, SY, 3.0))) if t < 26.6 else K(t, (26.62, (-1.45, SY, 3.0)), (26.9, (1.45, SY, 3.0)), (27.3, (1.45, SY, 3.0)), (27.62, (-5.6, -4.6, 4.5)), (28.1, (13, POS['line']+1.2, 8), 'i'))
    put(plane, ap, K(t, (25.55, (-35, 30, -60)), (26.15, (-25, -35, 40)), (26.6, (0, 0, -45 if not AR else 45)), (27.3, (0, 0, -45 if not AR else 45)), (27.62, (-20, 20, -60)), (28.1, (-10, 25, -95))), K(t, (25.55, 2.6), (26.15, 1.5), (26.6, .62), (27.3, .62), (27.62, 1.0), (28.1, 1.3)), 25.55 <= t < 28.1)
    # 12 the ribbon
    rc.bevel_factor_end = K(t, (27.45, .01), (28.15, POS['ru1'], 's'), (31.0, POS['ru1']), (31.95, 1.0)); rc.bevel_factor_start = K(t, (27.7, 0), (28.5, POS['ru0']), (31.05, POS['ru0']), (32.0, POS['rz'])); rc.bevel_depth = K(t, (28, .07), (31.1, .07), (31.95, .26)); put(ribbon, on=27.45 <= t < 32.05)
    # 13 nothing to pay
    spin = K(t, (31.7, 50), (32.5, -14, 'o'), (33.5, 10)); z2 = K(t, (33.5, 0), (34.15, 1))
    put(zero, (ZX*(1-z2), ZY*(1-z2)+(-1.9)*z2, 2.2*z2), (K(t, (33.5, 0), (33.85, 62), (34.2, 0)), spin*(1-z2), 0), (K(t, (31.72, .9), (32.2, .84, 'b'))*(1-z2)+.46*z2, K(t, (31.72, .9), (32.2, .84, 'b'))*(1-z2)+.305*z2, K(t, (31.72, .25), (32.2, 1, 'b'))*(1-z2)+.3*z2), 31.72 <= t < 34.25)
    put(dollar, K(t, (31.95, (-3.1, 9, 3)), (32.45, (-2.75, .3, 0), 'b'), (33.5, (-2.75, .3, 0)), (34.0, (-12, .4, -3), 'i')), (0, K(t, (31.95, -60), (32.6, 14, 'o'), (33.5, -6)), 0), .84, 31.95 <= t < 34.0)
    # 14 the invitation
    ez = K(t, (33.7, (0, -18, -2)), (34.3, (0, -1.0, 0), 'o'), (35.1, (0, -1.0, 0)), (35.55, (0, -19, -4), 'i')); put(env, ez, (K(t, (33.7, -40), (34.35, -6, 'o')), K(t, (33.7, 0), (34.9, 5)), 0), 1, 33.7 <= t < 35.55)
    fo = K(t, (34.55, 0), (34.98, -176)); put(flap, None, (fo, 0, 0))
    for x in kin(flap): x.hide_render = not 33.7 <= t < 35.55
    put(seal, K(t, (34.1, (0, -1.9, .55)), (34.42, (0, -1.9, .55)), (34.75, (0, 1.5, 7)), (35.15, (0, 9, 26), 'i')), (K(t, (34.42, -6), (34.75, 20), (35.1, 60)), K(t, (34.42, 5), (35.1, 200, 'i')), 0), 1, 34.15 <= t < 35.15)
    put(card, K(t, (34.72, (0, -1.1, .15)), (35.15, (0, 3.2, .4)), (35.45, (0, -.4, 4))), (K(t, (34.9, -6), (35.45, 0)), K(t, (34.9, 5), (35.45, 0)), 0), K(t, (35.15, 1), (35.5, 1.05)), 34.74 <= t < 35.42)
    on = 35.34 <= t < 37.25; put(cal, K(t, (35.34, (0, -.4, 3.6)), (35.8, (0, -.5, 0)), (36.75, (0, -.5, 0)), (37.25, (0, 1, -16), 'i')), (K(t, (35.34, 0), (35.8, -9), (36.75, -5)), K(t, (35.34, 0), (35.8, 15), (36.7, -7), (37.2, 0)), 0), K(t, (35.34, .9), (35.7, 1, 'b')), on)
    for i, g in enumerate(leaves):
        d = (35.62, 35.80, 35.98, 36.18, 99)[i]; u = K(t, (d, 0), (d+(.34 if i < 3 else .42), -345)); put(g, None, (u, 0, 0))
        for x in kin(g): x.hide_render = not (on and (i == 4 or t < d+.42) and (i < 2 or t > (35.62, 35.8, 35.98)[i-2]))
    # 15 the seventh
    put(seven, (0, K(t, (36.85, -.9), (37.6, 5.05, 'o')), K(t, (36.85, 1.2), (37.15, 7), (37.9, 0, 'o'))), (K(t, (36.85, -8), (37.9, -3)), K(t, (36.85, -40), (37.9, 2, 'o'), (43.6, -11, 'l')), 0), K(t, (36.85, .25), (37.7, .66, 'o')), 36.85 <= t)
    put(end, (0, K(t, (39.4, -12), (40.0, -3.93, 'o')), 1), (0, K(t, (39.4, -70), (40.2, 0, 'o')), 0), .56, 39.4 <= t)

# ---------------------------------------------------------------- draw
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 12; cy.transmission_bounces = 12; cy.glossy_bounces = 4; cy.diffuse_bounces = 1; cy.transparent_max_bounces = 16; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.blur_glossy = .5
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = SCALE; sc.render.fps = FPS; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
os.makedirs('out', exist_ok=True)
def still(n):
    p = scr(n)
    if os.path.exists(p): SCR.filepath = p; SCR.reload()
    sc.render.filepath = f'{os.getcwd()}/out/{LANG}-{n:04d}.jpg'; bpy.ops.render.render(write_still=True)
if STEP > 1:
    for n in range(F0, F1, STEP): state(n/FPS); still(n)
else:
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    for n in range(F0-1, F1+1):
        state(n/FPS)
        for o in ANIM.values():
            for p in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(p, frame=n)
            if o.type == 'CURVE' and o in [q[0] for q in petals]: o.keyframe_insert('color', frame=n)
        for o in bpy.data.objects:
            if o.type not in ('EMPTY', 'LIGHT', 'CAMERA'): o.keyframe_insert('hide_render', frame=n)
        for s, p in VAL: s.keyframe_insert(p, frame=n)
    for n in range(F0, F1): sc.frame_set(n); still(n)
