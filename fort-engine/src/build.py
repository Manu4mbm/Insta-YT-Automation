import json,math,sys,numpy as np
from mesh import *
from shapely.geometry import Polygon,box as sbox,Point,LineString,MultiPolygon
from shapely.geometry.polygon import orient
from shapely.prepared import prep
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt,median_filter
from PIL import Image,ImageDraw
rng=np.random.default_rng(7)
D=json.load(open('../data/osm_xy.json'));W=D['W'];Wp=lambda i:np.array(W[str(i)]['pts'])
S=lambda s,d:sd(s,d)
def toSD(p): p=np.asarray(p);return np.stack([p[...,0]*U[0]+p[...,1]*U[1],p[...,0]*VV[0]+p[...,1]*VV[1]],-1)
# ---------------- terrain -----------------
H=np.load('../data/H5.npy').astype(float)-420
bad=H<-40; 
if bad.any():
    idx=distance_transform_edt(bad,return_distances=False,return_indices=True);H=H[tuple(idx)]
H=gaussian_filter(median_filter(H,5),1.2)
EXT=640;ST=2.0;ng=int(2*EXT/ST)+1;gx=np.linspace(-EXT,EXT,ng);GX,GY=np.meshgrid(gx,gx)
G=map_coordinates(H,[(GY+3200)/5,(GX+3200)/5],order=1)
SDg=toSD(np.stack([GX,GY],-1));Sg,Dg=SDg[...,0],SDg[...,1]
def rast(polys,soft=0):
    im=Image.new('L',(ng,ng),0);d=ImageDraw.Draw(im)
    for p in polys: d.polygon([((x+EXT)/ST,(y+EXT)/ST) for x,y in p],fill=1)
    return np.asarray(im).astype(bool)
pal=orient(Polygon(Wp(192093292)).buffer(0));courts=[Polygon(Wp(i)).buffer(0) for i in (192093291,192093290,192093288,192093289)]
Cfl=[64.,61.,59.,52.]
lake=Polygon(Wp(163418159)).buffer(0);kes=Polygon(Wp(192118827)).buffer(0)
print('lake',lake.bounds,'area',lake.area)
capz=np.interp(Sg,[-260,-210,-160,-75,-40,24,60,134,200],[66,60,56,51,49.5,46,41,40.5,30])
front=(Dg>-34)&(Sg>-215)&(Sg<150)
cap=capz-np.clip(Dg+26,0,200)*0.33
cap=np.where(Dg>-34,cap,999);cap=np.where((Sg>-215)&(Sg<150),cap,999)
# keep natural lower bench near the ramp wall
G=np.minimum(G,np.maximum(cap,G-22)) 
inn=rast([list(pal.exterior.coords)])
dist_in=distance_transform_edt(inn)*ST;dist_out=distance_transform_edt(~inn)*ST
G=gaussian_filter(G,1.6)
Gin=np.interp(Sg,[-211,-160,-80,-30,24,60,134],[58,56,52,50,48,42,42])
G=np.where(inn,np.minimum(G,Gin-2),G)
lk=rast([list(lake.buffer(2.6).exterior.coords)]);dl=distance_transform_edt(~lk)*ST;dli=distance_transform_edt(lk)*ST
G=np.where(lk,-0.5-np.minimum(dli*.35,4),np.maximum(G,1.4+np.minimum(dl*.02,1.5)))
near=np.exp(-dl/10.)*(~lk);G=G*(1-near)+near*np.minimum(G,3.2)
# rocky relief away from built parts
def fbm(shape,base,octs,seed,gain=.5):
    r=np.random.default_rng(seed);out=np.zeros(shape);a=1
    for o in range(octs):
        f=base*2**o;g=r.standard_normal((f+3,f+3));yy=np.linspace(0,f,shape[0]);xx=np.linspace(0,f,shape[1]);out+=a*map_coordinates(g,np.meshgrid(yy+1,xx+1,indexing='ij'),order=3,mode='nearest');a*=gain
    return out
gy_,gx_=np.gradient(G,ST);slope=np.hypot(gy_,gx_)
R=fbm(G.shape,60,4,3,.55);bld=np.clip((dist_out-6)/14,0,1)*np.clip(dl/16,0,1)*(~inn)
G=G+R*np.clip(slope*1.6,.05,.9)*bld*.95
def gz(p):
    p=np.asarray(p,float);q=np.atleast_2d(p);r=map_coordinates(G,[(q[...,1]+EXT)/ST,(q[...,0]+EXT)/ST],order=1,mode='nearest');return r if p.ndim>1 else r[0]
def Hz(p): p=np.asarray(p,float);q=np.atleast_2d(p);r=map_coordinates(H,[(q[...,1]+3200)/5,(q[...,0]+3200)/5],order=1,mode='nearest');return r if p.ndim>1 else r[0]
def ground(p):
    p=np.asarray(p,float);i=(np.abs(p[...,0])<EXT-4)&(np.abs(p[...,1])<EXT-4);return np.where(i,gz(p),Hz(p))
# ---------------- paint raster ------------
PR=0.5;pn=int(2*EXT/PR);imP=Image.new('L',(pn,pn),0);imL=Image.new('L',(pn,pn),0);imC=Image.new('L',(pn,pn),0)
dP,dL,dC=ImageDraw.Draw(imP),ImageDraw.Draw(imL),ImageDraw.Draw(imC);px=lambda P:[((x+EXT)/PR,(y+EXT)/PR) for x,y in P]
paths=[]
for i,w in W.items():
    t=w['tags'];h=t.get('highway')
    if h:
        wd={'secondary':9,'service':5,'residential':5,'footway':3,'steps':3,'path':2.4,'pedestrian':4,'unclassified':5,'tertiary':6}.get(h,4)
        P=np.array(w['pts']); 
        if np.abs(P).min()>900: continue
        dP.line(px(P),fill=255,width=int(wd/PR),joint='curve');paths.append((h,wd,P))
    if t.get('leisure') in('park','garden') or t.get('landuse')=='grass': dL.polygon(px(w['pts']),fill=255)
# ---------------- fort --------------------
m=M()
O,WM,DK,OW,RB,TR,GR,PV,WD_,LW,DW,RS,FO,WA,TH,FR,GD=range(17)   # materials
NICHE=17;WHT=18
zones=[('south',-230,-163,71,70.5),('man',-163,-78,75,64),('aram',-78,-29.5,68.5,61),('diwan',-29.5,24.5,69,59),('jaleb',24.5,140,59,52)]
ERA={'south':1,'man':1,'aram':2,'diwan':2,'jaleb':3}
pc=[prep(c.buffer(.05)) for c in courts];pp=prep(pal.buffer(-.4))
def strip(a,b): return Polygon([S(a,-400),S(b,-400),S(b,400),S(a,400)])
gcut=lambda a,b,c,d:Polygon([S(a,c),S(b,c),S(b,d),S(a,d)])
solid=pal.difference(MultiPolygon([c for c in courts])).difference(gcut(62.8,80.2,-44,-15)).difference(gcut(23.9,30.8,-65.7,-55.3))
def wall_top(p0,p1,o,roof,style,rail=True):
    ledge(m,p0,p1,o,roof-.05,.28,.32,O)
    if style=='mer': merlons(m,np.array(p0)-np.array(o)*.05,np.array(p1)-np.array(o)*.05,roof+.2,mat=O)
    else:
        n3=[o[0],o[1],0];facade(m,p0,p1,o,roof+.2,roof+1.05,0,mat=O);facade(m,np.array(p0)-np.array(o)*.35,np.array(p1)-np.array(o)*.35,-np.array(o),roof+.0,roof+1.05,0,mat=O)
        m.quads([[v3(p0,roof+1.05),v3(p1,roof+1.05),v3(np.array(p1)-np.array(o)*.35,roof+1.05),v3(np.array(p0)-np.array(o)*.35,roof+1.05)]],[0,0,1],O)
def court_wall(p0,p1,o,fl,roof,zn):
    L=np.linalg.norm(np.array(p1)-p0);z=fl;k=0
    while z<roof-1.2:
        h=4.4 if k==0 else 3.7
        zt=min(z+h,roof)
        if zt-z<2.6 or L<2.2: facade(m,p0,p1,o,z,zt,0,mat=O)
        elif k==0: facade(m,p0,p1,o,z,zt,max(1,int(L/3.1)),2.05,3.35,0 if L>6 else .5,'arch',1.0,O,8,rng,.75)
        else: facade(m,p0,p1,o,z,zt,max(1,int(L/2.5)),1.0,1.85,.8,'arch',.45,O,8,rng,.6)
        if zt<roof-.5 and L>2: eave(m,p0,p1,o,zt+.05,1.05,.42,O)
        z=zt;k+=1
def outer_wall(p0,p1,o,roof,fl,zn,s,d):
    p0=np.array(p0);p1=np.array(p1);L=np.linalg.norm(p1-p0);xs=np.linspace(0,1,max(2,int(L/4)));gb=float(np.min(ground(p0+(p1-p0)*xs[:,None]+np.array(o)*1.0)))-3
    east=o[0]*VV[0]+o[1]*VV[1]>.7
    if L<2.4: facade(m,p0,p1,o,gb,roof,0,mat=O);return
    if zn=='jaleb' and east and s>80:
        zb=42.0
        facade(m,p0,p1,o,gb,zb,0,mat=O);n=int(round(L/3.15))
        facade(m,p0,p1,o,zb,52.6,n,1.75,9.6,.35,'arch',.85,O,NICHE,mid=.40)
        ledge(m,p0,p1,o,52.6,.3,.3,O)
        facade(m,p0,p1,o,52.9,54.6,n,.55,.6,.5,'flat',.3,O,8,rng,.4);ledge(m,p0,p1,o,54.6,.25,.28,O)
        facade(m,p0,p1,o,54.85,56.7,n,.6,.7,.5,'flat',.3,O,8,rng,.5);ledge(m,p0,p1,o,56.7,.28,.34,O)
        facade(m,p0,p1,o,56.98,roof,n,.7,.85,.55,'flat',.3,O,8,rng,.6);return
    if zn=='aram' and east:
        facade(m,p0,p1,o,gb,61.5,0,mat=O);n=max(1,int(L/3.6))
        facade(m,p0,p1,o,61.5,63.6,n,.75,.95,.6,'arch',.35,O,8,rng,.7);facade(m,p0,p1,o,63.6,65.2,0,mat=O);ledge(m,p0,p1,o,65.2,.3,.42,O)
        facade(m,p0,p1,o,65.5,roof,max(1,int(L/2.6)),1.1,1.75,.6,'arch',.5,O,8,rng,.8);return
    if zn=='diwan' and east:
        facade(m,p0,p1,o,gb,60.6,0,mat=O);ledge(m,p0,p1,o,60.6,.28,.35,O);n=max(1,int(round(L/2.9)))
        facade(m,p0,p1,o,60.88,65.0,n,1.75,3.0,.55,'arch',.9,O,8,rng,.85);eave(m,p0,p1,o,65.15,.9,.36,O)
        facade(m,p0,p1,o,65.0,roof,max(1,int(L/2.0)),.95,1.9,.7,'arch',.5,O,8,rng,.8);return
    if zn=='jaleb':
        zz=max(gb,roof-7.5);facade(m,p0,p1,o,gb,zz,0,mat=O);ledge(m,p0,p1,o,zz,.28,.3,O)
        facade(m,p0,p1,o,zz+.28,roof-3.4,max(1,int(L/4)),.8,1.2,.9,'arch',.35,O,8,rng,.5);ledge(m,p0,p1,o,roof-3.4,.28,.34,O)
        facade(m,p0,p1,o,roof-3.12,roof,max(1,int(L/2.6)),.8,1.1,.9,'flat',.35,O,8,rng,.6);return
    # man / south / west sides
    a=roof-4.0;b=roof-7.6;c=roof-11.4
    facade(m,p0,p1,o,gb,min(c,max(gb,c)),0,mat=O)
    if c>gb: ledge(m,p0,p1,o,c,.28,.32,O);facade(m,p0,p1,o,c+.28,b,max(1,int(L/4.2)),.75,1.0,1.3,'arch',.35,O,8,rng,.55)
    else: b=max(b,gb)
    facade(m,p0,p1,o,b,a,max(1,int(L/3.2)),.95,1.5,1.0,'arch',.4,O,8,rng,.65);ledge(m,p0,p1,o,a,.3,.38,O)
    facade(m,p0,p1,o,a+.3,roof,max(1,int(L/2.7)),.95,1.7,.8,'arch',.45,O,8,rng,.7)
for zn,a,b,roof,fl in zones:
    m.cur=ERA[zn];g=solid.intersection(strip(a,b)).buffer(-.001);gs=[q for q in getattr(g,'geoms',[g]) if q.area>4]
    for q in gs:
        q=orient(q,1.0)
        poly_flat(m,list(q.exterior.coords)[:-1],roof,PV,[list(h.coords)[:-1] for h in q.interiors])
        for ring in [q.exterior]+list(q.interiors):
            R_=np.array(ring.coords)
            for p0,p1 in zip(R_[:-1],R_[1:]):
                L=np.linalg.norm(p1-p0)
                if L<.15: continue
                t=(p1-p0)/L;o=np.array([t[1],-t[0]]);mid=(p0+p1)/2+o*.6;ci=[i for i,c in enumerate(pc) if c.contains(Point(mid))]
                s_,d_=toSD((p0+p1)/2)
                if ci: court_wall(p0,p1,o,Cfl[ci[0]],roof,zn);wall_top(p0,p1,o,roof,'flat')
                elif gcut(62.7,80.3,-44,-15).contains(Point(mid)) or gcut(23.8,30.9,-65.8,-55.2).contains(Point(mid)): continue
                elif pp.contains(Point(mid)): facade(m,p0,p1,o,roof-12,roof,0,mat=O);wall_top(p0,p1,o,roof,'flat')
                else: outer_wall(p0,p1,o,roof,fl,zn,s_,d_);wall_top(p0,p1,o,roof,'mer' if zn in('south',) else 'flat')
for c,z,e in zip(courts,Cfl,(1,2,2,3)):
    m.cur=e;c=orient(c);poly_flat(m,list(c.exterior.coords)[:-1],z,PV)
LV=np.array(VV);LU=np.array(U)
def tw(s,d,r,zt,rows=(),dm=O,domeh=None,fin=1.2,bands=(),zb=None,mat=O):
    c=S(s,d);zb=float(ground(c+LV*r))-4 if zb is None else zb
    a0=math.atan2(LV[1],LV[0])+math.pi/8
    octower(m,c,r,zb,zt,mat,dm,rng,rows,domeh,a0,fin);ringbands(m,c,r,bands,mat,8,a0)
# ---- Jaleb Chowk east towers + Suraj Pol
m.cur=3
for s in (90.5,107,123.5):
    tw(s,-27.4,3.05,61.0,rows=[(42.6,46.6,1.3,3.1,.4,'arch',NICHE,.18),(47.2,51.2,1.3,3.1,.4,'arch',O,.15),(53.0,56.3,1.15,2.2,.5,'arch',9,.3),(57.2,60.2,.9,1.1,.9,'flat',8,.35)],bands=(42.1,46.7,51.9,56.6),domeh=3.5)
tw(133.6,-28.4,3.0,60.5,rows=[(53.0,56.3,1.15,2.2,.5,'arch',9,.3),(57.2,60.0,.9,1.1,.9,'flat',8,.35)],bands=(46.7,51.9,56.6),domeh=3.3)
def gate(s0,s1,d0,d1,zb,zfl,zt,aw,ah,frame=True,face=+1,chh=2,zf=None):
    """gate block with through passage along d; face=+1 looks to +d"""
    sc=(s0+s1)/2
    for dd,o in ((d1,LV),(d0,-LV)):
        P=S(s0,dd),S(s1,dd);L=s1-s0;sidew=(L-aw)/2
        facade(m,P[0],P[1],o,zb,zfl,0,mat=O)
        if dd==d1 and frame:
            fw=aw+5.6;a,b=sc-fw/2,sc+fw/2;ztf=zt-3.2
            for (x0,x1) in ((s0,a),(b,s1)):
                q0,q1=S(x0,dd),S(x1,dd);facade(m,q0,q1,o,zfl,zfl+(ztf-zfl)*.5,1,.75,1.0,2.6,'flat',.4,O,8,rng,.6);facade(m,q0,q1,o,zfl+(ztf-zfl)*.5,ztf,1,.75,1.0,1.5,'flat',.4,O,8,rng,.6)
            # white marble frame, slightly proud
            q0,q1=S(a,dd+.35),S(b,dd+.35)
            zA=zfl+ah+.75
            bw=2.5
            for (x0,x1) in ((a,a+bw),(b-bw,b)):
                r0,r1=S(x0,dd+.35),S(x1,dd+.35)
                for k_ in range(3):
                    z0_=zfl+(zA-zfl)*k_/3;z1_=zfl+(zA-zfl)*(k_+1)/3
                    facade(m,r0,r1,o,z0_,z1_,1,1.05,1.65,.6,'arch',.3,WM,8,rng,.55);ledge(m,r0,r1,o,z1_-.2,.2,.25,WM)
                jc=S((x0+x1)/2,dd+.55);jz=zfl+(zA-zfl)*.60
                box(m,jc,LU,.95,.75,jz-.25,jz+.05,WM,bot=True);chhatri(m,jc,.85,jz,1.55,6,WM,O,.7,fin=.35,colr=.07,base=.5)
            facade(m,S(a+bw,dd+.35),S(b-bw,dd+.35),o,zfl,zA,1,aw,ah,0,'arch',1.0,WM,through=True)
            # recessed panels above
            ledge(m,q0,q1,o,zA,.25,.3,WM);facade(m,q0,q1,o,zA+.25,ztf,6,(fw/6)*.70,1.45,.3,'flat',.16,WM,FR);ledge(m,q0,q1,o,ztf,.3,.4,WM)
            for x in (a,b): 
                facade(m,S(x,dd),S(x,dd+.35),(LU if x==b else -LU),zfl,ztf,0,mat=WM)
            facade(m,P[0],P[1],o,ztf,zt,0,mat=O)
            facade(m,S(a,dd),S(sc-aw/2,dd),o,zfl,ztf,0,mat=O);facade(m,S(sc+aw/2,dd),S(b,dd),o,zfl,ztf,0,mat=O)
            facade(m,S(sc-aw/2,dd),S(sc+aw/2,dd),o,zfl+ah,ztf,0,mat=O)
        else:
            facade(m,P[0],P[1],o,zfl,zt,1,aw,ah,0,'arch',1.0,O,through=True)
        ledge(m,P[0],P[1],o,zt-2.6,.3,.35,O)
        x=(np.arange(int(L/.8))+.5)*.8;boxes(m,S(s0,dd)+LU*x[:,None]+o*.2,LU,.12,.2,zt-1.0,zt-.45,O,bot=True)
        ledge(m,P[0],P[1],o,zt-.45,.3,.45,O);merlons(m,np.array(P[0])+o*.2,np.array(P[1])+o*.2,zt-.15,mat=O,w=1.2,h=1.5)
    for ss,o in ((s0,-LU),(s1,LU)):
        P=S(ss,d0),S(ss,d1);facade(m,P[0],P[1],o,zb,zfl,0,mat=O);facade(m,P[0],P[1],o,zfl,zt,2,.8,1.1,(zt-zfl)*.55,'flat',.4,O,8,rng,.5);merlons(m,P[0],P[1],zt-.15,mat=O,w=1.2,h=1.5);ledge(m,P[0],P[1],o,zt-.45,.3,.45,O)
    # passage walls/ceiling
    for x,o in ((sc-aw/2,LU),(sc+aw/2,-LU)): facade(m,S(x,d0),S(x,d1),o,zfl,zfl+ah*.62,0,mat=O)
    A=arch(aw,ah,ah-aw*.62,'arch')
    for a_,b_ in zip(A[:-1],A[1:]):
        dx,dz=b_-a_;l=math.hypot(dx,dz);nn=LU*(dz/l);nz=-dx/l
        m.quads([[v3(S(sc+a_[0],d0),zfl+a_[1]),v3(S(sc+b_[0],d0),zfl+b_[1]),v3(S(sc+b_[0],d1),zfl+b_[1]),v3(S(sc+a_[0],d1),zfl+a_[1])]],[nn[0],nn[1],nz],O)
    m.quads([[v3(S(s0,d0),zfl),v3(S(s1,d0),zfl),v3(S(s1,d1),zfl),v3(S(s0,d1),zfl)]],[0,0,1],PV)
    m.quads([[v3(S(s0,d0),zt),v3(S(s1,d0),zt),v3(S(s1,d1),zt),v3(S(s0,d1),zt)]],[0,0,1],PV)
    if chh:
        for x in ((sc-(aw/2+1.7)),(sc+(aw/2+1.7))): chhatri(m,S(x,d1-2.2),1.35,zt,1.9,8,O,fin=.8,colr=.11,base=.9)
gate(62.5,80.5,-38,-24.6,38,52,66,4.7,7.6)
# terrace bastion in front of Suraj Pol + ramp down to Bhairav gate
def blk(s0,s1,d0,d1,zb,zt,mat=O,mer=True,batter=.06,win=None,mh=1.25,skip=()):
    c=[(s0,d0),(s1,d0),(s1,d1),(s0,d1)];sc,dc=(s0+s1)/2,(d0+d1)/2;b=(zt-zb)*batter
    for i in range(4):
        (a0,b0),(a1,b1)=c[i],c[(i+1)%4];o=S((a0+a1)/2-sc,(b0+b1)/2-dc);o=o/np.linalg.norm(o)
        ex=lambda s,d:(s+np.sign(s-sc)*b,d+np.sign(d-dc)*b)
        A,B=S(a0,b0),S(a1,b1);C_,E_=S(*ex(a1,b1)),S(*ex(a0,b0));nn=np.array([o[0],o[1],batter]);nn/=np.linalg.norm(nn)
        m.quads([[v3(E_,zb),v3(C_,zb),v3(B,zt),v3(A,zt)]],nn,mat);ledge(m,A,B,o,zt-.1,.25,.22,mat)
        if mer and i not in skip: merlons(m,A,B,zt+.1,mat=mat,h=mh)
        if win and i in win:
            for (x,z,w,h) in win[i]:
                q=A+(B-A)*x;t=(B-A)/np.linalg.norm(B-A);q=q+o*(batter*(zt-z)+.12);facade(m,q-t*w*.75,q+t*w*.75,o,z-.35,z+h+.35,1,w,h,.35,'arch',.10,mat,8,rng,.6)
    m.quads([[v3(S(*p),zt) for p in c]],[0,0,1],PV)
blk(54,80.3,-24.8,-15,34,52,win={2:[(.55,45.2,1.5,2.4)]},skip=(0,))
gate(48.6,54,-20,-6.5,34,43.5,50.5,3.0,4.6,frame=False,chh=0)
def ramp(P,wid,z0s,mat=O,ph=1.3,zb=None,path=True):
    """sloped walkway w/ parapets; P world polyline, z per vertex"""
    P=np.asarray(P,float)
    for i in range(len(P)-1):
        a,b=P[i],P[i+1];t=(b-a)/np.linalg.norm(b-a);n=np.array([-t[1],t[0]])*wid/2;za,zb_=z0s[i],z0s[i+1]
        m.quads([[v3(a-n,za),v3(b-n,zb_),v3(b+n,zb_),v3(a+n,za)]],[0,0,1],PV)
        for sg in (1,-1):
            q0,q1=a+n*sg,b+n*sg;o=n/np.linalg.norm(n)*sg;g=min(float(ground(q0+o)),float(ground(q1+o)))-3
            for off,oo in ((.0,o),(-.4,-o)):
                r0,r1=q0+o*off,q1+o*off;m.quads([[v3(r0,g),v3(r1,g),v3(r1,zb_+ph),v3(r0,za+ph)]],[oo[0],oo[1],0],mat)
            m.quads([[v3(q0,za+ph),v3(q1,zb_+ph),v3(q1-o*.4,zb_+ph),v3(q0-o*.4,za+ph)]],[0,0,1],mat)
ramp([S(58,-13.4),S(54,-13.4)],6,[51.8,50.5],path=False)
# side wing range south of gate handled by palace polygon; Singh Pol inside
m.cur=2
gate(23.6,31,-66,-55,50,58.8,68,3.4,5.0,frame=False,chh=2)
for k in range(22): box(m,S(31.3+k*.42+.21,-60.5),LU,.21,4.2,50,59-.31*k,PV)
for d in (-65.4,-55.6): 
    m.quads([[v3(S(31,d),50),v3(S(40.6,d),50),v3(S(40.6,d),53.2),v3(S(31,d),60.2)]],[LV[0]*(1 if d>-60 else -1),LV[1]*(1 if d>-60 else -1),0],O)
# Diwan-i-Aam pillared hall
def hall(s0,s1,d0,d1,fl,h,ns,nd,mat=RS,roofmat=O,plinth=.9,dbl=True,topm=True):
    c=S((s0+s1)/2,(d0+d1)/2);box(m,c,LU,(s1-s0)/2+1,(d1-d0)/2+1,fl-.2,fl+plinth,PV)
    z=fl+plinth;ss=np.linspace(s0+.5,s1-.5,ns);dd=np.linspace(d0+.5,d1-.5,nd)
    C=np.array([S(a,b) for a in ss for b in dd])
    boxes(m,C,LU,.36,.36,z,z+.5,mat);boxes(m,C,LU,.2,.2,z+.5,z+h-1.0,mat);boxes(m,C,LU,.42,.42,z+h-1.0,z+h-.5,mat,bot=True)
    for a in ss: box(m,S(a,(d0+d1)/2),LV,(d1-d0)/2,.2,z+h-.5,z+h,mat,bot=True)
    for b in dd: box(m,S((s0+s1)/2,b),LU,(s1-s0)/2,.2,z+h-.5,z+h,mat,bot=True)
    box(m,c,LU,(s1-s0)/2,(d1-d0)/2,z+h,z+h+.5,roofmat,bot=True)
    k=[(s0,d0),(s1,d0),(s1,d1),(s0,d1)]
    for i in range(4):
        A,B=S(*k[i]),S(*k[(i+1)%4]);o=(A+B)/2-c;eave(m,A,B,o,z+h+.35,1.5,.62,roofmat,br=1.6)
        if topm: merlons(m,A,B,z+h+.5,mat=roofmat,w=.7,h=.8)
hall(2.5,20,-50.5,-33,59,5.6,6,6)
# Ganesh Pol (south side of 2nd court) facing +s
m.cur=2
gx0=S(-19.0,-66),S(-19.0,-47)
zz=59
facade(m,S(-19,-60),S(-19,-53),LU,zz,zz+9.4,1,4.6,7.9,0,'arch',1.6,FR,DW,rev=FR)
for (d0,d1) in ((-66,-60),(-53,-47)):
    for k_ in range(3): facade(m,S(-19,d0),S(-19,d1),LU,zz+k_*3.13,zz+(k_+1)*3.13,2,1.7,2.4,.35,'arch',.7,FR,9 if k_ else 8,rng,.8)
ledge(m,*gx0,LU,zz+9.4,.3,.5,WM);facade(m,*gx0,LU,zz+9.7,zz+13.6,7,1.7,2.7,.6,'arch',.6,FR,9);eave(m,*gx0,LU,zz+13.9,1.2,.5,O)
box(m,S(-24.5,-56.5),LU,5.4,9.4,zz-3,zz+13.6,O);facade(m,*gx0,LU,zz+13.6,zz+14.6,0,mat=WM)
bangla(m,S(-21.5,-56.5),LV,3.6,1.9,zz+15.6,2.0,O);facade(m,S(-19.4,-60),S(-19.4,-53),LU,zz+14.6,zz+16,3,1.3,1.1,.2,'arch',.4,O,9);box(m,S(-21.6,-56.5),LV,3.5,1.9,zz+13,zz+15.7,O)
for d in (-64.0,-49.0): chhatri(m,S(-21.6,d),1.7,zz+13.6,2.2,8,O,O,1.7,fin=.8)
for d in (-64.0,-49.0): chhatri(m,S(-28,d),1.5,zz+13.6,2.0,8,O,O,1.5,fin=.7)
# Jai Mandir / Sheesh Mahal : marble upper storey over the lake
s0,s1=-63.5,-39.5;z=68.5
P=S(s0,-22.8),S(s1,-22.8)
facade(m,S(s0,-22.4),S(s1,-22.4),LV,65.45,z,0,mat=WM)
Pq=S(-65.5,-22.6),S(-38.5,-22.6)
facade(m,*Pq,LV,38,58.4,0,mat=O);facade(m,*Pq,LV,58.4,60.6,5,.7,.9,.6,'arch',.35,O,8,rng,.7);facade(m,*Pq,LV,60.6,62.6,7,.55,.6,.6,'flat',.3,O,8,rng,.5);facade(m,*Pq,LV,62.6,65.5,0,mat=O);ledge(m,*Pq,LV,65.2,.35,.55,O)
for ss_,oo_ in ((-65.5,-LU),(-38.5,LU)): facade(m,S(ss_,-22.6),S(ss_,-31),oo_,38,65.5,0,mat=O)
m.quads([[v3(S(-65.5,-22.6),65.5),v3(S(-38.5,-22.6),65.5),v3(S(-38.5,-31),65.5),v3(S(-65.5,-31),65.5)]],[0,0,1],PV)
zu=72.6
fr=[(s0,s0+7.6),(s0+7.6,s1-7.6),(s1-7.6,s1)]
for i,(a,b) in enumerate(fr):
    n=3
    facade(m,S(a,-22.35),S(b,-22.35),LV,z-3.0,z+.3,n if i==1 else 2,1.15,1.9,.7,'arch',.5,WM,9);ledge(m,S(a,-22.35),S(b,-22.35),LV,z+.3,.25,.35,WM)
    facade(m,S(a,-22.35),S(b,-22.35),LV,z+.55,zu,n,1.5 if i==1 else 1.0,2.6,.5,'arch',.6,WM,9)
for (a,b,o) in ((S(s0,-22.35),S(s0,-44),-LU),(S(s1,-22.35),S(s1,-44),LU),(S(s0,-44),S(s1,-44),-LV)): facade(m,a,b,o,61 if o is not LU else z,zu,max(2,int(np.linalg.norm(b-a)/3.2)),1.7,3.4,.4,'arch',.8,WM,9,rng)
poly_flat(m,[S(s0,-22.35),S(s1,-22.35),S(s1,-44),S(s0,-44)],zu,WM)
for (a,b,o) in ((S(s0,-22.35),S(s1,-22.35),LV),(S(s0,-44),S(s1,-44),-LV),(S(s0,-22.35),S(s0,-44),-LU),(S(s1,-22.35),S(s1,-44),LU)): eave(m,a,b,o,zu+.1,1.1,.45,WM)
bangla(m,S(-51.5,-26.2),LU,4.6,3.2,zu+1.1,2.3,WM)
box(m,S(-51.5,-26.2),LU,4.5,3.1,zu,zu+1.2,WM)
for s in (-59.6,-43.4): 
    box(m,S(s,-26),LU,2.6,2.6,zu,zu+.8,WM);dome(m,S(s,-26),2.5,zu+.8,2.5,O,28,1.0)
for s in (-61,-42): chhatri(m,S(s,-41),1.6,zu,2.1,8,WM,WM,1.5,fin=.7)
rowsT=[(60.2,63.6,1.25,2.6,.4,'arch',9,.4),(66.0,69.6,1.45,2.7,.4,'arch',9,.4)]
tw(-26.6,-22.2,3.35,71.6,rows=rowsT,bands=(59.6,64.2,65.4,70.2),domeh=3.4,fin=1.5)
tw(-68.5,-23.0,3.15,69.4,rows=[(57.2,60.6,1.2,2.6,.4,'arch',9,.4),(64.0,67.4,1.35,2.6,.4,'arch',9,.4)],bands=(56.6,61.2,63.2,68.0),domeh=3.2,fin=1.4)
tw(1.6,-19.9,2.9,69.6,rows=[(60.9,64.2,1.2,2.6,.4,'arch',9,.4),(65.4,68.6,1.2,2.3,.4,'arch',9,.4)],bands=(60.2,64.6),domeh=1.5,fin=.8)
tw(21.4,-20.4,2.9,69.6,rows=[(60.9,64.2,1.2,2.6,.4,'arch',9,.4),(65.4,68.6,1.2,2.3,.4,'arch',9,.4)],bands=(60.2,64.6),domeh=1.5,fin=.8)
# Sukh Niwas (west side of garden)
for x in np.linspace(-60,-44,3): chhatri(m,S(x,-92),1.7,68.5,2.1,8,O,O,1.6,fin=.7)
# dark-domed pavilion & twin turrets at the N-E corner of Man Singh palace
m.cur=1
def turret(s,d,zb,h,w=2.3,mat=O):
    c=S(s,d);box(m,c,LU,w,w,zb,zb+h,mat)
    for (a,b,o) in ((S(s-w,d+w),S(s+w,d+w),LV),(S(s+w,d+w),S(s+w,d-w),LU),(S(s-w,d-w),S(s+w,d-w),-LV),(S(s-w,d+w),S(s-w,d-w),-LU)):
        facade(m,a+o*.05,b+o*.05,o,zb+h-3.3,zb+h,2,1.0,2.0,.6,'arch',.4,mat,9);eave(m,a,b,o,zb+h+.1,.8,.35,mat,br=.9)
    chhatri(m,c,w*.86,zb+h,2.2,8,mat,mat,w*.8,fin=.9)
turret(-81.5,-34,75,5.0);turret(-88,-36,75,3.6,2.0)
c=S(-74.5,-36.5);octower(m,c,4.1,68.5,75.6,O,DK,rng,[(69.6,74.2,1.9,3.2,.6,'arch',9,.6)],4.4,None,1.7);ringbands(m,c,4.1,(69.0,74.6))
# corner towers and roof chhatris of Man Singh palace
for (s,d) in ((-160.5,-33),(-160.5,-111),(-83,-111)): turret(s,d,75,3.4,2.1)
for (s,d) in ((-121,-34),(-140,-34),(-104,-34),(-121,-84),(-140,-84),(-104,-84),(-85,-58),(-157,-58)): chhatri(m,S(s,d),1.6,75,2.1,8,O,O,1.55,fin=.7)
for s in (-137,-118): tw(s,-29.6,1.75,72.5,rows=[(66.6,69.8,.8,2.0,.5,'arch',9,.3)],bands=(61,66,70.4),domeh=1.9,fin=.9)
# Baradari in the Man Singh court
hall(-126,-113,-58.5,-45.5,64,4.0,4,4,mat=O,roofmat=O,plinth=.7)
# projecting gate-block below (s -107..-97)
blk(-108,-96.5,-25,-3.5,38,57.5,win={2:[(.25,53.6,.8,1.2),(.5,53.6,.8,1.2),(.75,53.6,.8,1.2),(.5,47.5,1.7,3.0)],1:[(.2,53.6,.8,1.2),(.4,53.6,.8,1.2),(.6,53.6,.8,1.2),(.8,53.6,.8,1.2)]})
# far south rampart details
for (s,d) in ((-209,-109),(-209,-53)): tw(s,d,3.2,73.5,rows=[(69.6,72.6,1.1,2.0,.5,'arch',9,.4)],bands=(69,),domeh=3.0)
# gardens: Aram Bagh star parterre
def starbed(poly_sd,cell,z,mat=WM,w=.22,h=.35,green=True,hedge=True):
    s0,s1,d0,d1=poly_sd;ns=max(1,int((s1-s0)/cell));nd=max(1,int((d1-d0)/cell));cs=(s1-s0)/ns;cd=(d1-d0)/nd
    if green: m.quads([[v3(S(s0,d0),z+.12),v3(S(s1,d0),z+.12),v3(S(s1,d1),z+.12),v3(S(s0,d1),z+.12)]],[0,0,1],GR)
    seg=[]
    for i in range(ns):
        for j in range(nd):
            c=np.array([s0+(i+.5)*cs,d0+(j+.5)*cd]);r=np.array([cs,cd])/2
            p=[c+r*np.array([math.cos(a),math.sin(a)])*1.0 for a in np.arange(8)*math.pi/4]
            for k in range(8): seg.append((p[k],p[(k+3)%8]))
            seg+= [(c+r*[-1,-1],c+r*[1,-1]),(c+r*[-1,-1],c+r*[-1,1])]
    seg+= [(np.array([s1,d0]),np.array([s1,d1])),(np.array([s0,d1]),np.array([s1,d1]))]
    A=np.array([S(*a) for a,b in seg]);B=np.array([S(*b) for a,b in seg]);L=np.linalg.norm(B-A,axis=1)
    boxes(m,(A+B)/2,B-A,L/2,w/2,z,z+h,mat)
m.cur=2
starbed((-71,-38,-76,-56),6.6,61.0);box(m,S(-54.5,-66),LU,2.2,2.2,61,61.6,WM)
# Kesar Kyari
kz=4.4;K=orient(kes);kc=list(K.exterior.coords)[:-1]
def lakewall(ring,zb,zt,mat=OW,arches=True,mer=False,inward=False):
    R_=np.array(ring)
    for p0,p1 in zip(R_,np.roll(R_,-1,0)):
        L=np.linalg.norm(p1-p0)
        if L<.3: continue
        t=(p1-p0)/L;o=np.array([t[1],-t[0]])*(-1 if inward else 1)
        facade(m,p0,p1,o,zb,.6,0,mat=mat);facade(m,p0,p1,o,.6,zt,int(L/9) if arches and L>12 else 0,1.1,1.6,.7,'arch',.6,mat,8);ledge(m,p0,p1,o,zt-.05,.3,.3,mat)
        # railing
        k=max(1,int(L/1.1));x=(np.arange(k)+.5)*L/k;boxes(m,p0+t*x[:,None]-o*.3,t,.07,.07,zt+.2,zt+1.15,RS);box(m,(p0+p1)/2-o*.3,t,L/2,.06,zt+1.0,zt+1.12,RS,bot=True);box(m,(p0+p1)/2-o*.3,t,L/2,.05,zt+.55,zt+.63,RS,bot=True)
lakewall(kc,-5,kz);poly_flat(m,kc,kz,PV)
starbed((-66,-14,143,162),5.6,kz,w=.3,h=.4);starbed((-66,-14,165,181),5.6,kz,w=.3,h=.4);starbed((-62,8,184,204),5.6,kz,w=.3,h=.4);starbed((-10,8,143,181),5.4,kz,w=.3,h=.4)
blk(-98.5,-79.5,188,209.5,-5,11.0,mat=OW,batter=.0,win={i:[(.15,1.5,2.2,3.4),(.38,1.5,2.2,3.4),(.62,1.5,2.2,3.4),(.85,1.5,2.2,3.4),(.12,7.6,.8,1.4),(.31,7.6,.8,1.4),(.5,7.6,.8,1.4),(.69,7.6,.8,1.4),(.88,7.6,.8,1.4)] for i in range(4)})
for a in ((-70.5,141.5),(10.5,139),(12.5,204)): chhatri(m,S(*a),1.7,kz,2.4,8,O,O,1.7,fin=.8)
# lake shore walls
m.cur=0
Lk=np.array(orient(lake).exterior.coords)[:-1]
from shapely.geometry import LinearRing
ring=LinearRing(Lk);kb=kes.buffer(1.5)
P=np.array([ring.interpolate(x).coords[0] for x in np.arange(0,ring.length,3.0)])
for p0,p1 in zip(P,np.roll(P,-1,0)):
    if kb.contains(Point((p0+p1)/2)): continue
    L=np.linalg.norm(p1-p0);t=(p1-p0)/L;inn_=np.array([-t[1],t[0]]);zt=max(2.6,min(7.5,float(ground((p0+p1)/2-inn_*4))+1.0));zt=3.0+1.2*round((zt-3.0)/1.2)
    s_,d_=toSD((p0+p1)/2);
    if s_>-60 and d_<130: zt=max(zt,7.8)
    facade(m,p0,p1,inn_,-5,zt,0,mat=OW);facade(m,p0-inn_*4.6,p1-inn_*4.6,-inn_,-3,zt,0,mat=OW);m.quads([[v3(p0,zt),v3(p1,zt),v3(p1-inn_*4.6,zt),v3(p0-inn_*4.6,zt)]],[0,0,1],PV);ledge(m,p0,p1,inn_,zt-.35,.35,.22,OW)
# ---------------- draped walls -------------
def dens(P,st,closed=False):
    P=np.asarray(P,float);out=[]
    if closed and np.linalg.norm(P[0]-P[-1])>.01: P=np.vstack([P,P[:1]])
    for a,b in zip(P[:-1],P[1:]):
        k=max(1,int(np.linalg.norm(b-a)/st));out+= [a+(b-a)*j/k for j in range(k)]
    out.append(P[-1]);return np.array(out)
def dwall(P,h,th,mat=OW,mer=True,st=4.,base=3.,mh=1.25):
    P=dens(P,st);g=ground(P);k=np.ones(3)/3
    if len(g)>4: g=np.convolve(np.pad(g,1,'edge'),k,'valid')
    z=g+h;T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;N=np.stack([-T[:,1],T[:,0]],1)*th/2
    A,B=P+N,P-N;n1=len(P)-1
    if n1<1: return
    V_=lambda X,Z:np.column_stack([X,Z])
    for X,sg in ((A,1),(B,-1)):
        nn=np.column_stack([N[:-1]/(th/2)*sg,np.zeros(n1)]);m.quads(np.stack([V_(X[:-1],g[:-1]-base),V_(X[1:],g[1:]-base),V_(X[1:],z[1:]),V_(X[:-1],z[:-1])],1),nn,mat)
        if mer:
            for a,b,za,zb in zip(X[:-1],X[1:],z[:-1],z[1:]): merlons(m,a,b,za,zb,mat=mat,h=mh,th=.4)
    m.quads(np.stack([V_(A[:-1],z[:-1]),V_(A[1:],z[1:]),V_(B[1:],z[1:]),V_(B[:-1],z[:-1])],1),[0,0,1],mat)
def bastion(c,r,h,mat=OW,mer=True):
    g=float(ground(c));revolve(m,c,[(r*1.12,g-5),(r,g+h)],mat,20);P=ngon(c,r,20);poly_flat(m,P,g+h,PV)
    if mer:
        for a,b in zip(P,P[1:]+P[:1]): merlons(m,a,b,g+h,mat=mat,w=.9)
used=set()
for i,w in W.items():
    t=w['tags'];bt=t.get('barrier')
    if bt not in('city_wall','wall','retaining_wall') or int(i) in(192118827,191861482): continue
    P=np.array(w['pts']);
    if pal.buffer(1).contains(LineString(P)) : continue
    sdp=toSD(P);cl=np.linalg.norm(P[0]-P[-1])<.5;L=LineString(P).length
    far=np.hypot(*P.mean(0))>520
    m.cur=3 if bt=='city_wall' and sdp[:,1].mean()<-120 else (1 if sdp[:,0].mean()<-80 else 3)
    if cl and bt=='city_wall':
        q=Polygon(P).buffer(0);a=q.area
        if a<L*3.2: # double-line wall : draw centreline-ish via both sides
            R_=dens(P,4.);h=6.0
            for a_,b_ in zip(R_[:-1],R_[1:]):
                l=np.linalg.norm(b_-a_)
                if l<.2: continue
                tt=(b_-a_)/l;o=np.array([tt[1],-tt[0]]);
                if q.contains(Point((a_+b_)/2+o*.3)): o=-o
                ga,gb_=float(ground(a_)),float(ground(b_));m.quads([[v3(a_,ga-4),v3(b_,gb_-4),v3(b_,gb_+h),v3(a_,ga+h)]],[o[0],o[1],0],OW);merlons(m,a_,b_,ga+h,gb_+h,mat=OW)
            for qq in getattr(q,'geoms',[q]):
                rr=dens(np.array(orient(qq).exterior.coords),4.)[:-1];poly_flat(m,rr,ground(rr)+h-.05,PV)
        else: dwall(P,6.0,2.2)
    elif bt=='city_wall': dwall(P,6.0 if not far else 6.5,2.4)
    elif bt=='retaining_wall': dwall(P,3.6,1.4,O,mer=False)
    else:
        sm,dm_=sdp.mean(0)
        big=int(i) in (43251567,192280059,192280062,192119232,192119233,192119235,192280057,192280055)
        dwall(P,3.8 if big else 2.2,1.0 if big else .6,O if big else OW,mer=big and int(i) in(43251567,192119235,192119232),mh=1.3)
# parapets beside footpaths on the front slope (zig-zag ramp)
m.cur=3
for h,wd,P in paths:
    s_=toSD(P)
    if h in('footway','steps','path','service','pedestrian') and (s_[:,0]>-215).all() and (s_[:,0]<262).all() and (s_[:,1]>-24).all() and (s_[:,1]<108).all():
        Q_=dens(P,3.);
        if len(Q_)<3: continue
        T=np.gradient(Q_,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;N=np.stack([-T[:,1],T[:,0]],1)*(wd/2+.3)
        for sg in (1,-1): dwall(Q_+N*sg,1.15,.45,O,mer=False,st=3.,base=2.5)
# lower gates (real positions)
def rgate(s,d,ang,w,dep,h,aw,ah,mat=O):
    """free gate, facing direction ang (world rad)"""
    c=S(s,d);ax=np.array([math.cos(ang),math.sin(ang)]);ay=np.array([-ax[1],ax[0]]);g=float(ground(c))-.2
    for sg in (1,-1):
        o=ax*sg;a,b=c+ax*sg*dep/2-ay*w/2,c+ax*sg*dep/2+ay*w/2;facade(m,a,b,o,g-3,g,0,mat=mat);facade(m,a,b,o,g,g+h,1,aw,ah,0,'arch',.9,mat,through=True);ledge(m,a,b,o,g+h-.6,.3,.3,mat);merlons(m,a,b,g+h,mat=mat)
        o=ay*sg;a,b=c+ay*sg*w/2-ax*dep/2,c+ay*sg*w/2+ax*dep/2;facade(m,a,b,o,g-3,g+h,0,mat=mat);merlons(m,a,b,g+h,mat=mat)
        a,b=c+ay*sg*aw/2-ax*dep/2,c+ay*sg*aw/2+ax*dep/2;facade(m,a,b,-o,g,g+ah,0,mat=mat)
    k=[c+ax*dep/2+ay*w/2,c-ax*dep/2+ay*w/2,c-ax*dep/2-ay*w/2,c+ax*dep/2-ay*w/2];poly_flat(m,k,g+h,PV);poly_flat(m,k,g+ah,mat,up=-1)
aS=math.atan2(LU[1],LU[0]);rgate(105,-6.5,aS+.5,9.5,7,10.5,4.0,6.2);rgate(107.5,49.5,aS+.6,8,6,8,3.4,5.0)
# bastions
for (x,y,r,h) in ((-202,-285,11,9),(-115,-237,4,7),(24,-202,5,7),(-325,-400,7,8),(-390,-357,7,8)): bastion((x,y),r,h)
# ruined stone houses on the slope
m.cur=1
for i in (191861468,191861469,191861470):
    q=orient(Polygon(Wp(i)).buffer(0));R_=np.array(q.exterior.coords);g=float(ground(np.array(q.centroid.coords[0])))
    for a,b in zip(R_[:-1],R_[1:]):
        t=(b-a)/np.linalg.norm(b-a);o=np.array([t[1],-t[0]]);facade(m,a,b,o,g-5,g+4.2,max(1,int(np.linalg.norm(b-a)/3.5)),.9,1.4,6.2,'flat',.5,RB,8);facade(m,a-o*.5,b-o*.5,-o,g-2,g+4.2,0,mat=RB);m.quads([[v3(a,g+4.2),v3(b,g+4.2),v3(b-o*.5,g+4.2),v3(a-o*.5,g+4.2)]],[0,0,1],RB)
for (s,d,a,b) in ((34,74,8,3.2),(-60,86,8,3.5),(150,30,7,3.5)):
    c=S(s,d);g=float(ground(c));blk(s-a,s+a,d-b,d+b,g-5,g+3.6,mat=RB,mer=False,batter=0,win={2:[(.2,g+1.2,.8,1.2),(.5,g+1.2,.8,1.2),(.8,g+1.2,.8,1.2)]})
# ---------------- Jaigarh on the ridge ----
m.cur=3
for r in D['R']:
    if r['tags'].get('building')!='yes' or r['tags'].get('name'): continue
    o=[x for x in r['m'] if x[1]=='outer'];i_=[x for x in r['m'] if x[1]=='inner']
    if not o or o[0][0] not in W: continue
    try: q=Polygon(Wp(o[0][0]),[Wp(x[0]) for x in i_ if x[0] in W]).buffer(0)
    except Exception: continue
    for qq in getattr(q,'geoms',[q]):
        if qq.area<30 or np.hypot(*qq.centroid.coords[0])>1500: continue
        qq=orient(qq);g=float(np.median(ground(np.array(qq.exterior.coords))));h=9
        poly_flat(m,list(qq.exterior.coords)[:-1],g+h,PV,[list(k.coords)[:-1] for k in qq.interiors])
        for rg in [qq.exterior]+list(qq.interiors):
            R_=np.array(rg.coords)
            for a,b in zip(R_[:-1],R_[1:]):
                l=np.linalg.norm(b-a)
                if l<.3: continue
                t=(b-a)/l;oo=np.array([t[1],-t[0]]);facade(m,a,b,oo,g-10,g+h-4,0,mat=OW);facade(m,a,b,oo,g+h-4,g+h,int(l/3),1.1,2.2,.7,'arch',.4,OW,8,rng,.5);merlons(m,a,b,g+h,mat=OW)
for (x,y,h) in ((-560,-20,20),(-470,-90,9),(-700,-560,10),(-600,-250,12),(-640,-660,9),(-455,-60,8),(-520,20,9)):
    c=np.array([x,y],float);g=float(ground(c));octower(m,c,4.2,g-6,g+h,OW,O,rng,[(g+h-4.4,g+h-.8,1.7,2.6,.5,'arch',9,.5)],3.6);ringbands(m,c,4.2,(g+h-4.8,g+h*.5),OW)
# ---------------- town --------------------
m.cur=4;TOWN=[]
nb=0
for i,w in W.items():
    t=w['tags']
    if 'building' not in t: continue
    P=np.array(w['pts']); 
    if len(P)<4: continue
    q=Polygon(P).buffer(0)
    if q.is_empty or q.area<12 or pal.buffer(3).intersects(q) or lake.intersects(q): continue
    q=max(getattr(q,'geoms',[q]),key=lambda a:a.area)
    c=np.array(q.centroid.coords[0]);s_,d_=toSD(c)
    if np.hypot(*c)>900 or int(i) in(191861468,191861469,191861470,191861478,192116836): continue
    if -215<s_<150 and d_>-30 and d_<108: continue
    q=orient(q);g=float(np.min(ground(np.array(q.exterior.coords))));h=3.3*rng.integers(1,4)+.6;mt=TH;R_=np.array(q.exterior.coords);nb+=1
    if t.get('name') and 'emple' in t['name']:
        mt=WM;h=7;revolve(m,c,[(4,g+h),(4.2,g+h+3),(3.4,g+h+8),(1.8,g+h+13),(.9,g+h+15.5),(1.3,g+h+16),(.3,g+h+17.5)],O,16)
    poly_flat(m,R_[:-1],g+h-.7,PV)
    dq=[];dl_=[];dn=[];dnl=[]
    for a,b in zip(R_[:-1],R_[1:]):
        l=np.linalg.norm(b-a)
        if l<.4: continue
        t_=(b-a)/l;o=np.array([t_[1],-t_[0]]);facade(m,a,b,o,g-4,g+h,0,mat=mt);facade(m,a-o*.2,b-o*.2,-o,g+h-.7,g+h,0,mat=mt);m.quads([[v3(a,g+h),v3(b,g+h),v3(b-o*.2,g+h),v3(a-o*.2,g+h)]],[0,0,1],mt)
        n=int(l/2.8)
        for fl in range(int(h/3.3)):
            for k in range(n):
                x=(k+.5)*l/n;z=g+fl*3.3+1.1;c0=a+t_*(x-.5)+o*.03;c1=a+t_*(x+.5)+o*.03;Q=[v3(c0,z),v3(c1,z),v3(c1,z+1.4),v3(c0,z+1.4)]
                if rng.random()<.45: dl_.append(Q);dnl.append([o[0],o[1],0])
                else: dq.append(Q);dn.append([o[0],o[1],0])
    if dq: m.quads(dq,np.array(dn),8)
    if dl_: m.quads(dl_,np.array(dnl),9)
print('houses',nb)
# Dil-Aram Bagh pavilions + garden walls
m.cur=2
for i in (163418162,163418155):
    P=Wp(i);R_=P[:-1] if np.linalg.norm(P[0]-P[-1])<.1 else P;gq=orient(Polygon(R_).buffer(0));R_=np.array(gq.exterior.coords);
    for a,b in zip(R_[:-1],R_[1:]):
        if np.linalg.norm(b-a)>1: dwall([a,b],1.6,.5,O,mer=False)
for s in (0,): 
    for (a,b) in ((163.5,156.5),(117.5,158.5)):
        g=float(ground(S(a,b)));hall(a-3.4,a+3.4,b-5,b+5,g,3.6,3,4,mat=WM,roofmat=O,plinth=1.0,topm=False);bangla(m,S(a,b),LV,4.4,2.6,g+5.6,1.7,O)
# ---------------- terrain mesh ------------
m.cur=0
P_,N_,mat_,era_=m.fin();print('fort tris',len(P_))
# base z for growth: use ground below each era's part -> stored global per tri via zmin of its cluster (approx by ground at xy)
# ---- tessellate
def tess(P,N,A,L):
    done=[];it=0
    while len(P):
        e=np.linalg.norm(P-np.roll(P,-1,1),axis=2);mx=e.argmax(1);l=e.max(1);big=l>L(P,A)
        done.append((P[~big],N[~big],A[~big]));P,N,A,mx=P[big],N[big],A[big],mx[big]
        if len(P)==0 or it>16: break
        it+=1;i=np.arange(len(P));a,b,c=mx,(mx+1)%3,(mx+2)%3
        M_=(P[i,a]+P[i,b])/2;Nm=N[i,a]+N[i,b];Nm/=np.linalg.norm(Nm,axis=1,keepdims=True)+1e-9
        P1=np.stack([P[i,a],M_,P[i,c]],1);P2=np.stack([M_,P[i,b],P[i,c]],1);N1=np.stack([N[i,a],Nm,N[i,c]],1);N2=np.stack([Nm,N[i,b],N[i,c]],1)
        P=np.concatenate([P1,P2]);N=np.concatenate([N1,N2]);A=np.concatenate([A,A])
    return [np.concatenate(x) for x in zip(*done)]
def Lf(P,A):
    c=P.mean(1);r=np.hypot(c[:,0],c[:,1]);return np.where(r<330,2.0,np.where(r<600,5,12))
idx=np.arange(len(P_));Pt,Nt,ix=tess(P_,N_,idx,Lf);mat_=mat_[ix];era_=era_[ix];print('tess',len(Pt))
# terrain grids
def grid(xs,ys,Zf,hole=None):
    X,Y=np.meshgrid(xs,ys);Z=Zf(np.stack([X,Y],-1));P=np.stack([X,Y,Z],-1).astype(np.float32)
    gyy=np.gradient(Z,ys,axis=0);gxx=np.gradient(Z,xs,axis=1);N=np.stack([-gxx,-gyy,np.ones_like(Z)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    ok=np.ones((len(ys)-1,len(xs)-1),bool)
    if hole is not None: cx=(X[:-1,:-1]+X[1:,1:])/2;cy=(Y[:-1,:-1]+Y[1:,1:])/2;ok=~((np.abs(cx)<hole)&(np.abs(cy)<hole))
    f=lambda A:np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1]],2)[ok]
    q=f(P);n=f(N).astype(np.float32);return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),np.concatenate([n[:,[0,1,2]],n[:,[0,2,3]]])
T1=grid(gx[20:-20],gx[20:-20],gz)
far=np.arange(-3200,3201,20.);T2=grid(far,far,lambda p:np.where((np.abs(p[...,0])<601)&(np.abs(p[...,1])<601),ground(p)-6,Hz(p)),hole=580)
print('terrain',len(T1[0]),len(T2[0]))
Pa=np.concatenate([Pt,T1[0],T2[0]]);Na=np.concatenate([Nt,T1[1],T2[1]]).astype(np.float32);nt=len(T1[0])+len(T2[0])
Ma=np.concatenate([mat_,np.full(nt,TR,np.uint8)]);Ea=np.concatenate([era_,np.zeros(nt,np.float32)])
Pa=Pa.astype(np.float32)
# weld per (pos,normal)
import os
os.makedirs('../bin',exist_ok=True)
V=Pa.reshape(-1,3);NN=Na.reshape(-1,3)
key=np.concatenate([np.round(V*200).astype(np.int32),np.round(NN*60).astype(np.int32)],1)
kv=np.ascontiguousarray(key).view(np.dtype((np.void,key.dtype.itemsize*6))).ravel()
_,fi,inv=np.unique(kv,return_index=True,return_inverse=True);inv=inv.ravel()
Vu,Nu=V[fi],NN[fi];T=inv.reshape(-1,3).astype(np.uint32);good=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[good];Ma=Ma[good];Ea=Ea[good]
Vu.astype(np.float32).tofile('../bin/v.bin');Nu.astype(np.float32).tofile('../bin/n.bin');T.tofile('../bin/t.bin');Ma.tofile('../bin/m.bin');Ea.astype(np.uint8).tofile('../bin/e.bin')
print('verts',len(Vu),'tris',len(T))
np.stack([np.asarray(imP),np.asarray(imL)],-1).astype(np.uint8).tofile('../bin/paint.bin')
np.save('../bin/G.npy',G)
# ---------------- vegetation / people instances ----------
inst=[]  # x,y,z,scale,rot,type,tint
P_mask=np.asarray(imP)>0
def onpath(p): i=int((p[1]+EXT)/PR);j=int((p[0]+EXT)/PR);return 0<=i<pn and 0<=j<pn and P_mask[max(0,i-3):i+4,max(0,j-3):j+4].any()
bl=[Polygon(w['pts']).buffer(1.5) for w in W.values() if 'building' in w['tags'] and len(w['pts'])>3]
from shapely.strtree import STRtree
tree=STRtree(bl);palb=prep(pal.buffer(7));lakb=prep(lake.buffer(6.5))
def ok(p):
    pt=Point(p); return not(palb.contains(pt) or lakb.contains(pt) or onpath(p) or len(tree.query(pt,predicate='within')))
nz=fbm((400,400),12,4,11)
dens_=lambda p:nz[int((p[1]+EXT)/(2*EXT)*399),int((p[0]+EXT)/(2*EXT)*399)]
cnt=0
for k in range(26000):
    p=rng.uniform(-630,630,2);s_,d_=toSD(p);nn=dens_(p)
    fr=(-215<s_<230)&(-30<d_<110)
    if fr and rng.random()>.30: continue
    if not ok(p): continue
    g=float(gz(p));hill=g>14
    if hill:
        if nn<-.1 and rng.random()>.25: continue
        inst.append((*p,g-.1,rng.uniform(.5,1.3),rng.uniform(0,6.28),3+rng.integers(0,2),rng.random()))
        if rng.random()<.07 and not fr: inst.append((*(p+rng.uniform(-3,3,2)),g-.2,rng.uniform(.5,.85),rng.uniform(0,6.28),rng.integers(0,3),rng.random()))
    elif rng.random()<.10: inst.append((*p,g-.2,rng.uniform(.6,1.15),rng.uniform(0,6.28),rng.integers(0,3),rng.random()))
def put(s,d,sc,ty,z=None):
    p=S(s,d)
    if z is None and lake.buffer(9).contains(Point(p)): return
    inst.append((*p,float(gz(p))-.2 if z is None else z,sc,rng.uniform(0,6.28),ty,rng.random()))
for (s,d,sc) in ((-20,140.5,1.05),(-44,139.5,.75),(-76,139,.8),(6,141,.6),(-68,183,.55),(-10,207,.5)): put(s,d,sc,0,kz)
for (a,b,sc) in ((130,130,1.),(150,128,.9),(133,185,1.1),(150,188,.9),(128,160,.7),(153,172,.8),(140,143,.7),(20,96,.9),(-30,100,1.),(-70,98,.9),(-110,96,1.1),(-140,88,1.2),(-165,70,1.1),(100,84,.8),(185,120,1.),(200,160,1.1),(230,150,1.),(215,190,.9),(-130,70,1.),(-180,40,1.1),(-60,60,.6),(75,62,.6)): put(a,b,sc,rng.integers(0,3))
for k in range(26): put(rng.uniform(170,300),rng.uniform(120,230),rng.uniform(.6,1.),rng.integers(0,3))
for k in range(15000):
    p=rng.uniform(-420,420,2);s_,d_=toSD(p);
    if not(-300<s_<300 and -330<d_<118): continue
    g=float(gz(p));
    if g<9: continue
    e=2.0;sl=abs(float(gz(p+[e,0]))-g)+abs(float(gz(p+[0,e]))-g)
    if sl<.75 and rng.random()>.18: continue
    if not ok(p): continue
    for j in range(rng.integers(1,4)):
        q_=p+rng.normal(0,1.6,2)
        if onpath(q_): continue
        inst.append((*q_,float(gz(q_))-.12,rng.choice([.35,.5,.7,1.1,1.8],p=[.3,.3,.22,.13,.05])*rng.uniform(.7,1.3),rng.uniform(0,6.28),9+rng.integers(0,2),rng.random()))
for k in range(26000):
    p=rng.uniform(-420,420,2);s_,d_=toSD(p)
    if not(-260<s_<300 and -300<d_<122): continue
    if float(gz(p))<7 or not ok(p) or (dens_(p)<-.35 and rng.random()<.6): continue
    inst.append((*p,float(gz(p))-.05,rng.uniform(.16,.42),rng.uniform(0,6.28),3+rng.integers(0,2),rng.uniform(.75,1.0)))
far_=0
for k in range(60000):
    p=rng.uniform(-1700,1700,2)
    if np.abs(p).max()<632: continue
    g=float(Hz(p))
    if g<16 or np.hypot(*p)>1700: continue
    if rng.random()>.42: continue
    inst.append((*p,g-.3,rng.uniform(.9,1.9),rng.uniform(0,6.28),3+rng.integers(0,2),rng.random()));far_+=1
print('far shrubs',far_)
inst=np.array(inst,np.float32);inst.tofile('../bin/inst.bin');print('instances',len(inst))
# lights: positions (x,y,z,r,g,b,range)
Ls=[]
warm=np.array([1.0,.56,.22]);
R_=np.array(orient(pal).exterior.coords)
q=orient(pal).exterior
for x in np.arange(0,q.length,4.2):
    p=np.array(q.interpolate(x).coords[0]);p2=np.array(q.interpolate(x+.5).coords[0]);t=(p2-p)/(np.linalg.norm(p2-p)+1e-9);o=np.array([t[1],-t[0]]);c=p+o*2.6;s_,d_=toSD(c)
    e=1.0 if d_>-60 else .45;Ls.append((*c,float(gz(c))+.9,*(warm*34*e),30))
    if e==1.0 and int(x/4.2)%2==0: c2=p+o*10;Ls.append((*c2,float(gz(c2))+.8,*(np.array([1,.60,.27])*300),62))
for s in np.arange(56,80,4): c=S(s,-12.4);Ls.append((*c,float(gz(c))+1,*(warm*50),26))
for s in (67,71.5,76): c=S(s,-20.5);Ls.append((*c,53,*(np.array([1,.74,.45])*55),24))
for s in np.arange(-62,-40,4): c=S(s,-20.9);Ls.append((*c,64.2,*(np.array([1,.80,.55])*18),14))
for c_,z,st in zip(courts,Cfl,(9,8,8,11)):
    b=toSD(np.array(c_.exterior.coords));
    for s in np.arange(b[:,0].min()+3,b[:,0].max()-2,st):
        for d in (b[:,1].min()+2.5,b[:,1].max()-2.5): 
            if c_.contains(Point(S(s,d))): Ls.append((*S(s,d),z+1.6,*(warm*26),20))
for s in np.linspace(5,18,3): 
    for d in np.linspace(-48,-35,3): Ls.append((*S(s,d),63.5,*(warm*14),14))
for x in np.arange(0,LineString(Wp(43251567)).length,7.):
    p=np.array(LineString(Wp(43251567)).interpolate(x).coords[0])+LV*2.2;Ls.append((*p,float(gz(p))+.7,*(warm*22),18))
for i in (192280059,192280062,192119235,192119232,192119233,191861483):
    l=LineString(Wp(i))
    for x in np.arange(0,l.length,7.): p=np.array(l.interpolate(x).coords[0])+LV*1.8;Ls.append((*p,float(gz(p))+.7,*(warm*18),16))
for h,wd,P in paths:
    s_=toSD(P)
    if h in('footway','steps','path','service') and (s_[:,0]>-215).all() and (s_[:,0]<262).all() and (s_[:,1]>-24).all() and (s_[:,1]<108).all():
        l=LineString(P)
        for x in np.arange(2,l.length,8.): p=np.array(l.interpolate(x).coords[0]);Ls.append((*p,float(gz(p))+1.8,*(warm*12),14))
for x in np.arange(0,ring.length,7.):
    p=np.array(ring.interpolate(x).coords[0]);p2=np.array(ring.interpolate(x+.5).coords[0]);t=(p2-p)/(np.linalg.norm(p2-p)+1e-9);c=p+np.array([-t[1],t[0]])*1.8
    if not kb.contains(Point(c)): Ls.append((*c,.7,*(warm*15),14))
q=orient(kes).exterior
for x in np.arange(0,q.length,5.): 
    p=np.array(q.interpolate(x).coords[0]);p2=np.array(q.interpolate(x+.5).coords[0]);t=(p2-p)/(np.linalg.norm(p2-p)+1e-9);o=np.array([t[1],-t[0]]);Ls.append((*(p+o*1.8),.7,*(warm*20),16));Ls.append((*(p-o*2.5),kz+1.6,*(warm*7),11))
for i,w in W.items():
    if w['tags'].get('barrier')=='city_wall':
        l=LineString(w['pts'])
        for x in np.arange(0,l.length,13.):
            p=np.array(l.interpolate(x).coords[0])
            if np.hypot(*p)<900 : 
                for o in (np.array([2.6,-1.6]),): Ls.append((*(p+o),float(ground(p+o))+.8,*(warm*34),24))
for i,w in W.items():
    if 'building' in w['tags'] and len(w['pts'])>3 and rng.random()<.6:
        c=np.array(w['pts'])[rng.integers(0,len(w['pts'])-1)]+rng.uniform(-1.5,1.5,2);s_,d_=toSD(c)
        if np.hypot(*c)<800 and not pal.contains(Point(c)): Ls.append((*c,float(ground(c))+4.5,*(np.array([1,.68,.36])*rng.uniform(10,26)),18))
Ls=np.array(Ls,np.float32);Ls.tofile('../bin/lights.bin');print('lights',len(Ls))
