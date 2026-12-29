import subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;D=45.9;N=int(D*sr)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r): e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a)**1.5 if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
mix=np.zeros((N,2))
vo=ld('audio/vo.wav');v=np.zeros((N,2));v[:min(N,len(vo))]=vo[:N]
rms=np.sqrt(uniform_filter1d((v**2).mean(1),int(.12*sr)));act=np.clip(rms/.03,0,1);act=uniform_filter1d(act,int(.30*sr));duck=(1-.52*act)[:,None]
db=lambda x:10**(x/20)
M_=ld('audio/music.mp3');mus=np.zeros((N,2))
for at,end,off,fi,fo in [(0, 36.75, 3.2, 0.02, 0.5), (36.35, 45.9, 38.85, 0.35, 0.7)]:
    x=M_[int(off*sr):int((off+end-at)*sr)];x=x*env(len(x),fi,fo);i=int(at*sr);n=min(len(x),N-i);mus[i:i+n]+=x[:n]
mix+=mus*db(-6.0)*duck
def put(p,at,dur,g,a,r,off=0,lp=None):
    x=ld(p)[int(off*sr):int((off+dur)*sr)]
    if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0)
    x=x*env(len(x),a,r)*db(g);x=np.tanh(x*1.0)/1.0;i=int(at*sr);n=min(len(x),N-i);mix[i:i+n]+=x[:n]*(1-.25*act[i:i+n,None])
def tone(at,dur,f0,f1,g,dec=3.,h=(1,.3)):
    n=int(dur*sr);t=np.arange(n)/sr;f=f0*(f1/f0)**(t/dur);p=2*np.pi*np.cumsum(f)/sr;x=sum(a*np.sin(p*(k+1)) for k,a in enumerate(h))*np.exp(-t*dec);x[:240]*=np.linspace(0,1,240);x[-960:]*=np.linspace(1,0,960);i=int(at*sr);n=min(n,N-i);mix[i:i+n]+=(x[:n]*db(g))[:,None]
Q='/home/claude/himalaya/audio/quake1.mp3'
x=ld(Q);e=np.sqrt(uniform_filter1d((x**2).mean(1),2400));o=max(0,int(np.argmax(e>.35*e.max()))/sr-.15)

put('audio/sink.mp3',1.35,2.6,9,.01,.9,0)
put('audio/sink2.mp3',2.0,1.4,7,.05,.6,.2)
for a,g in((6.52,-10),(8.38,-9),(9.93,-8),(10.28,-9),(18.0,-9),(26.0,-3.5),(28.1,-10),(30.78,-9),(32.25,-9),(35.60,-9),(41.62,-5)): put(Q,a,2.6,g,.02,2.0,o)
for a in(12.1,13.3,14.5,15.7,16.7): tone(a,1.1,1180,1170,-27,3.2)
tone(17.12,.75,900,140,-24,1.2)
put('audio/volc.mp3',18.02,3.0,-9,.01,1.2,.1);put('audio/volc2.mp3',19.6,2.0,-12,.4,.8,.2)
put('audio/sink2.mp3',20.95,2.0,9,.02,.8,.1)
put('audio/drain.mp3',22.55,4.6,6,.05,1.6,.1);put('audio/drain2.mp3',23.4,3.2,6,.2,1.4,.3)
put('audio/flag.mp3',36.48,6.2,-9,.12,1.4,0)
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
