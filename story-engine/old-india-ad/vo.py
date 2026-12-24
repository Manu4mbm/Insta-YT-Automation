import numpy as np,subprocess,json
sr=48000;T=1.06;B=.6
b=np.frombuffer(subprocess.run("ffmpeg -v error -i audio/voice.mp3 -ar 48000 -ac 1 -f f32le -".split(),capture_output=True).stdout,np.float32)
sil=[(.698889,1.1244),(1.87392,2.07866),(2.94311,3.41508),(4.55447,4.99798),(5.71553,6.03771),(7.77311,8.29866),(9.7117,10.1956),(10.7199,11.1453),(11.8451,12.2158),(12.8914,13.2614),(14.0748,14.3287),(15.1563,15.6014),(16.1949,16.5117),(17.5519,17.9838),(19.002,19.3717),(20.2745,20.5988),(22.3874,22.8106),(24.6699,25.122),(26.1404,26.5561),(27.0339,27.3756),(27.8822,28.258),(29.0494,29.373),(30.1751,30.5979),(31.5291,31.9166),(33.015,33.4157),(34.3328,34.7799),(35.5336,35.9777),(36.4705,36.6877)]
N='slate phone antenna cassette surahi lantern fan marbles radio trunk scooter charpai roof'.split()
bt=dict(zip(N,[8,5,5,3,4,4,4,3,4,5,4,5,7]))
st=[.085,4.998,8.299,11.145,13.261,15.601,17.984,20.599,22.811,25.122,28.258,30.598,33.416];en=[4.554,7.773,10.72,12.891,15.156,17.552,20.2745,22.387,24.67,27.882,30.175,33.015,37.304]
lead=dict(slate=.10,phone=.28,antenna=.12,cassette=.12,surahi=.14,lantern=.16,fan=.14,marbles=.06,radio=.10,trunk=.12,scooter=.14,charpai=.20,roof=.45)
gap={'slate':[.30,.10,.34],'phone':[.26],'antenna':[.62],'cassette':[.20],'surahi':[.22],'lantern':[.42],'fan':[.24],'trunk':[.34,.24],'scooter':[.30],'charpai':[.34],'roof':[.42,.36,.16]}
words=json.load(open('audio/words_raw.json'))
tot=sum(bt.values())*B;out=np.zeros(int(tot*sr)+sr);t0=0;S={};W=[]
f=int(.006*sr);r=np.linspace(0,1,f)
for n,a,e in zip(N,st,en):
    sl=[(x,y) for x,y in sil if x>a+.05 and y<e-.05];g=gap.get(n,[.2]*len(sl));assert len(g)>=len(sl),(n,len(sl))
    cuts=[];cur=a-.03
    pieces=[]
    for (x,y),k in zip(sl,g):
        k=min(k*T,y-x) if k*T<y-x else k*T
        if k<=y-x: pieces.append((cur,x+k*.5,0));cur=y-k*.5
        else: pieces.append((cur,(x+y)/2,k-(y-x)));cur=(x+y)/2
    pieces.append((cur,e+.10,0));buf=[];m=[];acc=0
    for x,y,ex in pieces:
        c=b[int(x*sr):int(y*sr)].copy();c[:f]*=r;c[-f:]*=r[::-1];buf+=[c,np.zeros(int(ex*sr),np.float32)];m.append((x,y,acc));acc+=(y-x)+ex
    raw=np.concatenate(buf);v=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar","48000","-ac","1","-i","-","-af",f"atempo={T},highpass=f=70","-f","f32le","-ar","48000","-ac","1","-"],input=raw.tobytes(),capture_output=True).stdout,np.float32)
    s=t0+lead[n];i=int(s*sr);out[i:i+len(v)]+=v;dur=bt[n]*B
    print(f'{n:9s} {t0:6.2f}-{t0+dur:6.2f} speech {s:6.2f}-{s+len(v)/sr-.09:6.2f} spare {t0+dur-(s+len(v)/sr-.09):.2f}')
    ws=[]
    for w in words:
        if w['start']>=a-.12 and w['start']<e-.02:
            q=[(x,y,z) for x,y,z in m if w['start']<=y] ;x,y,z=q[0];ws.append([w['text'],round((max(w['start'],x)-x+z)/T+lead[n],3)])
    S[n]=dict(t0=round(t0,3),dur=round(dur,3),words=ws);t0+=dur
out=out[:int(tot*sr)]
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-af","loudnorm=I=-15:TP=-1.5","-ar","48000","audio/vo.wav"],input=out.astype(np.float32).tobytes())
json.dump(S,open('audio/scenes.json','w'),ensure_ascii=False,indent=0)
for n in N: print(n,' '.join(f'{a}@{t}' for a,t in S[n]['words']))
print('total',tot)
