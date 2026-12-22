import numpy as np,subprocess
SR=48000
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
m=ld('/home/claude/amer/audio/m2.mp3');mono=m.mean(1)
# exact first downbeat
env=np.abs(mono);i0=np.argmax(env[int(.4*SR):int(1.2*SR)]>.12*env.max())/SR+.4
# refine the grid: maximise low-band onset at i0+2.5k
from scipy.signal import butter,sosfilt
lo=np.abs(sosfilt(butter(4,150,'low',fs=SR,output='sos'),mono));h=480;e=lo[:len(lo)//h*h].reshape(-1,h).mean(1);d=np.maximum(0,np.diff(e,prepend=0))
best=max(((sum(d[min(len(d)-1,int((t0+2.5*k*b)*100)+j)] for k in range(22) for j in(0,1,2)),t0,b) for t0 in np.arange(.55,.75,.005) for b in (.998,.999,1.,1.001,1.002)));print('first onset',i0,'grid',best)
t0,b=best[1],best[2]*2.5
bar=lambda k:t0+b*k-.012     # cut 12 ms before the beat
dur=39.2;out=np.zeros((int((dur+.0)*SR)+SR,2),np.float32)
def put(vt,k0,nb,tail=.03):
    a=int(bar(k0)*SR);n=int(nb*b*SR);f=int(tail*SR);seg=m[a:a+n+f].copy();r=np.linspace(0,1,int(.008*SR))[:,None];seg[:len(r)]*=r;seg[-f:]*=np.linspace(1,0,f)[:,None];o=max(0,int((vt-.012)*SR));out[o:o+len(seg)]+=seg[:len(out)-o]
put(0,0,2);put(5,5,7);put(22.5,2,3);
a=int(bar(19)*SR);seg=m[a:a+int((dur-30+.012)*SR)].copy();o=int((30-.012)*SR);r=np.linspace(0,1,int(.008*SR))[:,None];seg[:len(r)]*=r;out[o:o+len(seg)]+=seg
print('final hit at video',30+3*b)
# sunset bars slightly softer, finale fuller
t=np.arange(len(out))/SR;g=np.interp(t,[0,4.98,5,22.4,22.6,29.9,30,99],[.92,.92,.95,.95,.9,.9,1.06,1.06]);out*=g[:,None]
bd=ld('/home/claude/amer/audio/birds.mp3');n=int(5.2*SR);x=bd[:n]*np.interp(np.arange(n)/SR,[0,.2,2.4,5.2],[1,1,.8,0])[:,None];out[:n]+=x*(.11/np.sqrt((bd**2).mean()+1e-9))*.55
fw=ld('/home/claude/amer/audio/fw.mp3');s=int(29.9*SR);n=min(len(fw),len(out)-s);out[s:s+n]+=fw[:n]*(.10/np.sqrt((fw**2).mean()+1e-9))*.55
L=int(dur*SR);out=out[:L];f=int(.35*SR);out[-f:]*=np.linspace(1,0,f)[:,None]**1.3
out*=.9/np.abs(out).max();out.astype(np.float32).tofile('/home/claude/amer/audio/mix.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /home/claude/amer/audio/mix.f32 -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 /home/claude/amer/audio/mix.wav',shell=True)
