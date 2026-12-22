from lib import *
import json
LAT0,LON0=26.9258,75.8236;KX=111320*math.cos(math.radians(LAT0));KY=110850.
def en(lon,lat): return (np.asarray(lon)-LON0)*KX,(np.asarray(lat)-LAT0)*KY
def warp(e,n):
    """stylised map: opens up the walled city, compresses the far north"""
    e=np.asarray(e,float);n=np.asarray(n,float);r2=(e*e+n*n)/1000.**2;k=(1+2.1*np.exp(-r2))/8.;x,y=e*k,n*k
    return 175*np.arcsinh(x/175),190*np.arcsinh(y/190)
PL=dict(hawa=(26.9239,75.8267),samrat=(26.9248,75.8246),palace=(26.9262,75.8234),albert=(26.9116,75.8195),nahar=(26.9373,75.8155),jal=(26.9534,75.8461),amer=(26.9855,75.8513))
POS={k:np.array(warp(*en(b,a))) for k,(a,b) in PL.items()}
POS.update(samrat=np.array([6.,-46.]),hawa=np.array([90.,-56.]),palace=np.array([-20.,34.]),albert=np.array([-44.,-196.]),nahar=np.array([-116.,186.]),jal=np.array([136.,262.]),amer=np.array([66.,414.]))
SC=dict(hawa=.95,samrat=.80,palace=.95,albert=1.35,nahar=1.05,jal=1.35,amer=1.45)
RAD=dict(hawa=31.1,samrat=33,palace=33,albert=33,nahar=62,jal=33,amer=62)
ORDER=['hawa','samrat','palace','albert','nahar','jal','amer']
def terrain():
    H=np.load('/home/claude/jaipur/data/H13.npy');x0,y0,n=np.load('/home/claude/jaipur/data/H13meta.npy')
    def h(e,nn):
        from scipy.ndimage import map_coordinates
        lon=LON0+np.asarray(e)/KX;lat=LAT0+np.asarray(nn)/KY;px=((lon+180)/360*n-x0)*256-.5;py=((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n-y0)*256-.5;return map_coordinates(H,[py,px],order=1,mode='nearest')
    return h
def zmap(h,e,n,x,y):
    z=np.maximum(h(e,n)-(452+np.maximum(n,0)*.0035),0)*.24
    for k,p in POS.items():
        R=RAD[k]*SC[k];d=np.hypot(x-p[0],y-p[1]);z=z*np.clip((d-R*1.0)/(R*.55),0,1)**.8
    return z
def diorama(sc,vis=None,seed=5,grow=None):
    h=terrain();E_=np.linspace(-5200,6200,300);N_=np.linspace(-4200,9600,360);EE,NN=np.meshgrid(E_,N_,indexing='ij');X,Y=warp(EE,NN);Z=zmap(h,EE,NN,X,Y);P=np.stack([X,Y,Z],-1)
    C0=np.array([20.,110.]);AX=np.array([285.,430.]);ins=lambda x,y:((x-C0[0])/AX[0])**2+((y-C0[1])/AX[1])**2
    # ground, low = engraved slate, high = hills
    from kit import M as Me
    q=grid_mesh(X,Y,Z,HILL);Pp,Nn,mt,a=q.fin();mt=np.where(Pp[...,2].max(1)<.35,GROUND,HILL).astype(np.uint8);k=ins(Pp[...,0],Pp[...,1]).max(1)<1.0
    # cut out the gear pits / discs
    cen=Pp.mean(1)
    for nm,p in POS.items():
        if nm!='jal': k&=np.hypot(cen[:,0]-p[0],cen[:,1]-p[1])>0
    sc.put((Pp[k],Nn[k],mt[k],a[k]))
    # rim: brass and wood oval with ticks
    rm=M();ring(rm,1.0,1.022,-6,.9,BRASS,256,.002);sc.put(rm,T(C0[0],C0[1],0)@S(AX[0],AX[1],3.));rm=M();ring(rm,1.022,1.10,-6,.5,COBALT,256,.002);ring(rm,1.10,1.125,-6,1.,BRASS,256,.002);ring(rm,1.125,1.22,-6,.1,WOOD,256,.002);ring(rm,1.22,1.24,-6,.7,BRASS,256,.002);sc.put(rm,T(C0[0],C0[1],0)@S(AX[0],AX[1],3.))
    st=M();
    for i in range(96):
        a_=i*2*np.pi/96;p=C0+AX*1.06*[math.cos(a_),math.sin(a_)];stud(st,(p[0],p[1],1.5),6.2 if i%4==0 else 3.4,3.0 if i%4==0 else 1.8,3.2 if i%4==0 else 2.,math.atan2(AX[0]*math.sin(a_),AX[1]*math.cos(a_)) if 0 else a_,GOLD if i%4==0 else TURQ)
    sc.put(st)
    tb=M();lathe(tb,(0,0),[(1,-.02),(1,0),(.5,0)],WOOD,200);sc.put(tb,T(C0[0],C0[1]+40,-8)@S(690,690,400))
    tb=M();lathe(tb,(0,0),[(1,-.02),(1.0,.012),(.985,.012),(.985,0)],BRASS,200);sc.put(tb,T(C0[0],C0[1]+40,-8)@S(700,700,400))
    gd=M();lathe(gd,(0,0),[(4200,-60),(300,-60)],GROUND,96);sc.put(gd);hills(sc,r0=1050,r1=2700,h=190,seed=33,low=.5,wall=False)
    # gears on the table around the oval
    g1=M();gear(g1,3.0,26,.45,BRASS);g2=M();gear(g2,2.0,18,.5,COPPER,spokes=5);G=[sc.proto(g1,'g1'),sc.proto(g2,'g2')]
    for i in range(30):
        a_=(i+.5)*2*np.pi/30;s=(13 if i%2 else 15);p=C0+(AX*1.24+s*(2.0 if i%2 else 2.9))*[math.cos(a_),math.sin(a_)];sc.put(G[i%2],T(p[0],p[1],-7)@S(s,s,8),[Spin((.5 if i%2 else -.35))])
    # lake
    L=np.array([p for w in json.load(open('/home/claude/jaipur/data/lake.json')) for p in w]);lx,ly=warp(*en(L[:,0],L[:,1]));from scipy.ndimage import gaussian_filter1d as gf;pl=gf(np.stack([lx,ly],1),9,axis=0,mode='wrap')[::4];c=pl.mean(0);p=POS['jal'];pl=(pl-c)*1.55+p+[0,-4];lk=M();poly_flat(lk,pl,.45,LAKE);sc.put(lk);q,_=road(np.vstack([pl,pl[:2]]),1.5,z=.45,s0=-500,th=.5);sc.put(q)
    from matplotlib.path import Path as MP;lakep=MP(pl);inl=lambda x,y:lakep.contains_points(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1))
    free=lambda x,y,m=1.05:all(math.hypot(x-p_[0],y-p_[1])>RAD[k_]*SC[k_]*m for k_,p_ in POS.items())
    # real roads
    W=json.load(open('/home/claude/jaipur/data/ways.json'));rd=[];r=np.random.default_rng(seed)
    for w in W:
        hw=w['tags'].get('highway')
        if hw not in('trunk','primary','secondary','tertiary') or len(w['geometry'])<2: continue
        g=np.array(w['geometry']);e,n=en(g[:,0],g[:,1]);x,y=warp(e,n);xy=np.stack([x,y],1);keep=[xy[0]]
        for q in xy[1:]:
            if np.linalg.norm(q-keep[-1])>1.2: keep.append(q)
        if len(keep)<2: continue
        xy=np.array(keep);d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]);m_=max(2,int(d[-1]/5)+1);f=np.linspace(0,d[-1],m_);xy=np.stack([np.interp(f,d,xy[:,0]),np.interp(f,d,xy[:,1])],1)
        o=[(ins(*q)<.985) and free(*q) for q in xy]
        i=0
        while i<len(xy):
            if not o[i]: i+=1;continue
            j=i
            while j+1<len(xy) and o[j+1]: j+=1
            if j>i: rd.append((xy[i:j+1],{'trunk':1.7,'primary':1.5,'secondary':1.1,'tertiary':.75}[hw]))
            i=j+1
    for i in range(-3,5):
        for (p0,p1) in (((-10+44*i,-150),(-10+44*i,172)),((-170,6+40*i),(150,6+40*i))):
            f=np.linspace(0,1,66);xy=np.array(p0)*(1-f[:,None])+np.array(p1)*f[:,None];o=[math.hypot(x+10,y-10)<163 and free(x,y,1.02) for x,y in xy];i0=0
            while i0<len(xy):
                if not o[i0]: i0+=1;continue
                j=i0
                while j+1<len(xy) and o[j+1]: j+=1
                if j>i0+1: rd.append((xy[i0:j+1],.8))
                i0=j+1
    from scipy.interpolate import RegularGridInterpolator
    from scipy.spatial import cKDTree
    kd=cKDTree(np.stack([X.ravel(),Y.ravel()],1));zr=Z.ravel()
    def zat(xy): d,i=kd.query(np.atleast_2d(xy),3);w=1/(d+.01);return (zr[i]*w).sum(1)/w.sum(1)
    RP=[]
    for xy,w in rd:
        q,_=road(xy,w,z=zat(xy)+.12,s0=-500,th=.25);RP.append(q)
        L_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]);f=np.arange(1.5,L_[-1],3.4 if w>1 else 5.5)
        for a_ in f: x,y=np.interp(a_,L_,xy[:,0]),np.interp(a_,L_,xy[:,1]);sc.lamps.append((x,y,float(zat([x,y])[0])+1.6,15,8.2,3.1,.34,-9.))
    sc.put(tuple(np.concatenate([q[i] for q in RP]) for i in range(4)))
    # route: glowing thread through the seven monuments
    way=[POS['hawa'],POS['samrat'],POS['palace'],np.array([-62,-60.]),POS['albert'],np.array([-130.,-110]),np.array([-140.,40]),POS['nahar'],np.array([-20.,150]),np.array([60.,160]),POS['jal'],np.array([POS['jal'][0]+66,POS['jal'][1]+70]),POS['amer']]
    from scipy.interpolate import CubicSpline
    way=np.array(way);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(way,axis=0),axis=1)**.6)]);cs=CubicSpline(s,way);f=np.linspace(0,s[-1],420);rt=cs(f);dl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(rt,axis=0),axis=1))]);stops=[float(np.interp(s[i],f,dl)) for i in(0,1,2,4,7,10,12)]
    q,_=road(rt,2.3,z=zat(rt)+.4,s0=0,th=.45);sc.put(q);sc.route=(rt,dl,stops,zat)
    # houses
    Hh=house_protos(sc);cnt=0
    tree_=cKDTree(np.concatenate([x for x,_ in rd]))
    for i in range(26000):
        rr=abs(r.normal(0,1700));a_=r.uniform(0,6.283);e,n=rr*math.cos(a_)*.95,rr*math.sin(a_)*1.25-200
        if r.random()<.45: e,n=r.uniform(-4200,4200),r.uniform(-3800,7800)
        elif r.random()<.6: e,n=r.uniform(-900,900),r.uniform(-900,900)
        x,y=map(float,warp(e,n))
        if ins(x,y)>.97 or not free(x,y,1.09): continue
        z=float(zat([x,y])[0])
        if z>4 or inl(x,y)[0]: continue
        d,_=tree_.query([x,y])
        near=math.hypot(x+10,y-10)<165
        if d<1.9 or (not near and d>26 and r.random()<.75): continue
        if near and (abs((x+10)%44-22)>20.4 or abs((y-6)%40-20)>18.4): continue
        sc.put(Hh[r.integers(len(Hh))],T(x,y,z-.2)@Rz(r.integers(0,4)*np.pi/2+.14)@S(r.uniform(.85,1.25),r.uniform(.85,1.25),r.uniform(.7,1.3)),tint=r.random());cnt+=1
        if cnt>8200: break
    # closed discs under every monument, each with the lid of its own scene
    CC=dict(hawa=COBALT,samrat=TEAL,palace=COBALT,albert=RED,nahar=COBALT,amer=RED);IC=dict(hawa=(COBALT,TURQ,RED,WHITE),samrat=(TURQ,COBALT,CREAM,WHITE),palace=(TEAL,GOLD,COBALT,WHITE),albert=(LEAF,CREAM,LEAF,WHITE),nahar=(LEAF,OCHRE,RED,WHITE),amer=(RED,GOLD,TURQ,WHITE));NI=dict(hawa=20,samrat=12,palace=16,albert=16,nahar=24,amer=24)
    inv=lambda k_:(lambda t:bS(len(t),1.-np.minimum(vis[k_](t)[:,0,0],1.)))
    for k_,p_ in POS.items():
        if k_=='jal': continue
        R=RAD[k_]*SC[k_];m=M();fl_=CREAM if k_=='samrat' else (COBALT if k_=='amer' else (WOOD if k_=='nahar' else STONE));ring(m,0,R*.93,-1,.4,fl_,96);ring(m,R*.93,R,-1,.9,BRASS,96);ring(m,R*.80,R*.93,-1,.6,CC[k_],96);studs(m,R*.865,40,R*.03,R*.016,.4,.6,GOLD);inlay(m,R*.78,NI[k_],z=.42,cols=IC[k_]);sc.put(m,T(p_[0],p_[1],.1))
        if vis is None: continue
        A=T(p_[0],p_[1],.6)@S(SC[k_])
        if k_=='samrat':
            for q in mon.astrolabe(16.5): sc.put(q,A,[inv(k_)])
        if k_=='palace':
            f=sc.proto(mon.feather(31),'feather');[sc.put(f,A@T(0,0,.7+.08*(q%3))@Rz(2*np.pi*q/15-np.pi/2),[inv(k_)]) for q in range(15)]
        if k_=='albert':
            lf=M();petal(lf,17,8.6,1.3,TEAL,GOLD,.05,z=.25);lf2=M();petal(lf2,11.5,5.0,1.2,RED,GOLD,.07,z=1.0)
            for h_,pp in enumerate((sc.proto(lf,'leaf1'),sc.proto(lf2,'leaf2'))): [sc.put(pp,A@Rz(q*np.pi/6+h_*np.pi/12)@T(4.2-1.7*h_,0,0),[inv(k_)]) for q in range(12)]
    ST=dict(hawa=st_hawa,samrat=st_samrat,palace=st_palace,albert=st_albert,nahar=st_nahar,jal=st_jal,amer=st_amer)
    for k_,p_ in POS.items():
        s=SC[k_];A=T(p_[0],p_[1],dict(jal=.4).get(k_,.6))@S(s)
        if k_=='nahar': A=T(p_[0],p_[1],-.5)@S(s)
        op=None if vis is None else [vis[k_]]+(grow[k_] if grow else [])
        ST[k_](sc,A,1.0,op)
    print('houses',cnt,'roads',len(rd),{k:v.round() for k,v in POS.items()},'route',[round(x) for x in stops])
    return h
if __name__=='__main__':
    sc=Scene('tm',2);diorama(sc)
    cam=track(2,fov=40,zf=700,ap=.002,shut=0,fog=.0005,kr=900,kx=60,ky=80,city=1.)
    cam[0,:6]=[60,-640,430,55,60,0];cam[1,:6]=[55,75,1180,55,75.5,0];cam[1,IX['zf']]=1180
    sc.write(cam)
