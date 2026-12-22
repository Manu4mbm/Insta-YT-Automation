from kit import *
rng=np.random.default_rng(7)
def bay(w,d,h,big=False,blind=False,seed=0):
    """semi-octagonal jharokha, faces -y, local origin at wall face centre, z from 0 to h (cornice); roof above"""
    r=np.random.default_rng(seed);m=M();c=w*(.20 if big else .27);P=[np.array(p) for p in((-w/2,0),(-w/2+c,-d),(w/2-c,-d),(w/2,0))]
    zc=.55 if blind else .95    # corbel height
    # corbel (inverse stepped)
    if not blind:
        for k in range(4):
            s=.55+.15*k;q=[np.array((p[0]*(.80+.05*k),p[1]*s)) for p in P];z0=k*zc/4;z1=(k+1)*zc/4
            for a,b in zip(q[:-1],q[1:]):
                o=np.array([b[1]-a[1],-(b[0]-a[0])]);facade(m,a,b,o,z0,z1,mat=PINK if k%2==0 else WHITE)
            poly_flat(m,[q[0],q[1],q[2],q[3]],z0,PINK,up=-1);poly_flat(m,[q[0],q[1],q[2],q[3]],z1,PINK)
    zs=zc;zt=h
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        o=np.array([b[1]-a[1],-(b[0]-a[0])]);o/=np.linalg.norm(o);L=np.linalg.norm(b-a);front=i==1;t=(b-a)/L
        ww=L*(.62 if front and big else .66);hh=(zt-zs)*(.70 if big else .66)
        facade(m,a,b,o,zs,zt,1,ww,hh,(zt-zs)*.18,'arch',.16,PINK,GREENW if not blind else PINK,None,frame=None,rev=WHITE)
        zb=zs+(zt-zs)*.18;cc=(a+b)/2
        if not blind:   # white jali grid
            nx=6 if front and big else (4 if front else 2);nz=6
            for k in range(1,nx): boxes(m,[cc+t*(k/nx-.5)*ww-o*.05],t,.022,.022,zb,zb+hh*(1-.30*abs(k/nx-.5)*2*.9),WHITE)
            for k in range(1,nz): boxes(m,[cc-o*.05],t,ww/2,.02,zb+hh*.86*k/nz-.018,zb+hh*.86*k/nz+.018,WHITE)
            if front: boxes(m,[cc-o*.02],t,ww*.17,.03,zb+.02,zb+hh*.42,TEAL)
        # painted white outline frame
        fr=.05
        for s_ in(-1,1): boxes(m,[cc+t*s_*(ww/2+.10)+o*.02],t,fr/2,.03,zs+.10,zt-.12,WHITE)
        boxes(m,[cc+o*.02],t,ww/2+.12,.03,zt-.16,zt-.11,WHITE);boxes(m,[cc+o*.03],t,L*.40,.03,zs+.10,zs+(zt-zs)*.13,WHITE)
        ledge(m,a,b,o,zs-.02,.09,.07,WHITE);ledge(m,a,b,o,zt-.02,.10,.12,WHITE);eave(m,a,b,o,zt+.16,.30,.14,PINK,br=99,th=.05);ledge(m,a,b,o,zt+.14,.07,.05,WHITE)
    # corner colonnettes
    for p in P[1:3]: revolve(m,p,[(.07,zs),(.05,zs+.2),(.05,zt-.2),(.08,zt)],WHITE,6)
    if big:
        # curved bangla crown: extruded arch with bands
        u=np.linspace(0,np.pi,15);R=w*.52;H=w*.40
        prof=np.stack([-np.cos(u)*R,zt+.22+np.sin(u)**.8*H],1)
        for k,(off,yy,mt) in enumerate(((0,-d*.96,PINK),(-.05,-d*1.06,PINK),(-.17,-d*1.10,WHITE),(-.24,-d*1.16,PINK),(-.50,-d*1.19,WHITE),(-.56,-d*1.22,PINK))):
            s=1+off/R;pr=np.stack([prof[:,0]*s,zt+.22+(prof[:,1]-zt-.22)*(1+off/H*.9)],1);plate(m,np.vstack([pr,[[R*s,zt+.18],[-R*s,zt+.18]]]),[],yy,.02 if k==0 else yy+.10,mt)
        a_=np.stack([prof[:,0]*1.0,np.full(15,-d*.98),prof[:,1]],1)
        for x,f in ((0,.62),(-R*.52,.42),(R*.52,.42)): finial(m,(x,-d*.45),zt+.22+H*(1 if x==0 else .87),f)
    else:
        rr=w*.47;q=[p*[.98,.98] for p in P]
        prf=[(1.03,.20),(1.10,.36),(1.06,.62),(.86,.92),(.55,1.12),(.22,1.22),(.02,1.26)]
        for (s0,z0),(s1,z1) in zip(prf[:-1],prf[1:]):
            for a,b in zip(q[:-1],q[1:]):
                A=[v3_(a*s0,zt+z0*rr),v3_(b*s0,zt+z0*rr),v3_(b*s1,zt+z1*rr),v3_(a*s1,zt+z1*rr)];n=np.cross(A[1]-A[0],A[2]-A[0]);n/=np.linalg.norm(n)+1e-9;n=n if n@[0,-1,.3]>0 or n[2]>0 else -n;m.quads([A],n,PINK)
        finial(m,(0,-d*.28),zt+1.24*rr,.45)
    return m
def v3_(p,z): return np.array([p[0],p[1],z],float)
COLS=[(0,1),(2.9,0),(5.7,1),(8.55,0),(10.75,0),(13.35,1),(16.1,0)]
def hawa(sc,t0,X=None,speed=1.,glow=None,static=False):
    """adds the Hawa Mahal; telescopic floors, then the 60+ jharokhas pop out"""
    X=np.eye(4) if X is None else X;G=glow
    small=sc.proto(bay(2.0,.95,3.05),'hm_s');bigp=sc.proto(bay(3.35,1.0,3.35,True),'hm_b');smallg=sc.proto(bay(2.0,.55,3.0,blind=True),'hm_gs');bigg=sc.proto(bay(3.35,.6,3.3,True,blind=True),'hm_gb')
    lv=[(0,5.3,17.6,0.),(5.3,10.55,17.6,0.),(10.55,15.6,17.5,.35),(15.6,20.6,17.0,.75),(20.6,24.2,11.6,1.15)]
    def ops(o): return None if static else o
    for i,(z0,z1,hw,y) in enumerate(lv):
        m=M();dep=6.5-i*.6
        if i==4:   # curved shoulder top
            xs=[-11.6,-11.6,-9.6,-9.6,-7.2,-7.2,-4.3,-4.3,4.3,4.3,7.2,7.2,9.6,9.6,11.6,11.6];zz=[z0,z0+1.6,z0+1.6,z0+2.6,z0+2.6,z1-.3,z1-.3,z1,z1,z1-.3,z1-.3,z0+2.6,z0+2.6,z0+1.6,z0+1.6,z0]
            plate(m,np.stack([xs,zz],1),[],y,y+2.6,PINK)
        else:
            box(m,(0,y+dep/2),(1,0),hw,dep/2,z0,z1,PINK)
            for sx in(-1,1): facade(m,(sx*hw,y) if sx<0 else (hw,y),(sx*hw,y+dep),(sx,0),z0+.4,z1-.4,3,1.0,2.4,.6,'arch',.25,PINK,8,rng,.6)
        tw=4.3 if i==4 else hw
        ledge(m,(-tw,y),(tw,y),(0,-1),z1-.34,.12,.16,WHITE);ledge(m,(-tw,y),(tw,y),(0,-1),z1-.18,.16,.28,PINK);ledge(m,(-hw,y),(hw,y),(0,-1),z0+.12,.10,.10,WHITE)
        if i==0:
            box(m,(0,y+2.6),(1,0),hw+.8,3.4,-1.2,.9,PINK);ledge(m,(-hw-.8,-.8),(hw+.8,-.8),(0,-1),.72,.14,.14,WHITE);ledge(m,(-hw-.8,-.8),(hw+.8,-.8),(0,-1),.28,.08,.08,WHITE)
            eave(m,(-hw,y),(hw,y),(0,-1),z1+.10,1.25,.42,PINK,br=.8,th=.10);ledge(m,(-hw-1.2,-1.15),(hw+1.2,-1.15),(0,-1),z1-.38,.09,.12,WHITE)
        # relief panels between bays
        cols=[c for c in COLS if c[0]<hw]
        xs=sorted([s*c for c,_ in cols for s in((-1,1) if c else (1,))]);mids=[(a+b)/2 for a,b in zip(xs[:-1],xs[1:])]
        for x in mids:
            if i<4: boxes(m,[[x,y-.03]],(1,0),.07,.06,z0+.5,z1-.5,WHITE)
        d0=.55/speed;p=sc.proto(m,f'hm_f{i}')
        sc.put(p,X,ops([Rise(t0+i*.30/speed,1.0/speed,(0,0,-(z1+3+i*1.5)),settle)]),tint=.11*i+.03,glow=G)
        for j,(cx,big) in enumerate(COLS):
            if i==4 and cx>11: continue
            if i==3 and cx>17: continue
            for s in((1,) if cx==0 else (-1,1)):
                zoff=0.;x=s*cx
                if i==4: x=s*{0:0,2.9:2.9,5.7:5.7,8.55:8.4,10.75:10.55}[cx];zoff={8.55:-1.0,10.75:-1.9}.get(cx,-.05 if big else 0.)
                if i==3: x=s*{16.1:15.6,13.35:13.0,10.75:10.55}.get(cx,cx);zoff={16.1:-1.1,13.35:-.35}.get(cx,0.)
                pp=(bigg if big else smallg) if i==0 else (bigp if big else small)
                Y=T(x,y,z0+(.62 if i==0 else .30)+zoff)
                tt=t0+.75/speed+i*.34/speed+abs(x)*.030/speed
                sc.put(pp,X@Y,ops([Rise(tt,.55/speed,(0,3.2,0),back),Grow(tt,.42/speed,(0,.4,0))]),tint=rng.random(),glow=G)
    # slender turrets with kiosks on the crown
    m=M();revolve(m,(0,0),[(.30,0),(.30,2.6),(.42,2.75),(.42,2.9),(.26,3.0)],PINK,8);ring(m,0,.44,2.62,2.74,WHITE,8,.01);dome(m,(0,0),.40,3.0,.5,PINK,10,0);finial(m,(0,0),3.5,.42);tp=sc.proto(m,'hm_t')
    for x,z in((-4.25,21.6),(4.25,21.6),(-1.65,21.9),(1.65,21.9),(-7.2,21.2),(7.2,21.2),(-9.45,19.9),(9.45,19.9),(-11.6,19.2),(11.6,19.2)):
        sc.put(tp,X@T(x,1.0,z),ops([Rise(t0+2.3/speed+abs(x)*.03,.5/speed,(0,0,-34),settle)]),tint=.3,glow=G)
    # side wings
    for s in(-1,1):
        m=M();x0,x1=17.6,24.5
        for z0,z1,n,w,h in((0,5.3,2,2.3,3.6),(5.3,9.2,2,2.2,2.6)):
            facade(m,(x0,.4),(x1,.4),(0,-1),z0,z1,n,w,h,.5,'arch',.35,PINK,8,rng,.8,rev=WHITE);ledge(m,(x0,.4),(x1,.4),(0,-1),z1-.22,.14,.22,WHITE)
        box(m,((x0+x1)/2,3.4),(1,0),(x1-x0)/2,2.9,0,9.2,PINK);eave(m,(x0,.4),(x1,.4),(0,-1),5.35,1.1,.4,PINK,br=.8);merlons(m,(x0,.5),(x1,.5),9.2,w=.62,h=.8,gap=.12,th=.22,mat=PINK);chhatri(m,((x0+x1)/2,2.6),1.35,9.2,1.7,8,PINK,dh=1.2,fin=.45,base=.2,colr=.09)
        A=X@(S(s,1,1));o=M()
        if s<0:
            P,N,mt,a=m.fin();P=P*[-1,1,1];N=N*[-1,1,1];o.P=[P[:,::-1].copy()];o.N=[N[:,::-1].copy()];o.mat=[mt];o.era=[a];m=o
        sc.put(sc.proto(m,f'hm_w{s}'),X,ops([Rise(t0+.9/speed,1.1/speed,(0,0,-14),settle)]),tint=.77,glow=G)
