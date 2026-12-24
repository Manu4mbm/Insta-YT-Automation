import numpy as np,cv2,ctypes,os,sys
TW,TH=7680,7168;X0,Y0,n=178,108,256
def px(lo,la): la=np.radians(np.asarray(la,float));return ((np.asarray(lo,float)+180)/360*n-X0)*256,((1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n-Y0)*256
PL=dict(nagai=(79.85,10.77),thanj=(79.13,10.78),car=(92.75,9.17),nic=(93.75,7.1),aceh=(95.35,5.55),kedah=(100.38,5.68),panai=(100.15,2.45),malayu=(103.62,-1.60),pal=(104.76,-2.99),takua=(98.35,8.87),nst=(99.97,8.43),patt=(101.25,6.87))
XY={k:px(*v) for k,v in PL.items()}
def spline(P,step=2.):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,max(8,int(np.hypot(*(Q[i+1]-Q[i]))/step)),endpoint=False)[:,None];a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o=np.vstack(o+[Q[-2][None]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];g=np.arange(0,s[-1],1.);return np.stack([np.interp(g,s,o[:,0]),np.interp(g,s,o[:,1])],1)
# 0: the fleet, 1: the India-China trade lane
R0=spline([px(79.95,10.77),px(82.2,10.3),px(87,9.4),px(91.6,8.5),px(93.55,7.62),px(95.3,6.75),px(97.6,6.05),px(99.6,5.75),px(100.25,5.72)])
R0b=spline([px(100.05,5.35),px(99.8,4.4),px(100.4,3.1),px(101.6,2.3),px(103.0,1.25),px(104.1,1.05),px(104.75,.2),px(104.75,-1.0),px(105.0,-1.9),px(104.95,-2.45)])
RT=np.vstack([R0,spline([R0[-1],px(100.12,5.55),px(100.05,5.35)])[1:],R0b[1:]]);LEN0=len(R0);LENT=len(RT)
R1=spline([px(80.6,12.3),px(84,11.2),px(88.6,9.9),px(92.2,9.95),px(95.5,8.0),px(98.6,5.9),px(100.0,3.9),px(101.4,2.45),px(103.2,1.2),px(104.6,1.5),px(105.6,4.0),px(107.6,7.2),px(110.2,11.0),px(110.8,14.5),px(110.6,17.5)])
def field(R,maxd=150):
    f='data/f_%d_%d.npz'%(len(R),int(R.sum())%99991)
    if os.path.exists(f): z=np.load(f);return z['d'],z['s']
    im=np.full((TH//2,TW//2),255,np.uint8);S=np.zeros((TH//2,TW//2),np.float32);Q=np.int32(np.round(R/2));ok=(Q[:,0]>=0)&(Q[:,1]>=0)&(Q[:,0]<TW//2)&(Q[:,1]<TH//2);im[Q[ok][:,1],Q[ok][:,0]]=0;S[Q[ok][:,1],Q[ok][:,0]]=np.arange(len(R),dtype=np.float32)[ok]
    d,l=cv2.distanceTransformWithLabels(im,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(l.max()+1,np.float32);z=im==0;lut[l[z]]=S[z];s=lut[l];d=cv2.GaussianBlur(d,(0,0),1.0)*2;s=cv2.blur(s,(3,3));np.savez(f,d=d.astype(np.float32),s=s.astype(np.float32));return d.astype(np.float32),s.astype(np.float32)
lib=None
def load():
    global lib,_k
    lib=ctypes.CDLL(os.path.abspath('src/sea.so'));d0,s0=field(RT);d1,s1=field(R1);hl=cv2.imread('data/hl.png',0) if os.path.exists('data/hl.png') else np.zeros((TH//2,TW//2),np.uint8);_k=[np.ascontiguousarray(a) for a in(d0,s0,d1,s1,hl)];lib.init(*[a.ctypes.data_as(ctypes.c_void_p) for a in _k])
class View:
    """camera: looks at ground point (x,y) from distance dist, pitch (90 = straight down), heading (0 = north up), f in output px"""
    def __init__(s,x,y,dist,pitch=55,head=0,W=1080,H=1920,f=1700,cy=0):
        p,h=np.radians(pitch),np.radians(head);fw=np.array([np.sin(h)*np.cos(p),-np.cos(h)*np.cos(p),-np.sin(p)]);r=np.array([np.cos(h),np.sin(h),0]);u=np.cross(fw,r);u=u if u[2]>0 else -u;s.F,s.R,s.U,s.f,s.W,s.H=fw,r,u,f,W,H;s.C=np.array([x,y,0.])-fw*dist-u*cy/f*dist;s.dist=dist
    def pt(s,x,y,z=0):
        d=np.array([x,y,z],float)-s.C;k=d@s.F
        if k<1: return None
        return s.W/2+(d@s.R)/k*s.f,s.H/2-(d@s.U)/k*s.f,s.f/k
def render(v,t,ss=1.5,sun=(-.55,-.62,.42),night=0,warm=.5,cloud=.8,cz0=130,fog=9000,p0=0,p1=0,lw=3.2,hl=0,spec=1.,wave=1.,dash=0):
    if lib is None: load()
    W,H=int(v.W*ss),int(v.H*ss);sn=np.array(sun)/np.linalg.norm(sun);a=np.array([*v.C,*v.F,*v.R,*v.U,v.f*ss,t,*sn,night,warm,cloud,cz0,fog,p0,p1,lw*ss,hl,spec,wave,dash],np.float32);o=np.empty((H,W,3),np.uint8);lib.frame(a.ctypes.data_as(ctypes.c_void_p),W,H,o.ctypes.data_as(ctypes.c_void_p));return cv2.resize(o,(v.W,v.H),interpolation=cv2.INTER_AREA) if ss!=1 else o
if __name__=='__main__':
    import time
    load();O=[]
    for a,k in [((*XY['nagai'],700,38,60),dict(warm=.9,p0=200)),((2900,2900,3600,62,0),dict(p0=LENT)),((*R0[1500],900,30,100),dict(p0=1500,warm=.8)),((*R0[1500],900,30,100),dict(p0=1500,night=1,warm=0)),((*XY['nic'],900,40,110),dict(p0=2200)),((4700,3500,2300,58,20),dict(p1=9000,hl=1)),((*XY['kedah'],620,34,95),dict(p0=LEN0,warm=1.)),((*XY['pal'],800,40,150),dict(p0=LENT))]:
        t=time.time();O.append(cv2.resize(render(View(*a),3.,**k),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));print(round(time.time()-t,2))
    cv2.imwrite('out/b.jpg',np.vstack([np.hstack(O[:4]),np.hstack(O[4:])]));print(LEN0,LENT,LEN0*.611,len(R1))
