import sys,subprocess,numpy as np,librosa
def load(f):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","22050","-"],capture_output=True).stdout
    return np.frombuffer(b,np.float32),22050
def ear(f):
    y,sr=load(f);d=len(y)/sr
    f0,v,_=librosa.pyin(y,fmin=70,fmax=300,sr=sr,frame_length=1024)
    f0=f0[~np.isnan(f0)]
    st=12*np.log2(f0/np.median(f0))
    rms=librosa.feature.rms(y=y,hop_length=256)[0];sil=(rms<0.1*rms.max()).mean()
    dpitch=np.abs(np.diff(st))
    return dict(dur=round(d,2),pitch_sd_st=round(st.std(),2),pitch_range_st=round(np.ptp(np.percentile(st,[5,95])),1),jitter=round(np.median(dpitch),2),silence=round(sil,2),
      flat=round(float(librosa.feature.spectral_flatness(y=y).mean()),4))
if __name__=="__main__":
    for f in sys.argv[1:]:print(f.split("/")[-1],ear(f))
