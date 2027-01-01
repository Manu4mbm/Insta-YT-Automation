# joins shots, moves the pictures, draws every label. comp.py out.mp4 [shot0 shot1] | comp.py still f1,f2,.. (needs out/f_%05d.ppm for map shots)
import sys,math,subprocess,cv2,numpy as np,os,random
sys.path.insert(0,'src')
from tl import FR,g,NF,DUR,D,X
from geo import pa,hat,GD
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(int(os.environ.get('CVT','1')))
W,H=1920,1080;A3=np.array
SHOT={x[0]:x for x in FR}
e=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
back=lambda x:(lambda x:1+2.2*(x-1)**3+1.2*(x-1)**2)(max(0,min(1,x)))
def fade(t,a,b,i=.28,o=.28): return e((t-a)/i)*e((b-t)/o)
SP={}
def sp(n):
    if n not in SP:
        a=cv2.imread(f'titles/s/{n}.png',-1);ys=np.nonzero(a[...,3].max(1))[0];xs=np.nonzero(a[...,3].max(0))[0];a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].astype(np.float32);al=a[...,3:]/255;SP[n]=(a[...,:3]*al,al)
    return SP[n]
def put(im,c,al,x,y,o=1.,s=1.):
    if o<=.003: return
    if abs(s-1)>.004: c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR);al=cv2.resize(al,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR)[...,None]
    h,w=c.shape[:2];x=int(round(x));y=int(round(y));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    r=im[y0:y1,x0:x1].astype(np.float32);cc=c[y0-y:y1-y,x0-x:x1-x];aa=al[y0-y:y1-y,x0-x:x1-x]
    im[y0:y1,x0:x1]=np.clip(r*(1-aa*o)+cc*o+.5,0,255).astype(np.uint8)
def cen(im,n,cx,cy,o=1,s=1):
    c,a=sp(n);put(im,c,a,cx-c.shape[1]*s/2,cy-c.shape[0]*s/2,o,s)
def lef(im,n,x,cy,o=1,s=1):
    c,a=sp(n);put(im,c,a,x,cy-c.shape[0]*s/2,o,s)
def pop(t,a,d=.35): return .72+.28*back((t-a)/d)
FT={};NC={}
def num(im,s,cx,cy,sz=150,col=(255,201,60),o=1,font='R',anchor='m'):
    k=(s,sz,col,font)
    if k not in NC:
        f=FT.setdefault((font,sz),ImageFont.truetype(f'titles/{font}.ttf',sz));l,t_,r,b=f.getbbox(s);pd=30;i=Image.new('RGBA',(r-l+2*pd,b-t_+2*pd));d=ImageDraw.Draw(i);sh=Image.new('L',i.size);ImageDraw.Draw(sh).text((pd-l,pd-t_+4),s,font=f,fill=235);sh=cv2.GaussianBlur(A3(sh),(0,0),9)
        d.text((pd-l,pd-t_),s,font=f,fill=col+(255,));q=A3(i).astype(np.float32);a=q[...,3:]/255;base=A3([24,8,0],np.float32)*(sh[...,None]/255.);al=1-(1-a)*(1-sh[...,None]/255.*.9);NC[k]=(q[...,2::-1]*a+base*(1-a),al.astype(np.float32))
        if len(NC)>400: NC.pop(next(iter(NC)))
    c,a=NC[k];put(im,c,a,cx-(c.shape[1]/2 if anchor=='m' else 30),cy-c.shape[0]/2,o)
def ind(n):
    s=str(int(n));
    if len(s)<=3: return s
    h,t=s[:-3],s[-3:];p=[]
    while len(h)>2: p.insert(0,h[-2:]);h=h[:-2]
    return ','.join([h]+p+[t]) if h else ','.join(p+[t])
# ---- 3D points
class Cam:
    def __init__(s,n,d):
        s.n=n;s.d=d;o=A3([d['cx'],d['cy'],d['cz']]);t=A3([d['tx'],d['ty'],d['tz']]);F=t-o;s.o=o;s.F=F/np.linalg.norm(F);R=np.cross(s.F,[0,0,1]);s.R=R/np.linalg.norm(R);s.U=np.cross(s.R,s.F);s.tf=math.tan(math.radians(d['fov']/2))
    def w(s,p):
        r=np.asarray(p,float)-s.o;z=r@s.F;z=np.where(z<.05,.05,z);return np.stack([(r@s.R)/z/(s.tf*W/H)*.5*W+.5*W,.5*H-(r@s.U)/z/s.tf*.5*H],-1)
    def P(s,lo,la,up=0,h=None,r=0):
        x,y=pa(s.n,lo,la);z=(hat(s.n,lo,la,r) if h is None else h)-s.d['sea'];return (x,y,max(0,z)*s.d['ex']+up)
    def __call__(s,lo,la,up=0,h=None,r=0): return s.w(s.P(lo,la,up,h,r))
def poly(im,Q,col,w,o=1,closed=False,ol=True):
    if o<=.01 or len(Q)<2: return
    q=np.clip(Q,-4000,6000);x0,y0=np.maximum(0,q.min(0)-w-8).astype(int);x1,y1=np.minimum([W,H],q.max(0)+w+8).astype(int)
    if x1<=x0 or y1<=y0: return
    r=im[y0:y1,x0:x1];ov=r.copy();q=((q-[x0,y0])*16).astype(np.int32).reshape(-1,1,2)
    if ol: cv2.polylines(ov,[q],closed,(28,14,6),w+5,cv2.LINE_AA,4)
    cv2.polylines(ov,[q],closed,col,w,cv2.LINE_AA,4);r[:]=cv2.addWeighted(ov,o,r,1-o,0)
def fillp(im,Q,col,o):
    if o<=.01: return
    q=np.clip(Q,-4000,6000);x0,y0=np.maximum(0,q.min(0)-3).astype(int);x1,y1=np.minimum([W,H],q.max(0)+3).astype(int)
    if x1<=x0 or y1<=y0: return
    r=im[y0:y1,x0:x1];ov=r.copy();cv2.fillPoly(ov,[((q-[x0,y0])*16).astype(np.int32)],col,cv2.LINE_AA,4);r[:]=cv2.addWeighted(ov,o,r,1-o,0)
GOLD=(74,215,255);CY=(255,235,120);RED=(60,60,255);WH=(255,255,255);GRN=(150,255,120)
def dashes(im,Q,k,o,col=GOLD,w=8,dash=26,gap=18):   # Q screen polyline, k part drawn
    if o<=.01 or k<=0: return
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];L=s[-1]*min(1,k);f=lambda v:np.stack([np.interp(v,s,Q[:,0]),np.interp(v,s,Q[:,1])],-1);x=0
    x0,y0=np.maximum(0,Q.min(0)-20).astype(int);x1,y1=np.minimum([W,H],Q.max(0)+20).astype(int)
    if x1<=x0 or y1<=y0: return
    r=im[y0:y1,x0:x1];ov=r.copy();seg=[]
    while x<L: seg.append(((f(np.linspace(x,min(L,x+dash),5))-[x0,y0])*16).astype(np.int32).reshape(-1,1,2));x+=dash+gap
    cv2.polylines(ov,seg,False,(28,14,6),w+6,cv2.LINE_AA,4);cv2.polylines(ov,seg,False,col,w,cv2.LINE_AA,4);r[:]=cv2.addWeighted(ov,o,r,1-o,0)
def arrow(im,p,d,o,col=GOLD,s=1.):
    if o<=.01: return
    u=A3(d,float);u/=max(1e-6,np.hypot(*u));v=A3([-u[1],u[0]]);p=A3(p,float);q=A3([p+u*30*s,p-u*20*s+v*26*s,p-u*8*s,p-u*20*s-v*26*s]);poly(im,q,(28,14,6),6,o,True,False);fillp(im,q,col,o)
def pin(im,p,o,col=(60,201,255),r=9):
    x,y=p
    if o<=.01 or not(20<x<W-20 and 20<y<H-20): return
    X0,Y0=int(x)-24,int(y)-24;X0,Y0=max(0,X0),max(0,Y0);r_=im[Y0:Y0+48,X0:X0+48];ov=r_.copy();c=(int((x-X0)*16),int((y-Y0)*16));cv2.circle(ov,c,(r+4)*16,(28,14,6),-1,cv2.LINE_AA,4);cv2.circle(ov,c,(r+1)*16,WH,-1,cv2.LINE_AA,4);cv2.circle(ov,c,(r-2)*16,col,-1,cv2.LINE_AA,4);r_[:]=cv2.addWeighted(ov,o,r_,1-o,0)
def label(im,n,p,t,a,b,dx=0,dy=-58,pn=True,col=(60,201,255)):
    o=fade(t,a,b)
    if o<=0: return
    if pn: pin(im,p,o,col)
    w=sp(n)[0].shape[1]/2+24;cen(im,n,min(W-w,max(w,p[0]+dx)),min(H-50,max(44,p[1]+dy)),o,pop(t,a))
def arc3(c,a,b,h=1.5,n=60):   # raised arc between two lon/lat points
    A,B=A3(c.P(*a)),A3(c.P(*b));u=np.linspace(0,1,n)[:,None];return c.w(A+(B-A)*u+np.c_[u*0,u*0,4*u*(1-u)*h])
def path(c,P,n=160,up=0):
    P=A3(P,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=np.linspace(0,s[-1],n);q=np.stack([np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])],1)
    for _ in range(6): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return c.w(A3([(*pa(c.n,a,b),up) for a,b in q]))
def ring(c,lo,la,km,n=120):
    x,y=pa(c.n,lo,la);r=km*1000/GD[c.n][1];t=np.linspace(0,2*math.pi,n,endpoint=False);return c.w(np.stack([x+r*np.cos(t),y+r*np.sin(t),t*0],1))
def glow(im,f,o=1.):    # f draws on a half-size float layer
    L=np.zeros((H//2,W//2,3),np.float32);f(L);B=cv2.GaussianBlur(L,(0,0),6)*1.6+L;im[:]=np.clip(im+cv2.resize(B,(W,H))*o,0,255).astype(np.uint8)
def ships(im,Q,t,o,n=26,sp_=.028,seed=1,col=(70,185,255)):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];T_=s[-1];f=lambda v:(np.interp(v*T_,s,Q[:,0]),np.interp(v*T_,s,Q[:,1]));rg=random.Random(seed);K=[(rg.random(),rg.choice([1,-1]),rg.uniform(.8,1.25)) for _ in range(n)]
    def dr(L):
        for u0,dr_,v in K:
            u=(u0+dr_*t*sp_*v)%1;a=min(1,u/.05,(1-u)/.05);x,y=f(u);x2,y2=f(min(1,max(0,u-dr_*.009)));off=5*dr_
            if -20<x<W+20 and -20<y<H+20: cv2.line(L,(int(x2*8),int((y2+off)*8)),(int(x*8),int((y+off)*8)),tuple(.34*a*k for k in col),3,cv2.LINE_AA,4);cv2.circle(L,(int(x*8),int((y+off)*8)),70,tuple(1.2*a*k for k in col),-1,cv2.LINE_AA,4)
    glow(im,dr,o)
def radar(im,c,t,C,km,col,o,per=2.6,k=3):
    if o<=.01: return
    def dr(L):
        for lo,la in C:
            for i in range(k):
                u=((t/per)+i/k)%1;q=ring(c,lo,la,km*u+2);cv2.polylines(L,[np.clip(q*8,-60000,60000).astype(np.int32).reshape(-1,1,2)],True,tuple((1-u)**1.2*1.1*x for x in col),2,cv2.LINE_AA,4)
    glow(im,dr,o)
def donut(im,cx,cy,r,f,o,col=GOLD,w=34):
    if o<=.01: return
    x0,y0=int(cx-r-w),int(cy-r-w);R=im[y0:int(cy+r+w),x0:int(cx+r+w)];ov=R.copy();c=(int((cx-x0)*16),int((cy-y0)*16));cv2.ellipse(ov,c,(r*16,r*16),0,0,360,(60,34,14),w+8,cv2.LINE_AA,4);cv2.ellipse(ov,c,(r*16,r*16),0,0,360,(120,92,64),w-6,cv2.LINE_AA,4);cv2.ellipse(ov,c,(r*16,r*16),0,-90,-90+360*f,col,w,cv2.LINE_AA,4);R[:]=cv2.addWeighted(ov,o,R,1-o,0)
def shade(im,o,x0=0,x1=W,y0=0,y1=H):
    if o>.01: im[y0:y1,x0:x1]=cv2.convertScaleAbs(im[y0:y1,x0:x1],alpha=1-o)
GR=(np.linspace(1,0,420)**1.25)[:,None,None].astype(np.float32);GL=(np.linspace(1,0,1000)**1.3)[None,:,None].astype(np.float32)
def top(im,o,h=420):
    if o>.01: g_=GR if h==420 else cv2.resize(GR[:,:,0],(1,h))[:,:,None];im[:h]=(im[:h]*(1-.62*o*g_)+A3([30,14,4],np.float32)*.25*o*g_).astype(np.uint8)
def bot(im,o,h=420):
    if o>.01: im[H-h:]=(im[H-h:]*(1-.66*o*GR[::-1][:h])).astype(np.uint8)
def left(im,o):
    if o>.01: im[:,:1000]=(im[:,:1000]*(1-.66*o*GL)).astype(np.uint8)
def right(im,o):
    if o>.01: im[:,W-1000:]=(im[:,W-1000:]*(1-.66*o*GL[:,::-1])).astype(np.uint8)
# ---- moving pictures
SRC={};NOI=cv2.resize(cv2.GaussianBlur(np.random.default_rng(5).random((135,480)).astype(np.float32),(0,0),9),(2880,810));NOI=((NOI-NOI.min())/(NOI.max()-NOI.min()))[...,None]
def source(n):
    if n not in SRC:
        a=cv2.imread(f'img/{n}.png');b=a.astype(np.float32);wm=np.clip((b[...,2]-b[...,0]-40)/90,0,1)*np.clip((b.max(2)-120)/90,0,1);gl=cv2.GaussianBlur(cv2.resize(b*wm[...,None],(512,288),interpolation=cv2.INTER_AREA),(0,0),9);SRC[n]=(a,gl)
        if len(SRC)>5: SRC.pop(next(iter(SRC)))
    return SRC[n]
VG=(1-.34*np.clip((np.hypot(np.linspace(-1,1,W)[None]*.95,np.linspace(-1,1,H)[:,None]*.9)-.45)/.9,0,1)**1.6)[...,None].astype(np.float32);VG8=(VG*255).astype(np.uint8)
def picture(s,t,a,b):
    im,gl=source(s['im']);u=(t-a)/(b-a);u=.7*u+.3*e(u);c=[p+(q-p)*u for p,q in zip(s['c0'],s['c1'])];z=max(1.0,c[2]);hw,hh=.5/z,.5/z;cx=min(1-hw,max(hw,c[0]));cy=min(1-hh,max(hh,c[1]));k=2048/z/W
    M=np.float32([[k,0,cx*2048-k*W/2],[0,k,cy*1152-k*H/2]]);wt=s.get('water')
    if wt:
        gx,gy=np.meshgrid(np.arange(0,W+8,8),np.arange(0,H+8,8));sx=gx*M[0,0]+M[0,2];sy=gy*M[1,1]+M[1,2];v=sy/1152;y0,y1,A=wt;m=np.clip((v-y0)/.05,0,1)*np.clip((y1+.02-v)/.03,0,1)*np.clip((v-y0)/(1-y0)*1.3+.12,0,1);per=18+60*np.clip((v-y0)/(1-y0),0,1)
        dx=m*A*(np.sin(sy/per*3.1+t*1.9+.011*sx)+.6*np.sin(sy/per*5.3-t*2.6+.019*sx));dy=m*A*.55*(np.sin(sx/per*1.7+t*1.6)+.5*np.sin(sx/per*2.9-t*2.2+sy*.02))
        dx=cv2.resize(dx.astype(np.float32),(W+8,H+8),interpolation=cv2.INTER_LINEAR)[:H,:W];dy=cv2.resize(dy.astype(np.float32),(W+8,H+8),interpolation=cv2.INTER_LINEAR)[:H,:W]
        mx=np.arange(W,dtype=np.float32)[None]*M[0,0]+M[0,2]+dx;my=np.arange(H,dtype=np.float32)[:,None]*M[1,1]+M[1,2]+dy;o=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    else: o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    fx=s.get('fx');S_=lambda x,y:((x-M[0,2])/M[0,0],(y-M[1,2])/M[1,1])
    if fx in('ember','lamp','lamps'):
        f={'ember':.55,'lamp':.30,'lamps':.42}[fx];fl=f*(.55+.45*(math.sin(t*9.1)*.5+math.sin(t*14.7+1)*.3+math.sin(t*23.3)*.2))
        G=cv2.warpAffine(gl,np.float32([[M[0,0]/4,0,M[0,2]/4],[0,M[1,1]/4,M[1,2]/4]]),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);o=np.clip(o+G*fl,0,255).astype(np.uint8)
    if fx=='ember':
        rg=random.Random(3)
        def dr(L):
            for i in range(90):
                x0=rg.gauss(.52,.06);v=rg.uniform(.10,.26);ph=rg.random();dr_=rg.uniform(-.10,.16);u_=(ph+t*v)%1;x=x0+dr_*u_+.01*math.sin(t*3+i);y=.34-.34*u_+.12*(u_**2)*rg.random();X,Y=S_(x*2048,y*1152);al=min(1,u_/.1)*(1-u_)**1.3
                if 0<X<W and 0<Y<H: cv2.circle(L,(int(X*8),int(Y*8)),int(rg.uniform(14,34)),(40*al,120*al,255*al),-1,cv2.LINE_AA,4)
        glow(o,dr,.9)
    if fx=='rain':
        rg=random.Random(8)
        def dr(L):
            for i in range(130):
                x=rg.uniform(.57,.985);sp_=rg.uniform(.9,1.5);y=((rg.random()+t*sp_)%1)*.43;l=rg.uniform(.012,.03)
                if abs(((x-.575)%.1375)-.0)<.006: continue
                X,Y=S_(x*2048,y*1152);X2,Y2=S_((x-.002)*2048,(y+l)*1152)
                if 0<X<W and 0<Y<H: cv2.line(L,(int(X/2),int(Y/2)),(int(X2/2),int(Y2/2)),(54,44,36),1,cv2.LINE_AA)
        glow(o,dr,.8)
    if fx=='mist':
        sh=int(t*26)%2880;N=np.roll(NOI,-sh,1)[:,:W];N2=np.roll(NOI,int(t*15)%2880,1)[:,300:300+W];al=cv2.resize((N*N2)[...,0],(W,H))[...,None];al=np.clip((al-.22)*1.3,0,.42);o=(o*(1-al*.55)+A3([150,142,132],np.float32)*al*.55).astype(np.uint8)
    if fx=='dust':
        rg=random.Random(6)
        def dr(L):
            for i in range(70):
                v=rg.random();x=.60-.20*v+rg.uniform(-.05,.07)+.012*math.sin(t*.5+i);y=.20+.62*v+.02*math.sin(t*.37+i*2);a_=.35+.35*math.sin(t*1.1+i);X,Y=S_(x*2048,y*1152)
                if 0<X<W and 0<Y<H: cv2.circle(L,(int(X*8),int(Y*8)),12,(70*a_,95*a_,110*a_),-1,cv2.LINE_AA,4)
        glow(o,dr,.8)
    if s.get('dark'): o=cv2.convertScaleAbs(o,alpha=1-s['dark'])
    return cv2.multiply(o,cv2.merge([VG8]*3) if VG8.ndim==2 else np.repeat(VG8,3,2),scale=1/255.),S_
exec(compile(open('src/draw.py').read(),'src/draw.py','exec'),globals())
def frame(raw,x,f):
    t=f/30;n,k,i,j,s,a,b=x
    if k=='P': im,S_=picture(s,t,a,b);c=S_
    else: im=raw;c=Cam(k,dict(D,**s(t,a,b)))
    return im,c,t
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in map(int,sys.argv[2].split(',')):
            x=[q for q in FR if q[2]<=f<q[3]][0];raw=None
            if x[1]!='P':
                raw=cv2.imread(f'out/f_{f:05d}.ppm')
                if raw.shape[1]!=W: raw=cv2.resize(raw,(W,H),interpolation=cv2.INTER_CUBIC)
            im,c,t=frame(raw,x,f);draw(im,x[0],t,c);cv2.imwrite(f'out/c_{f:05d}.jpg',im,[1,92])
        sys.exit()
    names=[x[0] for x in FR];i0=names.index(sys.argv[2]) if len(sys.argv)>2 else 0;i1=names.index(sys.argv[3])+1 if len(sys.argv)>3 else len(FR);out=sys.argv[1]
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset',os.environ.get('PRE','fast'),'-crf','18','-maxrate','14M','-bufsize','28M','-g','60','-threads','1','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    prev=None;NFD=9
    if i0>0:   # last clean frame of the shot before this part
        q=FR[i0-1]
        if q[1]=='P': prev=picture(q[4],(q[3]-1)/30,q[5],q[6])[0]
        else:
            r=subprocess.run(['ffmpeg','-v','error','-sseof','-0.2','-i',f'scenes/{q[0]}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;prev=np.frombuffer(r[-W*H*3:],np.uint8).reshape(H,W,3).copy()
    for x in FR[i0:i1]:
        rd=None
        if x[1]!='P': rd=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',f'scenes/{x[0]}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        for f in range(x[2],x[3]):
            raw=None
            if rd: raw=np.frombuffer(rd.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
            im,c,t=frame(raw,x,f);u=(f-x[2]+1)/(NFD+1)
            if prev is not None and u<1 and x[0] not in CUT: im=cv2.addWeighted(im,e(u),prev,1-e(u),0)
            if f==x[3]-1: last=im.copy()
            draw(im,x[0],t,c)
            if t<.0: pass
            if f>NF-16: im=cv2.convertScaleAbs(im,alpha=max(0,(NF-1-f)/15))
            wr.stdin.write(im.tobytes())
        prev=last
        if rd: rd.stdout.close();rd.wait()
        print(x[0],flush=True)
    wr.stdin.close();wr.wait();os.rename(out+'.tmp.mp4',out);print('done')
