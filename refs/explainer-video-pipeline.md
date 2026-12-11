# Code-built explainer video (voice → timeline → 3D → text layer → mix)

Everything is reproducible; nothing is hand-keyed. Full working example: `examples/code-built-explainer/`.

1. **Script** (`script.txt`) — short Arabic lines; 2–2.5 words/second. Plain text only: models that read style instructions aloud will say them.
2. **Voice** — one TTS request for all lines (`tts.py`, models tried in order, one attempt each). Trim edges with `silenceremove`, then speed up ~1.08 with `atempo` if it drags.
3. **Timeline** — `scripts/word_times.py voice.wav words.json` (Whisper word timestamps). Pick the spoken keyword for each visual event; keep your own clean text for display (Whisper misspells).
4. **Envelope** — `scripts/voice_envelope.py voice.wav env.json` → one 0..1 value per frame to drive mouth/pulse/glow.
5. **3D plate** — a Blender script reads the timeline + envelope and keys every layer (`refs/blender-by-code.md`). Test with `still` frames at 3–4 timestamps (hero, mid-build, end) before the full render.
6. **Text layer** — `overlay.html` exposes `window.seek(t)`; `render_overlay.py` screenshots 24 fps transparent PNGs with a headless browser (Arabic shaping and fonts for free). Pill label per stage, progress bar, synced captions, call-to-action.
7. **Composite and mix** — ffmpeg overlay of plate + text frames; voice + music with sidechain ducking, −14 LUFS (`refs/sound-for-video.md`).
8. **QA** — `scripts/qa_reel.py`; a contact sheet every ~2.4 s (`ffmpeg -vf "fps=1/2.4,scale=270:-1,tile=6x2"`) to catch cropping, overlaps (a label covering the subject), unreadable captions. Fix overlay-only problems by re-rendering just the overlay (cheap); camera problems by re-rendering only the affected frame range (`anim F0 F1`).
9. **Honest report:** what was measured, what wasn't (aesthetics, voice naturalness).

## Lessons from three iterations of one video
1. Character from an AI 3D generator (A-pose, grumpy face) + procedural poses = "bad animation". Replaced by an abstract hero mascot + concept props. Don't animate what you can't rig/act well.
2. Stylised blocks looked cheap; the second version added realistic windows/embers; the third (street, wet reflections, volumetric backlight, rain) is what read as "strong". Show the owner a still of the *environment* early — realism is decided by camera + light + reflections, not by object count.
3. Captions: white with a dark soft shadow, never dark text over a dark ground; CTA pill in a contrasting cream.
4. The video's content should follow the product: when the skill grew from 8 to 10 areas the voice, labels, props and stage times were all regenerated from `words.json` — keep every stage time in one list.
5. Update the overlay and recomposite without touching 3D when only text changes (minutes, not an hour).

## Instagram-specific
9:16, 1080×1920, 24 fps, ≤ 30 s for the hook format; keep everything inside the safe zone (nothing in top 12%/bottom 20% that matters); a clear CTA in the last 3–4 s ("comment WORD and I'll send the link" — only promise a link that exists).
