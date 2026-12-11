"""voice_envelope.py — per-frame loudness envelope of a voice track, to drive a mouth, a pulse or a glow.
Usage: python voice_envelope.py voice.wav env.json [fps=24]
Output: JSON list, one 0..1 value per video frame (fast attack, slower release, small noise gate)."""
import json, subprocess, sys
import numpy as np
f, out = sys.argv[1], sys.argv[2]; fps = int(sys.argv[3]) if len(sys.argv) > 3 else 24
sr = 24000; hop = sr // fps
y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                                 capture_output=True).stdout, np.float32)
r = np.array([np.sqrt((y[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(len(y) // hop)])
r = np.clip(r / np.percentile(r, 95), 0, 1)
e = np.zeros_like(r)
for i, v in enumerate(r): e[i] = max(v, e[i - 1] * .55) if i else v
e[e < .08] = 0
json.dump([round(float(x), 3) for x in e], open(out, "w")); print(len(e), "frames ->", out)
