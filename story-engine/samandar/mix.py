import subprocess,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;D=45.5;N=int(D*sr)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r): e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a)**1.5 if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
mix=np.zeros((N,2))
vo=ld('audio/vo.wav');v=np.zeros((N,2));v[:min(N,len(vo))]=vo[:N]
rms=np.sqrt(uniform_filter1d((v**2).mean(1),int(.12*sr)));act=np.clip(rms/.03,0,1);act=uniform_filter1d(act,int(.30*sr));duck=(1-.52*act)[:,None]
mu=ld('audio/music.mp3')[:N];mu=mu*env(len(mu),.02,.6);db=lambda x:10**(x/20)
mus=np.zeros((N,2));mus[:len(mu)]=mu;mix+=mus*db(-6.0)*duck
def put(p,at,dur,g,a,r,off=0,lp=None):
    x=ld(p)[int(off*sr):int((off+dur)*sr)]
    if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0)
    x=x*env(len(x),a,r)*db(g);i=int(at*sr);n=min(len(x),N-i);mix[i:i+n]+=x[:n]*(1-.25*act[i:i+n,None])
Q='/home/claude/himalaya/audio/quake1.mp3'
x=ld(Q);e=np.sqrt(uniform_filter1d((x**2).mean(1),2400));o=max(0,int(np.argmax(e>.35*e.max()))/sr-.15)
x=ld('audio/ice.mp3');e=np.sqrt(uniform_filter1d((x**2).mean(1),1200));oi=max(0,int(np.argmax(e>.45*e.max()))/sr-.04);print('ice onset',oi)
F_='audio/flood.mp3'
put('audio/ice.mp3',0,3.4,-3.5,.005,1.6,oi)
put(F_,.35,3.6,-9,1.0,.5,1)
put(F_,3.7,3.2,-6,.25,.5,5)                    # water climbs over the town
for a,b in((6.8,1.7),(8.44,.75),(9.06,.7),(9.62,1.0)): put(F_,a,b,-8,.12,.25,3+a)
put(F_,10.45,5.4,-9,.4,1.6,8)
put(F_,17.5,5.2,-8,.8,.7,14)
put(F_,22.86,1.5,-10,.15,.5,3)
put(F_,30.2,1.6,-12,.2,.6,18,1400);put(F_,32.1,3.5,-11,.9,.6,9,2600)
put(F_,35.7,5.6,-15,.5,1.4,2,2600)
for a,g in((4.92,-8),(16.5,-9),(22.08,-3.5),(25.38,-8),(33.58,-9)): put(Q,a,2.6,g,.02,2.0,o)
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
