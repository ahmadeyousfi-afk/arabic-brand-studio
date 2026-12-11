# Sound for code-built video

Most AI-made motion pieces are silent. Sound makes them feel produced.

- **Generate in code when you can** (pure-Python synthesis: pads, plucks, soft hand-drum): no samples, no licences, identical on every run. `examples/code-built-explainer/music.py` is a 40-line example: a Hijaz-flavoured pluck pattern over a slow pad, normalised.
- **Cue from the timeline, never from typed numbers.** If a sound belongs to an on-screen event, take its time from the same JSON the picture reads (e.g. Whisper word times), so sound can't drift.
- **Accent, don't narrate:** not every motion needs a sound. Continuous drift stays silent.
- **Levels:** hero hits 0.25–0.35, supporting 0.08–0.2, pad ~0.03, ducked ~65% under the hero. Pan follows on-screen position. One key for every tonal sound; pitch rises with progress and resolves on the payoff. One big riser and one impact per video.
- **Voice + music mix (the recipe that worked):** voice highpass 90 Hz, +3 dB at 2.5 kHz, loudnorm −16; music loudnorm −26 then `sidechaincompress` (threshold 0.02, ratio 6) keyed by the voice **padded to the full duration** (`apad=whole_dur`), else the music cuts out; final alimiter + loudnorm −14 LUFS, true peak ≤ −1.5.
- **Luxury product reels** are the exception: no whoosh/impact, real licensed music only (see `luxury-reels.md`).
- **Verify:** `scripts/qa_reel.py` for loudness/peak; a waveform with beat lines to check each transient lands on its beat; `scripts/beatgrid.py song.wav` for BPM, beats and downbeats when cutting to a song.
