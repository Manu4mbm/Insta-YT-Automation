from kit import *
def house_protos(sc,n=14,seed=3):
    r=np.random.default_rng(seed);out=[]
    for k in range(n):
        m=M();w,d=r.uniform(1.6,2.9),r.uniform(1.6,3.2);h=r.choice([1.7,3.2,3.2,4.7,6.2],p=[.2,.3,.2,.2,.1])
        def blk(cx,cy,w,d,z0,h,par=.32):
            box(m,(cx,cy),(1,0),w/2,d/2,z0,z0+h,HOUSE,top=False)
            for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
                p=np.array([cx+a[0]*w/2,cy+a[1]*d/2]);q=np.array([cx+b[0]*w/2,cy+b[1]*d/2]);c=(p+q)/2;ax=q-p;nn=np.array([-ax[1],ax[0]])/np.linalg.norm(ax);boxes(m,[c+nn*.05],ax,np.linalg.norm(ax)/2,.05,z0+h-.02,z0+h+par,ROOF)
            box(m,(cx,cy),(1,0),w/2,d/2,z0+h-.05,z0+h,ROOF)
        blk(0,0,w,d,0,h)
        if r.random()<.6: s=r.uniform(.4,.62);blk((r.random()-.5)*w*(1-s),(r.random()-.5)*d*(1-s),w*s,d*s,h,1.5,.2)
        if r.random()<.35: chhatri(m,(w*.25,-d*.25),.42,h+.02,.7,6,HOUSE,dm=ROOF,dh=.42,fin=.18,base=.08,colr=.05)
        if r.random()<.5: ledge(m,(-w/2,-d/2),(w/2,-d/2),(0,-1),1.5,.08,.16,ROOF)
        out.append(sc.proto(m,f'house{k}'))
    return out
def city(sc,r0,r1,step=3.6,seed=1,keep=None,ground=True,rot=0.,wave=None,dens=1.,roads=(),hs=1.,cx=0,cy=0,hfall=0.):
    r=np.random.default_rng(seed);H=house_protos(sc);n=int(r1/step)+1;cnt=0;R=Rz(rot)
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            # small lanes every 5 lots, wide street every 15
            gx=i*step+ (i//5)*1.4 +(i//15)*2.6;gy=j*step+(j//5)*1.4+(j//15)*2.6
            x=gx+r.uniform(-.25,.25);y=gy+r.uniform(-.25,.25);p=R@np.array([x,y,0,1]);x,y=p[0]+cx,p[1]+cy;d=math.hypot(x-cx,y-cy)
            if d<r0 or d>r1 or r.random()>dens: continue
            if keep is not None and not keep(x,y): continue
            s=hs*r.uniform(.92,1.22);zz=s*r.uniform(.75,1.25)*(1+hfall*0);X=T(x,y,0)@Rz(rot+r.integers(0,4)*np.pi/2)@S(s,s,zz);cnt+=1;op=None
            if wave is not None:
                t0,v,rmax=wave
                if d<rmax: op=[Rise(t0+(d-r0)/v+r.uniform(0,.25),.55,(0,0,-9),back)]
            sc.put(H[r.integers(len(H))],X,op,tint=r.random(),fl=4 if r.random()<.25 else 0)
    if ground:
        m=M();lathe(m,(0,0),[(1800,-.02),(400,-.02),(r0-3 if ground is True else ground,-.02)],GROUND,96);sc.put(m,T(cx,cy,0))
    # city lamps along lanes
    return cnt
def lamps_line(sc,p0,p1,gap,z,col=(1.,.55,.2),k=9.,size=.16,off=0.,ton=-9.,v=None,rng=np.random.default_rng(5)):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float);L=np.linalg.norm(p1-p0);t=(p1-p0)/L;nn=np.array([-t[1],t[0]]);n=int(L/gap)
    for i in range(n+1):
        for s in((-1,1) if off else (0,)):
            p=p0+t*(i*gap)+nn*off*s;sc.lamps.append((p[0],p[1],z,col[0]*k,col[1]*k,col[2]*k,size,ton if v is None else ton+i*gap/v))
def lamps_scatter(sc,n,r0,r1,z=(1.,6.),seed=2,cx=0,cy=0,k=6.,keep=None,size=(.10,.2),ton=-9.):
    r=np.random.default_rng(seed)
    for _ in range(n):
        d=math.sqrt(r.uniform(r0*r0,r1*r1));a=r.uniform(0,2*np.pi);x,y=cx+d*math.cos(a),cy+d*math.sin(a)
        if keep is not None and not keep(x,y): continue
        c=np.array((1.,.50,.17)) if r.random()<.72 else (np.array((1.,.78,.5)) if r.random()<.7 else np.array((.45,.75,1.)));c=c*k*r.uniform(.4,1.6);sc.lamps.append((x,y,r.uniform(*z),c[0],c[1],c[2],r.uniform(*size),ton))
def road(pts,w,z=.05,mat=ROAD,s0=0.,edge=True,th=.12):
    """brass inlay strip along a polyline, attribute = distance along path"""
    p=np.asarray(pts,float);d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.stack([-d[:,1],d[:,0]],1);s=s0+np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
    zz=np.broadcast_to(np.asarray(z,float),(len(p),));m=M();A=np.column_stack([p+n*w/2,zz+th]);B=np.column_stack([p-n*w/2,zz+th]);A0=A-[0,0,th];B0=B-[0,0,th];at=[]
    def strip(a,b,nn):
        q=np.stack([b[:-1],b[1:],a[1:],a[:-1]],1);m.quads(q,nn,mat);sa=np.stack([s[:-1],s[1:],s[1:]],1);sb=np.stack([s[:-1],s[1:],s[:-1]],1);at.append(np.concatenate([sa,sb]))
    strip(A,B,[0,0,1]);strip(A0,A,np.column_stack([(n[:-1]),0*n[:-1,:1]]));strip(B,B0,np.column_stack([-(n[:-1]),0*n[:-1,:1]]))
    P=np.concatenate(m.P);N=np.concatenate(m.N);mt=np.concatenate(m.mat);return (P,N,mt,np.concatenate(at).astype(np.float32)),s[-1]

def fbm2(x,y,seed=0,oct=5):
    r=np.random.default_rng(seed);z=0*x;a=1.
    for o in range(oct):
        for _ in range(3):
            th=r.uniform(0,np.pi*2);ph=r.uniform(0,np.pi*2);f=2.**o*r.uniform(.8,1.25);z=z+a*np.sin(f*(x*np.cos(th)+y*np.sin(th))+ph+1.3*np.sin(f*.6*(x*np.sin(th)-y*np.cos(th))))/3
        a*=.52
    return z
def grid_mesh(X,Y,Z,mat):
    P=np.stack([X,Y,Z],-1);du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;N*=np.sign(N[...,2:3]+1e-9)
    f=lambda A:np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,4,3);m=M();m.quads(f(P),f(N),mat);return m
def hills(sc,r0=330,r1=900,h=95,seed=11,a0=0.,a1=2*np.pi,wall=True,low=.35):
    """Aravalli ridge around the city, with a lit fort wall on the crest"""
    na,nr=360,40;a=np.linspace(a0,a1,na+1);r=np.linspace(0,1,nr+1);A,R=np.meshgrid(a,r,indexing='ij');rr=r0+(r1-r0)*R
    prof=np.sin(np.pi*np.clip(R*1.15,0,1))**1.2;hh=low+(1-low)*np.clip(.5+.75*fbm2(np.cos(A)*3.2,np.sin(A)*3.2,seed,3),0,1.3);Z=h*prof*hh*(1+.35*fbm2(np.cos(A)*rr/60,np.sin(A)*rr/60,seed+1,5))-1.5
    sc.put(grid_mesh(rr*np.cos(A),rr*np.sin(A),Z,HILL))
    if wall:
        j=np.argmax(Z,1)
        for i in range(0,na,1):
            if fbm2(np.array([a[i]*3.]),np.array([.3]),5,2)[0]>-.15: sc.lamps.append((rr[i,j[i]]*math.cos(a[i]),rr[i,j[i]]*math.sin(a[i]),Z[i,j[i]]+2.5,14,8,3.2,.55,-9.))
