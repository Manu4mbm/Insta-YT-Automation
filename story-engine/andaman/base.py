import sys;sys.path.insert(0,'src')
from common import *
import fmap as F
from fmap import View,pxf
def key(f,K_,t):
    """camera keys (time, lon, lat, dist, pitch, heading), eased; f=None takes map pixels"""
    k=np.array(K_,float);t=np.clip(t,k[0,0],k[-1,0]);i=int(np.clip(np.searchsorted(k[:,0],t)-1,0,len(k)-2));n=len(k)
    x,y=f(k[:,1],k[:,2]) if f else (k[:,1],k[:,2]);P=np.stack([x,y,np.log(k[:,3]),k[:,4],k[:,5]],1);u=(t-k[i,0])/(k[i+1,0]-k[i,0]);d=lambda j:(P[min(n-1,j+1)]-P[max(0,j-1)])/(k[min(n-1,j+1),0]-k[max(0,j-1),0]) if 0<j<n-1 else P[0]*0;h=k[i+1,0]-k[i,0];a,b=P[i],P[i+1];ma,mb=d(i)*h,d(i+1)*h;u2,u3=u*u,u*u*u;c=(2*u3-3*u2+1)*a+(u3-2*u2+u)*ma+(-2*u3+3*u2)*b+(u3-u2)*mb
    return View(c[0],c[1],np.exp(c[2]),c[3],c[4])
def lin(K_,t): K_=np.array(K_,float);return float(np.interp(t,K_[:,0],K_[:,1]))
def tag(im,v,p,key_,k,up=90,s=1.,z=0,out=0.,c=(120,220,255),dx=0,lim=(1200,1290)):
    """pill on a stalk above (or below) a map point"""
    if k<=0 or out>=1: return
    q=v.pt(p[0],p[1],z)
    if q is None: return
    X,Y,_=q;e=back(k/.24,1.9);u=up*min(1,k/.16);sp=spr(key_);w=np.where(sp[:,:,3].max(0)>20)[0];hw=(w[-1]-w[0])/2*s+16;Xc=float(np.clip(X+dx,hw,W-hw))
    if not 40<X<W-40: return
    out=max(out,ss(*lim,Y-up))
    if out>=1: return
    a=1-out;o=im.copy() if a<1 else im
    cv2.line(o,(int(X*8),int(Y*8)),(int(X*8),int((Y-u)*8)),(30,18,10),7,cv2.LINE_AA,3);cv2.line(o,(int(X*8),int(Y*8)),(int(X*8),int((Y-u)*8)),(255,255,255),3,cv2.LINE_AA,3)
    r=(k*.8)%1;cv2.circle(o,(int(X),int(Y)),int(8+40*r),c,2,cv2.LINE_AA) if r<.75 else 0;cv2.circle(o,(int(X),int(Y)),10,(30,18,10),-1,cv2.LINE_AA);cv2.circle(o,(int(X),int(Y)),6,c,-1,cv2.LINE_AA)
    if a<1: cv2.addWeighted(o,a,im,1-a,0,im)
    put(im,sp,Xc,Y-u-(34*s if up>0 else -30*s),min(1,e*2)*a,max(.05,e)*s)
def ground(im,v,P,col,a,edge=None,ew=4,z=0):
    """translucent shape lying on the map; P = map pixels"""
    if a<=0: return
    q=[v.pt(x,y,z) for x,y in P]
    if any(p is None for p in q): return
    q=np.int32([(np.clip(p[0],-9000,9000)*8,np.clip(p[1],-9000,9000)*8) for p in q]);o=im.copy();cv2.fillPoly(o,[q],col,cv2.LINE_AA,3);cv2.addWeighted(o,a,im,1-a,0,im)
    if edge is not None: cv2.polylines(im,[q],True,(20,14,8),ew+5,cv2.LINE_AA,3);cv2.polylines(im,[q],True,edge,ew,cv2.LINE_AA,3)
def arc(im,v,a,b,k,col,h=260,w=8,dash=True):
    """a flying dashed line from map point a to b, k = 0..1"""
    n=60;P=[]
    for i in range(int(n*min(1,k))+1):
        u=i/n;p=v.pt(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,h*4*u*(1-u));P.append(p)
    for i in range(len(P)-1):
        if P[i] is None or P[i+1] is None or (dash and i%4==3): continue
        A,B=[(int(np.clip(p[0],-4000,5000)*8),int(np.clip(p[1],-4000,5000)*8)) for p in P[i:i+2]];cv2.line(im,A,B,(24,14,8),w+6,cv2.LINE_AA,3)
    for i in range(len(P)-1):
        if P[i] is None or P[i+1] is None or (dash and i%4==3): continue
        A,B=[(int(np.clip(p[0],-4000,5000)*8),int(np.clip(p[1],-4000,5000)*8)) for p in P[i:i+2]];cv2.line(im,A,B,col,w,cv2.LINE_AA,3)
    if P[-1]: cv2.circle(im,(int(P[-1][0]),int(P[-1][1])),w+6,(24,14,8),-1,cv2.LINE_AA);cv2.circle(im,(int(P[-1][0]),int(P[-1][1])),w+2,col,-1,cv2.LINE_AA)
class S:
    k='ind';ss=1.12;lay={};foot='f1';flash=True
    def __init__(s,t0,t1): s.t0,s.dur=t0,t1-t0;s.du=Dust(34,(255,225,180),int(t0*10)+5,v=(14,-10),big=7);s.prep()
    def prep(s): pass
    def opt(s,t): return {}
    def lev(s,t): return 0.
    def draw(s,im,v,t): pass
    def top(s,im,t): pass
    def grade(s,im,t): return im
    def frame(s,t):
        F.layers(s.k,**s.lay);v=s.cam(t);im=np.ascontiguousarray(F.render(s.k,v,s.t0+t,s.lev(t),s.ss,**{'cloud':.3,**s.opt(t)}));im=s.grade(im,t);s.draw(im,v,t);s.du.draw(im,t)
        if s.flash and t<.10 and s.t0>.1: im=cv2.convertScaleAbs(im,alpha=1+.30*(1-t/.10))
        s.top(im,t);put(im,spr(s.foot),540,1530,.88) if s.foot else None;caption(im,s.t0+t);return im
    def T(s,w): return w-s.t0
    def head(s,im,key_,k,y=250,out=0.): (pop(im,k,key_,y,over=1.25) if out<=0 else put(im,spr(key_),540,y,1-out)) if k>0 and out<1 else None
