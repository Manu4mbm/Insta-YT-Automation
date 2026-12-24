import cv2,numpy as np,json,sys,subprocess
cv2.setNumThreads(1)
K=1.75;SW,SH=1260,2240;W,H=1080,1920;FPS=30;PAD=300   # source canvas = PAD rows of extended top + SH
CH=SH+PAD
CAP=json.load(open('titles/caps.json'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
eo=lambda x:1-(1-np.clip(x,0,1))**3
def back(x,s=1.9): x=np.clip(x,0,1)-1;return x*x*((s+1)*x+s)+1
rng=np.random.default_rng(5)
def U(x,y): return x*K,y*K+PAD
def pad(a):
    # extend the smooth top upward: stretch the first rows, soften
    t=a[:260];ex=cv2.resize(cv2.flip(t,0),(SW,PAD),interpolation=cv2.INTER_LINEAR)
    ex=cv2.GaussianBlur(ex,(0,0),9) if a.ndim==3 else ex
    o=np.concatenate([ex,a],0)
    if a.ndim==3:
        s=o[PAD-60:PAD+60].copy();b=cv2.GaussianBlur(o[PAD-160:PAD+160],(0,0),14)[100:220];w=(1-np.abs(np.linspace(-1,1,120)))[:,None,None];o[PAD-60:PAD+60]=(s*(1-w)+b*w).astype(np.uint8)
    return o
def load(n):
    hi=cv2.imread(f'hi/{n}.png');lo=cv2.resize(cv2.imread(f'img/{n}.png'),(SW,SH),interpolation=cv2.INTER_CUBIC)
    a=cv2.addWeighted(cv2.resize(hi,(SW,SH),interpolation=cv2.INTER_AREA),.6,lo,.4,0)
    d=cv2.imread(f'dep/{n}.png',-1).astype(np.float32)/65535;d=cv2.dilate(d,np.ones((17,17)));d=cv2.GaussianBlur(d,(0,0),6)
    d=np.concatenate([np.repeat(d[:1],round(PAD/K),0),d],0);d=cv2.resize(d,(W//2,int(CH/SW*W/2)))
    m=cv2.resize(cv2.imread(f'msk/{n}.png',0),(SW,SH),interpolation=cv2.INTER_CUBIC);m=np.concatenate([np.zeros((PAD,SW),np.uint8),m],0)
    return pad(a),d,m
def blend(dst,src,a):  # a uint8 mask, same size
    ia=cv2.bitwise_not(a);a3=cv2.merge([a]*3);i3=cv2.merge([ia]*3)
    return cv2.add(cv2.multiply(dst,i3,scale=1/255),cv2.multiply(src,a3,scale=1/255))
def add_sprite(im,sp,cx,cy,g=1.):   # additive BGR uint8 sprite
    h,w=sp.shape[:2];x0=int(round(cx-w/2));y0=int(round(cy-h/2));x1=max(0,x0);y1=max(0,y0);x2=min(im.shape[1],x0+w);y2=min(im.shape[0],y0+h)
    if x2<=x1 or y2<=y1: return
    s=sp[y1-y0:y2-y0,x1-x0:x2-x0]
    if g!=1: s=cv2.convertScaleAbs(s,alpha=float(g))
    im[y1:y2,x1:x2]=cv2.add(im[y1:y2,x1:x2],s)
_g={}
def glow(r,col,p=2.):
    k=(int(r),tuple(col),p)
    if k not in _g:
        r=int(r);y,x=np.mgrid[-r:r+1,-r:r+1];q=np.clip(1-np.sqrt(x*x+y*y)/r,0,1)**p;_g[k]=(q[...,None]*np.array(col)).clip(0,255).astype(np.uint8)
    return _g[k]
def disc(r,col):
    k=('d',int(r),tuple(col))
    if k not in _g:
        r=int(r);y,x=np.mgrid[-r-2:r+3,-r-2:r+3];q=np.clip(r+.5-np.sqrt(x*x+y*y),0,1)*(.6+.4*np.sqrt(x*x+y*y)/r);_g[k]=(q[...,None]*np.array(col)).clip(0,255).astype(np.uint8)
    return _g[k]
def put(im,sp,x,y,a=1.,s=1.):    # straight-alpha BGRA sprite, centred at x,y
    if s!=1: sp=cv2.resize(sp,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    h,w=sp.shape[:2];x0=int(round(x-w/2));y0=int(round(y-h/2));x1=max(0,x0);y1=max(0,y0);x2=min(im.shape[1],x0+w);y2=min(im.shape[0],y0+h)
    if x2<=x1 or y2<=y1 or a<=0: return
    s_=sp[y1-y0:y2-y0,x1-x0:x2-x0];al=s_[:,:,3]
    if a<1: al=cv2.convertScaleAbs(al,alpha=float(a))
    im[y1:y2,x1:x2]=blend(im[y1:y2,x1:x2],s_[:,:,:3].copy(),al)
# ---------- parallax camera
gy,gx=np.mgrid[0:H//2,0:W//2].astype(np.float32);gx=gx*2+.5;gy=gy*2+.5
class Cam:
    """focus camera: base-frame point (fx,fy) is shown at screen (540,sy), zoomed; parallax px,py and depth push dz act on the depth map"""
    def __init__(s,D,d0=.45): s.D=D;s.d0=d0
    def maps(s,fx=540,fy=960,zoom=1.,px=0,py=0,rot=0.,dz=0.,sy=960,free=False):
        q=SW/W
        if not free and zoom>1.0:   # stay inside the picture
            e=10+abs(rot)*900;fy=float(np.clip(fy,min(960,sy/zoom+e),max(960,1920-(1920-sy)/zoom-e)));e=abs(px)*.5+abs(rot)*900;lo,hi=540/zoom+e,1080-540/zoom-e;fx=float(np.clip(fx,lo,hi)) if lo<hi else 540.
        X=(gx-540)/zoom;Y=(gy-sy)/zoom
        if rot: c,n=np.cos(rot),np.sin(rot);X,Y=X*c+Y*n,-X*n+Y*c
        X=X+fx;Y=Y+fy;x,y=X,Y;oy=PAD/q
        for _ in range(3):
            d=cv2.remap(s.D,(x*.5-.25).astype(np.float32),((y+oy)*.5-.25).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-s.d0
            x=X-px*d-(X-fx)*dz*d;y=Y-py*d-(Y-fy)*dz*d
        s.last=(fx,fy,zoom,px,py,rot,dz,sy);f=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
        return (f(x)*q-.5).astype(np.float32),((f(y)+oy)*q-.5).astype(np.float32)
    def pt(s,ux,uy,d):
        fx,fy,zoom,px,py,rot,dz,sy=s.last;q=SW/W;x=ux*K/q;y=uy*K/q;d=d-s.d0
        x=(x+px*d-fx*dz*d)/(1-dz*d);y=(y+py*d-fy*dz*d)/(1-dz*d);X=(x-fx)*zoom;Y=(y-fy)*zoom
        if rot: c,n=np.cos(rot),np.sin(rot);X,Y=X*c-Y*n,X*n+Y*c
        return X+540,Y+sy
class Puppet:
    """a soft elliptical patch of the picture that can nod, bob, swell: gives painted figures life"""
    def __init__(s,ux,uy,rx,ry,pivot=None,hard=.35):
        cx,cy=U(ux,uy);rx*=K;ry*=K;s.x0=max(0,int(cx-rx));s.y0=max(0,int(cy-ry));s.x1=min(SW,int(cx+rx));s.y1=min(CH,int(cy+ry));yy,xx=np.mgrid[s.y0:s.y1,s.x0:s.x1].astype(np.float32);r=np.hypot((xx-cx)/rx,(yy-cy)/ry);s.w=(1-np.clip((r-hard)/(1-hard),0,1)**2)**2;s.w[r>1]=0
        s.xx,s.yy=xx,yy;s.p=U(*pivot) if pivot else (cx,cy)
    def __call__(s,im,ang=0,dx=0,dy=0,sx=1.,sy=1.):
        a=np.deg2rad(ang);c,n=np.cos(a),np.sin(a);X=s.xx-s.p[0]-dx;Y=s.yy-s.p[1]-dy;U_=(X*c+Y*n)/sx+s.p[0]-s.xx;V=(-X*n+Y*c)/sy+s.p[1]-s.yy
        im[s.y0:s.y1,s.x0:s.x1]=cv2.remap(im,(s.xx+s.w*U_).astype(np.float32),(s.yy+s.w*V).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
class Sway:
    """a tall thing leans about its foot; the lean fades out sideways so nothing tears"""
    def __init__(s,ux,uy,top,half,fall):
        cx,cy=U(ux,uy);s.y0=max(0,int(U(0,top)[1]));s.y1=int(cy);s.x0=max(0,int(cx-(half+fall)*K));s.x1=min(SW,int(cx+(half+fall)*K));yy,xx=np.mgrid[s.y0:s.y1,s.x0:s.x1].astype(np.float32);d=np.abs(xx-cx)/K;s.w=1-np.clip((d-half)/fall,0,1);s.w=s.w*s.w*(3-2*s.w);s.xx,s.yy,s.cy=xx,yy,cy
    def __call__(s,im,deg,up=0):
        h=(s.cy-s.yy);im[s.y0:s.y1,s.x0:s.x1]=cv2.remap(im,(s.xx-s.w*h*np.tan(np.deg2rad(deg))).astype(np.float32),(s.yy+s.w*up*np.clip(h/60,0,1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def warp(src,m,inter=cv2.INTER_CUBIC): return cv2.remap(src,m[0],m[1],inter,borderMode=cv2.BORDER_REFLECT_101)
# ---------- shared bits
def rotpatch(im,c,r,ang,feather=3,keep=None,src=None,sc=None):
    cx,cy=c;R=int(r+feather+4);x0,y0=int(cx)-R,int(cy)-R;roi=im[y0:y0+2*R,x0:x0+2*R]
    S=roi if src is None else src[int(sc[1])-R:int(sc[1])+R,int(sc[0])-R:int(sc[0])+R]
    M=cv2.getRotationMatrix2D((cx-x0,cy-y0),ang,1);w=cv2.warpAffine(S,M,(2*R,2*R),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    yy,xx=np.mgrid[0:2*R,0:2*R];a=np.clip((r-np.hypot(xx-(cx-x0),yy-(cy-y0)))/feather,0,1)
    if keep is not None: a=a*(1-keep[y0:y0+2*R,x0:x0+2*R]/255.)
    im[y0:y0+2*R,x0:x0+2*R]=blend(roi,w,(a*255).astype(np.uint8))
_band=None
def sweep(im,t,t0,t1,mask=None,gain=.9,col=(1,1,1)):
    """a soft diagonal light travels over the object"""
    global _band
    if t<t0 or t>t1: return im
    if _band is None:
        y,x=np.mgrid[0:CH//4,0:SW//4*4];q=np.exp(-((x-SW//4*1.8+.45*(y-CH/8)/1.)/26.)**2)+.45*np.exp(-((x-SW//4*1.8-46+.45*(y-CH/8))/9.)**2);_band=(q.clip(0,1)*255).astype(np.uint8)
    u=(t-t0)/(t1-t0);x=int((1-u)*(SW//4*2.6));b=_band[:,x:x+SW//4];b=cv2.resize(b,(SW,CH),interpolation=cv2.INTER_LINEAR)
    if mask is not None: b=cv2.multiply(b,mask,scale=1/255)
    s=cv2.multiply(im,cv2.merge([b]*3),scale=gain*2.0/255);return cv2.add(im,s)
class Dust:
    def __init__(s,n,col,seed,box=(0,0,W,H),v=(6,-16),r=(1.2,4),big=0,bright=(.25,.9)):
        g=np.random.default_rng(seed);s.p=np.stack([g.uniform(box[0],box[2],n),g.uniform(box[1],box[3],n),g.uniform(*r,n),g.uniform(0,6.3,n),g.uniform(*bright,n),g.uniform(.5,1.6,n)],1);s.box=box;s.v=v;s.col=np.array(col);s.big=big
        if big:
            q=np.stack([g.uniform(box[0],box[2],big),g.uniform(box[1],box[3],big),g.uniform(12,34,big),g.uniform(0,6.3,big),g.uniform(.06,.16,big),g.uniform(1.5,3,big)],1);s.p=np.concatenate([s.p,q])
    def draw(s,im,t,g=1.):
        bx=s.box;w,h=bx[2]-bx[0],bx[3]-bx[1]
        for x,y,r,ph,b,z in s.p:
            X=bx[0]+(x-bx[0]+s.v[0]*z*t+14*np.sin(ph+t*.9))%w;Y=bx[1]+(y-bx[1]+s.v[1]*z*t+8*np.cos(ph*2+t*.7))%h;tw=b*(.65+.35*np.sin(ph*3+t*3.2))*g
            c=tuple(np.round(s.col*tw/12.)*12)
            add_sprite(im,disc(r,c) if r>10 else glow(max(2,r*2.4),c,1.6),X,Y)
def fog(seed,col,sz=(64,40)):
    g=np.random.default_rng(seed);a=np.zeros((480,1080),np.float32)
    for k,w in((6,1.),(12,.6),(24,.35),(48,.18)): a+=w*cv2.resize(g.random((max(2,k*480//1080+1),k)).astype(np.float32),(1080,480),interpolation=cv2.INTER_CUBIC)
    a=(a-a.min())/(a.max()-a.min());a=np.clip((a-.42)/.5,0,1);a=cv2.hconcat([a,cv2.flip(a,1)]);e=np.sin(np.linspace(0,np.pi,480))[:,None]**1.3;return (a*e)[...,None]*np.array(col,np.float32)
class Fog:
    def __init__(s,seed,col): s.a=fog(seed,col).clip(0,255).astype(np.uint8)
    def draw(s,im,t,y,h,v,g):
        a=np.roll(s.a,int(v*t),1)[:,:1080];a=cv2.resize(a,(W,h));y0=int(y);y1=min(H,y0+h);im[y0:y1]=cv2.add(im[y0:y1],cv2.convertScaleAbs(a[:y1-y0],alpha=float(g)))
SP={}
def spr(k):
    if k not in SP: SP[k]=cv2.imread(f'titles/s/{k}.png',-1)
    return SP[k]
def caption(im,T,y=1405):
    for i,c in enumerate(CAP):
        n=CAP[i+1]['t'][0]-.05 if i+1<len(CAP) else 1e9
        if c['t'][0]-.06<=T<min(n,c['e']+.55):
            if not c['show']: return
            k=max([0]+[j for j,x in enumerate(c['t']) if T>=x-.03]);q=eo((T-c['t'][0]+.06)/.15);put(im,spr(f'cap{i}_{k}'),540,y+(1-q)*18,q,.92+.08*q if q<1 else 1.);return
def shade(im,y0,y1,g):   # soft dark band behind words
    a=np.clip(1-np.abs(np.linspace(-1,1,y1-y0))**2.2,0,1)*g;m=((1-a)*255).astype(np.uint8)[:,None];im[y0:y1]=cv2.multiply(im[y0:y1],np.repeat(np.repeat(m,W,1)[...,None],3,2),scale=1/255)
def flash(im,g,col=(255,255,255)): return cv2.addWeighted(im,1-g,np.full_like(im,col),g,0) if g>.01 else im
def inpaint_big(src,mask,grow=9,q=4,blur=3):
    m=cv2.dilate(mask,np.ones((grow,grow)));lo=cv2.resize(src,(SW//q,CH//q),interpolation=cv2.INTER_AREA);ml=(cv2.resize(m,(SW//q,CH//q),interpolation=cv2.INTER_AREA)>10).astype(np.uint8);b=cv2.inpaint(lo,ml,7,cv2.INPAINT_TELEA);b=cv2.resize(b,(SW,CH),interpolation=cv2.INTER_CUBIC);return blend(src,b,cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7))),(0,0),blur))
