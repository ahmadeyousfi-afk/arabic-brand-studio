"""Rainy orange street at dusk; ten voice-reactive props, one per skill layer; a glowing spark waits at the end.
blender -b -P street.py -- still SEC | anim [f0 f1]   (env: RX RY SAMPLES)"""
import bpy, bmesh, math, json, sys, os, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]; mode = args[0]
FPS, TOT = 24, 33.0
T = [7.66, 9.30, 11.68, 12.88, 14.36, 16.62, 18.68, 19.62, 20.78, 22.06]
ENV = json.load(open(os.path.join(HERE, 'env.json'))); env = lambda f: ENV[min(f - 1, len(ENV) - 1)]
ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
def pop(t):  # overshoot scale-in
    if t <= 0: return 0.0
    if t >= 1: return 1.0
    return 1 - (1 - t) ** 3 + math.sin(t * math.pi) * .12 * (1 - t)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = int(TOT * FPS); sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RX', 720)), int(os.environ.get('RY', 1280))
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', 16))
for k, v in (('use_raytracing', True), ('ray_tracing_method', 'SCREEN')):
    try: setattr(sc.eevee, k, v)
    except Exception as e: print('EEVEE opt', k, e)
try: sc.eevee.shadow_pool_size = '1024'
except Exception as e: print('pool', e)
try: sc.eevee.use_shadows = True; sc.eevee.volumetric_tile_size = '2'; sc.eevee.volumetric_samples = 48; sc.eevee.volumetric_end = 140
except Exception as e: print('vol opt', e)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.2
# ---- world
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); cr = nt.nodes.new('ShaderNodeValToRGB')
bgn = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
mr.inputs[1].default_value = -.1; mr.inputs[2].default_value = .9
nt.links.new(tc.outputs['Object'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bgn.inputs[0]); nt.links.new(bgn.outputs[0], out.inputs[0])
cr.color_ramp.elements[0].position = 0; cr.color_ramp.elements[0].color = (1, .42, .08, 1)
cr.color_ramp.elements[1].position = 1; cr.color_ramp.elements[1].color = (.22, .05, .05, 1); bgn.inputs[1].default_value = 1.0
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 6; sun.color = (1, .55, .25); sun.angle = math.radians(3)
so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(-84), 0, math.radians(8))
# ---- helpers
def mat(name, rgb, rough=.6, em=None, es=0, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if em: p.inputs['Emission Color'].default_value = (*em, 1); p.inputs['Emission Strength'].default_value = es
    return m
def box(name, sx, sy, sz, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def obj(kind, name, loc, m, parent=None, **kw):
    if kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(radius=kw.get('r', 1), segments=24, ring_count=12)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(radius=kw.get('r', 1), depth=kw.get('d', 1), vertices=32)
    elif kind == 'tor': bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('R', 1), minor_radius=kw.get('r', .1), major_segments=48, minor_segments=12)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def mbox(name, w, d, h, loc, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; me.materials.append(m); return o
def empty(name, loc):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; return e
# window shader (rect windows, random lit, side faces only)
winval = []
def facade(name, base, glow=(1, .52, .18)):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']
    p.inputs[0].default_value = (*base, 1); p.inputs['Roughness'].default_value = .55
    tcn = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tcn.outputs['Object'], sx.inputs[0])
    def M(op, a, b=None):
        x = n.new('ShaderNodeMath'); x.operation = op
        (l.new(a, x.inputs[0]) if not isinstance(a, (int, float)) else setattr(x.inputs[0], 'default_value', a))
        if b is not None: (l.new(b, x.inputs[1]) if not isinstance(b, (int, float)) else setattr(x.inputs[1], 'default_value', b))
        return x
    hh = M('ADD', sx.outputs['X'], sx.outputs['Y'])
    hf = M('FRACT', M('MULTIPLY', hh.outputs[0], .42).outputs[0]); zf = M('FRACT', M('MULTIPLY', sx.outputs['Z'], .26).outputs[0])
    mh = M('LESS_THAN', hf.outputs[0], .55); mz = M('LESS_THAN', zf.outputs[0], .6)
    cell = n.new('ShaderNodeCombineXYZ')
    l.new(M('FLOOR', M('MULTIPLY', hh.outputs[0], .42).outputs[0]).outputs[0], cell.inputs['X'])
    l.new(M('FLOOR', M('MULTIPLY', sx.outputs['Z'], .26).outputs[0]).outputs[0], cell.inputs['Z'])
    cell.inputs['Y'].default_value = float(random.randint(0, 50))
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; l.new(cell.outputs[0], wn.inputs['Vector'])
    rnd = M('GREATER_THAN', wn.outputs['Value'], .42)
    ng = n.new('ShaderNodeNewGeometry'); gz = n.new('ShaderNodeSeparateXYZ'); l.new(ng.outputs['Normal'], gz.inputs[0])
    side = M('LESS_THAN', M('ABSOLUTE', gz.outputs['Z']).outputs[0], .3)
    win = M('MULTIPLY', M('MULTIPLY', mh.outputs[0], mz.outputs[0]).outputs[0], M('MULTIPLY', rnd.outputs[0], side.outputs[0]).outputs[0])
    wv = n.new('ShaderNodeValue'); winval.append(wv); fin = M('MULTIPLY', win.outputs[0], wv.outputs[0])
    p.inputs['Emission Color'].default_value = (*glow, 1); l.new(fin.outputs[0], p.inputs['Emission Strength'])
    return m
random.seed(4)
FM = [facade(f'f{i}', c) for i, c in enumerate([(.30, .11, .05), (.22, .08, .04), (.38, .15, .07), (.16, .06, .04)])]
dark = mat('dark', (.03, .02, .02), .5); trim = mat('trim', (.10, .06, .04), .7)
# ---- street
road = mat('road', (.03, .025, .025), .08); rd = box('road', 11, 260, .1, (0, 70, -.05), road)
walk = mat('walk', (.12, .07, .05), .5)
for sx in (-1, 1): box('walk', 3.2, 260, .25, (sx * 7.1, 70, .12), walk)
paint = mat('paint', (.9, .8, .6), .3, (1, .8, .5), .5)
for k in range(40): box('dash', .18, 2.4, .02, (0, -20 + k * 5, .005), paint)
# buildings
bldgs = []
for side in (-1, 1):
    y = -35
    while y < 135:
        d = random.uniform(6, 9); h = random.uniform(14, 30); wd = random.uniform(7, 11)
        o = mbox('bld', wd, d, h, (side * (8.7 + wd / 2), y + d / 2, h / 2), random.choice(FM)); bldgs.append(o)
        # shopfront band glowing
        sh = mat('shop', (.05, .03, .02), .4, random.choice([(1, .7, .3), (1, .45, .15), (1, .9, .6)]), random.uniform(1.0, 2.0))
        box('shop', .15, d * .85, 2.6, (side * 8.75, y + d / 2, 1.5), sh)
        for fl in range(2, int(h // 4)):          # balconies
            if random.random() < .5: box('bal', 1.1, d * .6, .12, (side * 8.2, y + d / 2, fl * 3.6), trim)
        if random.random() < .6: box('roof', wd * .5, d * .5, 2.2, (side * (8.7 + wd / 2), y + d / 2, h + 1.1), trim)
        y += d + random.uniform(0, .3)
# lamps + poles + wires
lamps = []
lm = mat('lamphead', (1, .8, .5), .3, (1, .62, .22), 30)
poles = []
for k in range(14):
    side = -1 if k % 2 == 0 else 1; y = -14 + k * 10.5; x = side * 5.5
    box('pole', .14, .14, 8, (x, y, 4), dark); box('arm', 1.6, .1, .1, (x - side * .8, y, 7.9), dark)
    hd = obj('sph', 'head', (x - side * 1.5, y, 7.8), lm, r=.28)
    L = bpy.data.lights.new('l', 'POINT'); L.energy = 0; L.color = (1, .6, .25); L.shadow_soft_size = .3
    lo = bpy.data.objects.new('l', L); bpy.context.collection.objects.link(lo); lo.location = hd.location - Vector((0, 0, .4)); lamps.append((L, hd))
    poles.append((x, y))
for i in range(len(poles) - 1):
    for dz in (7.2, 6.6, 6.0):
        (x0, y0), (x1, y1) = poles[i], poles[i + 1]
        cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .02
        sp_ = cu.splines.new('POLY'); sp_.points.add(10)
        for j in range(11):
            u = j / 10; sag = 4 * u * (1 - u) * .9
            sp_.points[j].co = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, dz - sag, 1)
        co = bpy.data.objects.new('wire', cu); bpy.context.collection.objects.link(co); cu.materials.append(dark)
# parked cars
for k in range(10):
    side = -1 if k % 2 else 1; y = random.uniform(-10, 120); x = side * 4.4
    body = mat('car', random.choice([(.4, .12, .05), (.12, .12, .13), (.55, .35, .15)]), .25, None, 0, .6)
    b = box('car', 1.8, 4.2, .8, (x, y, .7), body); box('cab', 1.5, 2.2, .7, (x, y - .2, 1.35), body)
    box('tail', 1.5, .05, .2, (x, y - 2.12, .8), mat('tl', (1, .1, .05), .3, (1, .1, .05), 12))
# ---- rain (streaks)
rain_m = mat('rain', (1, .8, .6), .3, (1, .75, .5), 3.5); rain = []
rr = random.Random(9)
for i in range(420):
    bpy.ops.mesh.primitive_cylinder_add(radius=.012, depth=.9, vertices=6); r = bpy.context.active_object; r.data.materials.append(rain_m)
    rain.append((r, rr.uniform(-7, 7), rr.uniform(-6, 130), rr.uniform(0, 1), rr.uniform(.8, 1.3)))
# ---- fog volume
bpy.ops.mesh.primitive_cube_add(size=1); fog = bpy.context.active_object; fog.scale = (34, 190, 24); fog.location = (0, 60, 10); fog.name = 'fog'
fm = bpy.data.materials.new('fog'); fm.use_nodes = True; fn = fm.node_tree.nodes; fn.clear()
vs = fn.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value = (1, .62, .3, 1); vs.inputs['Density'].default_value = 0.0; vs.inputs['Anisotropy'].default_value = .55
fo = fn.new('ShaderNodeOutputMaterial'); fm.node_tree.links.new(vs.outputs[0], fo.inputs['Volume']); fog.data.materials.append(fm); fog.display_type = 'WIRE'
# ---- spark
spark = empty('spark', (0, 96, 12)); sm = mat('spark', (1, .30, .07), .4, (1, .24, .04), .6)
rays = []; rnd = random.Random(5)
for k in range(14):
    ang = k / 14 * 2 * math.pi; L = (1.0 if k % 2 == 0 else .72) * rnd.uniform(.9, 1.08)
    r = obj('sph', 'ray', (0, 0, 0), sm, spark, r=1); r.rotation_euler = (0, math.pi / 2 - ang, 0); rays.append((r, ang, L))
core = obj('sph', 'core', (0, 0, 0), sm, spark, r=.9)
SPK = 5.2
# ---- props (one per layer)
PX = lambda i: (-3.0 if i % 2 == 0 else 3.0); PY = lambda i: 10 + 8.2 * i
glowc = lambda i: [(1, .36, .08), (1, .3, .06), (1, .5, .16), (1, .4, .1), (1, .34, .08), (1, .55, .2), (1, .38, .1), (.5, .9, .35), (1, .45, .14), (1, .32, .07)][i]
PM = [mat(f'pm{i}', (.25, .08, .02), .35, glowc(i), 1.0) for i in range(10)]
props = []
def prop_root(i): return empty(f'prop{i}', (PX(i), PY(i), 0))
# 1 reels
P = prop_root(0); reels = [obj('tor', 'reel', (0, 0, 2.6 + 0 * j), PM[0], P, R=1.3, r=.16) for j in range(2)]
reels[0].location = (-.8, 0, 2.2); reels[1].location = (1.0, 0, 3.6)
for rl in reels:
    rl.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(6): a = k * math.pi / 3; obj('sph', 'hole', (math.cos(a) * .7, 0, math.sin(a) * .7), dark, rl, r=.2).scale = (1, .3, 1)
props.append(P)
# 2 equalizer bars
P = prop_root(1); bars = [box('bar', .34, .34, 1, ((k - 6.5) * .5, 0, 0), PM[1], P) for k in range(14)]
props.append(P)
# 3 frames
P = prop_root(2); frames = []
for k in range(3):
    f_ = box('fr', 1.7, .1, 2.2, (0, 0, 0), trim, P); box('img', 1.5, .12, 2.0, (0, 0, 0), PM[2], f_); frames.append(f_)
props.append(P)
# 4 cube + ring
P = prop_root(3); cubes = [box('c', .8, .8, .8, (0, 0, 0), PM[3], P) for _ in range(27)]; ring = obj('tor', 'ring', (0, 0, 3), PM[3], P, R=2.3, r=.07)
props.append(P)
# 5 UI panels
P = prop_root(4); panels = [box('ui', 2.6, .15, 1.2 - .0 * k, (0, 0, 1.4 + k * 1.5), PM[4], P) for k in range(3)]
arrows = [box('ar', .5, .12, .12, (0, 0, 0), PM[4], P) for _ in range(4)]
props.append(P)
# 6 QR + coins
P = prop_root(5); qr = []
qrr = random.Random(2)
for ix in range(9):
    for iy in range(9):
        fin_ = (ix < 3 and iy < 3) or (ix > 5 and iy < 3) or (ix < 3 and iy > 5)
        if fin_ or qrr.random() < .5: qr.append(box('q', .26, .26, .26, ((ix - 4) * .3, 0, 3 + (iy - 4) * .3), PM[5], P))
coins = [obj('cyl', 'coin', (1.8, 0, .2 + k * .16), PM[5], P, r=.45, d=.12) for k in range(6)]
props.append(P)
# 7 agents
P = prop_root(6); node = obj('sph', 'node', (0, 0, 3), PM[6], P, r=.55); agents = [obj('sph', 'ag', (0, 0, 3), PM[6], P, r=.22) for _ in range(8)]
props.append(P)
# 8 cost gauge
P = prop_root(7); tube = obj('cyl', 'tube', (0, 0, 2.2), trim, P, r=.55, d=4.4); tube.scale = (1, 1, 1)
liq = obj('cyl', 'liq', (0, 0, 2.2), PM[7], P, r=.48, d=4.2)
props.append(P)
# 9 sound rings
P = prop_root(8); srings = [obj('tor', 'sr', (0, 0, 3), PM[8], P, R=1, r=.05) for _ in range(6)]; spk = obj('sph', 'spk', (0, 0, 3), PM[8], P, r=.5)
props.append(P)
# 10 shield + dome
P = prop_root(9); shield = obj('sph', 'sh', (0, 0, 3), PM[9], P, r=1.4); shield.scale = (1, .25, 1.25)
key = box('key', .3, .3, .7, (0, -.35, 2.8), dark, P); keyc = obj('cyl', 'kc', (0, -.36, 3.3), dark, P, r=.28, d=.1); keyc.rotation_euler = (math.pi / 2, 0, 0)
dome_m = mat('dome', (1, .5, .2), .2, (1, .5, .2), .6); dome_m.blend_method = 'BLEND'
dome_m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .10
dome = obj('sph', 'dome', (0, 60, 0), dome_m, None, r=1); dome.scale = (0.01,) * 3
props.append(P)
# camera
cam_d = bpy.data.cameras.new('c'); cam_d.sensor_fit = 'HORIZONTAL'; cam = bpy.data.objects.new('cam', cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
tgt = empty('tgt', (0, 60, 6)); tco = cam.constraints.new('TRACK_TO'); tco.target = tgt; tco.track_axis = 'TRACK_NEGATIVE_Z'; tco.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.8
# camera y keyframes (time -> y)
CK = [(0, 40.0), (5.5, 40.0)] + [(T[i], PY(i) - 13.0) for i in range(10)] + [(26, PY(9) - 11), (33, PY(9) - 8)]
def cam_y(t):
    for (t0, y0), (t1, y1) in zip(CK, CK[1:]):
        if t0 <= t <= t1: return y0 + (y1 - y0) * ss((t - t0) / max(t1 - t0, 1e-6))
    return CK[-1][1]
state = {}
def frame(f):
    t = f / FPS; e = env(f)
    for wv in winval: wv.outputs[0].default_value = 1.7 * ss((t - T[4]) / 1.5)
    for L, hd in lamps: L.energy = 900 * ss((t - T[5]) / .8) * (.85 + .15 * math.sin(t * 7 + hd.location.y))
    lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 30 * ss((t - T[5]) / .8)
    vs.inputs['Density'].default_value = .012 * ss((t - T[6]) / 2.0)
    sun.energy = 5 + 4 * ss((t - T[7]) / 2.0)
    kr = ss((t - T[7]) / 1.0)
    for r, ex, ey, ph, sp_ in rain:
        life = (t * .85 * sp_ + ph) % 1.0; r.location = (ex + life * -2.0, ey, 9.5 - life * 10); r.rotation_euler = (0, math.radians(12), 0); r.scale = (kr, kr, kr)
    # spark
    spark.location = (0, 96, 12 + math.sin(t * 1.4) * .5); spark.rotation_euler = (0, t * .28, 0)
    sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .45 + .8 * e + 1.1 * ss((t - T[9]) / 1.2)
    big = 1 + .5 * ss((t - T[9]) / 1.5)
    for k, (r, ang, L) in enumerate(rays):
        reach = L * SPK * big * (1 + .17 * e * (1 + .5 * math.sin(k * 1.7 + t * 9)) + .05 * math.sin(t * 2 + k))
        r.scale = (.62, .62, reach); r.location = (math.cos(ang) * reach, 0, math.sin(ang) * reach)
    core.scale = (SPK / 5.0 * (1 + .12 * e),) * 3
    # props: reveal + react
    for i, P in enumerate(props):
        k = pop((t - T[i] + .2) / .7); P.scale = (max(k, .001),) * 3
        P.rotation_euler[2] = math.radians(18 if i % 2 == 0 else -18) * (1 - k)
        pe = ss((t - T[i]) / .5); g = PM[i].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        g.default_value = (.35 + 1.1 * e * pe) * (1 if k > 0 else 0)
    # 1 reels
    for j, rl in enumerate(reels): rl.rotation_euler = (math.pi / 2, t * (1.2 + 5 * e) * (1 if j == 0 else -1), 0)
    # 2 bars
    for k_, b in enumerate(bars):
        hgt = .35 + 3.2 * e * (.5 + .5 * math.sin(k_ * 1.3 + t * 8)) + .25 * math.sin(t * 3 + k_); b.scale = (.34, .34, max(hgt, .05)); b.location = ((k_ - 6.5) * .5, 0, hgt / 2)
    # 3 frames
    for k_, f_ in enumerate(frames):
        f_.location = ((k_ - 1) * 2.0, 0, 2.6 + .25 * math.sin(t * 1.5 + k_ * 2)); f_.rotation_euler = (0, 0, math.radians((k_ - 1) * -14 + 5 * math.sin(t + k_)))
    # 4 cube/ring
    sp3 = 1 + 1.6 * e
    for n_, c in enumerate(cubes):
        ix, iy, iz = n_ % 3 - 1, (n_ // 3) % 3 - 1, n_ // 9 - 1; c.location = (ix * .9 * sp3, iy * .9 * sp3, 3 + iz * .9 * sp3); c.rotation_euler = (t * .6, t * .4, 0); c.scale = (.5,) * 3
    ring.rotation_euler = (math.radians(70), t * .9, 0)
    # 5 UI panels + rtl arrows (move right -> left)
    for k_, p_ in enumerate(panels):
        slide = 1 - ss((t - T[4] - k_ * .25) / .6); p_.location = (slide * 6 + math.sin(t + k_) * .1, 0, 1.2 + k_ * 1.5); p_.scale = (2.6 - k_ * .3, .15, 1.0)
    for k_, a_ in enumerate(arrows):
        u = ((t * .5 + k_ / 4) % 1.0); a_.location = (3 - u * 6, -.3, .4); a_.scale = (.5 * (1 - abs(u - .5) * 1.4), .12, .12)
    # 6 QR + coins
    P6 = props[5]
    for q in qr: q.rotation_euler = (0, 0, math.sin(t * .8) * .25)
    for k_, c in enumerate(coins): c.location = (1.8 + (1.2 if False else 0), 0, .2 + k_ * .16 + max(0, math.sin(t * 5 + k_ * .8)) * .5 * e); c.rotation_euler = (0, 0, t)
    # 7 agents orbit
    for k_, a_ in enumerate(agents):
        ang = t * (.8 + k_ * .07) + k_ * .785; rr_ = 1.6 + .6 * (k_ % 3) + .5 * e; a_.location = (math.cos(ang) * rr_, math.sin(ang) * rr_ * .45, 3 + math.sin(ang * 1.3) * .4)
    node.scale = (1 + .2 * e,) * 3
    # 8 cost gauge drop
    lv = 1 - .82 * ss((t - T[7] - .4) / 3.0); liq.scale = (1, 1, max(lv, .02)); liq.location = (0, 0, 2.2 - 2.1 * (1 - lv))
    # 9 sound rings
    for k_, s_ in enumerate(srings):
        u = ((t * .9 + k_ / 6) % 1.0); s_.scale = (.4 + u * 3.2 * (.6 + e), .4 + u * 3.2 * (.6 + e), .4 + u * 3.2 * (.6 + e)); s_.rotation_euler = (math.pi / 2, 0, 0)
    spk.scale = (1 + .35 * e,) * 3
    # 10 shield + dome
    shield.rotation_euler = (0, 0, math.sin(t * 1.2) * .25)
    dsz = 70 * ss((t - T[9] - .3) / 2.2); dome.scale = (max(dsz, .01),) * 3; dome.location = (0, PY(9) + 30, 0)
    # camera
    cy = cam_y(t); k_ = ss((t - 5.4) / 2.6)
    cam.location = (math.sin(t * .35) * .7, cy, 1.9 + 3.2 * ss((t - 26) / 4) + .08 * math.sin(t * 1.7))
    tgt.location = (0, cy + 40 + 20 * (1 - k_) * 0, 4.8 + 2.5 * (1 - k_) + 2.0 * ss((t - 26) / 4)); tgt.location.y = cy + 26 + (96 - 26 - cy + 40) * (1 - k_) * 0.0
    if t < 8: tgt.location = Vector((0, 96, 12)).lerp(Vector((0, cy + 26, 4.6)), k_)
    cam_d.lens = 150 + (24 - 150) * k_; cam_d.dof.focus_distance = max(abs(96 - cy) * (1 - k_) + 14 * k_, 2); cam_d.dof.use_dof = t < 8.5
def handler(scn, *a): frame(scn.frame_current)
if mode == 'stills':
    for tt in args[1].split(','):
        f = int(float(tt) * FPS) + 1; sc.frame_set(f); frame(f); sc.render.filepath = os.path.join(HERE, f'st_{tt}.png'); bpy.ops.render.render(write_still=True)
elif mode == 'still':
    f = int(float(args[1]) * FPS) + 1; sc.frame_set(f); frame(f)
    sc.render.filepath = os.path.join(HERE, f'st_{args[1]}.png'); bpy.ops.render.render(write_still=True)
else:
    f0 = int(args[1]) if len(args) > 1 else 1; f1 = int(args[2]) if len(args) > 2 else sc.frame_end
    sc.frame_start, sc.frame_end = f0, f1; bpy.app.handlers.frame_change_pre.append(handler)
    PL = os.environ.get('PLATE_DIR', os.path.join(HERE, 'plate')); os.makedirs(PL, exist_ok=True); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = PL + '/p_'
    bpy.ops.render.render(animation=True)
