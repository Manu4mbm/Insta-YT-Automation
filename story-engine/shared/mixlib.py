import subprocess,numpy as np,json
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
sr=48000;db=lambda x:10**(x/20)
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
def env(n,a,r):
    e=np.ones(n);a=int(a*sr);r=int(r*sr);e[:a]=np.linspace(0,1,a) if a else 1;e[n-r:]*=np.linspace(1,0,r)**1.3;return e[:,None]
class Mix:
    def __init__(s,D,music,mg=-9.5,duck=.52,fade=.6,moff=0):
        s.N=int(D*sr);s.mix=np.zeros((s.N,2));vo=ld('audio/vo.wav')[:s.N];s.v=np.zeros((s.N,2));s.v[:len(vo)]=vo;rms=np.sqrt(np.maximum(0,uniform_filter1d((s.v**2).mean(1),int(.10*sr))));s.act=uniform_filter1d(np.clip(rms/.03,0,1),int(.24*sr))
        mu=ld(music)[int(moff*sr):][:s.N];lv=np.sqrt(np.maximum(1e-9,uniform_filter1d((mu**2).mean(1),int(3.0*sr))));ref=np.percentile(lv,50);mu=mu*np.clip((ref/lv)**.85,.4,2.2)[:,None]*(10**(-20/20)/ref);mu=mu*env(len(mu),.004,fade);s.mix[:len(mu)]+=mu*db(mg)*(1-duck*s.act)[:len(mu),None]
    def put(s,p,at,dur,g,a=.005,r=.08,off=0,hp=None,lp=None):
        p=p if '/' in p else f'audio/{p}.mp3';x=ld(p);x=x[int(off*sr):int((off+dur)*sr)]
        if hp: x=sosfilt(butter(2,hp,'high',fs=sr,output='sos'),x,axis=0)
        if lp: x=sosfilt(butter(2,lp,fs=sr,output='sos'),x,axis=0)
        x=x/max(1e-6,np.abs(x).max());x=x*env(len(x),a,min(r,len(x)/sr*.9))*db(g);i=int(max(0,at)*sr);m=min(len(x),s.N-i);s.mix[i:i+m]+=x[:m]
    def done(s,TL,vg=1.08):
        mix=s.mix+s.v*vg;pk=np.abs(mix).max();q=max(1,pk/.98);mix/=q;open('/tmp/mx.f32','wb').write(mix.astype(np.float32).tobytes());base=['ffmpeg','-v','info','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/mx.f32']
        o=subprocess.run(base+['-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):])
        subprocess.run(base+['-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','audio/final.wav'],capture_output=True)
        print(' '.join(subprocess.run('ffmpeg -i audio/final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True,capture_output=True,text=True).stdout.split()));b=mix-s.v*vg/q
        for n,a,e in TL: z=slice(int(a*sr),int(e*sr));r=lambda k:20*np.log10(np.sqrt((k[z]**2).mean())+1e-9);print(n,round(r(s.v*vg/q),1),round(r(b),1),end=' | ')
        print()
