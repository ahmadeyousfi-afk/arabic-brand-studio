"""watch_gemini.py — a critic eye: send a video to a multimodal model, get timestamped notes + score.
Usage: PYTHONUTF8=1 python watch_gemini.py reel.mp4 [ref.mp4]    |   --vs A.mp4 B.mp4
Env: GEMINI_API_KEY (never hard-code keys). Set BRAND_RULES to your hard rules.
Pairwise (--vs) is more reliable than an absolute score."""
import base64, json, os, subprocess, sys, tempfile, urllib.request, urllib.error

RULES = os.environ.get("BRAND_RULES", "no camera shake or jitter, no text over scenes (end card only), "
        "slow luxurious motion, calm single voice, real soft music")

def small(src):
    out = os.path.join(tempfile.gettempdir(), "wg_" + str(abs(hash(src))) + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", "scale=-2:960,fps=15", "-c:v", "libx264",
                    "-b:v", "1500k", "-c:a", "aac", "-b:a", "64k", out], check=True)
    return out

def part(v):
    return {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(open(small(v), "rb").read()).decode()}}

ASK = ("You are a strict creative director for luxury product ads. Critique the FIRST video (a 9:16 reel). "
       f"The owner's hard rules: {RULES}. Report with timestamps: shake/jitter or interpolation artifacts, overlaid text, "
       "label distortion, pacing, lighting/grade, transitions, audio. Then a score /10 and the 3 most important fixes. "
       "{extra}Be concise.")
VS = ("Two candidate cuts (A then B) of the same luxury product reel. Ignore audio. Which looks MORE premium and less "
      "AI-artificial? Answer JSON: {winner:'A'|'B', margin:'slight'|'clear'|'large', A_strengths, A_weaknesses, B_strengths, B_weaknesses}.")

def ask(parts):
    for m in ["gemini-2.5-flash", "gemini-2.5-pro"]:
        r = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
            json.dumps({"contents": [{"parts": parts}]}).encode(),
            {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        try:
            j = json.load(urllib.request.urlopen(r, timeout=600))
            print(f"[{m}]\n" + j["candidates"][0]["content"]["parts"][0]["text"]); return
        except urllib.error.HTTPError as e:
            print(m, "ERR", e.code, file=sys.stderr)

if sys.argv[1] == "--vs":
    ask([{"text": VS}, part(sys.argv[2]), part(sys.argv[3])])
else:
    vids = sys.argv[1:3]
    extra = "The SECOND video is a professional reference; compare. " if len(vids) > 1 else ""
    ask([{"text": ASK.format(extra=extra)}] + [part(v) for v in vids])
