from kit import *; from city import *; from hawa import hawa; import mon
from tl import *
_c={}
def C(k,f):
    if k not in _c: _c[k]=f()
    return _c[k]
# ---------------------------------------------------------- static monuments (for the great map)
def about(ops,A):
    if not ops: return None
    Ai=np.linalg.inv(A);return [lambda t,o=o:Ai@o(t)@A for o in ops]
def st_hawa(sc,X,g,ops=None): hawa_static(sc,X,g,ops)
def hawa_static(sc,X,g,ops):
    s2=Scene('tmp',1);hawa(s2,0,T(0,3,0),1.,static=True)
    for i,q in enumerate(s2.inst):
        A=np.eye(4);A[:3,:4]=np.array(q[4:]).reshape(4,3).T;key=[k for k,v in s2.names.items() if v==q[0]][0];sc.put(sc.proto(s2.pr[q[0]],key),X@A,about(ops,A),tint=q[1],glow=g if ops else None)
def st_samrat(sc,X,g,ops=None):
    G,top,Q,H=C('sam',mon.samrat)
    for k,m in enumerate((G,top,*Q)): sc.put(sc.proto(m,f'sam{k}'),X,ops,glow=g if ops else None)
    r=sc.proto(C('rashi',mon.rashi),'rashi')
    for i in range(6): A=T(-24+i*7.6,-25,0)@Rz(.35);sc.put(r,X@A,about(ops,A))
def st_palace(sc,X,g,ops=None):
    z=0
    for k,(m,h) in enumerate(C('pal',mon.palace)): sc.put(sc.proto(m,f'pal{k}'),X@T(0,0,z),about(ops,T(0,0,z)),tint=.1*k,glow=g if ops else None);z+=h
    w=sc.proto(C('wing',mon.wing),'wing');sc.put(w,X@T(21,-6,0)@Rz(-np.pi/2),about(ops,T(21,-6,0)@Rz(-np.pi/2)),tint=.3,glow=g if ops else None);sc.put(w,X@T(-21,-28,0)@Rz(np.pi/2),about(ops,T(-21,-28,0)@Rz(np.pi/2)),tint=.6,glow=g if ops else None)
def st_albert(sc,X,g,ops=None):
    z=0
    for k,(m,h) in enumerate(C('alb',mon.albert)): sc.put(sc.proto(m,f'alb{k}'),X@T(0,0,z),about(ops,T(0,0,z)),tint=.13*k,glow=g if ops else None);z+=h
def jal_parts():
    a,tw,bp,tr=C('jal',mon.jalmahal);L=[(a,'jal0',T(0,0,0))]+[(tw,'jal1',T(x*19,y*14,0)) for x in(-1,1) for y in(-1,1)]+[(bp,'jal2',T(0,-12,5.7)),(bp,'jal2',T(0,12,5.7)),(bp,'jal2',T(17,0,5.7)@Rz(np.pi/2)),(bp,'jal2',T(-17,0,5.7)@Rz(np.pi/2)),(tr,'jal3',T(-9.5,0,5.9)),(tr,'jal3',T(9.5,0,5.9)@Rz(1))];return L
def st_jal(sc,X,g,ops=None):
    for i,(m,k,A) in enumerate(jal_parts()): sc.put(sc.proto(m,k),X@A,about(ops,A),tint=.09*i,glow=g if ops else None)
def nahar_parts():
    import hillf as h
    base,xy=C('nah',h.nahar);ws=C('ws',h.wallseg);bs=C('bs',h.bastion);L=[]
    for i in range(len(xy)-1):
        p,q=xy[i],xy[i+1];z0,z1=float(h.nz(*p)),float(h.nz(*q));X=np.eye(4);e=q-p;l=np.linalg.norm(e);X[:3,0]=(e[0],e[1],z1-z0);X[:3,1]=(-e[1]/l,e[0]/l,0);X[:3,3]=(p[0],p[1],z0);L.append((ws,'ws',X,i))
        if i%6==0: L.append((bs,'bs',T(p[0],p[1],z0),i))
    return base,L,xy
def nahar_palace():
    import hillf as h
    z=float(h.nz(4,-1))+1.5;L=[]
    for k,(m,hh) in enumerate(C('madh',h.madhavendra)): L.append((m,f'madh{k}',T(4,-1,z)@Rz(.39)));z+=hh
    return L
def st_nahar(sc,X,g,ops=None):
    b,L,xy=nahar_parts();sc.put(sc.proto(b,'nahb'),X,ops)
    for m,k,A,i in L: sc.put(sc.proto(m,k),X@A,about(ops,A))
    for j,(m,k,A) in enumerate(nahar_palace()): sc.put(sc.proto(m,k),X@A,about(ops,A),tint=.2+.3*j,glow=g if ops else None)
def st_amer(sc,X,g,ops=None):
    import hillf as h
    a=C('amer',h.amer);sc.put(sc.proto(a['base'],'amb'),X,ops);sc.put(sc.proto(a['skirt'],'ams'),X,ops);w=M();lathe(w,(0,0),[(a['R'],0),(0.001,0)],WATER);sc.put(sc.proto(w,'amw'),X,ops)
    for i,(p,c,hh) in enumerate(a['parts']): sc.put(sc.proto(p,f'am{i}'),X,ops,tint=(i*.137)%1,glow=g if ops else None)
# ---------------------------------------------------------- mechanical base used under every monument
def base(sc,R,cols=(COBALT,TURQ,GOLD),rim=WOOD,pit=True,floor=STONE,inl=(COBALT,TURQ,RED,WHITE),n=20,seed=4,spin=-.3,hole=None,Rin=None):
    """outer rim, gear pit with turning gears, toothed ring, inner floor; R = outer radius"""
    k=R/31.1;Rin=17.7*k if Rin is None else Rin
    m=M();ring(m,27.2*k,30.5*k,-.6,.55,rim,160);ring(m,30.5*k,31.1*k,-.6,.75,BRASS,160);ring(m,26.8*k,27.2*k,-.6,.75,BRASS,160);radbox(m,28.2*k,120,.9,.10,.50,.60,BRASS);radbox(m,28.5*k,24,1.7,.26,.50,.68,GOLD);balls(m,29.8*k,60,.17,.62,GOLD);sc.put(m)
    m=M();ring(m,0,27*k,-2.6,-2.2,IRON,96);sc.put(m)
    g1=M();gear(g1,3.0,26,.45,BRASS);g2=M();gear(g2,2.0,18,.5,COPPER,spokes=5);g3=M();gear(g3,1.25,13,.5,GOLD,spokes=4);G=[sc.proto(g1,'g1'),sc.proto(g2,'g2'),sc.proto(g3,'g3')]
    nn=16;Rg=(Rin+27*k)/2
    for i in range(nn):
        a=i*2*np.pi/nn;sg=1 if i%2 else -1;q=i%2;s=min(1.3,(27*k-Rin)/9.4);sc.put(G[q],T(Rg*math.cos(a),Rg*math.sin(a),-1.3+.25*q)@S(s,s,1),[Spin(sg*(1.0 if q==0 else 1.5))]);a+=np.pi/nn;sc.put(G[2],T((Rin+1.9*s)*math.cos(a),(Rin+1.9*s)*math.sin(a),-.9)@S(s,s,1),[Spin(-sg*2.2)])
    m=M();ring(m,24.4*k,26.6*k,-.5,.42,cols[0],160);ring(m,24.0*k,24.4*k,-.6,.55,BRASS,160);studs(m,25.5*k,48,.78,.34,.30,.42,cols[2]);studs(m,25.5*k,48,.30,.18,.18,.42,cols[1],np.pi/48);a=np.arange(110)*2*np.pi/110;ax=np.stack([np.cos(a),np.sin(a)],1);boxes(m,ax*(24*k-.25),ax,.35,.30,-.45,.35,BRASS);sc.put(m,None,[Spin(spin)])
    m=M();ring(m,0,Rin,-2.4,.0,floor,128);ring(m,Rin-.8,Rin,0,.30,BRASS,128);w=min(2.3,Rin*.13);ring(m,Rin-.8-w,Rin-.8,0,.16,cols[0],128);studs(m,Rin-.8-w/2,int(40*Rin/17.7),w*.30,.30,.26,.16,GOLD);ring(m,Rin-1.2-w,Rin-.8-w,0,.26,BRASS,128)
    if inl: inlay(m,Rin-1.4-w,n,cols=inl)
    sc.put(m);return Rin
def town(sc,R,seed=1,r1=250,wave=None,lamps=1500,road_=True,hill=True,keep=None,nl=.9,hseed=11,wall=True):
    st=lambda x,y:(not(abs(y)<3.2 or abs(x)<3.2)) and (keep is None or keep(x,y))
    city(sc,R+3,r1,3.7,keep=st,wave=wave,ground=R-.05,seed=seed)
    if road_:
        for s in((1,0),(-1,0),(0,1),(0,-1)):
            s=np.array(s,float)
            if keep is not None and not keep(*(s*(R+30))): continue
            q,L=road(np.stack([s*R+(s*(r1+10))*k for k in np.linspace(0,1,40)]),nl,z=.0,s0=-600);sc.put(q);lamps_line(sc,s*(R+2),s*r1,4.2,1.5,off=2.3,k=16)
    lamps_scatter(sc,lamps,R+9,r1,(1.5,7),k=7,keep=keep)
    if hill: hills(sc,seed=hseed,wall=wall)
# ---------------------------------------------------------- camera helper: orbit keys + exit crane
def orbit(t,k,az,el,R,tz,tx=None,ty=None,fov=46,exit=None,**kw):
    f=lambda v:keys(k,v,t,'c') if v is not None else 0*t
    A,E,RR,TZ,TX,TY=f(az),f(el),f(R),f(tz),f(tx),f(ty)
    if exit is not None:   # crane straight up into the map
        t0,t1=exit;u=np.clip((t-t0)/(t1-t0),0,1);w=u**2.2;E=E*(1-w)+w*1.53;RR=RR*(1-w)+w*(RR+190);TZ=TZ*(1-w)
    o=np.stack([TX+RR*np.cos(E)*np.cos(A),TY+RR*np.cos(E)*np.sin(A),TZ+RR*np.sin(E)],1);g=np.stack([TX,TY,TZ],1)
    zf=kw.pop('zf',None);zf=RR-kw.pop('near',4.) if zf is None else zf
    return track(len(t),ox=o[:,0],oy=o[:,1],oz=o[:,2],tx=g[:,0],ty=g[:,1],tz=g[:,2],fov=fov,zf=zf,**kw)
def fireworks(t,bursts,n=150,g=5.,seed=3):
    """bursts: (t0, pos, radius, colour, colour2). returns F x N x 7"""
    r=np.random.default_rng(seed);out=[]
    for (t0,p,R,c1,c2) in bursts:
        v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True);v*=R*(.75+.3*r.random((n,1)));two=r.random(n)<.35;c=np.where(two[:,None],np.array(c2),np.array(c1))
        for tr in range(3):  # short trails
            a=t-t0-.05*tr;q=1-np.exp(-2.4*np.maximum(a,0));P=np.array(p)[None,None]+v[None]*q[:,None,None];P[...,2]-=g*(np.maximum(a,0)**2)[:,None]*.5
            life=np.where((a>0)&(a<2.2),np.exp(-1.5*np.maximum(a,0))*1.0,0);tw=.7+.3*np.sin(a[:,None]*30+np.arange(n)[None]*1.7);I=(life[:,None]*tw)*(.9 if tr==0 else .4/tr)
            A=np.zeros((len(t),n,7));A[...,:3]=P;A[...,3:6]=c[None]*I[...,None]*26;A[...,6]=np.where(I>.01,R*.011*(1 if tr==0 else .7),0);out.append(A)
        # rising spark
        a=(t-t0+.7)/.7;P=np.array(p)[None]*[1,1,0]+np.array([0,0,1.])[None]*(p[2]*out3(a))[:,None];A=np.zeros((len(t),1,7));A[:,0,:3]=P;A[:,0,3:6]=[22,13,6];A[:,0,6]=np.where((a>0)&(a<1),R*.014,0);out.append(A)
    return np.concatenate(out,1).astype(np.float32)
def lanterns(sc,n,area,t0,seed=2,zmax=80,v=(2.2,4.2),size=1.,keep=None):
    """sky lanterns floating up"""
    r=np.random.default_rng(seed);p=sc.proto(mon.lantern(),'lantern');k=0
    while k<n:
        x,y=r.uniform(area[0],area[1]),r.uniform(area[2],area[3])
        if keep and not keep(x,y): continue
        k+=1;ts=t0+r.uniform(-6,3.5);vz=r.uniform(*v);dx,dy=r.uniform(-.5,.9),r.uniform(-.4,.6);ph=r.uniform(0,6);s=size*r.uniform(.8,1.3)
        def f(t,ts=ts,vz=vz,dx=dx,dy=dy,ph=ph):
            a=np.maximum(t-ts,0);P=np.stack([dx*a+.5*np.sin(a*.9+ph),dy*a+.4*np.cos(a*.7+ph),.4+vz*a],1);return bT(len(t),P)
        def h(t,ts=ts): k=np.clip((t-ts)/.5,0,1);return bS(len(t),np.where(t<ts,0,.05+.95*k))
        sc.put(p,T(x,y,0)@S(s),[f,h],tint=r.random(),glow=lambda t,ph=ph:1.0+.25*np.sin(t*6+ph))
def bird():
    m=M()
    for s in(-1,1): m.tris([[[.35,0,0],[-.25,0,0],[-.05,s*1.0,.55]],[[.1,s*.4,.22],[-.12,s*.4,.22],[-.35,s*1.35,.75]]],[0,0,1],IRON)
    m.tris([[[.55,0,.02],[-.6,.10,0],[-.6,-.10,0]]],[0,0,1],IRON);return m
def flock(sc,n,c,R,z,t0,seed=5,size=.7):
    r=np.random.default_rng(seed);p=sc.proto(bird(),'bird')
    for i in range(n):
        rr=R*r.uniform(.5,1.2);w=r.uniform(.5,.9);ph=r.uniform(0,6.28);zz=z+r.uniform(-4,6);s=size*r.uniform(.7,1.2);fl=r.uniform(14,19)
        def f(t,rr=rr,w=w,ph=ph,zz=zz,fl=fl):
            a=ph+w*t;k=np.clip((t-t0)/1.6,0,1);rad=rr*(.25+.75*out3(k));P=np.stack([c[0]+rad*np.cos(a),c[1]+rad*np.sin(a),zz*out3(k)+1.2*np.sin(t*1.3+ph)],1);A=bT(len(t),P)@bR((0,0,1),a+np.pi/2);S_=np.ones((len(t),3));S_[:,2]=np.sin(t*fl+ph)*1.1+.15;S_[S_[:,2]==0,2]=.01;return A@bS(len(t),S_*s)
        def h(t): return bS(len(t),np.where(t<t0,0.,1.))
        sc.put(p,None,[f,h],fl=2)

def balloon(k=0):
    m=M();pal=[(RED,GOLD),(COBALT,CREAM),(TURQ,OCHRE),(PINK,WHITE)][k%4];n=16
    pr=[(.55,-3.1),(1.6,-2.0),(2.55,-.6),(2.85,.6),(2.55,1.8),(1.75,2.7),(.7,3.15),(0.01,3.25)]
    for i in range(n): lathe(m,(0,0),pr,pal[i%2],3,a0=i*2*np.pi/n,a1=(i+1)*2*np.pi/n)
    ring(m,2.86,2.93,.3,.8,GOLD,48,.02);box(m,(0,0),(1,0),.38,.38,-4.6,-4.0,WOOD);ball(m,(0,0,-3.55),.20,LAMP,8)
    for x in(-.33,.33):
        for y in(-.33,.33): m.quads([[[x-.02,y,-4.],[x+.02,y,-4.],[x*1.6+.02,y*1.6,-3.1],[x*1.6-.02,y*1.6,-3.1]]],[0,-1,0],WOOD)
    return m
def balloons(sc,L,t0):
    for i,(x,y,z,s) in enumerate(L):
        p=sc.proto(balloon(i),f'balloon{i%4}');f=lambda t,x=x,y=y,z=z,i=i,s=s:bT(len(t),np.stack([x+.8*s*np.sin(t*.4+i),y+.6*s*np.cos(t*.3+i),z*(.55+.45*out3((t-t0)/3.))+.9*s*np.sin(t*.7+i)],1))@bS(len(t),np.where(t<t0,0.,s*np.minimum(1,.2+(t-t0)/.8)))
        sc.put(p,None,[f],fl=2,glow=lambda t,i=i:.9+.5*np.sin(t*7+i)**2)
        sc.light((x,y,z-3.3*s),(9*s*s,4.6*s*s,1.6*s*s),7*s,lambda t:smooth((t-t0)/1.))
