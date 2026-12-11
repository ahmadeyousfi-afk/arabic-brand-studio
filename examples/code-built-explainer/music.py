# original ambient bed generated in code (no samples, no licensing issues)
import numpy as np, wave
SR = 44100; DUR = 29.5
t = np.arange(int(SR * DUR)) / SR
def tone(f, t0, d, a=.25, kind='pluck'):
    n = int(d * SR); x = np.arange(n) / SR
    env = np.exp(-x * 3.2) if kind == 'pluck' else np.minimum(1, x / 1.2) * np.minimum(1, (d - x) / 1.5)
    w = np.sin(2*np.pi*f*x) + .35*np.sin(2*np.pi*2*f*x) + .12*np.sin(2*np.pi*3*f*x)
    return t0, a * env * w
out = np.zeros_like(t)
def add(t0, y):
    i = int(t0 * SR); y = y[:max(0, len(out) - i)]; out[i:i+len(y)] += y
# Hijaz-flavoured set on D: D Eb F# G A Bb C
scale = [293.66, 311.13, 369.99, 392.0, 440.0, 466.16, 523.25, 587.33]
chords = [(0, [146.83, 220.0, 293.66]), (7.3, [130.81, 196.0, 261.63]), (14.6, [155.56, 233.08, 311.13]), (21.9, [146.83, 220.0, 293.66])]
for t0, fs in chords:
    for f in fs: add(*tone(f, t0, 8.0, .07, 'pad'))
rng = np.random.default_rng(7); step = .6075
pat = [0, 2, 4, 2, 3, 5, 4, 2, 1, 3, 4, 7]
for k in range(int(DUR / step)):
    if k * step < 1.0: continue
    f = scale[pat[k % len(pat)]]; add(*tone(f, k * step, 1.6, .11 if k % 2 == 0 else .07))
# soft hand-drum pulse (dum / tak)
for k in range(int(DUR / (step * 2))):
    x = np.arange(int(.25 * SR)) / SR; add(k * step * 2, .22 * np.sin(2*np.pi*(70 + 40*np.exp(-x*30))*x) * np.exp(-x * 14))
out = out / np.abs(out).max() * .8
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('music ok')
