"""build_reel.py — يبني ريل منتجات فاخر من مجلد مشروع (بلا كتابة، بلا اهتزاز، صوت + موسيقى حقيقية).

Project folder:
  reel.json   {"scenes":[{"clip":"clips/a.mp4","vo":"vo/s0.wav"}, ...],
               "end":{"card":"end.mp4|end.png","vo":"vo/end.wav","dur":6.5},
               "music":"music.mp3", "transition":"cut|fade|black", "max_slow":1.7,
               "grade":"warm|lowkey", "out":"reel.mp4", "shots":true, "interp":false}
  interp=false افتراضياً: minterpolate يضاعف تشوّه مقاطع AI (3.5→5.5/10 عند إلغائه، 14/11).
  الصوت جاهز مسبقاً (Gemini أو ov_tts.py)، كل مشهد مقطع واحد.

التشغيل:  PYTHONUTF8=1 python build_reel.py <project_dir> [--draft]
  --draft: بلا minterpolate (أسرع 10×) للمعاينة.
"""
import json, os, subprocess, sys

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])

P = os.path.abspath(sys.argv[1]); DRAFT = "--draft" in sys.argv
C = json.load(open(os.path.join(P, "reel.json"), encoding="utf8"))
j = lambda f: os.path.join(P, f)
W = j("_build"); os.makedirs(W, exist_ok=True)
TR = C.get("transition", "fade"); X = 0.0 if TR == "cut" else 0.5
GRADE = {"warm": "eq=contrast=1.06:saturation=1.05:gamma=0.96,colorbalance=rs=.03:bs=-.03,vignette=PI/6",
         "lowkey": "eq=contrast=1.1:saturation=1.08:gamma=0.92,colorbalance=rs=.04:bs=-.04,vignette=PI/5"}[C.get("grade", "warm")]
PRE, POST = 0.3, 0.9  # صمت قبل/بعد الصوت داخل المشهد

# 1) مدد المشاهد من مدد الصوت
D = [max(5.0, round(PRE + dur(j(s["vo"])) + POST, 2)) for s in C["scenes"]]
S = [0.0]
for d in D: S.append(round(S[-1] + d, 2))
END = S[-1]; ED = C["end"].get("dur", 6.5); TOT = round(END + ED, 2)

def shots_scene(i, s, d):
    """أسلوب المرجع: لقطات قصيرة (~SHOT ث) بقطع حاد، تتناوب ماكرو (تكبير على التفصيلة) ثم كاملة،
    من نفس المقطع بمقاطع زمنية متتالية؛ إبطاء خفيف ثابت (slow) لتقليل تشوّه minterpolate."""
    shot = C.get("shot_len", 1.9); slow = C.get("shot_slow", 1.2); src = dur(j(s["clip"]))
    n = max(1, round(d / shot)); t = d / n
    cx, cy = s.get("focus", [0.5, 0.55]); z = s.get("zoom", 1.8)
    parts = []
    for k in range(n):
        need = t / slow; ss = min(max(0.0, src - need - 0.05), k * (src - need) / max(1, n - 1)) if n > 1 else 0
        macro = s.get("pattern", "mf")[k % len(s.get("pattern", "mf"))] == "m"
        crop = (f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{cx}:(ih-ih/{z})*{cy}," if macro else "")
        mi = "" if (DRAFT or not C.get("interp", False)) else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
        vf = (f"setpts={slow}*PTS,{mi}{crop}scale=1080:1920:flags=lanczos,"
              f"{'unsharp=5:5:0.6,' if macro else ''}{GRADE},fps=30,tpad=stop_mode=clone:stop_duration=2,format=yuv420p")
        o = f"{W}/s{i}_{k}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.2f}", "-i", j(s["clip"]), "-vf", vf, "-t", f"{t:.3f}",
             "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o]); parts.append(o)
    lst = f"{W}/s{i}.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{W}/s{i}.mp4"])

# 2) كل مشهد: إبطاء سلس حتى المدة المطلوبة (بلا اهتزاز، بلا كتابة) — أو لقطات قصيرة بأسلوب المرجع
for i, s in enumerate(C["scenes"]):
    if C.get("shots", False):
        shots_scene(i, s, D[i] + X); print("scene", i, D[i], "shots", flush=True); continue
    d = D[i] + X; src = dur(j(s["clip"]))
    f = d / src
    if f > C.get("max_slow", 1.7):
        print(f"تنبيه: المشهد {i} يحتاج إبطاء {f:.2f}× (> max_slow) — سيُكرَّر آخر إطار.")
        f = C.get("max_slow", 1.7)
    mi = "" if (DRAFT or not C.get("interp", False)) else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
    vf = (f"setpts={f}*PTS,{mi}scale=1080:1920:flags=lanczos,{GRADE},fps=30,"
          f"tpad=stop_mode=clone:stop_duration=3,format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-i", j(s["clip"]), "-vf", vf, "-t", f"{d:.2f}", "-an",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", f"{W}/s{i}.mp4"])
    print("scene", i, d, flush=True)

# 3) بطاقة الخاتمة
card = j(C["end"]["card"])
inp = ["-loop", "1", "-framerate", "30", "-i", card] if card.lower().endswith((".png", ".jpg")) else ["-i", card]
run(["ffmpeg", "-y", "-v", "error", *inp, "-vf",
     f"scale=1080:1920,fps=30,tpad=stop_mode=clone:stop_duration={ED},fade=t=out:st={ED-0.7}:d=0.7,format=yuv420p",
     "-t", f"{ED+X:.2f}", "-an", "-c:v", "libx264", "-crf", "16", f"{W}/end.mp4"])

# 4) ربط المشاهد
n = len(D); ins = []
for i in range(n): ins += ["-i", f"{W}/s{i}.mp4"]
ins += ["-i", f"{W}/end.mp4"]
if TR == "cut":
    fc = "".join(f"[{i}:v]" for i in range(n + 1)) + f"concat=n={n+1}:v=1:a=0[v]"; last = "[v]"
else:
    tr = "fadeblack" if TR == "black" else "fade"
    fc = ""; prev = "[0:v]"; acc = D[0]
    for i in range(1, n + 1):
        fc += f"{prev}[{i}:v]xfade=transition={tr}:duration={X}:offset={acc:.2f}[x{i}];"; prev = f"[x{i}]"
        if i < n: acc += D[i]
    fc = fc.rstrip(";"); last = prev
run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", last,
     "-c:v", "libx264", "-crf", "17", "-preset", "medium", f"{W}/video.mp4"])

# 5) المزج: صوت واضح فوق موسيقى حقيقية مع ducking (apad حتى لا تنقطع الموسيقى)
voice = [(j(s["vo"]), S[i] + PRE) for i, s in enumerate(C["scenes"])] + [(j(C["end"]["vo"]), END + 0.6)]
cmd = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", j(C["music"])]
fc = []; vl = []
for k, (f, t) in enumerate(voice, 1):
    cmd += ["-i", f]; d = int(t * 1000)
    fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,"
              f"equalizer=f=2500:t=q:w=1.2:g=3,loudnorm=I=-16:TP=-2,areverse,afade=t=in:d=0.15,areverse,"
              f"adelay={d}|{d}[v{k}]"); vl.append(f"[v{k}]")
fc.append("".join(vl) + f"amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOT},asplit=2[vm][vk]")
fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{TOT},loudnorm=I=-24:TP=-3,"
          f"equalizer=f=2200:t=q:w=1.5:g=-3,afade=t=in:d=1.2,afade=t=out:st={TOT-3.5}:d=3.5[mu]")
fc.append("[mu][vk]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=600[md]")
fc.append(f"[md][vm]amix=inputs=2:normalize=0:duration=longest,atrim=0:{TOT},alimiter=limit=0.9,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11[out]")
run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", f"{W}/mix.wav"])

out = j(C.get("out", "reel.mp4"))
run(["ffmpeg", "-y", "-v", "error", "-i", f"{W}/video.mp4", "-i", f"{W}/mix.wav", "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])
json.dump(dict(D=D, S=S, END=END, TOT=TOT), open(f"{W}/timing.json", "w"))
print("OK", out, round(dur(out), 2), "s")
