# joins the seven voice parts, shortens long pauses; writes audio/vo.wav + audio/map.json
import subprocess,re,json,numpy as np
SR=48000;KEEP=.52;GAP=.62;out=[];M=[];T=.35;out.append(np.zeros(int(T*SR),np.float32))
for k in range(1,8):
    f=f'audio/v{k}.mp3';a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32);D=len(a)/SR
    log=subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=n=-42dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    st=[max(0,float(x)) for x in re.findall(r'silence_start: (-?[\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]+[D]
    S=list(zip(st,en));a0=S[0][1]-.06 if S and S[0][0]<.05 else 0;a1=S[-1][0]+.12 if S and S[-1][1]>D-.1 else D
    cuts=[a0]
    for s,e in S:
        if s<=a0+.01 or e>=a1: continue
        if e-s>KEEP: m=KEEP/2;cuts+=[s+m,e-m]
    cuts.append(a1);seg=[(cuts[i],cuts[i+1]) for i in range(0,len(cuts),2)];L=[]
    for x,y in seg:
        b=a[int(x*SR):int(y*SR)].copy();n=min(240,len(b)//4);b[:n]*=np.linspace(0,1,n);b[-n:]*=np.linspace(1,0,n);out.append(b);L.append([x,y,T]);T+=len(b)/SR
    M.append(L);out.append(np.zeros(int(GAP*SR),np.float32));T+=GAP;print(k,round(D,1),'->',round(L[-1][2]+L[-1][1]-L[-1][0]-L[0][2],1),'start',round(L[0][2],2))
v=np.concatenate(out);open('/tmp/vo.f32','wb').write(v.tobytes());subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i /tmp/vo.f32 -ac 2 audio/vo.wav',shell=True)
json.dump(dict(map=M,T=T),open('audio/map.json','w'));print('total',round(T,1))
