import subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;D=45.0;N=int(D*sr)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r): e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a)**1.5 if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
mix=np.zeros((N,2))
vo=ld('audio/vo.wav');v=np.zeros((N,2));v[:min(N,len(vo))]=vo[:N]
rms=np.sqrt(uniform_filter1d((v**2).mean(1),int(.12*sr)));act=np.clip(rms/.03,0,1);act=uniform_filter1d(act,int(.30*sr));duck=(1-.52*act)[:,None]
mu=ld('audio/music.mp3')[:N];mu=mu*env(len(mu),.02,.6);db=lambda x:10**(x/20)
mus=np.zeros((N,2));mus[:len(mu)]=mu;mix+=mus*db(-7.5)*duck
def put(p,at,dur,g,a,r,off=0,lp=None):
    x=ld(p)[int(off*sr):int((off+dur)*sr)]
    if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0)
    x=x*env(len(x),a,r)*db(g);i=int(at*sr);n=min(len(x),N-i);mix[i:i+n]+=x[:n]*(1-.25*act[i:i+n,None])
x=ld('audio/quake1.mp3');e=np.sqrt(uniform_filter1d((x**2).mean(1),2400));on=int(np.argmax(e>.35*e.max()))/sr;print('quake onset',on)
o=max(0,on-.15)
put('audio/quake1.mp3',.72,4.2,-3,.03,2.6,o);put('audio/quake1.mp3',20.42,3.2,-4.5,.03,2.2,o)
put('audio/quake2.mp3',12.3,2.6,-9,.5,1.4,.5,900);put('audio/quake2.mp3',28.75,2.8,-5,.12,1.8,.5,1400);put('audio/quake2.mp3',43.2,1.7,-11,.4,1.0,2,900)
put('audio/wind1.mp3',4.3,7.4,-13,1.0,1.5,3);put('audio/wind1.mp3',20.7,2.4,-15,.5,1.2,12)
put('audio/rain1.mp3',13.4,8.0,-7,1.2,1.0,2)
put('/home/claude/jaipur/audio/water.mp3',23.3,4.6,-10,.6,1.8,0)
put('/home/claude/jaipur/audio/water.mp3',30.4,4.2,-15,.8,1.6,0)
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
