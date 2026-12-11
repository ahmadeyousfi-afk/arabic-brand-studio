"""Orange city built in 8 stages synced to the voice; a glowing spark mascot pulses with speech.
blender -b -P city.py -- still SEC | anim [f0 f1]"""
import bpy, bmesh, math, json, sys, os, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]; mode = args[0]
FPS, TOT = 24, 29.0
T = [8.18, 9.90, 12.60, 13.86, 15.06, 17.50, 19.62, 20.88]
ENV = json.load(open(os.path.join(HERE, 'env.json'))); env = lambda f: ENV[min(f - 1, len(ENV) - 1)]
ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
def ease(t):
    if t <= 0: return 0
    if t >= 1: return 1
    return 1 - (1 - t) ** 3 + math.sin(t * math.pi) * .04 * (1 - t)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = int(TOT * FPS)
RX, RY = (int(os.environ.get('RX', 1080)), int(os.environ.get('RY', 1920)))
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', 16))
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.25
try: sc.eevee.use_volumetric_shadows = False
except Exception: pass
# ---------- world: orange gradient sky + animated haze ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
bgn = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Object'], sp.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.15; mr.inputs[2].default_value = .85
nt.links.new(sp.outputs['Z'], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0])
cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = (1.0, .34, .04, 1)
cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (.30, .03, .03, 1)
nt.links.new(cr.outputs[0], bgn.inputs[0]); bgn.inputs[1].default_value = .9
nt.links.new(bgn.outputs[0], out.inputs[0])
vs = nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value = (1, .55, .25, 1); vs.inputs['Density'].default_value = 0.0

sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .68, .4); sun.angle = math.radians(5)
so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(68), math.radians(8), math.radians(-60))
# ---------- materials ----------
def mat(name, rgb, rough=.7, emis=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = rough
    if emis: p.inputs['Emission Color'].default_value = (*emis, 1); p.inputs['Emission Strength'].default_value = es
    return m
ground = mat('ground', (.09, .028, .02), .9); road = mat('road', (.07, .025, .02), .6)
winval = []   # shared 'windows on' value nodes (keyframed)
def bldg_mat(name, base):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']
    p.inputs[0].default_value = (*base, 1); p.inputs['Roughness'].default_value = .62
    tcn = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.4, 4.4, 3.6)
    ck = n.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0
    ck2 = n.new('ShaderNodeTexChecker'); ck2.inputs['Scale'].default_value = .37
    mp2 = n.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1.0, 1.0, 1.0); mp2.inputs['Location'].default_value = (.3, .1, .2)
    mw = n.new('ShaderNodeMath'); mw.operation = 'MULTIPLY'
    ck2.inputs['Color1'].default_value = (1, 1, 1, 1); ck2.inputs['Color2'].default_value = (0, 0, 0, 1)
    ck.inputs['Color1'].default_value = (1, 1, 1, 1); ck.inputs['Color2'].default_value = (0, 0, 0, 1)
    # windows only on side faces: use normal Z to mask roofs
    ng = n.new('ShaderNodeNewGeometry'); sz = n.new('ShaderNodeSeparateXYZ'); ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    mk = n.new('ShaderNodeMath'); mk.operation = 'LESS_THAN'; mk.inputs[1].default_value = .3
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul2 = n.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'
    wv = n.new('ShaderNodeValue'); winval.append(wv)
    l.new(tcn.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], ck.inputs['Vector'])
    l.new(ng.outputs['Normal'], sz.inputs[0]); l.new(sz.outputs['Z'], ab.inputs[0]); l.new(ab.outputs[0], mk.inputs[0])
    l.new(mp.outputs[0], mp2.inputs[0]); l.new(mp2.outputs[0], ck2.inputs['Vector']); l.new(ck.outputs['Fac'], mw.inputs[0]); l.new(ck2.outputs['Fac'], mw.inputs[1])
    l.new(mw.outputs[0], mul.inputs[0]); l.new(mk.outputs[0], mul.inputs[1]); l.new(mul.outputs[0], mul2.inputs[0]); l.new(wv.outputs[0], mul2.inputs[1])
    p.inputs['Emission Color'].default_value = (1, .62, .22, 1); l.new(mul2.outputs[0], p.inputs['Emission Strength'])
    return m
palette = [(.55, .17, .05), (.42, .12, .04), (.68, .26, .08), (.34, .09, .035)]
bm_ = [bldg_mat(f'b{i}', c) for i, c in enumerate(palette)]
spire_m = mat('spire', (1, .7, .3), .3, (1, .6, .2), 5)
# ---------- ground + roads ----------
bpy.ops.mesh.primitive_plane_add(size=600); g = bpy.context.active_object; g.data.materials.append(ground); g.name = 'ground'
N, SP = 9, 2.6
roads = []
for k in range(N + 1):
    for ax in (0, 1):
        bpy.ops.mesh.primitive_cube_add(size=1); r = bpy.context.active_object; r.data.materials.append(road)
        pos = (k - N / 2) * SP
        r.scale = (N * SP + 1, .34, .02) if ax == 0 else (.34, N * SP + 1, .02)
        r.location = (0, pos, .012) if ax == 0 else (pos, 0, .012); roads.append(r)
# ---------- buildings ----------
random.seed(11)
def make_building(w, d, h, mt):
    me = bpy.data.meshes.new('b'); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('bld', me); bpy.context.collection.objects.link(o); me.materials.append(mt); return o
B = []
for i in range(N):
    for j in range(N):
        cx, cy = (i - (N - 1) / 2) * SP, (j - (N - 1) / 2) * SP
        dist = math.hypot(cx, cy) / (N * SP / 2)
        if abs(cx) < 1.0 and abs(cy) < 1.0: continue   # plaza under the spark
        h = max(.7, max(0.0, 1 - dist) ** 1.3 * random.uniform(4.5, 9.0) + random.uniform(.4, 1.6))
        tier = 0 if h < 2.0 else (1 if h < 4.0 else 2)
        wd, dp = random.uniform(1.1, 1.75), random.uniform(1.1, 1.75)
        o = make_building(wd, dp, h, random.choice(bm_)); o.location = (cx + random.uniform(-.1, .1), cy + random.uniform(-.1, .1), 0)
        B.append((o, tier, dist, h))
        if h > 3.2:
            o2 = make_building(wd * .62, dp * .62, h * .28, o.data.materials[0]); o2.location = (o.location.x, o.location.y, h); o2.parent = o
            o2.location = (0, 0, h)
            if h > 5.2:
                o3 = make_building(.12, .12, h * .22, spire_m); o3.parent = o; o3.location = (0, 0, h * 1.28)
# ---------- street lamps (stage 6) ----------
lamps = []
lm = mat('lamp', (1, .8, .5), .3, (1, .65, .25), 14)
for k in range(40):
    a = random.uniform(0, 2 * math.pi); rr = random.uniform(2, N * SP / 2 - 1)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.1, location=(math.cos(a) * rr, math.sin(a) * rr, .9)); s = bpy.context.active_object; s.data.materials.append(lm); lamps.append(s)
# ---------- spark mascot ----------
spark = bpy.data.objects.new('spark', None); bpy.context.collection.objects.link(spark); spark.location = (0, 0, 10.5)
sm = mat('spark', (1, .30, .07), .4, (1, .25, .05), .5)
rays = []
NR = 14; rnd = random.Random(5)
for k in range(NR):
    ang = k / NR * 2 * math.pi; L = 1.0 if k % 2 == 0 else .72
    L *= rnd.uniform(.9, 1.08)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1); r = bpy.context.active_object
    r.parent = spark; r.data.materials.append(sm); bpy.ops.object.shade_smooth()
    r.rotation_euler = (0, math.pi / 2 - ang, 0); r.scale = (.30, .30, L * 2.6)
    r.location = (math.cos(ang) * L * 2.6, 0, math.sin(ang) * L * 2.6) if False else (0, 0, 0)
    rays.append((r, ang, L))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.7, location=(0, 0, 0)); core = bpy.context.active_object; core.parent = spark; core.data.materials.append(sm); bpy.ops.object.shade_smooth()
# rays are ellipsoids centred on the origin: shift outward along their axis so they radiate
for r, ang, L in rays:
    r.location = (0, 0, 0)
# camera
cam_d = bpy.data.cameras.new('c'); cam_d.sensor_fit = 'HORIZONTAL'; cam = bpy.data.objects.new('cam', cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); bpy.context.collection.objects.link(tgt)
tco = cam.constraints.new('TRACK_TO'); tco.target = tgt; tco.track_axis = 'TRACK_NEGATIVE_Z'; tco.up_axis = 'UP_Y'

def frame(f):
    t = f / FPS; e = env(f)
    # ground / roads (stage 1)
    for r in roads:
        k = ease((t - T[0] + .3) / .7); r.scale.z = .02 * max(k, .001); r.keyframe_insert('scale', frame=f)
    # buildings by tier
    for o, tier, dist, h in B:
        t0 = T[1 + tier] - .35 + dist * .5; k = ease((t - t0) / .8)
        o.scale = (1, 1, max(k, .001)); o.keyframe_insert('scale', frame=f)
    for wv in winval:
        wv.outputs[0].default_value = 3.2 * ss((t - T[4]) / 1.6); wv.outputs[0].keyframe_insert('default_value', frame=f)
    for s in lamps:
        k = ss((t - T[5]) / .8); s.scale = (max(k, .001),) * 3; s.keyframe_insert('scale', frame=f)
    sun.energy = 3.2 + 2.6 * ss((t - T[6]) / 2.0); sun.keyframe_insert('energy', frame=f); bgn.inputs[1].default_value = .8 + .5 * ss((t - T[6]) / 2.0); bgn.inputs[1].keyframe_insert('default_value', frame=f)
    # spark: pulse with the voice, slow spin, bigger glow at the end
    glow = .5 + .6 * e + .9 * ss((t - T[7]) / 1.2)
    sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = glow
    sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    spark.rotation_euler = (0, t * .28, 0); spark.keyframe_insert('rotation_euler', frame=f)
    bob = math.sin(t * 1.6) * .25; spark.location = (0, 0, 10.5 + bob); spark.keyframe_insert('location', frame=f)
    for k, (r, ang, L) in enumerate(rays):
        pul = 1 + .16 * e * (1 + .5 * math.sin(k * 1.7 + t * 9)) + .05 * math.sin(t * 2 + k)
        reach = L * 2.6 * pul
        r.scale = (.30, .30, reach); r.location = (math.cos(ang) * reach, 0, math.sin(ang) * reach)
        r.keyframe_insert('scale', frame=f); r.keyframe_insert('location', frame=f)
    cs = 1 + .12 * e; core.scale = (cs, cs, cs); core.keyframe_insert('scale', frame=f)
    # camera: hero close-up -> pull back -> orbit
    k = ss((t - 6.0) / 2.4)
    A = Vector((0, -17.0, 10.8)); At = Vector((0, 0, 10.5))
    ang = math.radians(-10 + 24 * t / TOT); r_ = 17.5 + 2.5 * ss((t - 22) / 3)
    Bp = Vector((math.sin(ang) * r_, -math.cos(ang) * r_, 9.0)); Bt = Vector((0, 0, 5.2))
    cam.location = A.lerp(Bp, k); tgt.location = At.lerp(Bt, k)
    cam_d.lens = 70 + (28 - 70) * k; cam_d.keyframe_insert('lens', frame=f)
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)

if mode == 'still':
    f = int(float(args[1]) * FPS) + 1
    for ff in range(max(1, f - 1), f + 1): frame(ff)
    sc.frame_set(f); sc.render.filepath = os.path.join(HERE, f'cstill_{args[1]}.png'); bpy.ops.render.render(write_still=True)
else:
    f0 = int(args[1]) if len(args) > 1 else 1; f1 = int(args[2]) if len(args) > 2 else sc.frame_end
    for f in range(f0, f1 + 1): frame(f)
    sc.frame_start, sc.frame_end = f0, f1; sc.render.image_settings.file_format = 'PNG'
    PL = os.environ.get('PLATE_DIR', os.path.join(HERE, 'plate')); os.makedirs(PL, exist_ok=True); sc.render.filepath = PL + '/p_'
    bpy.ops.render.render(animation=True)
