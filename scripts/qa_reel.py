"""qa_reel.py — pre-delivery checks for a vertical reel.
Usage: PYTHONUTF8=1 python qa_reel.py reel.mp4 [--lufs -14] [--tp -1.0]
Checks: 1080x1920, h264 video + aac audio, duration, integrated loudness, true peak."""
import json, re, subprocess, sys

def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f],
                       capture_output=True, text=True)
    return json.loads(r.stdout)

def loudness(f):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)

def main():
    f = sys.argv[1]
    arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    target, tp_max = arg("--lufs", -14.0), arg("--tp", -1.0)
    info = probe(f)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    lufs, tp = loudness(f)
    checks = [
        ("size 1080x1920", bool(v) and (v["width"], v["height"]) == (1080, 1920), f'{v and v["width"]}x{v and v["height"]}'),
        ("video h264", bool(v) and v["codec_name"] == "h264", v and v["codec_name"]),
        ("audio aac", bool(a) and a["codec_name"] == "aac", a and a["codec_name"]),
        ("loudness within ±1 LU", lufs is not None and abs(lufs - target) <= 1.0, f"{lufs} LUFS (target {target})"),
        (f"true peak <= {tp_max} dB", tp is not None and tp <= tp_max, f"{tp} dBFS"),
    ]
    for name, ok, val in checks:
        print(("PASS " if ok else "FAIL ") + name + "  ->  " + str(val))
    print(f"duration {dur:.2f}s")
    print("NOT CHECKED: aesthetics, pronunciation naturalness, text legibility, licensing — review by a human.")
    sys.exit(0 if all(c[1] for c in checks) else 1)

main()
