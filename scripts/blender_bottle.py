"""Blender (bpy) luxury perfume studio shot: ribbed green glass bottle, knurled gold cap, real label texture,
water droplets, single warm golden side light + rim, dark backdrop, slow camera dolly. Cycles GPU.
run: blender -b -P blender_bottle.py -- label.png out_dir [frames=60] [res=540x960] [samples=48]"""
import bpy, sys, math, random, os
argv = sys.argv[sys.argv.index("--") + 1:]
LABEL, OUT = argv[0], argv[1]
FR = int(argv[2]) if len(argv) > 2 else 60
RW, RH = map(int, (argv[3] if len(argv) > 3 else "540x960").split("x"))
SPP = int(argv[4]) if len(argv) > 4 else 48
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, setup):
    m = bpy.data.materials.new(name); m.use_nodes = True; setup(m.node_tree); return m

def glass(nt):
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.25, 0.75, 0.42, 1)
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.5

def gold(nt):
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (1.0, 0.72, 0.35, 1)
    b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.22
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 40; w.wave_type = "BANDS"; w.bands_direction = "Z" if hasattr(w, "bands_direction") else w.bands_direction
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.6
    nt.links.new(w.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])

def drop(nt):
    b = nt.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.33

def label(nt):
    b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(LABEL)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35
    b.inputs["Metallic"].default_value = 0.3

def floor(nt):
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.08, 0.06, 0.045, 1)
    b.inputs["Roughness"].default_value = 0.25

# bottle body: ribbed cylinder (radius modulated by angle) built as a mesh
import bmesh
me = bpy.data.meshes.new("body"); bm_ = bmesh.new()
SEG, RING, RIBS = 96, 40, 24
H, R = 2.0, 0.75
rings = []
for j in range(RING + 1):
    z = H * j / RING
    shoulder = 1.0 if z < 1.55 else max(0.35, math.cos((z - 1.55) / 0.45 * math.pi / 2) ** 0.6)
    base = 1.0 if z > 0.12 else 0.9 + 0.1 * z / 0.12
    row = []
    for i in range(SEG):
        a = 2 * math.pi * i / SEG; r = R * shoulder * base * (1 + 0.035 * abs(math.cos(RIBS * a / 2)))
        row.append(bm_.verts.new((r * math.cos(a), r * math.sin(a), z)))
    rings.append(row)
for j in range(RING):
    for i in range(SEG):
        bm_.faces.new((rings[j][i], rings[j][(i + 1) % SEG], rings[j + 1][(i + 1) % SEG], rings[j + 1][i]))
bm_.faces.new(rings[0][::-1]); bm_.faces.new(rings[-1])
bm_.to_mesh(me); body = bpy.data.objects.new("body", me); sc.collection.objects.link(body)
for p in me.polygons: p.use_smooth = True
sol = body.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.03
body.data.materials.append(mat("glass", glass))

# neck + cap
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.18, location=(0, 0, H + 0.05)); bpy.context.object.data.materials.append(mat("gold1", gold))
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=0.42, depth=0.42, location=(0, 0, H + 0.33)); cap = bpy.context.object
for v in cap.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.045 * math.cos(48 * a); v.co.x *= k; v.co.y *= k
cap.data.materials.append(bpy.data.materials["gold1"])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.44, location=(0, 0, H + 0.52)); dome = bpy.context.object
dome.scale = (1, 1, 0.45); dome.data.materials.append(bpy.data.materials["gold1"])
for o in (cap, dome):
    bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()

# label: curved plane on the front
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -R * 1.04, 0.85), rotation=(math.pi / 2, 0, 0))
lab = bpy.context.object; lab.scale = (0.78, 0.45, 1)
bend = lab.modifiers.new("b", "SIMPLE_DEFORM"); bend.deform_method = "BEND"; bend.deform_axis = "Z"; bend.angle = 0.0
lab.data.materials.append(mat("label", label))

# droplets on the glass
dm = mat("drop", drop)
for k in range(160):
    a = random.uniform(-math.pi * 0.95, -math.pi * 0.05); z = random.uniform(0.15, 1.5)
    if abs(z - 0.85) < 0.26 and abs(a + math.pi / 2) < 0.55: continue  # keep label clear
    r = R * 1.03; s = random.uniform(0.012, 0.035)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=s, location=(r * math.cos(a), r * math.sin(a), z))
    d = bpy.context.object; d.scale = (1, 0.55, 1.15); d.data.materials.append(dm)

# floor + backdrop
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat("floor", floor))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.003, 0.002, 1)

# lights: warm golden key from side (long shadow) + soft rim
def light(name, typ, loc, rot, energy, color, size):
    L = bpy.data.lights.new(name, typ); L.energy = energy; L.color = color
    if typ == "AREA": L.size = size
    o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
light("key", "AREA", (4.5, -1.5, 2.2), (math.radians(70), 0, math.radians(72)), 2600, (1.0, 0.66, 0.32), 1.0)
light("rim", "AREA", (-2.5, 2.5, 3.0), (math.radians(-55), 0, math.radians(-135)), 900, (1.0, 0.85, 0.6), 2.0)
light("fill", "AREA", (0, -5, 1.5), (math.radians(90), 0, 0), 25, (1.0, 0.9, 0.8), 4.0)

# camera: slow dolly-in + slight arc
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.0
tgt = bpy.data.objects.new("tgt", None); tgt.location = (0, 0, 1.1); sc.collection.objects.link(tgt)
cam.data.dof.focus_object = tgt
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt
for f, (x, y, z) in ((1, (1.2, -8.2, 1.6)), (FR, (0.4, -7.0, 1.4))):
    cam.location = (x, y, z); cam.keyframe_insert("location", frame=f)
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "BEZIER"

# render settings
sc.frame_start, sc.frame_end = 1, FR; sc.render.fps = 30
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
pref = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pref.compute_device_type = dev; pref.get_devices()
        for d in pref.devices: d.use = True
        sc.cycles.device = "GPU"; break
    except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = RW, RH
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [l for l in []] else "None"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(OUT, "f_")
bpy.ops.render.render(animation=True)
print("DONE", OUT)
