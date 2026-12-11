"""Find single-frame pops: frames whose difference spikes far above their neighbours.

Usage: python -I popcheck.py video.mp4 [--ratio 3] [--cuts 0.5,2.0,...]
Known cut times (seconds) passed with --cuts are ignored. Needs ffmpeg and numpy.
"""
import subprocess, sys
import numpy as np


def main():
    a = sys.argv[1:]
    path = a[0]
    ratio = float(a[a.index('--ratio') + 1]) if '--ratio' in a else 3.0
    cuts = [float(x) for x in a[a.index('--cuts') + 1].split(',')] if '--cuts' in a else []
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=r_frame_rate', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
    n, d = probe.strip().split()[0].strip(',').split('/')
    fps = float(n) / float(d)
    w, h = 160, 90
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray',
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    diff = np.abs(np.diff(fr, axis=0)).mean((1, 2))
    hits = []
    for i in range(2, len(diff) - 2):
        nb = np.median(np.r_[diff[i - 2:i], diff[i + 1:i + 3]])
        t = (i + 1) / fps
        if diff[i] > ratio * max(nb, 0.5) and not any(abs(t - c) < 1.5 / fps for c in cuts):
            if hits and t - hits[-1][0] < 2.5 / fps:   # into + out of the same pop
                continue
            hits.append((t, diff[i], nb))
    print(f'{len(fr)} frames @ {fps:.2f}fps  |  {len(hits)} suspicious frame(s)')
    for t, v, nb in hits[:40]:
        print(f'  {t:7.3f}s  frame {round(t * fps)}  diff {v:.1f} vs neighbours {nb:.1f}')


if __name__ == '__main__':
    main()
