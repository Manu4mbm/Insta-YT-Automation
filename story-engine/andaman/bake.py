# colour, city blocks and border glow for each map -> data/<k>/{alb.u8,g.f32,b.u8}
import numpy as np,cv2,json,sys;sys.path.insert(0,'src')
from dem import ext,pxf
CIT={'bay':[('kol',88.36,22.56,.9),('che',80.24,13.06,.8),('viz',83.28,17.72,.5),('bhu',85.83,20.29,.4),('ygn',96.15,16.85,.5),('bkk',100.52,13.75,.8),('sin',103.82,1.35,.8),('kul',101.69,3.14,.6)],'ind':[('mum',72.88,19.05,1.),('che',80.24,13.06,.9),('koc',76.30,9.98,.6),('kol',88.36,22.56,1.),('del',77.21,28.61,1.15),('jai',75.79,26.91,.8),('ben',77.59,12.97,1.),('hyd',78.47,17.40,.9),('sur',72.83,21.18,.6),('ahm',72.58,23.03,.8),('pat',85.14,25.60,.7),('guw',91.74,26.16,.55),('luc',80.95,26.85,.65),('nag',79.09,21.15,.6),('bho',77.41,23.25,.55),('sri',74.80,34.08,.4),('viz',83.28,17.72,.5),('bhu',85.83,20.29,.5),('pun',73.86,18.52,.6),('tvm',76.95,8.52,.35)],
'guj':[('mum',72.87,19.07,1.25),('sur',72.83,21.19,1.),('vad',73.19,22.31,.85),('ahm',72.58,23.03,1.2),('raj',70.80,22.30,.75),('bhv',72.14,21.76,.55),('jam',70.06,22.47,.5),('bhj',69.67,23.25,.4),('bha',72.98,21.70,.4),('gan',72.64,23.22,.45)],
'ben':[('kol',88.36,22.57,1.3),('pat',85.14,25.60,1.05),('guw',91.74,26.16,.95),('dha',90.40,23.78,1.1),('bhg',86.98,25.24,.5),('muz',85.39,26.12,.5),('mal',88.13,25.01,.45),('sil',88.42,26.71,.55),('agt',91.28,23.83,.45),('asa',86.96,23.68,.5),('she',91.88,25.57,.35)]}
def city(B,A,x,y,s,zoom,g):
    """separate straight towers on a loose grid, a few of them really tall"""
    big=zoom==10;bw,gap=(10,5) if big else (5,2);n=int((9 if big else 7)*s**.55);hm=(46 if big else 20)*s**.5;bs=.40 if big else .25;P=bw+gap;H,W=B.shape;x,y=int(x),int(y);R=n*P//2
    a=A[y-R-14:y+R+15,x-R-14:x+R+15].astype(np.float32);yy,xx=np.mgrid[-R-14:R+15,-R-14:R+15];w=np.clip((R+10-np.hypot(xx,yy))/14,0,1)[...,None]*.72;A[y-R-14:y+R+15,x-R-14:x+R+15]=(a*(1-w)+np.array((104,112,116.))*w).astype(np.uint8)
    for i in range(n):
        for j in range(n):
            u,v=(i-(n-1)/2)/(n/2),(j-(n-1)/2)/(n/2);r=np.hypot(u,v)
            if r>1.04 or g.random()<.12+.25*r: continue
            k=g.random();h=hm*(.16+.20*k+(.85*k**5+.35*k*k)*np.exp(-(r*1.35)**2));wx,wy=int(bw*g.uniform(.72,1.)),int(bw*g.uniform(.72,1.));X,Y=x-R+i*P+int(g.uniform(0,gap)),y-R+j*P+int(g.uniform(0,gap));B[Y:Y+wy,X:X+wx]=max(4,min(255,int(h/bs)));A[Y:Y+wy,X:X+wx]=(np.array([(238,236,230),(214,224,236),(236,222,206),(196,206,214)][g.integers(0,4)])*g.uniform(.86,1.04)).clip(0,255)
CIT['koc']=[('koc',76.29,9.98,1.05),('tri',76.21,10.52,.4),('kot',76.52,9.59,.35)]
CIT['che']=[('che',80.25,13.06,1.2),('pud',79.82,11.94,.4),('kan',79.70,12.83,.35)]
def fix(k,s,e):
    """the mosaic has one brighter rectangle: match it along both of its edges, then pull the broad colour towards Blue Marble"""
    s=s.astype(np.float32)+3;X,Y=dict(guj=(1535,2121),ben=(2559,1928)).get(k,(0,0));L=np.log(s);f=lambda v:cv2.GaussianBlur(v,(0,0),90,borderType=cv2.BORDER_REPLICATE)
    def med(a,b): return np.stack([np.clip(b-a,-1,1)[:,:,c].mean(1) for c in range(3)],1)
    if X:
     r=med(L[:Y,X-10:X-3],L[:Y,X+4:X+11]);b=med(L[Y-11:Y-4,:X].transpose(1,0,2),L[Y+4:Y+11,:X].transpose(1,0,2));r=f(r.astype(np.float32)[None])[0];b=f(b.astype(np.float32)[None])[0];r=np.stack([cv2.GaussianBlur(r[:,c][None],(0,0),60)[0] for c in range(3)],1);b=np.stack([cv2.GaussianBlur(b[:,c][None],(0,0),60)[0] for c in range(3)],1)
     yy,xx=np.mgrid[0:Y,0:X].astype(np.float32);wr=1/(X-xx+12);wb=1/(Y-yy+12);L[:Y,:X]+=((r[:,None]*wr[...,None]+b[None]*wb[...,None])/(wr+wb)[...,None])
    s=np.exp(L)-3;del L
    for ax,p in(((1,X),(0,Y)) if X else ()):   # hide the last hairline
        sl=(slice(0,Y),slice(p-3,p+4)) if ax==1 else (slice(p-3,p+4),slice(0,X));q=s[sl];n=q.shape[ax];t=np.linspace(0,1,n)[None,:,None] if ax==1 else np.linspace(0,1,n)[:,None,None];s[sl]=(q[:,:1]*(1-t)+q[:,-1:]*t) if ax==1 else (q[:1]*(1-t)+q[-1:]*t)
    z,x0,x1,y0,y1=e;H,W=s.shape[:2];bx0,by0=x0//4,y0//4;q=np.zeros(((y1//4-by0+1)*256,(x1//4-bx0+1)*256,3),np.uint8)
    for x in range(bx0,x1//4+1):
        for y in range(by0,y1//4+1): q[(y-by0)*256:(y-by0+1)*256,(x-bx0)*256:(x-bx0+1)*256]=cv2.imread(f'data/ind/t/b_{x}_{y}.jpg')
    ox,oy=(x0/4-bx0)*256,(y0/4-by0)*256;q=q[int(oy):int(oy)+H//4,int(ox):int(ox)+W//4].astype(np.float32);m=q.mean(2,keepdims=True);q=np.clip(m+(q-m)*1.35,2,255);bl=cv2.GaussianBlur(q,(0,0),12);sl_=cv2.GaussianBlur(cv2.resize(s,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),12);g=np.clip((bl+4)/(sl_+4),.3,3)**.70;return (s*cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)).clip(0,255).astype(np.uint8)
def bake(k):
    z,x0,x1,y0,y1=ext[k];W,H=(x1-x0+1)*256,(y1-y0+1)*256;s2=np.zeros((H,W,3),np.uint8);bm=np.zeros((H,W,3),np.uint8) if z==8 else None
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            sl=(slice((y-y0)*256,(y-y0+1)*256),slice((x-x0)*256,(x-x0+1)*256));s2[sl]=cv2.imread(f'data/{k}/t/s_{x}_{y}.jpg')
            if z==8: bm[sl]=cv2.imread(f'data/{k}/t/b_{x}_{y}.jpg')
    if z==10: s2=fix(k,s2,ext[k])
    h=np.fromfile(f'data/{k}/h.f32',np.float32).reshape(H,W);E=np.fromfile(f'data/{k}/E.f32',np.float32).reshape(H,W);land=np.fromfile(f'data/{k}/land.u8',np.uint8).reshape(H,W);ind=np.fromfile(f'data/{k}/ind.u8',np.uint8).reshape(H,W)
    raw=h.copy()
    hb=cv2.GaussianBlur(np.where(land>127,-1.,np.minimum(h,-1.)).astype(np.float32),(0,0),1.3 if k=='bay' else 4 if z==8 else 8);h=np.where(land>127,np.maximum(h,.3),np.minimum(hb,-1.)).astype(np.float32)
    # relief shading baked into the colour (light from the north-west)
    hs=cv2.GaussianBlur(np.maximum(h,0),(0,0),1.0);e=.018 if z==8 else .030;gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8*e;gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8*e;l=np.array((-.55,-.50,.67));l/=np.linalg.norm(l);sh=((-gx*l[0]-gy*l[1]+l[2])/np.sqrt(gx*gx+gy*gy+1)).clip(0,1)/l[2];del gx,gy
    if k=='bay':
        q=cv2.GaussianBlur(np.where(land>127,-1.,h).astype(np.float32),(0,0),1.6);e2=.0085;gx=cv2.Sobel(q,cv2.CV_32F,1,0,ksize=3)/8*e2;gy=cv2.Sobel(q,cv2.CV_32F,0,1,ksize=3)/8*e2;fsh=((-gx*l[0]-gy*l[1]+l[2])/np.sqrt(gx*gx+gy*gy+1)).clip(0,1)/l[2];del gx,gy,q
    A=np.zeros((H,W,4),np.uint8);si=(cv2.distanceTransform((ind>127).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((ind<=127).astype(np.uint8),cv2.DIST_L2,5));A[...,3]=(255*np.exp(-(si/(1.7 if z==8 else 3.4))**2)).astype(np.uint8)
    for y in range(0,H,512):
        s=slice(y,y+512);a=s2[s].astype(np.float32)/255;lu=a.mean(2,keepdims=True)
        if z==8: b=bm[s].astype(np.float32)/255;bl=b.mean(2,keepdims=True);det=np.clip((lu+.05)/(cv2.GaussianBlur(lu[...,0],(0,0),9)[...,None]+.05),.55,1.7);c=np.clip(bl+(b-bl)*1.45,0,1)**.66*(.35+.65*det)
        else: c=np.clip(lu+(a-lu)*1.30,0,1);c=c**.66*1.02
        c=c*np.array((.82,1.04,1.0));c=c*(.40+.60*np.clip(sh[s],0,1.7))[...,None];dim=np.where(ind[s]>127,1.,.60)[...,None];g=c.mean(2,keepdims=True);c=np.where(dim<1,(g+(c-g)*.62)*.66,c);
        if k=='bay':
            d=np.clip(-h[s],0,5000);X_=[0,60,400,1200,2400,3600,5000];R_=[(.60,.80,.88),(.50,.72,.82),(.40,.58,.68),(.34,.46,.55),(.33,.36,.42),(.34,.29,.30),(.30,.23,.22)];f=np.stack([np.interp(d,X_,[r[j] for r in R_]) for j in range(3)],-1);f*=(.18+.86*np.clip(fsh[s],0,1.9))[...,None];w=(land[s]<=127)[...,None];c=np.where(w,f,c)
        A[s,:,:3]=(np.clip(c,0,1)*255).astype(np.uint8)
    B=np.zeros((H,W),np.uint8);g=np.random.default_rng(3);rgb=A[...,:3].copy()
    for n,lo,la,sz in CIT[k]: x,y=pxf(k)(lo,la);city(B,rgb,x,y,sz,z,g)
    A[...,:3]=rgb;A.tofile(f'data/{k}/alb.u8');np.stack([h,np.minimum(E,900)],-1).astype(np.float32).tofile(f'data/{k}/g.f32');B.tofile(f'data/{k}/b.u8');open(f'data/{k}/dim.txt','w').write(f'{W} {H}');cv2.imwrite(f'out/{k}.jpg',cv2.resize(A[...,:3],None,fx=.22,fy=.22,interpolation=cv2.INTER_AREA));print(k,W,H)

def small(k,top):
    """close-up maps: coast from the height data itself"""
    z,x0,x1,y0,y1=ext[k];W,H=(x1-x0+1)*256,(y1-y0+1)*256;s2=np.zeros((H,W,3),np.uint8)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1): s2[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=cv2.imread(f'data/{k}/t/s_{x}_{y}.jpg')
    h=np.fromfile(f'data/{k}/h.f32',np.float32).reshape(H,W);h=np.where((h<-500)|(h>1000),-20,h);h=cv2.medianBlur(h.astype(np.float32),5);m=(h>top).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))) if k=='bar' else m;n,lab,st,_=cv2.connectedComponentsWithStats(m);keep=np.isin(lab,[i for i in range(1,n) if (i==1+st[1:,4].argmax() if k=='bar' else st[i,4]>60)]);land=(keep*255).astype(np.uint8);land=(cv2.GaussianBlur(land,(0,0),2)>127).astype(np.uint8)*255
    dt=cv2.distanceTransform((land<128).astype(np.uint8),cv2.DIST_L2,5);h=np.where(land>127,np.maximum(cv2.GaussianBlur(h,(0,0),1.2),.6),-np.minimum(dt*(1.1 if k=='bar' else .35)+1,400 if k=='bar' else 60)).astype(np.float32)
    a=s2.astype(np.float32)/255;lu=a.mean(2,keepdims=True);c=np.clip(lu+(a-lu)*1.35,0,1)**.58*1.05;wl=(land>127)[...,None];c=np.where(wl,c*np.array((.66,.98,1.10)),c)
    if k=='bar': c=np.where(wl,c*.86,c)
    if k=='bar':   # fresh ash and lava field inside the crater
        cx,cy=np.unravel_index(np.argmax(np.where(land>127,h,0)),h.shape)[::-1];print('peak',cx,cy,h.max())
    e=.24 if k=='bar' else .11;hs=cv2.GaussianBlur(np.maximum(h,0),(0,0),1.);gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8*e;gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8*e;l=np.array((-.55,-.50,.67));l/=np.linalg.norm(l);sh=((-gx*l[0]-gy*l[1]+l[2])/np.sqrt(gx*gx+gy*gy+1)).clip(0,1)/l[2]
    A=np.zeros((H,W,4),np.uint8);A[...,:3]=(np.clip(c*(.40+.60*np.clip(sh,0,1.8))[...,None],0,1)*255).astype(np.uint8);E=np.where(land>127,np.maximum(h,.1),0);land.tofile(f'data/{k}/land.u8')
    A.tofile(f'data/{k}/alb.u8');np.stack([h,E],-1).astype(np.float32).tofile(f'data/{k}/g.f32');np.zeros((H,W),np.uint8).tofile(f'data/{k}/b.u8');open(f'data/{k}/dim.txt','w').write(f'{W} {H}');cv2.GaussianBlur(cv2.dilate(land,np.ones((9,9))),(0,0),3).tofile(f'data/{k}/vm.u8');cv2.imwrite(f'out/{k}.jpg',cv2.resize(A[...,:3],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA));print(k,W,H,h.max())
for k in sys.argv[1:]: small(k,12. if k=='bar' else 1.5) if k in('bar','pb') else bake(k)
