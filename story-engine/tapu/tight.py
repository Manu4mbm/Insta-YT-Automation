import subprocess,numpy as np,json
sr=48000;T=1.07
raw=subprocess.run("ffmpeg -v error -i audio/voice.mp3 -ar 48000 -ac 1 -f f32le -".split(),capture_output=True).stdout
b=np.frombuffer(raw,np.float32);dur=len(b)/sr
log=subprocess.run("ffmpeg -i audio/voice.mp3 -af silencedetect=n=-42dB:d=0.2 -f null -".split(),capture_output=True,text=True).stderr
st=[float(l.split("silence_start: ")[1].split()[0]) for l in log.splitlines() if "silence_start" in l]
en=[float(l.split("silence_end: ")[1].split()[0]) for l in log.splitlines() if "silence_end" in l]
print(list(zip(st,en))[:3],dur)
# section breaks (raw time of silence start) get more air
sec=[3.608,8.153,16.538,19.573,23.727,28.491,31.222,35.793,40.15,46.281]
segs=[];cur=max(0,en[0]-0.03) if st[0]<0.05 else 0.0
for s,e in zip(st,en):
    if s<0.05: continue
    if e>dur-0.1: segs.append((cur,min(dur,s+0.2)));cur=None;break
    g=0.52 if min(abs(s-x) for x in sec)<0.1 else min(e-s,0.30 if e-s>0.45 else 0.2)
    g=min(g,e-s); segs.append((cur,s+g*0.6)); cur=e-g*0.4
if cur is not None: segs.append((cur,dur))
f=int(0.006*sr);out=[]
for x,y in segs:
    c=b[int(x*sr):int(y*sr)].copy();r=np.linspace(0,1,f);c[:f]*=r;c[-f:]*=r[::-1];out.append(c)
out=np.concatenate(out);LEAD=0.0
def mp(t):
    acc=0
    for x,y in segs:
        if t<=y: return (acc+max(0,t-x))/T
        acc+=y-x
    return acc/T
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-af",f"atempo={T},highpass=f=70,loudnorm=I=-15:TP=-1.5","-ar","48000","audio/vo.wav"],input=out.tobytes())
print('end',len(out)/sr/T,[ (round(t,2),round(mp(t),2)) for t in [0]+sec+[dur]])
json.dump({'segs':segs,'T':T},open('audio/segs.json','w'))
