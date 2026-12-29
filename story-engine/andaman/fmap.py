import numpy as np,cv2,ctypes,os,sys;sys.path.insert(0,'src')
from dem import pxf
LIB=None;CUR=None
FZ={'bay':(9.,70.,.0115,.25,.42),'bar':(0.,1.,.30,.25,.42),'pb':(3.,30.,.10,.25,.42),'ind':(5.,90.,.0115,.25,.42),'guj':(9.,90.,.014,.40,.36),'ben':(9.,90.,.017,.40,.36),'koc':(9.,90.,.014,.40,.36),'che':(9.,90.,.014,.40,.36),'pil':(0.,1.,.36,.25,.42),'tow':(0.,1.,3.,1.2,.111)}
SC=dict(bay=1.,bar=1.5,pb=1.4,ind=1.,guj=1.25,ben=1.25,koc=1.25,che=1.25,pil=1.2,tow=.55)
LAY=None
def layers(k,zt='',ov='',vm=''):
    global LAY
    use(k)
    if LAY!=(k,zt,ov,vm): q=lambda n:(f'data/{k}/{n}' if n else '').encode();LIB.layers(q(zt),q(ov),q(vm));LAY=(k,zt,ov,vm)
def use(k):
    global LIB,CUR,LAY
    if CUR==k: return
    if LIB is None: LIB=ctypes.CDLL(os.path.abspath('src/flood_a.so'));LIB.elev.restype=ctypes.c_float;LIB.elev.argtypes=[ctypes.c_float];LIB.ground.restype=ctypes.c_float;LIB.ground.argtypes=[ctypes.c_float]*2;LIB.layers.argtypes=[ctypes.c_char_p]*3;LIB.init.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.c_int]+[ctypes.c_float]*5
    w,h=map(int,open(f'data/{k}/dim.txt').read().split());LIB.init(f'data/{k}'.encode(),w,h,*FZ[k]);LIB.layers(b'',b'',b'');CUR=k;LAY=None
class View:
    """looks at ground point (x,y) from `dist`, pitch 90 = straight down, heading 0 = north up"""
    def __init__(s,x,y,dist,pitch=55,head=0,W=1080,H=1920,f=1700,up=0):
        p,h=np.radians(pitch),np.radians(head);fw=np.array([np.sin(h)*np.cos(p),-np.cos(h)*np.cos(p),-np.sin(p)]);r=np.array([np.cos(h),np.sin(h),0]);u=np.cross(fw,r);u=u if u[2]>0 else -u;s.F,s.R,s.U,s.f,s.W,s.H=fw,r,u,f,W,H;s.dist=dist;s.C=np.array([x,y,0.])-fw*dist+u*up/f*dist;s.head=head
    def pt(s,x,y,z=0):
        d=np.array([x,y,z],float)-s.C;k=d@s.F
        return None if k<1 else (s.W/2+(d@s.R)/k*s.f,s.H/2-(d@s.U)/k*s.f,s.f/k)
def render(k,v,t,L,ss=1.3,sunrel=14,sunel=26,cloud=.45,cz0=None,fog=None,line=1.,ghost=.9,spec=.9,wave=1.,lum=1.05,rock=0,foam=1.,warm=.5,hl=0.,see=0.,vn=0.,dr=0.,za=0.,zt=1.,zc=(.2,.2,.95),ova=0.,bright=1.):
    use(k);W,H=int(v.W*ss),int(v.H*ss);h=np.radians(v.head+sunrel);e=np.radians(sunel);sn=(np.sin(h)*np.cos(e),-np.cos(h)*np.cos(e),np.sin(e));a=np.array([*v.C,*v.F,*v.R,*v.U,v.f*ss,t,*sn,L,cloud,cz0 or 130,fog or max(2600,v.dist*3.4),line,ghost,spec,wave,lum,rock,foam,SC[k],warm,hl,see,vn,dr,za,zt,*zc,ova,bright],np.float32);o=np.empty((H,W,3),np.uint8);LIB.frame(a.ctypes.data_as(ctypes.c_void_p),W,H,o.ctypes.data_as(ctypes.c_void_p));return cv2.resize(o,(v.W,v.H),interpolation=cv2.INTER_AREA) if ss!=1 else o
if __name__=='__main__':
    import time;O=[]
    I,G,B=pxf('ind'),pxf('guj'),pxf('ben')
    for k,a,L in [('ind',(*I(80,18),6200,44,0),0),('ind',(*I(80,18),6200,44,0),66),('guj',(*G(72.9,19.1),760,30,-20),30),('guj',(*G(71.5,22.1),4200,50,0),66),('ben',(*B(88.36,22.57),800,30,-10),14),('ben',(*B(85.5,25.4),900,32,-60),66),('ben',(*B(89,24.2),5200,50,0),66),('ind',(*I(80.2,13.05),700,34,-60),12)]:
        t=time.time();O.append(cv2.resize(render(k,View(*a),3.,L),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));print(k,round(time.time()-t,2))
    cv2.imwrite('out/b.jpg',np.vstack([np.hstack(O[:4]),np.hstack(O[4:])]))
