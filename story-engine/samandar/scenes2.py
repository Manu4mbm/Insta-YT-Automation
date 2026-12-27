import sys;sys.path.insert(0,'src')
from common import *
import fmap as F
from fmap import View,pxf
TL=[('hook',0,3.72),('tow1',3.72,6.72),('mum',6.72,8.44),('koc',8.44,9.06),('che',9.06,9.62),('kol',9.62,10.45),('guj',10.45,17.42),('ben',17.42,22.86),('guw',22.86,24.30),('pct',24.30,27.45),('pil',27.45,30.12),('back',30.12,35.66),('tow2',35.66,41.06),('end',41.06,45.50)]
I,G,B,K,C=[pxf(k) for k in('ind','guj','ben','koc','che')]
def key(f,K_,t,jump=False):
    """camera keys (time, lon, lat, dist, pitch, heading), eased"""
    k=np.array(K_,float);t=np.clip(t,k[0,0],k[-1,0]);i=int(np.clip(np.searchsorted(k[:,0],t)-1,0,len(k)-2));n=len(k)
    x,y=f(k[:,1],k[:,2]);P=np.stack([x,y,np.log(k[:,3]),k[:,4],k[:,5]],1);u=(t-k[i,0])/(k[i+1,0]-k[i,0]);d=lambda j:(P[min(n-1,j+1)]-P[max(0,j-1)])/(k[min(n-1,j+1),0]-k[max(0,j-1),0]) if 0<j<n-1 else P[0]*0;h=k[i+1,0]-k[i,0];a,b=P[i],P[i+1];ma,mb=d(i)*h,d(i+1)*h;u2,u3=u*u,u*u*u;c=(2*u3-3*u2+1)*a+(u3-2*u2+u)*ma+(-2*u3+3*u2)*b+(u3-u2)*mb
    return View(c[0],c[1],np.exp(c[2]),c[3],c[4])
def lin(K_,t): K_=np.array(K_,float);return float(np.interp(t,K_[:,0],K_[:,1]))
def tag(im,v,p,key_,k,up=90,s=1.,z=0,out=0.,c=(120,220,255),dx=0):
    """pill on a stalk above a map point"""
    if k<=0 or out>=1: return
    q=v.pt(p[0],p[1],z)
    if q is None: return
    X,Y,_=q;e=back(k/.24,1.9);u=up*min(1,k/.16);sp=spr(key_);w=np.where(sp[:,:,3].max(0)>20)[0];hw=(w[-1]-w[0])/2*s+16;Xc=float(np.clip(X+dx,hw,W-hw))
    if not 70<X<W-40: return
    out=max(out,ss(1200,1290,Y-up))
    if out>=1: return
    cv2.line(im,(int(X*8),int(Y*8)),(int(X*8),int((Y-u)*8)),(30,18,10),7,cv2.LINE_AA,3);cv2.line(im,(int(X*8),int(Y*8)),(int(X*8),int((Y-u)*8)),(255,255,255),3,cv2.LINE_AA,3)
    r=(k*.8)%1;cv2.circle(im,(int(X),int(Y)),int(8+40*r),c,2,cv2.LINE_AA) if r<.75 else 0;cv2.circle(im,(int(X),int(Y)),10,(30,18,10),-1,cv2.LINE_AA);cv2.circle(im,(int(X),int(Y)),6,c,-1,cv2.LINE_AA);put(im,sp,Xc,Y-u-(34*s if up>0 else -30*s),min(1,e*2)*(1-out),max(.05,e)*s)
def gauge(im,L,a=1.,t=0.):
    """the sea-level tube on the left"""
    if a<=0: return
    x0,x1,y0,y1=44,84,600,1160;o=im.copy();cv2.rectangle(o,(x0-7,y0-7),(x1+7,y1+7),(40,24,12),-1,cv2.LINE_AA);cv2.rectangle(o,(x0,y0),(x1,y1),(92,60,34),-1);y=int(y1-(y1-y0)*L/66.)
    if y<y1:
        for q in range(x0,x1+1): yy=int(y+4*np.sin(q*.16+t*7));cv2.line(o,(q,min(y1,max(y0,yy))),(q,y1),(236,176,40),1)
    for m in range(0,67,11): yy=int(y1-(y1-y0)*m/66.);cv2.line(o,(x1-15,yy),(x1,yy),(255,255,255),2)
    cv2.addWeighted(o,a,im,1-a,0,im);put(im,spr('gt'),92,y0-40,a);put(im,spr(f'n{int(round(np.clip(L,0,66)))}'),172,y,a)
class S:
    k='ind';ss=1.18
    def __init__(s,t0,t1): s.t0,s.dur=t0,t1-t0;s.du=Dust(34,(255,225,180),int(t0*10)+5,v=(14,-10),big=7);s.prep()
    def prep(s): pass
    def opt(s,t): return {}
    def lev(s,t): return 66.
    def draw(s,im,v,t): pass
    def top(s,im,t): pass
    foot='f1';ga=1.
    def frame(s,t):
        v=s.cam(t);L=s.lev(t);im=np.ascontiguousarray(F.render(s.k,v,s.t0+t,L,s.ss,**{'cloud':.35,**s.opt(t)}));s.draw(im,v,t);s.du.draw(im,t)
        if t<.10 and s.t0>.1: im=cv2.convertScaleAbs(im,alpha=1+.30*(1-t/.10))
        ga=s.ga(t) if callable(s.ga) else s.ga;gauge(im,L,ga,s.t0+t) if ga>0 else None
        s.top(im,t);put(im,spr(s.foot),540,1530,.88) if s.foot else None;caption(im,s.t0+t);return im
    def T(s,w): return w-s.t0
    def head(s,im,key_,k,y=250,out=0.): (pop(im,k,key_,y,over=1.25) if out<=0 else put(im,spr(key_),540,y,1-out)) if k>0 and out<1 else None
START=(80.9,19.3,6900,46,-5)
class Hook(S):
    def cam(s,t): return key(I,[(0,*START),(3.72,82.0,19.2,5250,41,6)],t)
    def lev(s,t): return 66*S01(np.clip((t+.12)/2.7,0,1))
    def opt(s,t): return dict(cloud=.40*ss(-1,.5,t),spec=.8)
    ga=0
    def top(s,im,t): shade(im,60,620,.30);pop(im,t+.30,'h1',230,s0=.95,over=1.);pop(im,t-1.38+.08,'h2',410,over=1.7,wob=1.2);gauge(im,s.lev(t),ss(0,.25,t),t)
class Tow1(S):
    k='tow';ss=1.12;ga=0
    def lev(s,t): return lin([(0,0),(.25,1.),(2.45,66),(9,66)],t+.0)
    def cam(s,t): u=S01(np.clip(t/2.7,0,1));return View(lerp(760,790,u),lerp(838,812,u),lerp(700,860,u),lerp(13,31,u),lerp(-9,7,t/3),up=lerp(110,120,u))
    def opt(s,t): return dict(cloud=0,see=170,sunrel=-46,sunel=34,spec=.5,line=0,ghost=0,wave=.9,fog=2600)
    def draw(s,im,v,t):
        x,y=752,806;a=v.pt(x,y,6);b=v.pt(x,y,198+6)
        if a and b:
            k=ss(.15,.5,t);cv2.line(im,(int(a[0]),int(a[1])),(int(a[0]+(b[0]-a[0])*k),int(a[1]+(b[1]-a[1])*k)),(30,18,10),13,cv2.LINE_AA);cv2.line(im,(int(a[0]),int(a[1])),(int(a[0]+(b[0]-a[0])*k),int(a[1]+(b[1]-a[1])*k)),(74,207,255),6,cv2.LINE_AA)
            for m in range(0,67,6):
                q=v.pt(x,y,6+m*3)
                if m/66<=k: cv2.line(im,(int(q[0]-16),int(q[1])),(int(q[0]+16),int(q[1])),(74,207,255),4,cv2.LINE_AA)
            e=back((t-.5)/.24,1.9) if t>.5 else 0;put(im,spr('a3'),float(np.clip(b[0]-10,150,930)),b[1]-52,min(1,e*2),max(.05,e)) if e>0 else None
    def top(s,im,t): k=t-s.T(4.96)+.06;shade(im,80,560,.22*ss(0,.15,k));pop(im,k,'a1',270,over=1.7);pop(im,k-.75,'a2',410,over=1.4)
class City(S):
    ss=1.15;hdr=True
    def opt(s,t): return dict(cloud=.12,spec=.85)
    def top(s,im,t): s.head(im,'b1',t+(0 if s.first else 9),250);
class Mum(City):
    k='guj';first=True
    def lev(s,t): return lin([(0,1),(.7,4),(1.35,20),(1.72,24)],t)
    def cam(s,t): return key(G,[(0,72.3,18.2,1500,34,8),(1.05,72.84,18.98,520,26,16),(1.72,72.86,19.02,440,24,22)],t)
    def draw(s,im,v,t): tag(im,v,G(72.87,19.07),'k_mum',t-s.T(7.87)+.05,250)
class Koc(City):
    k='koc';first=False
    def lev(s,t): return lin([(0,6),(.62,26)],t)
    def cam(s,t): return key(K,[(0,76.27,10.02,560,27,48),(.62,76.31,10.0,430,24,62)],t)
    def draw(s,im,v,t): tag(im,v,K(76.29,9.98),'k_koc',t+.05,230)
class Che(City):
    k='che';first=False
    def lev(s,t): return lin([(0,6),(.56,26)],t)
    def cam(s,t): return key(C,[(0,80.26,13.0,560,27,-58),(.56,80.23,13.05,430,24,-72)],t)
    def draw(s,im,v,t): tag(im,v,C(80.25,13.06),'k_che',t+.05,230)
class Kol(City):
    k='ben';first=False
    def lev(s,t): return lin([(0,5),(.83,28)],t)
    def cam(s,t): return key(B,[(0,88.38,22.45,620,28,-18),(.83,88.36,22.55,450,24,-6)],t)
    def draw(s,im,v,t): tag(im,v,B(88.36,22.57),'k_kol',t+.02,250)
class Guj(S):
    k='guj'
    def ga(s,t): return 1-ss(4.0,4.3,t)
    def lev(s,t): return lin([(0,8),(.7,14),(1.5,26),(2.2,48),(2.9,62),(3.3,66),(9,66)],t)
    def cam(s,t): return key(G,[(0,72.35,20.7,1500,36,2),(1.2,72.8,21.35,1080,33,8),(1.6,72.86,21.7,1080,33,8),(2.35,72.92,22.4,1150,34,6),(3.4,72.35,22.6,1700,42,-4),(4.7,71.2,22.2,3700,52,-4),(6.97,70.95,22.15,4300,56,4)],t)
    def opt(s,t): return dict(cloud=.42*ss(3.3,4.6,t)+.08,spec=.85)
    def draw(s,im,v,t):
        o=ss(4.0,4.25,t);tag(im,v,G(72.83,21.19),'k_sur',t-s.T(11.60)+.05,170,1.,0,o);tag(im,v,G(73.19,22.31),'k_vad',t-s.T(12.11)+.05,170,1.,0,o);tag(im,v,G(72.58,23.03),'k_ahm',t-s.T(12.73)+.05,190,1.,0,o)
        k=t-s.T(14.95)+.05
        if k>0:
            tag(im,v,G(70.95,22.0),'saur',k,96);tag(im,v,G(69.75,23.3),'kut',k-.5,64)
        k=t-s.T(16.53)
        if k>0:   # the new island, circled
            a=v.pt(*G(70.95,21.95))
            if a: e=eo(k/.45);cv2.ellipse(im,(int(a[0]),int(a[1])),(int(470*e),int(330*e)),0,-90,-90+360*min(1,k/.5),(20,30,60),16,cv2.LINE_AA);cv2.ellipse(im,(int(a[0]),int(a[1])),(int(470*e),int(330*e)),0,-90,-90+360*min(1,k/.5),(74,207,255),8,cv2.LINE_AA)
    def top(s,im,t): k=t-s.T(16.53)+.05;s.head(im,'c1',t-s.T(10.73)+.15,250,ss(s.T(16.35),s.T(16.5),t));shade(im,90,440,.20*ss(0,.15,k));pop(im,k,'tapu',265,over=1.8)
class Ben(S):
    k='ben'
    def lev(s,t): return lin([(0,3),(1.3,9),(2.0,20),(2.9,38),(3.9,54),(4.6,64),(5.0,66),(9,66)],t)
    def cam(s,t): return key(B,[(0,88.7,21.75,1700,36,-6),(1.3,88.42,22.35,1350,34,-12),(2.5,88.05,24.05,1500,36,-22),(3.6,87.0,25.2,1500,36,-48),(4.55,85.35,25.55,760,29,-62),(5.44,85.15,25.6,520,25,-54)],t)
    def opt(s,t): return dict(cloud=.10,spec=.85)
    def draw(s,im,v,t): tag(im,v,B(88.36,22.57),'k_kol',t-.35,150,.9,0,ss(2.4,2.6,t));tag(im,v,B(85.14,25.60),'k_pat',t-s.T(22.14)+.05,200)
    def top(s,im,t): h=t-s.T(22.14)+.05;s.head(im,'d1',t-s.T(17.60)+.1,250,ss(s.T(21.9),s.T(22.06),t));shade(im,90,560,.24*ss(0,.15,h));pop(im,h,'patna',270,over=2.0);pop(im,h-.28,'patna2',428,over=1.3)
class Guw(S):
    k='ben'
    def cam(s,t): return key(B,[(0,91.3,26.02,1100,30,52),(1.44,91.72,26.14,520,25,66)],t)
    def opt(s,t): return dict(cloud=.10,spec=.85)
    def draw(s,im,v,t): tag(im,v,B(91.74,26.16),'k_guw',t+.02,210)
    def top(s,im,t): s.head(im,'d1',9,250)
class Pct(S):
    def cam(s,t): return key(I,[(0,84.2,22.2,4300,50,-10),(1.7,82.3,19.6,7300,54,-3),(3.15,81.9,19.3,7600,55,0)],t)
    def opt(s,t): return dict(cloud=.18,hl=ss(.25,.9,t),spec=.45)
    foot='s4'
    def top(s,im,t): k=t-.35;shade(im,60,560,.28*ss(0,.2,k));n=int(np.clip((t-.35)/.75,0,1)*12.01);(put(im,spr(f'q{n}'),540,265,min(1,k/.12),1+.16*np.exp(-max(0,t-1.1)*7)*(t>1.1)) if k>0 else None);pop(im,t-1.0,'pc2',432,over=1.3)
class Pil(S):
    k='pil';ga=0;foot='s3';ss=1.12
    def prep(s): s.P=json.load(open('data/pil/pos.json'))
    def cam(s,t): u=S01(np.clip(t/2.3,0,1));return View(lerp(1090,1395,u),lerp(930,815,u),lerp(1080,1270,u),lerp(24,15,u),lerp(-6,10,t/2.67),up=lerp(60,210,u))
    def opt(s,t): return dict(cloud=0,rock=1,see=80,sunrel=-44,sunel=30,spec=.5,line=0,ghost=0,wave=.8,fog=3200)
    def draw(s,im,v,t):
        for c,u in(('kol',74),('mum',-64),('pat',84),('ahm',74)): x,y,m=s.P[c];tag(im,v,(x,y),'v_'+c,t+.3,u,.78,F.LIB.elev(66.)+3)
        for c,w,kk in(('del',27.55,'u_delh'),('jai',28.06,'u_jai'),('ben',28.64,'u_ben')): x,y,m=s.P[c];tag(im,v,(x,y),kk,t-s.T(w)+.06,84,1.,F.LIB.elev(float(m))+16,0.,(120,255,150))
    def top(s,im,t): k=t-s.T(29.41)+.05;s.head(im,'p1',t+.1,262,ss(s.T(29.2),s.T(29.36),t));shade(im,90,440,.2*ss(0,.15,k));pop(im,k,'dry',262,over=1.7)
class Back(S):
    foot='s1';ss=1.12
    # the sea runs back at once, then rises again slowly while the years count up
    def yr(s,t): return float(np.clip((t-s.T(32.20))/(s.T(33.70)-s.T(32.20)),0,1))
    def lev(s,t): return 66*(1-S01(np.clip((t-.15)/1.35,0,1))) if t<s.T(32.0) else 66*s.yr(t)
    def cam(s,t): return key(I,[(0,82.0,19.0,7300,52,2),(1.7,82.8,20.6,5900,46,-8),(3.6,82.8,22.0,5000,42,-13),(5.54,83.0,23.2,4300,40,-17)],t)
    def opt(s,t): return dict(cloud=.30,spec=.75)
    def top(s,im,t):
        k=t-s.T(32.20)+.05;shade(im,60,560,.28*ss(0,.2,k));n=int(s.yr(t)*50)
        if 0<k and n<50: put(im,spr(f'r{n}'),540,262,min(1,k/.15))
        pop(im,t-s.T(33.70),'y1',262,over=1.35);pop(im,k-.25,'y2',412,over=1.3)
class Tow2(S):
    k='tow';ss=1.12;ga=0;foot='s2'
    def lev(s,t): return lin([(0,.02),(s.T(38.96),.10),(s.T(39.4),.5),(s.T(39.73),.55),(s.T(40.3),1.),(9,1.)],t)+.035*np.sin(t*2.6)
    def cam(s,t): u=S01(np.clip(t/5.4,0,1));return View(lerp(560,900,u),lerp(885,892,u),lerp(520,470,u),lerp(15,21,u),lerp(16,-10,u),up=lerp(80,60,u))
    def opt(s,t): return dict(cloud=0,see=110,sunrel=-46,sunel=34,spec=.5,line=0,ghost=0,wave=.9,fog=2300)
    def top(s,im,t): k=t-s.T(36.0)+.05;shade(im,90,560,.22*ss(0,.15,k));pop(im,k,'z1',232,over=1.3);pop(im,t-s.T(38.96)+.05,'z2',372,over=1.7)
class End(S):
    foot='s3';ga=0
    def lev(s,t): return 0.
    def cam(s,t): return key(I,[(0,81.2,20.6,6300,54,-9),(3.0,81.0,19.2,6700,50,-6),(4.44,*START)],t)
    def opt(s,t): return dict(cloud=.40*(1-.5*ss(0,1,t)*(1-ss(3.6,4.4,t))),spec=.8)
    def draw(s,im,v,t):
        o=ss(3.75,4.0,t)
        for i,(k,lo,la,u,c,dx) in enumerate([('u_delh',77.21,28.61,50,1,104),('v_mum',72.88,19.05,-46,0,30),('v_kol',88.36,22.56,-46,0,0),('u_jai',75.79,26.91,46,1,-120),('u_ben',77.59,12.97,46,1,-60),('v_che',80.24,13.06,56,0,104),('v_pat',85.14,25.6,50,0,40),('u_nag',79.09,21.15,-46,1,0),('v_ahm',72.58,23.03,50,0,-20),('u_luc',80.95,26.85,-44,1,20),('u_sri',74.8,34.08,-14,1,-150)]): tag(im,v,I(lo,la),k,t-.15-i*.17,u,.72,0,o,(120,255,150) if c else (110,120,255),dx)
    def top(s,im,t): o=ss(3.9,4.2,t);shade(im,60,600,.30*(1-o));s.head(im,'e1',t+.02,215,o);s.head(im,'e2',t-s.T(42.55)+.05,382,o)
ALL=dict(hook=Hook,tow1=Tow1,mum=Mum,koc=Koc,che=Che,kol=Kol,guj=Guj,ben=Ben,guw=Guw,pct=Pct,pil=Pil,back=Back,tow2=Tow2,end=End)
