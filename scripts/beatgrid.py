"""Beat grid for a song: BPM, beat times, downbeats, energy per bar, the drop.

Usage: python -I beatgrid.py song.(wav|mp3|m4a) [--bpm 120] [--json out.json]
Needs ffmpeg on PATH and numpy only.
"""
import json, subprocess, sys
import numpy as np

SR, HOP = 22050, 512


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def onset_envelope(y):
    n = 2048
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::HOP] * np.hanning(n)
    spec = np.abs(np.fft.rfft(frames, axis=1))
    low = spec[:, : int(150 * n / SR)].sum(1)            # kick band
    flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
    env = np.concatenate([[0], flux]) + 2 * np.concatenate([[0], np.maximum(np.diff(np.log1p(low)), 0)])
    return env / (env.max() or 1), low


def tempo(env, lo=70, hi=180, hint=None):
    fps = SR / HOP
    ac = np.correlate(env - env.mean(), env - env.mean(), 'full')[len(env) - 1:]
    lags = np.arange(len(ac))
    bpms = 60 * fps / np.maximum(lags, 1)
    ok = (bpms >= lo) & (bpms <= hi)
    if hint:
        ok &= np.abs(bpms - hint) < 6
    i = int(lags[ok][np.argmax(ac[ok])])
    a, b, c = ac[i - 1], ac[i], ac[i + 1]          # parabolic peak -> sub-frame lag
    lag = i + 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else i
    return 60 * fps / lag, lag


def main():
    args = sys.argv[1:]
    path = args[0]
    hint = float(args[args.index('--bpm') + 1]) if '--bpm' in args else None
    y = load(path)
    env, low = onset_envelope(y)
    bpm, lag = tempo(env, hint=hint)
    fps = SR / HOP
    # phase: offset that maximises onset energy on the grid
    period = lag
    grid = lambda o: np.arange(o, len(env) - 1, period).astype(int)
    off = max(np.arange(0, period, 0.25), key=lambda o: env[grid(o)].sum())
    # refine period + phase on detected peaks near the grid (least squares)
    g = np.arange(off, len(env) - 1, period)
    pk = np.array([max(range(max(int(x) - 3, 0), min(int(x) + 4, len(env))), key=lambda j: env[j]) for x in g])
    keep = env[pk] > 0.3 * env[pk].max()
    if keep.sum() > 4:
        k = np.arange(len(g))[keep]
        period, off = np.polyfit(k, pk[keep].astype(float), 1)
        bpm = 60 * fps / period
    bf = np.arange(off, len(env), period)                 # beat positions in frames
    beats = bf / fps + 1024 / SR                           # window centre -> seconds
    # downbeat: which of 4 phases has the strongest kick (peak within ±2 frames)
    kick = np.maximum(np.diff(np.log1p(low), prepend=0), 0)
    kv = np.array([kick[max(int(round(x)) - 2, 0):int(round(x)) + 3].max() for x in bf])
    ph = int(np.argmax([kv[p::4].sum() for p in range(4)]))
    downbeats = beats[ph::4]
    rms = np.sqrt(np.convolve(y ** 2, np.ones(HOP) / HOP, 'same'))[::HOP]
    bars = [float(rms[int(a * fps):int(b * fps)].mean()) for a, b in zip(downbeats[:-1], downbeats[1:])]
    jumps = np.diff(bars) if len(bars) > 1 else np.array([0])
    drop = float(downbeats[int(np.argmax(jumps)) + 1]) if len(bars) > 1 else None
    out = {'bpm': round(float(bpm), 2), 'duration': round(len(y) / SR, 3),
           'beats': [round(float(b), 3) for b in beats],
           'downbeats': [round(float(b), 3) for b in downbeats],
           'bar_energy': [round(e, 4) for e in bars], 'drop': drop}
    if '--json' in args:
        json.dump(out, open(args[args.index('--json') + 1], 'w'), indent=1)
    print(f"BPM {out['bpm']}  |  {len(beats)} beats  |  first downbeat {downbeats[0]:.3f}s  |  drop {drop}")
    print('downbeats:', ', '.join(f'{d:.2f}' for d in downbeats[:16]), '...' if len(downbeats) > 16 else '')


if __name__ == '__main__':
    main()
