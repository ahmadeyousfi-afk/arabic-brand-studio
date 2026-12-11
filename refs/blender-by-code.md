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
