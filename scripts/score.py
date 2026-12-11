import sys,re,difflib,subprocess,numpy as np
sys.path.insert(0,__import__("os").path.dirname(__file__))
from ear import ear
from faster_whisper import WhisperModel
_m=None
norm=lambda s:re.sub(r"[ً-ْـ\.\,\،\…!?؟]","",s).replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ى","ي").replace("ة","ه").split()
def score(f,text):
    global _m
    _m=_m or WhisperModel("small",device="cpu",compute_type="int8")
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    s,_=_m.transcribe(np.frombuffer(b,np.float32),language="ar");h=" ".join(x.text for x in s)
    e=ear(f);return round(difflib.SequenceMatcher(None,norm(text),norm(h)).ratio(),2),float(e["flat"]),e["dur"],h
if __name__=="__main__":print(score(sys.argv[1],sys.argv[2]))
