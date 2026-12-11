# Blender built by code, layer by layer

The viral "Claude built this street in Blender, layer by layer" format works because every stage is a script and every stage is visible: **wireframe → colour → texture → materials → sky → lights → air → rain**, each named on screen with the script that built it. No scans, no downloaded textures, no AI video. Copy the structure, not the scene.

## Recipe
1. One script builds the whole scene headlessly: `blender -b -P scene.py -- still SECONDS` for a test frame, `-- anim [f0 f1]` for frames.
2. **Stages are keyframed from a timeline** (e.g. Whisper word times), so each layer appears exactly when it's mentioned: buildings rise with ease + slight overshoot, windows light up via a shared "windows on" Value node, lamps scale in, the sun and sky brighten.
3. Render PNG sequences to a **local temp folder, not OneDrive/Dropbox** (hundreds of MB of syncing).
4. Text, progress bar, captions = a separate transparent HTML layer rendered with a headless browser (`examples/code-built-explainer/`), composited with ffmpeg. Never bake text into Blender.
5. EEVEE Next renders a 1080×1920 frame in ~3 s for a stylised scene — use `still` renders to iterate quickly, then one full run.

## Look (what made the orange city read as "designed")
- A single hue family with dark values for contrast: walls much darker than you think, roads darker still, bright windows and lamps as the only highlights.
- Sky = gradient driven by view direction (`Texture Coordinate: Object` → `Map Range` → `Color Ramp`), not a flat colour.
- Windows = two Checker textures multiplied (different scales) → irregular lit/unlit pattern; mask out roofs with the face normal (`abs(normal.z) < 0.3`).
- Silhouette variety: setback tops on tall buildings, thin emissive spires on the tallest.
- Use `Standard` view transform for saturated orange; **AgX washes orange into peach**.
- One iconic hero object (e.g. a glowing 14-ray spark: ellipsoids with alternating lengths, rotated into a plane facing the camera) pulsing with the voice envelope (`scripts/voice_envelope.py`).

## Gotchas learned the hard way
- **Portrait renders:** set `camera.data.sensor_fit = 'HORIZONTAL'`; with AUTO the 36 mm applies to the long (vertical) side and the horizontal FOV is far too narrow. Animate `lens` for a hero close-up → wide pull-back.
- **Orientation:** a radial ray (ellipsoid long axis = local Z) needs `rotation_euler = (0, π/2 − angle, 0)` to lie in the XZ plane facing a −Y camera; rotating about X makes the star edge-on.
- **Bone parenting uses the bone's TAIL** as the origin: a child parented to a bone floats away. Either compensate with the bone length, or skip parenting and set `child.matrix_world = arm.matrix_world @ pose_bone.matrix @ local_offset` each frame (after `view_layer.update()`).
- **Rigged GLB without textures + textured GLB without rig** (typical of AI 3D generators): decimate the textured mesh, copy skin weights from the rigged mesh with a `DATA_TRANSFER` modifier (vertex groups, nearest), add an `ARMATURE` modifier. Drive a cartoon mouth as a separate ellipsoid scaled by the voice envelope.
- **Complex numbers:** `(negative) ** 1.3` is complex in Python — `max(0, x) ** 1.3`.
- **World volume haze** in EEVEE Next can black out the sky; fake atmosphere with sun/sky brightening and gradients instead.
- Generated characters often have grumpy faces and stiff A-poses; procedural poses (nod, point, wave) looked amateur. An iconic abstract mascot + a strong environment beat a mediocre character.

## Related
`scripts/blender_bottle.py` (studio perfume bottle: glass, cap, label texture, droplets, golden side light), `scripts/lux25d.py` (2.5D push-in from a photo), `refs/explainer-video-pipeline.md`.

## Level 2: realism that actually reads (street-v3, `examples/code-built-explainer/street-v3/`)
The stylised city looked "like a game prototype". What moved it toward real, still 100% procedural and fast on a GTX 1660 (≈1 s/frame at 720p, ≈2–3 s at 1080×1920 in EEVEE Next):
- **Change the camera, not just the assets.** A low (1.9 m) forward dolly down a street canyon beats a top-down grid. Telephoto at the start (lens 150) → wide (24) while moving is a dolly-zoom that sells scale.
- **Wet asphalt:** roughness ≈ 0.08 + `scene.eevee.use_raytracing = True` (screen-space) gives real reflections of lamps and props for almost free.
- **Backlight:** a low sun at the end of the street + a bounded fog box (Volume Scatter, density ≈ 0.012, anisotropy 0.55) = god-rays. An *unbounded* world volume blacks out the sky; a bounded cube doesn't.
- **Real-dimension meshes:** build buildings with `bmesh` at true size (not object scale) so procedural window grids in `Object` coordinates have metre units. Per-window randomness = `White Noise` on the *floored* cell coordinates (a continuous Noise gives ugly blobs).
- **Cheap detail that reads as real:** balconies, shopfront bands, rooftop boxes, catenary power lines (poly curves with bevel), 14 lamp poles with real point lights, parked cars with taillights, 400 rain streaks as thin emissive cylinders animated modulo time.
- **Animate with a `frame_change_pre` handler**, not thousands of keyframes: `bpy.app.handlers.frame_change_pre.append(lambda scn: frame(scn.frame_current))`. Scene setup (~80 s for ~1500 `bpy.ops` calls) happens once; per-frame cost is only the render.
- **Test many stills in one process** (`-- stills 3,8.5,15,21,28`) — never launch Blender per still.
- Keep emissive props at strength ≈ 0.3–1.4 under the `Standard` view transform; higher blows to white.
- Shadow pool: with 14 lights raise `scene.eevee.shadow_pool_size` (max `'1024'`) or cut light count.

## Make objects react to the voice and the idea
Concept-specific props beat generic pulsing. For ten skill areas the props were: film reels that spin faster with speech (reels) · equalizer bars driven by the envelope (voice) · swaying picture frames (images) · a 27-cube block that bursts apart with the voice plus an orbiting ring (Blender) · UI panels sliding in right→left with RTL arrows (design) · a QR block and a bouncing coin stack (e-invoice/accounting) · eight agents orbiting a node (agent team) · a liquid gauge that drains (cost control) · concentric sound rings (audio) · a shield with keyhole and an expanding dome (safety). Each prop pops in when its keyword is spoken (`pop(t)` with overshoot) and then pulses with `env(frame)`. Camera keyframes (`time → y`) are set so the camera is ~13 m before each prop at the moment it appears.
