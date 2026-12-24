from common import *
import ctypes,os
L=ctypes.CDLL(os.path.abspath('src/sand.so'));L.init()
z_=np.load('data/path.npz');PT=z_['P'];INF=z_['info'].astype(float)
SEG=[];o=0
for a,b in INF: n=int(b-a);SEG.append((a,b,PT[o:o+n]));o+=n
T0,T1=0.,9.4                                   # the outline
TS=[(9.95,10.55),(10.85,.10),(11.07,.10),(11.29,.10),(11.86,.10),(12.06,.10),(12.28,.10)]   # Andaman stroke, then taps
TS=[(a,b if b>5 else a+b) for a,b in TS]
END=33.6
TL=[(f'p{i}',i*4.2,min(END,(i+1)*4.2)) for i in range(8)]
fr_=lambda s,k:(s[2][min(len(s[2])-1,max(0,int(k)))],s[0]+k)
def warp_t(u): return u+.018*np.sin(u*19)+.010*np.sin(u*47+1)      # the finger is never perfectly even
def finger(t):
    """tip position (canvas), lift 0..1, arc position"""
    if t<T1: u=np.clip(warp_t((t-T0)/(T1-T0)),0,1);s=SEG[0];k=u*(len(s[2])-1);return s[2][int(k)],0.,s[0]+k
    K=[(T1,SEG[0][2][-1],0,SEG[0][1])]
    for (a,b),s in zip(TS,SEG[1:]): K+=[(a,s[2][0],0,s[0]),(b,s[2][-1],0,s[1])]
    K.append((13.1,np.array([1900.,3300.]),1,INF[-1][1]+50))
    for (a,p,_,s0),(b,q,_,s1) in zip(K[:-1],K[1:]):
        if t<=b:
            u=np.clip((t-a)/max(1e-3,b-a),0,1);same=np.hypot(*(np.asarray(q)-p))<30 or (a,b) in [tuple(x) for x in TS]
            if same or (abs(a-TS[0][0])<1e-6): return p+(q-p)*u,0.,s0+(s1-s0)*u
            e=S01(u);return p+(q-p)*e,float(np.sin(np.pi*min(1,u))) if b<13 else float(S01(min(1,u*2))),s0
    return np.array([1900.,3300.]),1.,INF[-1][1]+50
def cam(t):
    if t<9.4:
        p,_,_=finger(max(0,t-.10));q=np.mean([finger(np.clip(t+d,0,9.4))[0] for d in np.linspace(-.7,.7,9)],0);z=lerp(1.72,1.30,S01(np.clip(t/3.5,0,1)));z=lerp(z,1.0,S01(np.clip((t-4.6)/4.4,0,1)));w=S01(np.clip((t-4.6)/4.4,0,1));c=np.array([lerp(q[0]+60,810,.30),q[1]+150]);c=c*(1-w)+np.array([810,1440.])*w
    else:
        K=[(9.4,810,1440,1.0),(10.2,860,1520,1.06),(12.4,830,1500,1.05),(13.4,810,1440,1.0),(15.6,790,1330,1.16),(18.2,810,1440,1.0),(22.8,810,1440,1.0),(24.6,800,1400,1.10),(28.0,810,1440,1.0),(END,810,1420,1.07)]
        i=max(0,min(len(K)-2,sum(t>=k[0] for k in K)-1));a,b=K[i],K[i+1];u=S01(np.clip((t-a[0])/(b[0]-a[0]),0,1));c=np.array([lerp(a[1],b[1],u),lerp(a[2],b[2],u)]);z=lerp(a[3],b[3],u)
    m=lambda v,half,lo,hi:np.clip(v,lo+half,hi-half);c[0]=m(c[0],810/z,0,1620);c[1]=m(c[1],1440/z,0,2880)
    if 13.2<t<18: s=np.sin(np.pi*(t-13.2)/4.8)*2.0;c=c+s*np.array([np.sin(t*47),np.sin(t*53+1)])
    return c,z
def scr(p,c,z): return 540+(p[0]-c[0])*z/1.5,960+(p[1]-c[1])*z/1.5
_h=None
def hand(im,x,y,z,lift,t):
    global _h
    if _h is None: a=cv2.imread('img/hand_cut.png',-1);a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);yy=np.arange(a.shape[0])[:,None];a[:,:,3]=(a[:,:,3]*np.clip((yy-236)/16.,.0,1)).astype(np.uint8);_h=a
    k=1.46*z/2*(1+.05*lift);want=np.degrees(np.arctan2(2500-y,1290-x));r=np.clip(want-60.4,-13,15)+1.2*np.sin(t*5);c,s=np.cos(np.radians(r))*k,np.sin(np.radians(r))*k;tip=(118,262)
    M=np.float32([[c,-s,x-c*tip[0]+s*tip[1]],[s,c,y-20*lift*z-s*tip[0]-c*tip[1]]]);o=cv2.warpAffine(_h,M,(W,H),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR)
    r2=np.radians(r+3.2);c2,s2=np.cos(r2)*k,np.sin(r2)*k;d=(10+46*lift)*z;M2=np.float32([[c2/4,-s2/4,(x+d-c2*tip[0]+s2*tip[1])/4],[s2/4,c2/4,(y+d*1.1-s2*tip[0]-c2*tip[1])/4]]);sh=cv2.warpAffine(_h[:,:,3],M2,(W//4,H//4),flags=cv2.INTER_AREA);sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),(3.0+5*lift)*z),(W,H));im=blend(im,(im*np.float32((.30,.26,.24))).astype(np.uint8),cv2.convertScaleAbs(sh,alpha=.72))
    f=o[:,:,:3];return blend(im,cv2.convertScaleAbs(f,alpha=1.03),o[:,:,3])
def grains(im,t,c,z):
    g=np.random.default_rng(5)
    for i in range(90):
        t0=g.uniform(0,.30);n=int((t-t0)/.30);ts=n*.30+t0;q=t-ts
        if ts<0 or ts>12.4 or q<0: g.uniform(size=5);continue
        p,l,_=finger(ts);r=np.random.default_rng(i*977+n);v=r.uniform(-1,1,2)*np.array([130,110]);h=r.uniform(40,150);R=r.uniform(1.0,2.8)*z
        if l>.05: continue
        x,y=scr(p,c,z);X=x+v[0]*q*z;Y=y+(v[1]*q-h*np.sin(np.pi*min(1,q/.30)))*z*.7;cv2.circle(im,(int(X*8),int(Y*8)),int(R*8),[(96,142,182),(150,196,232),(70,110,150)][i%3],-1,cv2.LINE_AA,3)
def lab(im,key,x,y,c,z,k,off,s=1.):
    if k<=0 or off>=1: return
    X,Y=scr((x*1.5,y*1.5),c,z);q=back(k/.26,1.9);put(im,spr(key),X,Y,min(1,q*2)*(1-off),max(.05,.7+.3*q)*s)
class S:
    def __init__(s,t0,t1): s.t0=t0
    def frame(s,t):
        t=t+s.t0;c,z=cam(t);p,l,arc=finger(t);rise=np.clip((t-13.1)/4.7,0,1);sea=S01(np.clip((t-18.5)/4.1,0,1))*.55+.45*np.clip((t-18.5)/4.1,0,1);riv=np.clip((t-22.9)/2.6,0,1);gr=np.clip((t-24.3)/3.4,0,1)
        a=np.array([c[0],c[1],z,t,arc,rise,sea if t>18.5 else 0,riv,gr,0,0,0],np.float32);im=np.empty((H,W,3),np.uint8);L.frame(a.ctypes.data_as(ctypes.c_void_p),W,H,im.ctypes.data_as(ctypes.c_void_p))
        grains(im,t,c,z)
        if t<13.1: x,y=scr(p,c,z);im=np.ascontiguousarray(hand(im,x,y,z,l,t))
        F=lambda a,b:ss(a,b,t);T=lambda key,a,b,y,ov=1.7:(None if t<a or t>b+.2 else (pop(im,t-a+.03,key,y,over=ov) if t<b else put(im,spr(key),540,y,1-(t-b)/.2)))
        if t<3.3: shade(im,110,600,.34*(1-F(3.1,3.3)))
        if t<3.1: pop(im,t+.30,'h1',250,s0=.94,over=1.);pop(im,t-.45,'h2',430,over=1.9,wob=1.5)
        elif t<3.3: q=1-(t-3.1)/.2;put(im,spr('h1'),540,250,q);put(im,spr('h2'),540,430,q)
        T('m1',9.75,12.75,300);lab(im,'and',705,1405,c,z,t-10.62,F(12.8,13.0));lab(im,'lak',122,1330,c,z,t-11.95,F(12.8,13.0),.92)
        T('r1',13.25,15.9,290);lab(im,'him',500,664,c,z,t-14.0,F(18.1,18.3));lab(im,'arv',300,905,c,z,t-15.0,F(18.1,18.3));lab(im,'gh',250,1290,c,z,t-16.1,F(18.1,18.3))
        T('s1',18.4,21.3,290);lab(im,'oce',430,1700,c,z,t-19.3,F(29.3,29.5));lab(im,'arb',150,1215,c,z,t-20.6,0);lab(im,'bay',735,1290,c,z,t-20.9,0)
        T('n1',22.8,24.5,290);T('n2',24.75,27.7,290);o=F(27.6,27.9);lab(im,'gan',520,872,c,z,t-23.5,o);lab(im,'bra',845,842,c,z,t-24.0,o);lab(im,'nar',395,1008,c,z,t-23.8,o);lab(im,'god',455,1142,c,z,t-24.2,o)
        if t>27.95: shade(im,110,600,.26*F(27.95,28.2))
        T('e1',28.0,99,232);T('e2',28.35,99,432);T('e3',29.6,99,1790)
        if t>28.6:
            g=np.random.default_rng(8);ind=[(300,700),(420,800),(300,1000),(420,1060),(500,1000),(620,1000),(330,1200),(420,1250),(360,1450),(330,1560),(880,880),(560,900),(250,1050),(680,960)]
            for i,(x,y) in enumerate(ind): q=((t-28.6)*.8-i*.13)%1.9;X,Y=scr((x*1.5,y*1.5),c,z);(cv2.circle(im,(int(X),int(Y)),int(6+44*q),(255,255,255),max(1,int(4*(1-q))),cv2.LINE_AA),cv2.circle(im,(int(X),int(Y)),8,(60,205,255),-1,cv2.LINE_AA)) if 0<=q<1 else None
        return im
ALL={n:S for n,_,_ in TL}
