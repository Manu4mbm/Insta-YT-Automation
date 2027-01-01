# evens out the sharpness of the fast-rendered scenes 3-8 (key frames came out crisper than the frames between them)
import subprocess,cv2,numpy as np,sys
from scipy.ndimage import maximum_filter1d,uniform_filter1d
W,H=1080,1920
def frames(p):
    r=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        b=r.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
K=lambda a:a-cv2.GaussianBlur(a,(3,3),0)
def en(im):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[200:1700:1].astype(np.float32);h=K(g);return float(np.minimum(np.abs(h),12).mean()),float(np.minimum(np.abs(K(h)),12).mean())
for s in sys.argv[1:]:
    p=f'scenes/{s}.mp4';E=np.array([en(f) for f in frames(p)]);T=uniform_filter1d(maximum_filter1d(E[:,0],13,mode='nearest'),13,mode='nearest')*.92;A=np.clip((T/E[:,0]-1)*E[:,0]/E[:,1],-.9,1.6)
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p',f'scenes/s_{s}.mp4'],stdin=subprocess.PIPE);O=[]
    lo_=0
    for f,a,e0,t in zip(frames(p),A,E[:,0],T):
        x=f.astype(np.float32);k=K(x);a0,v0=0.,e0;a*=.45;best=None
        for it in range(4):
            o=np.clip(x+k*a+.5,0,255).astype(np.uint8);v=en(o)[0]
            if best is None or abs(v-t)<abs(best[1]-t): best=(o,v)
            if abs(v-t)<.012*t: break
            g=(v-v0)/(a-a0) if abs(a-a0)>1e-4 else 1;a0,v0=a,v;a=float(np.clip(a+(t-v)/max(.08,g),-.9,1.6))
        w.stdin.write(best[0].tobytes());O.append(best[1])
    w.stdin.close();w.wait();print(s,'before',np.round(E[20:30,0],2),'after',np.round(O[20:30],2),flush=True)
