# cloud cover maps + ribbon paths (cold free, cold blocked, warm, soil grains)
import numpy as np,cv2,struct,pyproj
W,H=3500,4100;rng=np.random.default_rng(3)
P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
F=np.fromfile('data/F.f32',np.float32).reshape(H,W)[5::10,5::10];lon=np.load('data/lon.npy')[5::10,5::10];lat=np.load('data/lat.npy')[5::10,5::10]
h=np.fromfile('data/h.f32',np.float32).reshape(H,W);hb=cv2.GaussianBlur(h,(0,0),12)[5::10,5::10]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
B=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
# strong monsoon: Arabian Sea + Bay + piled up against the front, W Ghats, NE
c=.66*np.exp(-((lon-73.2)/2.6)**2)*ss(8,11,lat)*ss(23,19,lat)
c=np.maximum(c,.60*np.exp(-((lon-88.5)/5.5)**2-((lat-20.5)/4.2)**2))
c=np.maximum(c,.86*ss(-430,-90,F)*ss(60,-10,F)*ss(74,79,lon)*(lat<34))
c=np.maximum(c,.72*np.exp(-((lat-(22.5))/3.4)**2)*ss(72,78,lon)*ss(99,95,lon))
c=np.maximum(c,.85*np.exp(-((lon-92.5)/4)**2-((lat-25.8)/2.2)**2))
c=np.maximum(c,.46*ss(9,14,lat)*ss(28,24,lat)*ss(68,72,lon)*ss(99,95,lon))
c*=1-ss(-10,70,F);c1=B(c,6)
c=.34*np.exp(-((lon-80)/9)**2-((lat-11.5)/3.6)**2);c=np.maximum(c,.36*np.exp(-((lon-91)/4)**2-((lat-15)/3)**2));c2=B(c,8)
c1.astype(np.float32).tofile('data/c1.f32');c2.astype(np.float32).tofile('data/c2.f32')
Fk=F/100.
def samp(a,x,y): return float(a[int(np.clip((y+20.5)*10,0,409)),int(np.clip((x+17.5)*10,0,349))])
gy_,gx_=np.gradient(B(Fk,5))
K=140
def swirl(x,y,s): return np.sin(x*.55+s*1.7+1.3*np.sin(y*.31+s))+.6*np.sin(y*.83+s*2.9+x*.21)
sets=[]
def build(n,seed,step,z0,wid,ln,col,sp):
    X=[]
    for i in range(n):
        x,y=seed(i);p=[];z=z0(i)
        for k in range(K):
            p+= [x,y,z];dx,dy=step(x,y,i,k);x+=dx;y+=dy
        X.append(p+[rng.random(),sp*(.75+.5*rng.random())])
    sets.append((n,K,col,wid,ln,np.array(X,np.float32)))
sd=rng.random(4000)*20
# 0 cold air, free to pour south
def st0(x,y,i,k):
    a=-np.pi/2+.10+.30*swirl(x,y,sd[i])*.8;fan=np.clip((x-(-1))/14,-1,1)*.34;l=.125;return l*np.cos(a+fan),l*np.sin(a+fan)
build(760,lambda i:(rng.uniform(-15,16.5),rng.uniform(7,20)),st0,lambda i:.06+.42*rng.random()**2,.024,.30,(.36,.70,1.45),.24)
# 1 cold air, blocked: runs down to the plateau edge then slides along it
def st1(x,y,i,k):
    f=samp(Fk,x,y);g=np.array([samp(gx_,x,y),samp(gy_,x,y)]);g/=np.hypot(*g)+1e-6;tan=np.array([g[1],-g[0]])
    off=2.2+4.2*(i%97)/97;w=np.clip((f-off)/3,-1,1);v=-g*w*1.0+tan*(1.1-abs(w)*.9)*(1 if True else 1)+.18*np.array([swirl(x,y,sd[i]),swirl(y,x,sd[i]+3)]);v/=np.hypot(*v)+1e-6;return .15*v
build(240,lambda i:(rng.uniform(-12,12),rng.uniform(12,20)),st1,lambda i:.12+.5*rng.random(),.030,.22,(.40,.74,1.55),.20)
# 2 warm moist air: SW monsoon, turns up the plain against the front
def st2(x,y,i,k):
    f=samp(Fk,x,y);g=np.array([samp(gx_,x,y),samp(gy_,x,y)]);g/=np.hypot(*g)+1e-6
    bay=x>5.0-.0*y and y<3;a=.62 if not bay else 1.25
    if y>-4: a+=.12*(y+4)*(1 if x>2 else .35)
    v=np.array([np.cos(a),np.sin(a)])+.16*np.array([swirl(x,y,sd[i]),swirl(y,x,sd[i]+3)])
    near=np.clip((f+3.6-(i%53)/53*2.2)/2.2,0,1);tan=-np.array([g[1],-g[0]]);v=v*(1-near)+near*(tan*1.0-g*np.clip(f+.9,0,2)*1.6);v/=np.hypot(*v)+1e-6;return .155*v
def sd2(i):
    return (rng.uniform(-17,-9),rng.uniform(-18,-2)) if i%5<3 else (rng.uniform(4,14),rng.uniform(-19,-9))
build(300,sd2,st2,lambda i:.10+.45*rng.random(),.030,.20,(1.75,.72,.20),.20)
# 3 soil grains riding the rivers down
R=np.load('data/rivpts.npy');X=[];n3=0
for sid,cnt in ((1,40),(2,150),(3,60)):
    for main in (1.,.45):
        r=R[(R[:,2]==sid)&(R[:,3]==main)]
        # follow along-distance by greedy nearest steps
        for i in range(cnt if main==1. else cnt):
            s=r[rng.integers(len(r))];cur=s[:2].copy();al=s[4];p=[];jx,jy=rng.normal(0,.035,2)
            allr=R[R[:,2]==sid]
            for k in range(K):
                p+=[cur[0]/100+jx,cur[1]/100+jy,.03]
                if k%1==0:
                    c=allr[(allr[:,4]>al+3)&(allr[:,4]<al+14)]
                    if len(c):
                        d=np.hypot(c[:,0]-cur[0],c[:,1]-cur[1]);j=d.argmin()
                        if d[j]<30: cur=c[j,:2].copy();al=c[j,4]
            X.append(p+[rng.random(),.16*(.7+.6*rng.random())]);n3+=1
sets.append((n3,K,(1.1,.56,.12),.026,.040,np.array(X,np.float32)))
with open('data/paths.bin','wb') as f:
    f.write(struct.pack('i',len(sets)))
    for n,k,c,w,l,a in sets: f.write(struct.pack('ii3f2f',n,k,*c,w,l));f.write(a.tobytes())
im=np.zeros((820,700,3),np.uint8);im[...,1]=(cv2.resize(c1[::-1],(700,820))*200).astype(np.uint8);im[...,0]=(cv2.resize(c2[::-1],(700,820))*200).astype(np.uint8);im2=im.copy()
for q,(s,co) in enumerate(((0,(255,200,120)),(1,(255,120,255)),(2,(80,160,255)),(3,(0,255,255)))):
    a=sets[s][5];t=im if q in(0,3) else im2
    for r in a[::2]:
        p=r[:-2].reshape(-1,3);cv2.polylines(t,[np.stack([(p[:,0]+17.5)*20,820-(p[:,1]+20.5)*20],1).astype(np.int32)],False,co,1,cv2.LINE_AA)
cv2.imwrite('out/flows.jpg',np.hstack([im,im2]))
