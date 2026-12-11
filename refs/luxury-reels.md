# Luxury product reels (perfume, incense, sweets)

Learned across many iterations with a demanding owner. Slow, warm, restrained beats flashy.

## Hard NOs (each was rejected at least once)
- Camera shake, jitter, fast zooms. Even a slow zoom on a character was rejected once.
- Text over scenes. Allowed: the end card, and text physically printed on the product.
- Saying the product name aloud (check the script itself — a story can contain it implicitly).
- Whoosh/impact SFX, generated or drum-heavy music, hip-hop beds.
- Robotic voices (edge-tts class), more than one voice per reel.
- Still images posing as video; "cheap" animation; ASS glow on Arabic (it deforms letters).
- **Trusting any Arabic text inside AI footage** ("عبق اللبان" came out as "عبق التبان"). Cover it, overlay real text.
- Frame interpolation (`minterpolate`) on AI clips: it multiplies melting edges and smoke artifacts (judged luxury 3.5 → 5.5/10 once removed).

## MUSTs
- Benchmark against a reference the owner sends *before* building.
- Slow, warm golden light; low-key (rich blacks): `eq=gamma=0.92:contrast=1.1`, vignette, no brightening.
- One consistent voice. Real, licensed music with attribution.
- Soft crossfades (xfade) for calm sensory reels; hard cuts on beat for fast reels — ask if unclear.
- Graded slow motion at the key moment (spray, pour): 0.5x then 0.25x via `setpts` only.
- Mechanical ears before sending: Whisper + a multimodal judge, plus an honest "not checked" list.

## Video source, best to worst
1. Image-to-video generation from a clean product still (estimate cost first; ask before spending paid credits).
2. Chat-based video tools for characters/environment (smoke, sand, sea).
3. 3D (Blender): label stays 100% stable, unlimited retakes; needs photos of the bottle from every side.
4. 2.5D parallax from catalog photos: emergency or label macro shots only.
5. **The owner filming macro on a phone with side golden light** — often the most luxurious and cheapest. Ask for it early.

Scene prompt that works: `extreme macro, water droplets on glass, single warm golden side light, long hard shadow, shallow depth of field, very slow dolly, no camera shake, low-key, amber and black palette`.

## Style
- One shot ≈ 1.8 s; 2–3 shots per product (macro, then full bottle). End on a sensory beat (liquid, spray, cap).
- Palette: amber, black, beige. Grade: `eq=contrast=1.06:saturation=1.05:gamma=0.96,colorbalance=rs=.03:bs=-.03,vignette=PI/6`.

## Audio mix
- Voice: highpass 90 Hz, +3 dB at 2.5 kHz.
- Music: loudnorm −24, then sidechain duck (threshold 0.02, ratio 6) **with `apad=whole_dur` on the key signal** or the music cuts out.
- Final: −14 LUFS, true peak ≤ −1.5 dB.
- Music sources: Openverse (`license_type=commercial,modification`) or Wikimedia Commons (use a descriptive User-Agent and a Range header; plain curl may be blocked). Only CC0 / CC-BY; write the credit in the caption or `CREDITS.md`.
- A pairwise judge (A vs B) is more reliable than an absolute score — even a professional reference got 6.5/10.

## End card
Logo + call to action + URL, held ~1.5 s with a fade, inside the platform safe zone (nothing in the top 12% or bottom 20%).

## Pre-delivery checklist
- [ ] `python scripts/qa_reel.py reel.mp4` passes (1080×1920, h264+aac, −14 ±1 LUFS, TP ≤ −1).
- [ ] Contact sheet reviewed: no generated text, label intact, no shake.
- [ ] Whisper match ≥ 0.9 for every line; no product names spoken; one voice.
- [ ] Music runs to the end and fades softly; license + credit recorded.
- [ ] Report lists what was measured and what was not. Never publish without approval.

## Pitfalls found
- PIL Arabic without raqm: some fonts lack presentation forms (ق، ن show as boxes) and diacritics break letters. Use a font that has them, skip tashkeel on overlays, and *look* at the image before building.
- `silenceremove` with `stop_periods` eats pauses inside a line — trim the ends only.
- After mixing, true peak can drift to ≈ −1.4: apply `volume=-0.4dB`.
- Video generators sometimes read style instructions aloud; cut by aligning Whisper to the text, not by silence.
