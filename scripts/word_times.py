"""word_times.py — Whisper word timestamps for an Arabic voice track (to sync visuals to spoken keywords).
Usage: python word_times.py voice.wav words.json     (needs faster-whisper, ffmpeg)
Output: [[start, end, word], ...]. Whisper may misspell a word; use the timings, keep your own script text for display."""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
f, out = sys.argv[1], sys.argv[2]
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True).stdout, np.float32)
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(a, language="ar", word_timestamps=True)
W = [[round(w.start, 2), round(w.end, 2), w.word] for s in segs for w in s.words]
json.dump(W, open(out, "w"), ensure_ascii=False); print(len(W), "words ->", out)
