# sound: voice + three music beds (ducked) + a few effects, -14 LUFS
import subprocess,numpy as np,json,sys
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sys.path.insert(0,'src');from tl import g,DUR
sr=48000;N=int(DUR*sr)
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float32)
db=lambda x:10**(x/20);rms=lambda x:np.sqrt((x**2).mean())
vo=ld('audio/vo.wav');v=np.zeros((N,2),np.float32);v[:min(N,len(vo))]=vo[:N];vr=rms(v[np.abs(v[:,0])>.01]);v*=db(-17)/vr
r=np.sqrt(uniform_filter1d((v**2).mean(1),int(.12*sr)));act=uniform_filter1d(np.clip(r/.03,0,1),int(.35*sr));duck=(1-.50*act)[:,None].astype(np.float32)
mu=np.zeros((N,2),np.float32)
def bed(p,a,b,gain,off=0,fi=1.2,fo=2.0):   # loop a bed with 3 s crossfades from a to b
    x=ld(p);x=x*db(-20)/rms(x);e=len(x)-int(2.5*sr);x=x[int(off*sr):e];n=int((b-a)*sr);o=np.zeros((n,2),np.float32);p_=0;X=int(3*sr);first=True
    while p_<n:
        y=x.copy();
        if not first: y[:X]*=np.sin(np.linspace(0,np.pi/2,X))[:,None]
        y[-X:]*=np.cos(np.linspace(0,np.pi/2,X))[:,None];m=min(len(y),n-p_);o[p_:p_+m]+=y[:m];p_+=len(y)-X;first=False
    F=int(fi*sr);o[:F]*=np.linspace(0,1,F)[:,None];F=int(fo*sr);o[-F:]*=np.linspace(1,0,F)[:,None]**1.4;i=int(a*sr);m=min(n,N-i);mu[i:i+m]+=o[:m]*db(gain)
bed('audio/m1.mp3',0,g(4,7.3),-4.5,0,.05,3)
bed('audio/m2.mp3',g(4,5.0),g(6,1.0),-3.5,0,2.5,3)
bed('audio/m1.mp3',g(6,0)-1.0,g(7,64.8),-5.0,20,2.5,3)
bed('audio/m3.mp3',g(7,62.6),DUR,-1.0,0,2.5,1.2)
# quieter under the 1944 memorial
t=np.arange(N)/sr;q=np.interp(t,[g(5,29),g(5,31),g(5,46.5),g(5,49)],[1,.55,.55,1]).astype(np.float32);mu*=q[:,None]*db(-2.8)
mix=mu*duck
A='/home/claude/andaman/audio/';T_='/home/claude/tapu/audio/';R_='/home/claude/arab/audio/'
def fx(p,at,dur,gain,a=.05,r=1.,off=0,lp=None):
    x=ld(p)[int(off*sr):int((off+dur)*sr)].copy();x*=db(-18)/max(1e-4,rms(x))
    if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0).astype(np.float32)
    n=len(x);k=int(a*sr);e=np.ones(n,np.float32);e[:k]=np.linspace(0,1,k);k=int(r*sr);e[-k:]*=np.linspace(1,0,k)**1.3;i=int(at*sr);m=min(n,N-i);mix[i:i+m]+=(x*e[:,None]*db(gain))[:m]*(1-.35*act[i:i+m,None])
fx(A+'sink.mp3',g(1,3.5),2.2,-4);fx(A+'volc.mp3',g(1,17.2),3.0,-5,.2,.8);fx(R_+'hit.mp3',g(1,32.2),2.0,-7);fx(A+'drain.mp3',g(2,.5),6.3,-4,.3,1.6);fx(A+'drain2.mp3',g(2,17.0),3.6,-7,.3,1.2);fx(A+'drain.mp3',g(2,25.6),3.2,-9,.3,1.2)
fx(R_+'quake1.mp3',g(2,33.9),3.0,-12,.3,1.5);fx(A+'drain2.mp3',g(2,51.9),4.2,-7,.3,1.4);fx(A+'volc2.mp3',g(2,60.2),3.7,-6,.2,1.);fx(R_+'hit.mp3',g(2,66.9),1.6,-6);fx(R_+'hit.mp3',g(4,59.0),1.6,-6)
fx(A+'sink2.mp3',g(3,55.4),2.2,-8);fx(A+'flag.mp3',g(5,9.5),4.0,-10,.4,1.5);fx(R_+'quake2.mp3',g(6,75.6),5.0,-6,.2,2.);fx(R_+'hit.mp3',g(5,68.6),1.2,-12);fx(R_+'hit.mp3',g(5,73.7),1.2,-12);fx(R_+'hit.mp3',g(5,103),1.2,-12);fx(A+'sink.mp3',g(7,67.4),2.2,-6)
mix+=v;pk=np.abs(mix).max();mix/=max(1,pk/.98);open('/tmp/mix.f32','wb').write(mix.astype(np.float32).tobytes())
base=['ffmpeg','-v','info','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/mix.f32']
o=subprocess.run(base+['-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):])
gn=-14-float(j['input_i']);subprocess.run(base+['-af',f'volume={gn}dB,alimiter=limit=0.80:attack=4:release=80:level=false','-ar','48000','audio/final.wav'],capture_output=True);print('gain',round(gn,2),j['input_i'],j['input_tp'])
print(subprocess.run('ffmpeg -i audio/final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -4',shell=True,capture_output=True,text=True).stdout)
s=1/max(1,pk/.98)
for a in range(0,int(DUR),60):
    k=slice(a*sr,(a+60)*sr);r=lambda q:20*np.log10(rms(q[k])+1e-9);print(a//60,'voice',round(float(r(v*s)),1),'bed',round(float(r(mix-v*s)),1),end=' | ')
