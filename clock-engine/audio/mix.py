import numpy as np,subprocess
SR=48000;D='/home/claude/jaipur/audio/'
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
m=ld('m2.mp3');BAR=2.5;dur=55.0;out=np.zeros((int((dur+1)*SR),2),np.float32)
seq=[(0,0,14),(14,16,2),(16,18,1),(17,15,1),(18,17,2),(20,20,2)]   # (video bar, music bar, count)
F=int(.030*SR);pre=int(.012*SR)
for vb,mb,n in seq:
    a=int(mb*BAR*SR)-pre;b=int((mb+n)*BAR*SR)-pre+F;a0=max(a,0);s=m[a0:b].copy();o=int(vb*BAR*SR)-pre+(a0-a);
    if vb>0: s[:F]*=np.sqrt(np.linspace(0,1,F))[:,None]
    if vb+n<22: s[-F:]*=np.sqrt(np.linspace(1,0,F))[:,None]
    o=max(o,0);e=min(len(out),o+len(s));out[o:e]+=s[:e-o]
mus=out.copy();r=np.sqrt((mus[:int(35*SR)]**2).mean())
def add(x,t,g,fi=.02,fo=.4,L=None):
    n=len(x) if L is None else min(len(x),int(L*SR));x=x[:n].copy();a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];o=int(t*SR);e=min(len(out),o+n);k=g*r/np.sqrt((x**2).mean()+1e-9);out[o:e]+=x[:e-o]*k
ge=ld('gears.mp3');th=ld('thud.mp3');wa=ld('water.mp3');fw=ld('fw.mp3');bi=ld('birds.mp3')
pk=np.argmax(np.abs(th).max(1)>.35*np.abs(th).max())/SR
for i,(t,L) in enumerate(((0.05,2.2),(2.25,3.6),(10,3.0),(16.25,3.0),(22.5,3.0),(28.75,3.0),(41.25,3.2),(48.9,1.8))): add(ge[int((i*1.35%9)*SR):],t,.34,L=L,fo=.7)
for t,g in((2.25,.55),(10,.5),(16.25,.5),(22.5,.5),(28.75,.5),(41.25,.6),(50.0,.55)): add(th,max(0,t-pk),g)
add(wa,34.95,.62,fi=.05,fo=1.2,L=5.2);add(bi,24.1,.30,fi=.15,fo=.8,L=3.2);add(fw,44.9,.38,fi=.15,fo=.5,L=2.8);add(fw[int(6*SR):],50.0,.36,fi=.2,fo=.8,L=4.6)
out=out[:int(dur*SR)];f=int(.40*SR);out[-f:]*=np.linspace(1,0,f)[:,None]**1.2;out*=.9/np.abs(out).max();out.astype(np.float32).tofile(D+'mix.f32')
subprocess.run(f'ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i {D}mix.f32 -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 {D}mix.wav',shell=True)
print(subprocess.run(f'ffmpeg -i {D}mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3',shell=True,capture_output=True,text=True).stdout)
