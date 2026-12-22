import sys,math,struct,numpy as np
sys.path.insert(0,'/home/claude/insta-yt-automation/fort-engine/src')
import mesh as K
from mesh import box,boxes,facade,ledge,eave,merlons,revolve,dome,ngon,chhatri,octower,ringbands,poly_flat,bangla,arch
PINK,WHITE,OCHRE,CREAM,RED,TEAL,COBALT,WOOD,DARKW,LITW,COPPER,IRON,GROUND,ROAD,HOUSE,ROOF,BRASS,GOLD,WATER,LEAF,TRUNK,GLASS,GREENW,ROCK,LAMP,PAPER,TURQ,LAKE,PULSE,STONE,SKIN,CLOTH,HILL,MAPB=range(34)
K.DP[:]=K.DP
class M(K.M):
    def fin(m):
        P=np.concatenate(m.P);N=np.concatenate(m.N);mt=np.concatenate(m.mat);a=np.concatenate(m.era)
        ok=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-9
        return P[ok],N[ok],mt[ok],a[ok]
    def add(m,o,X=None):
        P,N,mt,a=o.fin()
        if X is not None:
            P=P@X[:3,:3].T+X[:3,3];Q=X[:3,:3];N=N@np.linalg.inv(Q);N=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-9)
        m.P.append(P.astype(np.float32));m.N.append(N.astype(np.float32));m.mat.append(mt);m.era.append(a)
    def radial(m,o,n,ph=0.,r=0.):
        for i in range(n): m.add(o,Rz(ph+i*2*np.pi/n)@T(r,0,0))
def T(x=0,y=0,z=0): A=np.eye(4);A[:3,3]=(x,y,z);return A
def S(x,y=None,z=None): return np.diag([x,x if y is None else y,x if z is None else z,1.])
def Rz(a): c,s=math.cos(a),math.sin(a);A=np.eye(4);A[:2,:2]=[[c,-s],[s,c]];return A
def Rx(a): c,s=math.cos(a),math.sin(a);A=np.eye(4);A[1:3,1:3]=[[c,-s],[s,c]];return A
def Ry(a): c,s=math.cos(a),math.sin(a);A=np.eye(4);A[0,0]=c;A[0,2]=s;A[2,0]=-s;A[2,2]=c;return A
def lathe(m,c,prof,mat,n=96,a0=0.,a1=2*np.pi):
    """hard-edged surface of revolution; prof (r,z) listed so that outward normal is to the right of travel (bottom->top outside, then top inwards)"""
    th=np.linspace(a0,a1,n+1);cs,sn=np.cos(th),np.sin(th)
    for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
        dr,dz=r1-r0,z1-z0;l=math.hypot(dr,dz)
        if l<1e-7: continue
        nr,nz=dz/l,-dr/l
        A=np.stack([c[0]+r0*cs,c[1]+r0*sn,np.full(n+1,z0)],1);B=np.stack([c[0]+r1*cs,c[1]+r1*sn,np.full(n+1,z1)],1);N=np.stack([nr*cs,nr*sn,np.full(n+1,nz)],1)
        m.quads(np.stack([A[:-1],A[1:],B[1:],B[:-1]],1),np.stack([N[:-1],N[1:],N[1:],N[:-1]],1),mat)
def ring(m,r0,r1,z0,z1,mat,n=128,b=.06,c=(0,0),a0=0.,a1=2*np.pi):
    b=min(b,(r1-r0)*.3,(z1-z0)*.45)
    p=[(r1,z0),(r1,z1-b),(r1-b,z1),(max(r0,0)+(b if r0>0 else 0),z1)]+([(r0,z1-b),(r0,z0)] if r0>0 else [])
    lathe(m,c,p,mat,n,a0,a1)
def radbox(m,r,n,L,w,z0,z1,mat,ph=0.):
    a=ph+np.arange(n)*2*np.pi/n;ax=np.stack([np.cos(a),np.sin(a)],1);boxes(m,ax*r,ax,L/2,w/2,z0,z1,mat)
def stud(m,p,L,w,h,ang,mat):
    """diamond stud"""
    c,s=math.cos(ang),math.sin(ang);x=np.array([c,s,0]);y=np.array([-s,c,0]);p=np.array(p,float);a=[p+x*L,p+y*w,p-x*L,p-y*w];t=p+[0,0,h]
    for i in range(4):
        q,r=a[i],a[(i+1)%4];n=np.cross(r-q,t-q);n/=np.linalg.norm(n);n=n if n[2]>0 else -n;m.tris([[q,r,t]],n,mat)
def studs(m,r,n,L,w,h,z,mat,ph=0.):
    for i in range(n):
        a=ph+i*2*np.pi/n;stud(m,(r*math.cos(a),r*math.sin(a),z),L,w,h,a,mat)
def ball(m,p,r,mat,n=14):
    a=np.linspace(-np.pi/2,np.pi/2,max(5,n//2)+1);revolve(m,p[:2],[(max(r*math.cos(t),1e-4),p[2]+r*math.sin(t)) for t in a],mat,n)
def balls(m,r,n,rad,z,mat,ph=0.,seg=10):
    for i in range(n):
        a=ph+i*2*np.pi/n;ball(m,(r*math.cos(a),r*math.sin(a),z),rad,mat,seg)
def gear(m,r,teeth,th,mat,hub=.18,spokes=6,tooth=None,rim=.16,z=0.,smat=None):
    tooth=tooth or r*.10;smat=mat if smat is None else smat
    ring(m,r*(1-rim)-tooth,r-tooth,z,z+th,mat,max(48,teeth*2),.03)
    a=np.arange(teeth)*2*np.pi/teeth;w=2*np.pi*r/teeth*.5
    Q=[];N=[]
    for t in a:   # tapered teeth
        c,s=math.cos(t),math.sin(t);e=np.array([c,s,0]);f=np.array([-s,c,0]);r0=r-tooth*1.05;r1=r
        k=[e*r0-f*w*.62,e*r1-f*w*.36,e*r1+f*w*.36,e*r0+f*w*.62];zt=np.array([0,0,z+th*.96]);zb=np.array([0,0,z+th*.04])
        Q.append([p+zt for p in k]);N.append([0,0,1])
        for i in range(3):
            p,q=k[i],k[i+1];n=np.cross(q-p,[0,0,1]);n/=np.linalg.norm(n)+1e-9;Q.append([p+zb,q+zb,q+zt,p+zt]);N.append(n)
    m.quads(Q,np.array(N),mat)
    ring(m,0,r*hub,z,z+th*1.5,smat,32,.05);ring(m,0,r*hub*.45,z,z+th*2.,GOLD,20,.05)
    a=np.arange(spokes)*2*np.pi/spokes;ax=np.stack([np.cos(a),np.sin(a)],1);L=(r*(1-rim)-tooth-r*hub*.8);boxes(m,ax*(r*hub*.8+L/2),ax,L/2,r*.045,z+th*.2,z+th*.8,smat)
def outline_petal(L,W,n=14,tip=.62):
    t=np.linspace(0,1,n+1);w=W/2*np.sin(np.pi*np.clip(t,0,1)**.85)**.9*(1-.25*t)
    x=L*t;return x,w
def petal(m,L,W,h,mat,rim=None,rw=.06,lift=0.,z=0.,curl=0.):
    """ridged enamel petal along +x, brass rim"""
    x,w=outline_petal(L,W);zc=lambda x_:z+lift*(x_/L)**1.5+curl*(x_/L)**3
    wi=np.maximum(w-rw*W*1.0,0) if rim is not None else w
    for s in (1,-1):
        A=np.stack([x,s*wi,zc(x)+h*.35],1);C=np.stack([x,0*x,zc(x)+h],1);C[0,2]=A[0,2];C[-1,2]=A[-1,2]
        q=np.stack([C[:-1],C[1:],A[1:],A[:-1]],1);n=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);l=np.linalg.norm(n,axis=1,keepdims=True);n=n/(l+1e-9);n*=np.sign(n[:,2:3]+1e-9);vn=np.concatenate([n[:1],(n[:-1]+n[1:])/2,n[-1:]]);vn[0]=n[min(1,len(n)-1)];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9;m.quads(q,np.stack([vn[:-1],vn[1:],vn[1:],vn[:-1]],1),mat)
        if rim is not None:
            B=np.stack([x,s*w,zc(x)+h*.35],1);B2=B+[0,0,h*.35];A2=A+[0,0,h*.35]
            m.quads(np.stack([A2[:-1],A2[1:],B2[1:],B2[:-1]],1),[0,0,1],rim)
            Bz=B.copy();Bz[:,2]-=h*.5;d=np.gradient(B[:,:2],axis=0);nn=np.stack([-d[:,1]*s,d[:,0]*s,0*x],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;nn=np.where((nn[:,1:2]*s)<0,-nn,nn)
            m.quads(np.stack([Bz[:-1],Bz[1:],B2[1:],B2[:-1]],1),np.stack([nn[:-1],nn[1:],nn[1:],nn[:-1]],1),rim)
            m.quads(np.stack([A[:-1],A[1:],A2[1:],A2[:-1]],1),np.stack([-nn[:-1],-nn[1:],-nn[1:],-nn[:-1]],1),rim)
def plate(m,out,holes,y0,y1,mat,rev=None,frame=None):
    """polygon in x-z plane with holes, extruded in y"""
    import mapbox_earcut as ec
    rings=[np.asarray(out,float)]+[np.asarray(h,float) for h in holes];v=np.concatenate(rings);t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1,3)
    for y,n in ((y0,-1),(y1,1)):
        P=np.stack([v[:,0],np.full(len(v),y),v[:,1]],1);m.tris(P[t],[0,n,0],mat)
    rev=mat if rev is None else rev
    for k,r in enumerate(rings):
        ar=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]);sg=np.sign(ar)*(1 if k==0 else -1);a=r;b=np.roll(r,-1,0);d=b-a;l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.stack([d[:,1]/l[:,0]*sg,0*l[:,0],-d[:,0]/l[:,0]*sg],1)
        f=lambda p,y:np.stack([p[:,0],np.full(len(p),y),p[:,1]],1)
        m.quads(np.stack([f(a,y0),f(b,y0),f(b,y1),f(a,y1)],1),n,mat if k==0 else rev)
def archpoly(cx,z0,w,h,K_=6):
    A=arch(w,h,h-w*.62,'arch',K_);return np.array([[cx-w/2,z0]]+[[cx+a[0],z0+a[1]] for a in A]+[[cx+w/2,z0]])
def finial(m,c,z,f,mat=GOLD):
    revolve(m,c,[(.10*f,z-.05*f),(.30*f,z+.10*f),(.12*f,z+.24*f),(.10*f,z+.34*f),(.24*f,z+.52*f),(.22*f,z+.66*f),(.07*f,z+.84*f),(.11*f,z+.96*f),(.03*f,z+1.15*f),(.012*f,z+1.7*f)],mat,10)
def tree(m,p,H,R,rng,n=260):
    p=np.array(p,float);revolve(m,p[:2],[(H*.05,p[2]-.1),(H*.035,p[2]+H*.45)],TRUNK,6)
    c=rng.normal(size=(9,3))*[R*.42,R*.42,H*.10]+p+[0,0,H*.68];i=rng.integers(0,9,n);q=rng.normal(size=(n,3));q/=np.linalg.norm(q,axis=1,keepdims=True);r=(rng.random(n)**.4)[:,None]*R*.52;o=c[i]+q*r*[1,1,.8]
    t=rng.normal(size=(n,3));t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(t,q);s=R*.16*(.6+.8*rng.random(n))[:,None];nn=q*.6+[0,0,.5];nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    m.tris(np.stack([o-t*s,o+b*s,o+t*s],1),nn,LEAF);m.tris(np.stack([o-t*s,o+t*s,o-b*s],1),nn,LEAF)
# ---------------------------------------------------------------- animation
def cl(x,a=0.,b=1.): return np.clip(x,a,b)
def smooth(x): x=cl(x);return x*x*(3-2*x)
def out3(x): x=cl(x);return 1-(1-x)**3
def inout(x): x=cl(x);return np.where(x<.5,4*x**3,1-(-2*x+2)**3/2)
def back(x,s=1.25): x=cl(x);return 1+(s+1)*(x-1)**3+s*(x-1)**2
def settle(x): # mechanical: fast, small overshoot, click
    x=cl(x);return 1-np.exp(-6.2*x)*np.cos(7.5*x)*(1-x)
def bT(F,v): A=np.tile(np.eye(4),(F,1,1));A[:,:3,3]=v;return A
def bS(F,s): A=np.tile(np.eye(4),(F,1,1));s=np.asarray(s);s=s if s.ndim==2 else np.repeat(s[:,None],3,1);A[:,0,0]=s[:,0];A[:,1,1]=s[:,1];A[:,2,2]=s[:,2];return A
def bR(ax,a): # rotation about axis through origin
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);x,y,z=ax;c,s=np.cos(a),np.sin(a);C=1-c;A=np.zeros((len(a),4,4));A[:,3,3]=1
    A[:,0,0]=c+x*x*C;A[:,0,1]=x*y*C-z*s;A[:,0,2]=x*z*C+y*s;A[:,1,0]=y*x*C+z*s;A[:,1,1]=c+y*y*C;A[:,1,2]=y*z*C-x*s;A[:,2,0]=z*x*C-y*s;A[:,2,1]=z*y*C+x*s;A[:,2,2]=c+z*z*C;return A
class Rise:   # from below by dz (vector)
    def __init__(s,t0,d,v,ease=back): s.t0,s.d,s.v,s.e=t0,d,np.asarray(v,float),ease
    def __call__(s,t): k=s.e((t-s.t0)/s.d);return bT(len(t),s.v[None]*(1-k[:,None]))
class Hinge:
    def __init__(s,t0,d,p,ax,ang,ease=back): s.t0,s.d,s.p,s.ax,s.ang,s.e=t0,d,np.asarray(p,float),ax,ang,ease
    def __call__(s,t): k=s.e((t-s.t0)/s.d);F=len(t);return bT(F,s.p)@bR(s.ax,s.ang*(1-k))@bT(F,-s.p)
class Grow:
    def __init__(s,t0,d,p=(0,0,0),ax=(1,1,1),ease=back): s.t0,s.d,s.p,s.a,s.e=t0,d,np.asarray(p,float),np.asarray(ax,float),ease
    def __call__(s,t):
        k=np.maximum(s.e((t-s.t0)/s.d),0);F=len(t);k=np.where(t<s.t0,0.,np.maximum(k,.002));sc=1-s.a[None]*(1-k[:,None]);sc=np.where((t<s.t0)[:,None],0.,sc);return bT(F,s.p)@bS(F,sc)@bT(F,-s.p)
class Spin:
    def __init__(s,w,p=(0,0,0),ax=(0,0,1),ph=0.,fn=None): s.w,s.p,s.ax,s.ph,s.fn=w,np.asarray(p,float),ax,ph,fn
    def __call__(s,t): F=len(t);a=s.ph+(s.fn(t) if s.fn else s.w*t);return bT(F,s.p)@bR(s.ax,a)@bT(F,-s.p)
class Scene:
    def __init__(s,name,F,fps=30.):
        s.name=name;s.F=F;s.t=np.arange(F)/fps;s.pr=[];s.names={};s.inst=[];s.anim=[];s.lamps=[];s.lights=[];s.pts=[]
    def proto(s,m,key=None):
        if key is not None and key in s.names: return s.names[key]
        s.pr.append(m.fin() if isinstance(m,M) else m);i=len(s.pr)-1
        if key is not None: s.names[key]=i
        return i
    def put(s,p,X=None,ops=None,tint=0.,fl=0,glow=None):
        if isinstance(p,(M,tuple)): p=s.proto(p)
        X=np.eye(4) if X is None else X;ai=-1
        if ops or glow is not None:
            A=np.tile(X,(s.F,1,1))
            for o in (ops or []): A=A@o(s.t)
            g=np.ones(s.F) if glow is None else (glow(s.t) if callable(glow) else np.full(s.F,glow))
            s.anim.append(np.concatenate([A[:,:3,:4].transpose(0,2,1).reshape(s.F,12),g[:,None]],1).astype(np.float32));ai=len(s.anim)-1;X=A[0]
        s.inst.append((p,float(tint),ai,fl)+tuple(np.asarray(X)[:3,:4].T.reshape(12)))
    def write(s,cam,d='/home/claude/jaipur/bin/'):
        with open(d+s.name+'.protos','wb') as f:
            f.write(struct.pack('i',len(s.pr)))
            for P,N,mt,a in s.pr:
                ha=int(np.any(a!=0));f.write(struct.pack('ii',len(P),ha));f.write(P.astype('f4').tobytes());f.write(N.astype('f4').tobytes());f.write(mt.astype('u1').tobytes())
                if ha: f.write((a if a.ndim==2 else np.repeat(a[:,None],3,1)).astype('f4').tobytes())
        I=np.zeros(len(s.inst),dtype=[('p','i4'),('t','f4'),('a','i4'),('fl','i4'),('M','f4',12)])
        for i,q in enumerate(s.inst): I[i]=(q[0],q[1],q[2],q[3],q[4:])
        I.tofile(d+s.name+'.inst')
        (np.stack(s.anim,1) if s.anim else np.zeros(0,'f4')).astype('f4').tofile(d+s.name+'.anim')
        np.array(s.lamps,'f4').tofile(d+s.name+'.lamps')
        (np.stack(s.lights,1) if s.lights else np.zeros(0,'f4')).astype('f4').tofile(d+s.name+'.light')
        (np.concatenate(s.pts,1) if s.pts else np.zeros(0,'f4')).astype('f4').tofile(d+s.name+'.pts')
        cam.astype('f4').tofile(d+s.name+'.cam')
        print(s.name,'protos',len(s.pr),'tris',sum(len(p[0]) for p in s.pr),'inst',len(s.inst),'anim',len(s.anim),'lamps',len(s.lamps))
    def light(s,pos,col,rad,k=None):
        L=np.zeros((s.F,8),np.float32);L[:,:3]=pos;L[:,3:6]=col;L[:,6]=rad
        if k is not None: L[:,3:6]*=k(s.t)[:,None]
        s.lights.append(L)
# ---------------------------------------------------------------- camera/environment track
KEYS=['ox','oy','oz','tx','ty','tz','fov','roll','kd','','','kc','','','ks','rd','','','rc','','','au','','','ah','','','fog','fc','','','star','time','lit','pulse','city','kx','ky','kcity','kr','dusk','wat','s1','','','s2','','','hz','shut','zf','ap','bloom','ex','sat','fade','vig']
IX={k:i for i,k in enumerate(KEYS) if k}
DEF=dict(ox=0,oy=-60,oz=30,tx=0,ty=0,tz=8,fov=38,roll=0,kd=(.80,-.50,.42),kc=(3.3,2.45,1.65),ks=.035,rd=(-.70,.45,.42),rc=(.30,.55,1.05),au=(.030,.050,.115),ah=(.045,.050,.085),fog=.0022,fc=(.030,.036,.075),star=1.,time=0,lit=1.,pulse=-99,city=1.,kx=0,ky=0,kcity=.16,kr=34,dusk=.42,wat=0,s1=(5.5,3.9,2.3),s2=(1.2,1.9,3.2),hz=1.6,shut=1.0,zf=60,ap=.008,bloom=.55,ex=1.15,sat=1.12,fade=1.,vig=.75)
def track(F,fps=30.,**kw):
    A=np.zeros((F,80),np.float32);t=np.arange(F)/fps
    d=dict(DEF);d.update(kw);d.setdefault('time',0)
    for k,v in d.items():
        i=IX[k]
        if callable(v): v=v(t)
        v=np.asarray(v,float)
        if v.ndim==0: A[:,i]=v
        elif v.ndim==1 and len(v)==F and not(F==3): A[:,i]=v
        elif v.ndim==1: A[:,i:i+len(v)]=v
        else: A[:,i:i+v.shape[1]]=v
    if not callable(kw.get('time')) and 'time' not in kw: A[:,IX['time']]=t
    return A
def keys(tk,vk,t,kind='pchip'):
    from scipy.interpolate import PchipInterpolator,CubicSpline
    vk=np.asarray(vk,float);tk=np.asarray(tk,float);t=np.clip(t,tk[0],tk[-1])
    return (PchipInterpolator if kind=='pchip' else (lambda a,b:CubicSpline(a,b,bc_type='clamped')))(tk,vk)(t)

def inlay(m,R,n,z=.0,cols=(COBALT,TURQ,RED,WHITE),lit=False):
    """flush floor mandala"""
    def flatpetal(L,W,r,ph,mat,zz):
        x,w=outline_petal(L,W,12)
        for i in range(n):
            A=Rz(ph+i*2*np.pi/n);P=np.stack([np.stack([r+x,w,0*x+zz],1),np.stack([r+x,-w,0*x+zz],1)]);P=P@A[:3,:3].T;q=np.stack([P[1,:-1],P[1,1:],P[0,1:],P[0,:-1]],1);m.quads(q,[0,0,1],mat)
    W=2*np.pi*R*.62/n
    flatpetal(R*.42,W*1.25,R*.50,0,BRASS,z+.02);flatpetal(R*.40,W*1.05,R*.505,0,cols[0],z+.03);flatpetal(R*.24,W*.5,R*.56,0,cols[1],z+.04)
    flatpetal(R*.36,W*.95,R*.24,np.pi/n,BRASS,z+.045);flatpetal(R*.34,W*.78,R*.245,np.pi/n,cols[2],z+.055);flatpetal(R*.2,W*.36,R*.29,np.pi/n,GOLD,z+.065)
    for r0,r1,mt in((.93,.95,BRASS),(.955,.975,cols[1]),(.98,1.,BRASS),(.20,.235,BRASS),(.10,.19,cols[0])): lathe(m,(0,0),[(R*r1,z+.03),(R*r0,z+.03)],mt,96)
