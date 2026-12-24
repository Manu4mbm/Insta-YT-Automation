import subprocess,numpy as np,json
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;D=36.6;N=int(D*sr);db=lambda x:10**(x/20)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r): e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a) if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
mix=np.zeros((N,2));vo=ld('audio/vo.wav')[:N];v=np.zeros((N,2));v[:len(vo)]=vo
rms=np.sqrt(np.maximum(0,uniform_filter1d((v**2).mean(1),int(.10*sr))));act=uniform_filter1d(np.clip(rms/.03,0,1),int(.22*sr))
mu=ld('audio/music.mp3')[:N];mus=mu*env(len(mu),.003,.45);mix[:len(mus)]+=mus*db(-9.5)*(1-.50*act)[:len(mus),None]
S=json.load(open('audio/scenes.json'))
def put(n,at,dur,g,a=.005,r=.08,off=0,hp=None):
    x=ld(f'audio/{n}.mp3');x=x/np.abs(x).max();x=x[int(off*sr):int((off+dur)*sr)]
    if hp: x=sosfilt(butter(2,hp,'high',fs=sr,output='sos'),x,axis=0)
    x=x/max(1e-6,np.abs(x).max());x=x*env(len(x),a,r)*db(g);i=int(at*sr);m=min(len(x),N-i);mix[i:i+m]+=x[:m]
def onset(n,lo=0,hi=99,th=.4):
    x=np.abs(ld(f'audio/{n}.mp3').mean(1))[int(lo*sr):int(min(hi,60)*sr)];return lo+np.argmax(x>th*x.max())/sr
T=lambda s,w,o=0:S[s]['t0']+dict((a,b) for a,b in S[s]['words'])[w]+o
t0=lambda s:S[s]['t0']
print({n:round(onset(n),2) for n in('ring','static','reel','water','match','marble','slap','kick','trunk','chalk')}, 'jingle',onset('trunk',2.2),'clack',[round(onset('marble',a,a+.6,.75),2) for a in(.4,1,1.6,2.2,2.8,3.4)])
put('chalk',.25,3.3,-19,.02,.3,.5,300)
put('ring',4.80,1.25,-13,.01,.12,.52)
put('static',T('antenna','आया',-.62),.62,-17,.01,.05,.6)
put('reel',10.80,1.72,-16,.01,.12,.3)
put('water',12.65,2.30,-17,.05,.35,.6)
put('match',T('lantern','प्रीमियम',-.06)-.16,1.2,-13,.004,.5,max(0,onset('match')-.02))
put('marble',19.80,.86,-21,.05,.05,.5);h=19.80+.86
for d,g in((0,-9),(.055,-15),(.12,-20)): put('marble',h+d-.004,.16,g,.001,.12,CL:=onset('marble',1.0,4.6,.9)-.004,900)
k=T('radio','थप्पड़',.30);o=onset('slap',0,.5,.3);put('slap',k-.01,.42,-7,.001,.2,max(0,o-.008));put('slap',k+.36,1.35,-17,.05,.3,1.3)
j=onset('trunk',2.2,4,.35);put('trunk',T('trunk','चाबी...',.02),1.1,-14,.004,.4,j-.02)
put('kick',T('scooter','किक',-.02),.95,-11,.01,.22,onset('kick',0,3,.25)-.05)
put('cricket',29.35,3.2,-24,.3,.7,3)
mix+=v*1.08
pk=np.abs(mix).max();print('peak',pk);mix/=max(1,pk/.98)
open('/tmp/mixp.f32','wb').write(mix.astype(np.float32).tobytes())
base=['ffmpeg','-v','info','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/mixp.f32']
o=subprocess.run(base+['-af','loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):])
subprocess.run(base+['-af',f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','audio/final.wav'],capture_output=True)
print(subprocess.run('ffmpeg -i audio/final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -4',shell=True,capture_output=True,text=True).stdout)
q=max(1,pk/.98);b=mix-v*1.08/q
for s in S: a=slice(int(S[s]['t0']*sr),int((S[s]['t0']+S[s]['dur'])*sr));r=lambda z:20*np.log10(np.sqrt((z[a]**2).mean())+1e-9);print(s,'voice',round(r(v*1.08/q),1),'bed',round(r(b),1))
