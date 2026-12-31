# cloud maps (wall / no wall) and wind ribbons
import numpy as np,cv2,struct
W,H=3500,4100;rng=np.random.default_rng(5)
lon=np.load('data/lon.npy')[5::10,5::10];lat=np.load('data/lat.npy')[5::10,5::10];dk=np.fromfile('data/F0.f32',np.float32).reshape(H,W)[5::10,5::10]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));B=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
g=lambda sd,seed:(lambda q:cv2.resize(q,(350,410),interpolation=cv2.INTER_CUBIC))(np.random.default_rng(seed).standard_normal((int(410/sd)+3,int(350/sd)+3)).astype(np.float32))
band=ss(7.2,8.6,lat)*ss(22.6,20.6,lat)
c=.80*ss(-230,-60,dk)*ss(30,-14,dk)*band                      # piled up on the windward side
c=np.maximum(c,.50*ss(-620,-220,dk)*ss(-60,-160,dk)*band*(1+.35*g(26,1)))
c=np.maximum(c,.16*ss(60,160,dk)*ss(8,11,lat)*np.clip(g(34,2),0,1.5));c1=B(np.clip(c,0,1),4)
d=.52*ss(-420,-140,dk)*ss(420,-10,dk)*band*(1+.45*g(22,3));d=np.maximum(d,.30*ss(-60,60,dk)*ss(620,260,dk)*band*np.clip(.6+.7*g(20,4),0,1.6));c2=B(np.clip(d,0,1),5)
c1.astype(np.float32).tofile('data/c1.f32');c2.astype(np.float32).tofile('data/c2.f32')
K=140;sets=[]
samp=lambda a,x,y:float(a[int(np.clip((y+20.5)*10,0,409)),int(np.clip((x+17.5)*10,0,349))])
def swirl(x,y,s): return np.sin(x*.45+s*1.7+1.3*np.sin(y*.31+s))+.6*np.sin(y*.73+s*2.9+x*.21)
def build(n,seed,step,z0,wid,ln,col,sp):
    X=[]
    for i in range(n):
        x,y=seed(i);p=[];z=z0(i)
        for k in range(K):
            zz=z
            r=step(x,y,i,k)
            if len(r)==3: dx,dy,zz=r
            else: dx,dy=r
            p+=[x,y,zz];x+=dx;y+=dy
        X.append(p+[rng.random(),sp*(.75+.5*rng.random())])
    sets.append((n,K,col,wid,ln,np.array(X,np.float32)))
sd=rng.random(4000)*20
# 0: monsoon wind that meets the wall, climbs it and slows down behind
def st0(x,y,i,k):
    d=samp(dk,x,y);a=.30+.13*swirl(x,y,sd[i]);sp=.17 if d<-40 else (.09 if d<30 else .115)
    lift=.10+.35*((i%37)/37);zz=lift+.55*ss(-110,-10,d)*ss(120,20,d);return sp*np.cos(a),sp*np.sin(a),zz
build(430,lambda i:(rng.uniform(-17,-9),rng.uniform(-17,8)),st0,lambda i:.2,.034,.22,(.55,1.05,1.65),.20)
# 1: no wall, the wind runs straight over
def st1(x,y,i,k):
    a=.24+.10*swirl(x,y,sd[i]);return .185*np.cos(a),.185*np.sin(a)
build(430,lambda i:(rng.uniform(-17,-9),rng.uniform(-17,8)),st1,lambda i:.10+.45*rng.random(),.034,.24,(.55,1.05,1.65),.24)
# 2: thin dry wind behind the wall
def st2(x,y,i,k):
    a=.12+.16*swirl(x,y,sd[i]);return .10*np.cos(a),.10*np.sin(a)
build(150,lambda i:(np.interp((yy:=rng.uniform(-13,10)),[-13,-8,0,10],[2.2,-.5,-4.5,-6.0]),yy),st2,lambda i:.12+.3*rng.random(),.030,.20,(1.7,.85,.30),.18)
# 3: water beads riding the rivers
R=np.load('data/rivpts.npy');X=[];n3=0
for sid,cnt in ((1,60),(2,60),(3,50)):
    allr=R[R[:,2]==sid]
    for main in (1.,.45):
        r=R[(R[:,2]==sid)&(R[:,3]==main)]
        if not len(r): continue
        for i in range(cnt if main==1. else cnt//2):
            s=r[rng.integers(len(r))];cur=s[:2].copy();al=s[4];p=[];jx,jy=rng.normal(0,.03,2)
            for k in range(K):
                p+=[cur[0]/50+jx,cur[1]/50+jy,.03];cc=allr[(allr[:,4]>al+2)&(allr[:,4]<al+9)]
                if len(cc):
                    dd=np.hypot(cc[:,0]-cur[0],cc[:,1]-cur[1]);j=dd.argmin()
                    if dd[j]<20: cur=cc[j,:2].copy();al=cc[j,4]
            X.append(p+[rng.random(),.18*(.7+.6*rng.random())]);n3+=1
sets.append((n3,K,(.45,1.1,1.6),.028,.05,np.array(X,np.float32)))
with open('data/paths.bin','wb') as f:
    f.write(struct.pack('i',len(sets)))
    for n,k,c,w,l,a in sets: f.write(struct.pack('ii3f2f',n,k,*c,w,l));f.write(a.tobytes())
print([s[0] for s in sets])
