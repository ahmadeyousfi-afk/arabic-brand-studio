import sys,asyncio,subprocess,re,difflib,argparse,numpy as np,edge_tts
from faster_whisper import WhisperModel
ap=argparse.ArgumentParser();ap.add_argument("text");ap.add_argument("out")
ap.add_argument("--voice");ap.add_argument("--rate",default="-5%");ap.add_argument("--pitch",default="-8Hz")
a=ap.parse_args()
norm=lambda s:re.sub(r"[ً-ْـ\.\,\،\…!?؟]","",s).replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ى","ي").replace("ة","ه").split()
def variants(t):
    t=re.sub("[ًٌٍ]","",t)
    v=[t,t.replace("اللي","اللّي"),t.replace("اللي","الّلي"),t.replace("اللي","الذي")]
    return list(dict.fromkeys(v))
voices=[a.voice] if a.voice else ["ar-SA-HamedNeural","ar-AE-HamdanNeural","ar-OM-AbdullahNeural"]
m=WhisperModel("small",device="cpu",compute_type="int8")
def hear(f):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    s,_=m.transcribe(np.frombuffer(b,np.float32),language="ar");return " ".join(x.text for x in s)
async def gen(t,v,f):
    await edge_tts.Communicate(t,v,rate=a.rate,pitch=a.pitch).save(f)
ref=norm(a.text);best=(-1,)
for v in voices:
    for i,t in enumerate(variants(a.text)):
        f=f"_q{i}.mp3";asyncio.run(gen(t,v,f));h=hear(f)
        sc=difflib.SequenceMatcher(None,ref,norm(h)).ratio();print(f"{sc:.2f} {v} v{i} | {h}")
        if sc>best[0]:best=(sc,v,t,h);subprocess.run(["cp",f,a.out])
print("BEST",best[:3])
