from kit import *; from city import grid_mesh,fbm2
from mon import tier,RG
D='/home/claude/amer/bin2/'
MP={0:OCHRE,1:CREAM,2:STONE,3:OCHRE,4:OCHRE,5:HILL,6:LEAF,7:STONE,8:DARKW,9:LITW,10:WOOD,11:PINK,12:RED,14:HOUSE,15:RED,16:GOLD,17:OCHRE}
def amer(S_=.2,Rm=300.,cell=42.):
    v=np.fromfile(D+'v.bin','f4').reshape(-1,3);n=np.fromfile(D+'n.bin','f4').reshape(-1,3);t=np.fromfile(D+'t.bin','u4').reshape(-1,3);m=np.fromfile(D+'m.bin','u1')
    c0=np.array([10.,15.,0]);P=v[t]-c0;N=n[t];cen=P.mean(1);r=np.hypot(cen[:,0],cen[:,1]);k=(r<Rm)&(m!=14);P,N,m,cen=P[k],N[k],m[k],cen[k]
    lut=np.zeros(256,np.uint8)
    for a,b in MP.items(): lut[a]=b
    base=np.isin(m,(5,6,7));P=(P*S_).astype(np.float32);mm=lut[m]
    # hill colours: garden lawns stay green
    out=dict(base=(P[base],N[base],mm[base],np.zeros(base.sum(),np.float32)),parts=[])
    s=~base;U=np.array([.5478,.8366]);Vv=np.array([.8366,-.5478]);a=np.floor((cen[s,:2]@U)/cell).astype(int);b=np.floor((cen[s,:2]@Vv)/cell).astype(int);key=a*1000+b;Ps,Ns,ms,cs=P[s],N[s],mm[s],cen[s]
    for q in np.unique(key):
        i=key==q
        if i.sum()<20: continue
        out['parts'].append(((Ps[i],Ns[i],ms[i],np.zeros(i.sum(),np.float32)),cs[i].mean(0)*S_,Ps[i][...,2].max()-Ps[i][...,2].min()))
    G=np.fromfile(D+'G.f32','f4');g=int(round(math.sqrt(len(G))));G=G.reshape(g,g)
    def gnd(x,y): # scaled coords in, scaled out
        from scipy.ndimage import map_coordinates
        X=np.asarray(x)/S_+c0[0];Y=np.asarray(y)/S_+c0[1];q=map_coordinates(G,[np.atleast_1d((Y+640)/2),np.atleast_1d((X+640)/2)],order=1,mode="nearest")*S_;return q if np.ndim(x) else float(q[0])
    out['gnd']=gnd
    th=np.linspace(0,2*np.pi,241);R=Rm*S_*.996;z=np.maximum(gnd(R*np.cos(th),R*np.sin(th)),0)
    sk=M();A=np.stack([R*np.cos(th),R*np.sin(th),0*th-9],1);B=np.stack([R*np.cos(th),R*np.sin(th),z+.15],1);nn=np.stack([np.cos(th),np.sin(th),0*th],1);sk.quads(np.stack([A[:-1],A[1:],B[1:],B[:-1]],1),np.stack([nn[:-1],nn[1:],nn[1:],nn[:-1]],1),ROCK);out['skirt']=sk;out['R']=R
    return out
# ------------------------------------------------------------ Nahargarh
def nz(x,y):
    """hill height for the Nahargarh ridge"""
    x=np.asarray(x,float);y=np.asarray(y,float);u=x*.92+y*.38;v=-x*.38+y*.92;r=np.hypot(x,y)
    h=27*np.exp(-((v+4*np.sin(u*.045))/19.)**2)*np.exp(-(u/64.)**4)*(1-.10*np.cos(u*.10+.5))
    h=h+2.6*fbm2(x*.09,y*.09,4,5)*np.exp(-(v/40)**2);return np.maximum(h*np.clip((66-r)/10,0,1)**.7,0)
def nahar():
    x=np.linspace(-66,66,265);X,Y=np.meshgrid(x,x,indexing='ij');Z=nz(X,Y);g=grid_mesh(X,Y,Z-.02,HILL);P,N,mt,a=g.fin();k=np.hypot(P[:,:,0],P[:,:,1]).max(1)<62;base=(P[k],N[k],mt[k],a[k])
    # wall path hugging the crest
    s=np.linspace(-46,50,60);path=[]
    u=np.concatenate([s,s[::-1]]);vv=np.concatenate([np.full(60,-1.),np.full(60,1.)])
    def crest(q): return -4*np.sin(q*.045)
    pts=[]
    for q in s: w=8.+3.2*np.sin(q*.16)+2.*np.sin(q*.37+1);pts.append((q,crest(q)-w))
    for q in s[::-1]: w=7.+2.6*np.sin(q*.13+2)+1.6*np.sin(q*.4);pts.append((q,crest(q)+w))
    pts=np.array(pts+[pts[0]]);xy=np.stack([pts[:,0]*.92-pts[:,1]*.38,pts[:,0]*.38+pts[:,1]*.92],1)
    d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]);n=int(d[-1]/3.4);f=np.linspace(0,d[-1],n+1);xy=np.stack([np.interp(f,d,xy[:,0]),np.interp(f,d,xy[:,1])],1)
    return base,xy
def wallseg():
    """unit wall: x 0..1, height 3, to be sheared along the slope"""
    m=M();q=lambda:None
    box(m,(.5,0),(1,0),.5,.62,-4,2.6,OCHRE,top=True)
    for y in(-.55,.55):
        k=4
        for i in range(k): 
            x=(i+.5)/k;plate(m,[(x-.095,2.6),(x+.095,2.6),(x+.095,3.2),(x+.05,3.42),(x,3.5),(x-.05,3.42),(x-.095,3.2)],[],y-.09,y+.09,OCHRE)
    ledge(m,(0,-.62),(1,-.62),(0,-1),2.42,.14,.10,CREAM);ledge(m,(0,.62),(1,.62),(0,1),2.42,.14,.10,CREAM);return m
def bastion():
    m=M();revolve(m,(0,0),[(1.95,-5),(1.72,3.2),(1.9,3.35),(1.9,3.6)],OCHRE,28);ring(m,0,1.9,3.3,3.6,OCHRE,28)
    for i in range(12):
        a=i*np.pi/6;q=M();plate(q,[(-.26,3.6),(.26,3.6),(.26,4.2),(.14,4.5),(0,4.62),(-.14,4.5),(-.26,4.2)],[],-.10,.10,OCHRE);m.add(q,T(1.78*math.cos(a),1.78*math.sin(a),0)@Rz(a+np.pi/2))
    ringbands(m,(0,0),1.82,(2.6,),CREAM,28);return m
def madhavendra():
    """palace block on the ridge"""
    P=[];m=M();tier(m,8.5,4.6,-3,6.2,9,OCHRE,CREAM,.85,wn=.52,rail=False);box(m,(0,0),(1,0),8.6,4.7,-6,-2.8,ROCK);P.append((m,3.2))
    m=M();tier(m,8.0,4.2,0,3.6,9,OCHRE,CREAM,.95,wn=.55)
    for x in(-6.8,-2.3,2.3,6.8):
        for y in(-3.4,3.4): octower(m,(x,y),.95,3.6,5.0,OCHRE,rng=RG,rows=[(3.75,4.95,.55,.9,.1,'arch',9,.15)],domeh=1.05,fin=.6)
    bangla(m,np.array([0,-3.4]),(1,0),1.3,.9,5.0,1.0,OCHRE,14,.3);box(m,(0,-3.4),(1,0),1.3,.9,3.6,5.0,OCHRE);P.append((m,3.6));return P
