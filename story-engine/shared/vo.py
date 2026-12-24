# tighten pauses, speed up a little, map every word to its new time
import sys;sys.path.insert(0,"src")
import numpy as np,subprocess,json,sys
from cfg import T,GAPS,HOLD,FIX,CUTS
sr=48000
b=np.frombuffer(subprocess.run("ffmpeg -v error -i audio/voice.mp3 -ar 48000 -ac 1 -f f32le -".split(),capture_output=True).stdout,np.float32);dur=len(b)/sr
log=subprocess.run("ffmpeg -i audio/voice.mp3 -af silencedetect=n=-40dB:d=0.18 -f null -".split(),capture_output=True,text=True).stderr
st=[float(l.split("silence_start: ")[1].split()[0]) for l in log.splitlines() if "silence_start" in l];en=[float(l.split("silence_end: ")[1].split()[0]) for l in log.splitlines() if "silence_end" in l]
z=sorted([(a,b) for a,b in zip(st,en) if not any(b>x and a<y for x,y in CUTS)]+[(a,b) for a,b in CUTS]);st=[a for a,_ in z];en=[b for _,b in z]
cur=0. if not(st and st[0]<.05) else en[0]-.03
P=[];lens=[]
for s,e in zip(st,en):
    if s<.05: continue
    if e>dur-.12: P.append((cur,min(dur,s+.12),0));cur=None;break
    k=GAPS(s,e);g=[v for t,v in HOLD if s-.05<=t<=e+.05];k=(g[0] if g else k)*T
    if k<=e-s: P.append((cur,s+k*.45,0));cur=e-k*.55
    else: m=(s+e)/2;P.append((cur,m,k-(e-s)));cur=m
if cur is not None: P.append((cur,dur,0))
f=int(.006*sr);r=np.linspace(0,1,f);buf=[];M=[];acc=0
for x,y,ex in P:
    c=b[int(x*sr):int(y*sr)].copy();c[:f]*=r;c[-f:]*=r[::-1];buf+=[c,np.zeros(int(ex*sr),np.float32)];M.append((x,y,acc));acc+=(y-x)+ex
def mp(t):
    for x,y,a in M:
        if t<=y: return (max(t,x)-x+a)/T
    return acc/T
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-af",f"atempo={T},highpass=f=70,loudnorm=I=-15:TP=-1.5","-ar","48000","audio/vo.wav"],input=np.concatenate(buf).tobytes())
raw=[w for w in json.load(open('audio/words_raw.json')) if w.get('type','word')=='word'];W=[];tag=False
for w in raw:
    x=w['text']
    if any(a<=w['start']<b-.02 for a,b in CUTS): continue
    if '[' in x: tag=True
    if not tag: W.append([FIX.get(x,x),round(mp(w['start']),3),round(mp(w['end']),3)])
    if ']' in x: tag=False
# drop leading style words that the recogniser lists without a bracket
while W and W[0][0].isascii(): W.pop(0)
json.dump(dict(words=W,end=acc/T),open('audio/w.json','w'),ensure_ascii=False)
print('end',round(acc/T,2),'|',' '.join(f'{a}@{s:.2f}' for a,s,e in W))
