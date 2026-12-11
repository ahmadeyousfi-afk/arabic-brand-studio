"""2.5D luxury shot from a real product photo: slow push-in + parallax (subject vs bg),
light sweep across the glass (masked to the product), drifting golden dust bokeh, vignette.
usage: python lux25d.py photo.jpg out.mp4 [dur=5] [mode=push|pan]"""
import sys,subprocess,numpy as np,cv2
from rembg import remove
src,out=sys.argv[1],sys.argv[2]; DUR=float(sys.argv[3]) if len(sys.argv)>3 else 5; MODE=sys.argv[4] if len(sys.argv)>4 else "push"
W,H,FPS=1080,1920,30
img=cv2.imread(src); img=cv2.resize(img,(int(W*1.25),int(H*1.25)),interpolation=cv2.INTER_LANCZOS4)
ok,enc=cv2.imencode(".png",img); cut=cv2.imdecode(np.frombuffer(remove(enc.tobytes()),np.uint8),cv2.IMREAD_UNCHANGED)
alpha=(cut[:,:,3].astype(np.float32)/255.0)
bg=cv2.GaussianBlur(img,(0,0),6)  # bg slightly softer -> depth
h0,w0=img.shape[:2]; rng=np.random.default_rng(7)
N=int(__import__("os").environ.get("DUST","70")); P=np.c_[rng.uniform(0,W,N),rng.uniform(0,H,N),rng.uniform(1.5,7,N),rng.uniform(-6,6,N),rng.uniform(-22,-6,N),rng.uniform(.15,.6,N)]
yy,xx=np.mgrid[0:H,0:W]; vig=np.clip(1-0.55*(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2),0.35,1)[...,None]
ease=lambda u:u*u*(3-2*u)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
  "-c:v","libx264","-crf","16","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
def crop(a,s,dx,dy):
    cw,ch=w0/s,h0/s; x=(w0-cw)/2+dx; y=(h0-ch)/2+dy
    M=np.float32([[W/cw,0,-x*W/cw],[0,H/ch,-y*H/ch]])
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
for f in range(int(DUR*FPS)):
    u=ease(f/(DUR*FPS-1))
    if MODE=="push": s_fg,s_bg,dx,dy=1.0+0.10*u,1.0+0.05*u,0,0
    else: s_fg,s_bg,dx,dy=1.06,1.04,-40+80*u,0
    B=crop(bg,s_bg,dx*0.5,dy).astype(np.float32); F=crop(img,s_fg,dx,dy).astype(np.float32); A=crop(alpha,s_fg,dx,dy)[...,None]
    fr=B*(1-A)+F*A
    # light sweep: diagonal soft band moving left->right, only on the product
    c=-0.4+1.8*u; band=np.exp(-(((xx/W)+(yy/H)*0.35-c)/0.07)**2)[...,None]
    fr+=band*A*np.array([60,120,170],np.float32)*0.9
    # golden dust bokeh
    t=f/FPS
    for x,y,r,vx,vy,a in P:
        px=int((x+vx*t)%W); py=int((y+vy*t)%H); rr=int(r*2.2)
        if rr<1: continue
        x0,x1,y0,y1=max(0,px-rr*3),min(W,px+rr*3),max(0,py-rr*3),min(H,py+rr*3)
        g=np.exp(-(((xx[y0:y1,x0:x1]-px)**2+(yy[y0:y1,x0:x1]-py)**2)/(2*rr*rr)))[...,None]
        fr[y0:y1,x0:x1]+=g*a*np.array([90,170,235],np.float32)*(0.6+0.4*np.sin(t*2+x))
    fr=fr*vig
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("OK",out)
