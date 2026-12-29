import subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;D=48.3;N=int(D*sr)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r): e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a)**1.5 if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
mix=np.zeros((N,2))
vo=ld('audio/vo.wav');v=np.zeros((N,2));v[:min(N,len(vo))]=vo[:N]
rms=np.sqrt(uniform_filter1d((v**2).mean(1),int(.12*sr)));act=np.clip(rms/.03,0,1);act=uniform_filter1d(act,int(.30*sr));duck=(1-.52*act)[:,None]
db=lambda x:10**(x/20)
M_=ld('audio/music.mp3');mus=np.zeros((N,2))
for at,end,off,fi,fo in [(0, 48.3, 2.3, 0.02, 0.7)]:
    x=M_[int(off*sr):int((off+end-at)*sr)];x=x*env(len(x),fi,fo);i=int(at*sr);n=min(len(x),N-i);mus[i:i+n]+=x[:n]
gate=np.interp(np.arange(N)/sr,[0,9.5,9.65,10.8,11.1,99],[1,1,.12,.12,1,1])[:,None]
mix+=mus*gate*db(-4.0)*duck
def put(p,at,dur,g,a,r,off=0,lp=None):
    x=ld(p)[int(off*sr):int((off+dur)*sr)]
    if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0)
    x=x*env(len(x),a,r)*db(g);x=np.tanh(x*1.0)/1.0;i=int(at*sr);n=min(len(x),N-i);mix[i:i+n]+=x[:n]*(1-.25*act[i:i+n,None])
def tone(at,dur,f0,f1,g,dec=3.,h=(1,.3)):
    n=int(dur*sr);t=np.arange(n)/sr;f=f0*(f1/f0)**(t/dur);p=2*np.pi*np.cumsum(f)/sr;x=sum(a*np.sin(p*(k+1)) for k,a in enumerate(h))*np.exp(-t*dec);x[:240]*=np.linspace(0,1,240);x[-960:]*=np.linspace(1,0,960);i=int(at*sr);n=min(n,N-i);mix[i:i+n]+=(x[:n]*db(g))[:,None]
Q='/home/claude/himalaya/audio/quake1.mp3'
x=ld(Q);e=np.sqrt(uniform_filter1d((x**2).mean(1),2400));o=max(0,int(np.argmax(e>.35*e.max()))/sr-.15)

tone(1.10,1.15,620,120,-24,.8)                       # the red runs back
put(Q,6.02,2.6,-3,.02,2.0,o)                         # seal
put('audio/tear.mp3',9.72,1.7,24,.01,.5,1.15);put('audio/tear2.mp3',9.85,1.4,24,.05,.5,3.2);put(Q,9.74,1.8,-10,.02,1.4,o)
for a,g in((14.66,-10),(15.36,-10),(16.07,-10),(16.86,-10),(17.33,-10)): put(Q,a,1.4,g,.02,1.0,o)
for i in range(11): tone(18.25+i*.07,.5,1400+130*i,1400+130*i,-33,7,(1,.4,.2))
put(Q,20.70,2.2,-10,.02,1.6,o)
for i in range(18): tone(22.95+i*.085,.35,2300-85*i,2200-85*i,-34,9,(1,.4))
put(Q,24.48,2.4,-7,.02,1.8,o)
put('audio/cric.mp3',27.50,1.0,12,.002,.5,1.78);put('audio/cric2.mp3',28.28,.8,14,.002,.4,.95)
put('audio/train2.mp3',29.62,2.3,-5,.02,.8,.05);put('audio/train.mp3',30.7,1.2,6,.1,.5,1.6)
put('audio/ships.mp3',32.3,5.5,8,.02,1.5,.95);put('audio/ships2.mp3',35.2,4.2,8,.1,1.2,1.0)
put(Q,34.24,2.6,-5,.02,2.0,o)
for a in(35.4,37.6,38.05): put(Q,a,1.4,-11,.02,1.0,o)
put(Q,40.60,2.6,-8,.02,2.0,o)
for i in range(9): tone(41.75+i*.09,.7,1900+160*i,1900+160*i,-35,5,(1,.3))
tone(46.95,1.2,120,560,-25,.2)
mix+=v*1.06
pk=np.abs(mix).max();print('peak',pk);mix/=max(1,pk/.98)
open('/tmp/mix.f32','wb').write(mix.astype(np.float32).tobytes())
base=['ffmpeg','-v','info','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/mix.f32']
import json,re
o=subprocess.run(base+['-af','loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):])
subprocess.run(base+['-af',f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','audio/final.wav'],capture_output=True)
print(subprocess.run('ffmpeg -i audio/final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -4',shell=True,capture_output=True,text=True).stdout)
# voice vs bed in each 5 s
b=mix/1-v*1.06/max(1,pk/.98)
for t in range(0,45,5):
    s=slice(t*sr,(t+5)*sr);r=lambda q:20*np.log10(np.sqrt((q[s]**2).mean())+1e-9);print(t,round(r(v*1.06/max(1,pk/.98)),1),round(r(b),1))
