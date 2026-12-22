import numpy as np, math
U=np.array([0.5478,0.8366]);VV=np.array([0.8366,-0.5478])
def sd(s,d): return np.array([s*U[0]+d*VV[0], s*U[1]+d*VV[1]])
class M:
    def __init__(m): m.P=[];m.N=[];m.mat=[];m.era=[];m.cur=0.0;m.col=[]
    # quads arrays: q (n,4,3), nrm (n,3) or (n,4,3)
    def quads(m,q,n,mat):
        q=np.asarray(q,np.float32).reshape(-1,4,3); n=np.asarray(n,np.float32)
        if n.ndim==1: n=np.broadcast_to(n,(len(q),3))
        if n.ndim==2: n=np.repeat(n[:,None,:],4,1)
        a=q[:,[0,1,2]];b=q[:,[0,2,3]];na=n[:,[0,1,2]];nb=n[:,[0,2,3]]
        m.tris(np.concatenate([a,b]),np.concatenate([na,nb]),mat)
    def tris(m,t,n,mat):
        t=np.asarray(t,np.float32).reshape(-1,3,3); n=np.asarray(n,np.float32)
        if n.ndim==1: n=np.broadcast_to(n,(len(t),3))
        if n.ndim==2: n=np.repeat(n[:,None,:],3,1)
        m.P.append(t);m.N.append(n.astype(np.float32));m.mat.append(np.full(len(t),mat,np.uint8));m.era.append(np.full(len(t),m.cur,np.float32))
    def fin(m):
        return np.concatenate(m.P),np.concatenate(m.N),np.concatenate(m.mat),np.concatenate(m.era)
def v3(p,z): return np.array([p[0],p[1],z],np.float32)
def box(m,c,ax,hx,hy,z0,z1,mat,top=True,bot=False):
    """oriented box: centre c(2), axis ax(2), half sizes"""
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);ay=np.array([-ax[1],ax[0]]);c=np.asarray(c,float)
    k=[c-ax*hx-ay*hy,c+ax*hx-ay*hy,c+ax*hx+ay*hy,c-ax*hx+ay*hy]
    ns=[-ay,ax,ay,-ax];q=[];n=[]
    for i in range(4):
        a,b=k[i],k[(i+1)%4];q.append([v3(a,z0),v3(b,z0),v3(b,z1),v3(a,z1)]);n.append([ns[i][0],ns[i][1],0])
    if top: q.append([v3(p,z1) for p in k]);n.append([0,0,1])
    if bot: q.append([v3(p,z0) for p in k]);n.append([0,0,-1])
    m.quads(q,np.array(n),mat)
def boxes(m,C,AX,hx,hy,z0,z1,mat,bot=False):
    """many boxes vectorised; C(n,2) AX(n,2) others scalar or (n,)"""
    C=np.asarray(C,float).reshape(-1,2);n=len(C)
    if n==0: return
    AX=np.broadcast_to(np.asarray(AX,float),(n,2));AX=AX/np.linalg.norm(AX,axis=1,keepdims=True);AY=np.stack([-AX[:,1],AX[:,0]],1)
    f=lambda a:np.broadcast_to(np.asarray(a,float),(n,))[:,None]
    hx,hy,z0,z1=f(hx),f(hy),f(z0),f(z1)
    k=[C-AX*hx-AY*hy,C+AX*hx-AY*hy,C+AX*hx+AY*hy,C-AX*hx+AY*hy];ns=[-AY,AX,AY,-AX]
    for i in range(4):
        a,b=k[i],k[(i+1)%4]
        q=np.stack([np.hstack([a,z0]),np.hstack([b,z0]),np.hstack([b,z1]),np.hstack([a,z1])],1);m.quads(q,np.hstack([ns[i],np.zeros((n,1))]),mat)
    m.quads(np.stack([np.hstack([p,z1]) for p in k],1),np.tile([0,0,1.],(n,1)),mat)
    if bot: m.quads(np.stack([np.hstack([p,z0]) for p in k],1),np.tile([0,0,-1.],(n,1)),mat)
def arch(w,h,hs,kind,K=5):
    """profile left->right points (x,z) from springing; h total, hs spring"""
    if kind=='flat': return np.array([[-w/2,h],[w/2,h]])
    th=np.linspace(0,1,K+1)
    # pointed (ogee-ish) arch
    x=-w/2*np.cos(th*np.pi/2)**1.0; z=hs+(h-hs)*(np.sin(th*np.pi/2)**0.85)
    L=np.stack([x,z],1);R=L[::-1]*[-1,1]
    return np.vstack([L,R[1:]])
def facade(m,p0,p1,out,z0,z1,n=0,w=1.,h=2.,sill=.8,kind='arch',depth=.5,mat=0,back=8,rng=None,lit=.55,through=False,frame=None,rev=None,mid=None):
    """wall band with n equally spaced openings"""
    p0=np.asarray(p0,float);p1=np.asarray(p1,float);L=np.linalg.norm(p1-p0)
    if L<1e-3 or z1<=z0: return
    t=(p1-p0)/L;out=np.asarray(out,float);out=out/np.linalg.norm(out);n3=np.array([out[0],out[1],0])
    def W(x,z,off=0.): 
        q=p0+t*x-out*off; return np.array([q[0],q[1],z])
    Q=[]
    if n<=0 or w<=0:
        m.quads([[W(0,z0),W(L,z0),W(L,z1),W(0,z1)]],n3,mat);return
    c=L/n
    if w>c*.86: w=c*.86
    hs=h-w*.62 if kind=='arch' else h
    A=arch(w,h,max(hs,h*.3),kind);zs=z0+sill
    if zs+h>z1-.05:
        k=(z1-.05-zs)/h;A=A*[1,k]
    rev=mat if rev is None else rev
    tr=[];bk=[];bl=[];rq=[];rn=[]
    for i in range(n):
        xc=(i+.5)*c;xl,xr=xc-w/2,xc+w/2
        Q+= [[W(i*c,z0),W(xl,z0),W(xl,z1),W(i*c,z1)],[W(xr,z0),W((i+1)*c,z0),W((i+1)*c,z1),W(xr,z1)]]
        if sill>0: Q.append([W(xl,z0),W(xr,z0),W(xr,zs),W(xl,zs)])
        pts=[(xc+a[0],zs+a[1]) for a in A]
        for a,b in zip(pts[:-1],pts[1:]):
            if b[0]-a[0]>1e-6: Q.append([W(a[0],a[1]),W(b[0],b[1]),W(b[0],z1),W(a[0],z1)])
        ring=[(xl,zs)]+pts+[(xr,zs)]
        cen=(xc,zs+h*.5)
        for a,b in zip(ring,ring[1:]+ring[:1]):
            dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz)
            if l<1e-6: continue
            nx,nz=dz/l,-dx/l
            if nx*(cen[0]-a[0])+nz*(cen[1]-a[1])<0: nx,nz=-nx,-nz
            rq.append([W(*a),W(*b),W(b[0],b[1],depth),W(a[0],a[1],depth)]);rn.append([t[0]*nx,t[1]*nx,nz])
        if not through:
            f=[W(p[0],p[1],depth) for p in ring];f0=W(cen[0],cen[1],depth)
            L_=[[f0,f[k],f[(k+1)%len(f)]] for k in range(len(f))]
            (bl if (rng is not None and rng.random()<lit) else bk).extend(L_)
            if mid: 
                zz=zs+h*mid
                rq.append([W(xl,zz),W(xr,zz),W(xr,zz+.35),W(xl,zz+.35)]);rn.append(n3)
    m.quads(Q,n3,mat);m.quads(rq,np.array(rn),rev)
    if bk: m.tris(bk,n3,back)
    if bl: m.tris(bl,n3,9 if back==8 else back)
def ledge(m,p0,p1,out,z,h,proj,mat=0):
    p0=np.asarray(p0,float);p1=np.asarray(p1,float);o=np.asarray(out,float);o=o/np.linalg.norm(o);L=np.linalg.norm(p1-p0)
    if L<.05: return
    box(m,(p0+p1)/2+o*proj/2,(p1-p0),L/2+proj*.5,proj/2,z,z+h,mat,bot=True)
def eave(m,p0,p1,out,z,proj,drop,mat=0,br=1.3,th=.12):
    p0=np.asarray(p0,float);p1=np.asarray(p1,float);o=np.asarray(out,float);o=o/np.linalg.norm(o);L=np.linalg.norm(p1-p0)
    if L<.3: return
    t=(p1-p0)/L;a0,a1=p0-t*proj,p1+t*proj;b0,b1=a0+o*proj,a1+o*proj
    n=np.array([o[0]*drop,o[1]*drop,proj]);n/=np.linalg.norm(n)
    m.quads([[v3(p0,z),v3(p1,z),v3(b1,z-drop),v3(b0,z-drop)]],n,mat)
    m.quads([[v3(p0,z-th),v3(p1,z-th),v3(b1,z-drop-th),v3(b0,z-drop-th)]],-n,mat)
    m.quads([[v3(b0,z-drop-th),v3(b1,z-drop-th),v3(b1,z-drop),v3(b0,z-drop)]],[o[0],o[1],0],mat)
    k=max(1,int(L/br));x=(np.arange(k)+.5)*L/k
    boxes(m,p0+t*x[:,None]+o*proj*.32,t,.09,proj*.32,z-drop-.45,z-drop*.3-.05,mat,bot=True)
def merlons(m,p0,p1,z0,z1=None,w=1.05,h=1.25,gap=.18,th=.45,mat=0):
    """kangura parapet; z may vary linearly"""
    p0=np.asarray(p0,float);p1=np.asarray(p1,float);L=np.linalg.norm(p1-p0)
    if L<.6: return
    z1=z0 if z1 is None else z1;t=(p1-p0)/L;nrm=np.array([-t[1],t[0]]);k=max(1,int(round(L/(w+gap))));c=L/k;w=c-gap
    A=np.array([[-.5,0],[-.5,.45],[-.44,.66],[-.3,.83],[-.14,.94],[0,1.],[.14,.94],[.3,.83],[.44,.66],[.5,.45],[.5,0]])
    x=(np.arange(k)+.5)*c;C=p0+t*x[:,None];Z=z0+(z1-z0)*x/L
    X=A[:,0]*w;ZZ=A[:,1]*h;ln=len(A)
    for s_ in (1,-1):
        o=nrm*th/2*s_
        P=np.zeros((k,ln,3));P[:,:,0]=C[:,None,0]+t[0]*X+o[0];P[:,:,1]=C[:,None,1]+t[1]*X+o[1];P[:,:,2]=Z[:,None]+ZZ
        T=np.concatenate([np.stack([P[:,0],P[:,j],P[:,j+1]],1) for j in range(1,ln-1)]);m.tris(T,[nrm[0]*s_,nrm[1]*s_,0],mat)
        if s_==1: F=P
    for j in range(ln-1):
        dx,dz=X[j+1]-X[j],ZZ[j+1]-ZZ[j];l=math.hypot(dx,dz);nn=np.array([t[0]*(-dz/l),t[1]*(-dz/l),dx/l])
        m.quads(np.stack([F[:,j],F[:,j+1],P[:,j+1],P[:,j]],1),nn,mat)
def revolve(m,c,prof,mat,n=24,rib=0,a0=0.,smooth=True):
    """prof list (r,z) bottom->top"""
    pr=np.array(prof,float);th=a0+np.arange(n+1)*2*np.pi/n;R=pr[:,0];Z=pr[:,1]
    dr=np.gradient(R);dz=np.gradient(Z);l=np.hypot(dr,dz)+1e-9;nr=dz/l;nz=-dr/l
    cs,sn=np.cos(th),np.sin(th);k=(1+rib*np.abs(np.cos(th*n/4))) if rib else np.ones_like(th)
    P=np.stack([c[0]+R[:,None]*cs*k,c[1]+R[:,None]*sn*k,np.repeat(Z[:,None],n+1,1)],-1)
    N=np.stack([nr[:,None]*cs,nr[:,None]*sn,np.repeat(nz[:,None],n+1,1)],-1)
    q=np.stack([P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1]],2).reshape(-1,4,3);nn=np.stack([N[:-1,:-1],N[:-1,1:],N[1:,1:],N[1:,:-1]],2).reshape(-1,4,3)
    if not smooth:
        am=(th[:-1]+th[1:])/2;nn=np.stack([np.repeat((nr[:-1]+nr[1:])[:,None]/2,n,1)*np.cos(am),np.repeat((nr[:-1]+nr[1:])[:,None]/2,n,1)*np.sin(am),np.repeat((nz[:-1]+nz[1:])[:,None]/2,n,1)],-1).reshape(-1,3)
        nn=nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9)
    m.quads(q,nn,mat)
DP=np.array([[1.0,0],[1.04,.12],[1.05,.28],[1.0,.46],[.88,.64],[.70,.80],[.46,.93],[.22,1.01],[.08,1.06]])
def dome(m,c,r,z,h,mat=0,n=24,fin=1.0,finmat=16):
    revolve(m,c,[(a*r,z+b*h) for a,b in DP],mat,n)
    zt=z+h*1.06
    if fin>0:
        f=fin;revolve(m,c,[(.30*f*r/2.6+.05,zt-.05),(.34*f,zt+.12*f),(.12*f,zt+.25*f),(.10*f,zt+.35*f),(.26*f,zt+.55*f),(.24*f,zt+.7*f),(.08*f,zt+.88*f),(.12*f,zt+1.02*f),(.03*f,zt+1.2*f),(.015,zt+1.75*f)],finmat,10)
def ngon(c,r,n=8,a0=None):
    a0=np.pi/n if a0 is None else a0
    return [np.array([c[0]+r*math.cos(a0+i*2*np.pi/n),c[1]+r*math.sin(a0+i*2*np.pi/n)]) for i in range(n)]
def chhatri(m,c,r,z,h=2.4,n=8,mat=0,dm=None,dh=None,a0=None,fin=.8,base=.35,colr=.13):
    """pillared kiosk"""
    dm=mat if dm is None else dm;dh=r*.95 if dh is None else dh
    P=ngon(c,r,n,a0)
    revolve(m,c,[(0.01,z+base),(r*1.12,z+base),(r*1.12,z)][::-1],mat,n,a0=(np.pi/n if a0 is None else a0),smooth=False)
    for p in P:
        q=np.array(c)+(p-np.array(c))*.92;revolve(m,q,[(colr*1.5,z+base),(colr*1.5,z+base+.25),(colr,z+base+.35),(colr*.85,z+base+h-.4),(colr*1.6,z+base+h)],mat,8)
    zt=z+base+h
    # lintel w/ shallow arches
    for i in range(n):
        a,b=P[i],P[(i+1)%n];mid=(a+b)/2;o=mid-np.array(c);facade(m,a,b,o,zt-.75,zt+.25,1,np.linalg.norm(b-a)*.8,.62,0,'arch',.12,mat,through=True)
        facade(m,b,a,-o,zt-.75,zt+.25,1,np.linalg.norm(b-a)*.8,.62,0,'arch',.0,mat,through=True)
        eave(m,a,b,o,zt+.28,r*.36,r*.17,mat,br=99)
    revolve(m,c,[(r*1.0,zt+.2),(r*1.0,zt+.45),(r*.93,zt+.5)],mat,n,a0=(np.pi/n if a0 is None else a0),smooth=False)
    revolve(m,c,[(r*1.0,zt+.24),(0.01,zt+.25)],mat,n)  # ceiling
    dome(m,c,r*.9,zt+.48,dh,dm,24,fin)
def octower(m,c,r,z0,z1,mat=0,dm=None,rng=None,rows=(),domeh=None,a0=None,fin=1.1,n=8,crown=True):
    """rows: list of (z_bottom,z_top,w,h,sill,kind,back,depth)"""
    P=ngon(c,r,n,a0);c=np.array(c,float);z=z0
    rows=sorted(rows)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];o=(a+b)/2-c;zz=z0
        for (zb,zt,w,h,sl,kd,bk,dp) in rows:
            if zb>zz: facade(m,a,b,o,zz,zb,0,mat=mat)
            facade(m,a,b,o,zb,zt,1,w,h,sl,kd,dp,mat,bk,rng);zz=zt
        facade(m,a,b,o,zz,z1,0,mat=mat)
    dm=mat if dm is None else dm
    if crown:
        a_=np.pi/n if a0 is None else a0
        revolve(m,c,[(r,z1-.5),(r*1.1,z1-.3),(r*1.1,z1-.1),(r*1.3,z1),(r*1.3,z1+.12),(r*1.02,z1+.35),(r*1.02,z1+.7)],mat,n,a0=a_,smooth=False)
        dome(m,c,r*.95,z1+.7,domeh or r*1.0,dm,28,fin)
def ringbands(m,c,r,zs,mat=0,n=8,a0=None,pr=.16,h=.28):
    for z in zs: revolve(m,c,[(r,z),(r*1.0+pr,z+.05),(r*1.0+pr,z+h),(r,z+h+.08)],mat,n,a0=(np.pi/n if a0 is None else a0),smooth=False)
def poly_flat(m,pts,z,mat,holes=(),up=1):
    import mapbox_earcut as ec
    rings=[np.asarray(pts,np.float64)]+[np.asarray(h,np.float64) for h in holes]
    vs=np.concatenate(rings);ends=np.cumsum([len(r) for r in rings]).astype(np.uint32)
    t=ec.triangulate_float64(vs,ends).reshape(-1,3)
    if len(t)==0: return
    z=np.broadcast_to(np.asarray(z,float),(len(vs),));V3=np.column_stack([vs,z]);m.tris(V3[t],[0,0,up],mat)
def bangla(m,c,ax,hx,hy,z,rise,mat=1,nseg=16,over=.6):
    """curved bangla/vault roof: long axis ax, curved eaves"""
    ax=np.asarray(ax,float)/np.linalg.norm(ax);ay=np.array([-ax[1],ax[0]]);u=np.linspace(-1,1,nseg+1);v=np.linspace(-1,1,9)
    UU,Vv=np.meshgrid(u,v,indexing='ij')
    Z=z+rise*(1-np.abs(UU)**2.2)*.55+rise*.55*(1-np.abs(Vv)**2.0)-.25*np.abs(UU)**4
    X=UU*(hx+over);Y=Vv*(hy+over);P=np.stack([c[0]+ax[0]*X+ay[0]*Y,c[1]+ax[1]*X+ay[1]*Y,Z],-1)
    du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True);N*=np.sign(N[...,2:3])
    f=lambda A:np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,4,3)
    m.quads(f(P),f(N),mat);Pb=P.copy();Pb[...,2]-=.22;m.quads(f(Pb),-f(N),mat)
    for i,s_ in ((0,-1),(-1,1)):
        e=P[:,i];g=Pb[:,i];m.quads(np.stack([e[:-1],e[1:],g[1:],g[:-1]],1),[ay[0]*s_,ay[1]*s_,0],mat)
        e=P[i];g=Pb[i];m.quads(np.stack([e[:-1],e[1:],g[1:],g[:-1]],1),[ax[0]*s_,ax[1]*s_,0],mat)
    # tympanum fill
    for s_ in (-1,1):
        yy=c+ay*hy*s_;xs=u*hx;zt=z+rise*(1-np.abs(u*hx/(hx+over))**2.2)*.55+rise*.55*(1-(hy/(hy+over))**2)-.24
        a=np.stack([yy[0]+ax[0]*xs,yy[1]+ax[1]*xs,zt],1);b=a.copy();b[:,2]=z-.6
        m.quads(np.stack([b[:-1],b[1:],a[1:],a[:-1]],1),[ay[0]*s_,ay[1]*s_,0],mat)
