import numpy as np,json,pyproj,heapq
from scipy.spatial import cKDTree
P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84');W,H=3500,4100;X0,Y0=-1750.,-2050.
g=json.load(open('data/ne_10m_rivers_lake_centerlines.geojson'))
sysm={1:({'Shiquan','Indus'},{'Jhelum','Chenab','Ravi','Beas','Sutlej'},(67.5,23.9)),
2:({'Ganges'},{'Yamuna','Ghäghara','Gandak','Sapt','Chambal','Betwa','Son'},(90.6,23.2)),
3:({'Maquan','Yarlung','Dihang','Brahmaputra'},{'Tista','Luhit','Mamas'},(90.5,23.6)),
4:({'Narmada','Godävari','Krishna','Mahäna Nadï'},{'Cauvery','Tapi','Penner','Brahmani','Wainganga','Bhima','Tungabhadra','Kolidam'},None)}
allp=[];ally=[]
for sid,(main,trib,mouth) in sysm.items():
    segs=[]
    for f in g['features']:
        nm=f['properties'].get('name');c=f['geometry']
        if not c or nm not in main|trib: continue
        for l in (c['coordinates'] if c['type']=='MultiLineString' else [c['coordinates']]):
            a=np.array(l)[:,:2]
            if a[:,0].min()<60 or a[:,0].max()>100: continue
            x,y=P(a[:,0],a[:,1]);p=np.stack([x/1000,y/1000],1)
            q=[p[0]]
            for i in range(1,len(p)):
                d=np.hypot(*(p[i]-p[i-1]));k=max(1,int(np.ceil(d/1.)))
                q+= [p[i-1]+(p[i]-p[i-1])*j/k for j in range(1,k+1)]
            segs.append((np.array(q),nm in main,nm))
    pts=np.concatenate([s[0] for s in segs]);mainf=np.concatenate([[s[1]]*len(s[0]) for s in segs]);N=len(pts)
    adj=[[] for _ in range(N)];o=0
    for s in segs:
        for i in range(len(s[0])-1): adj[o+i].append(o+i+1);adj[o+i+1].append(o+i)
        o+=len(s[0])
    T=cKDTree(pts)
    o=0
    for s in segs: # join ends to anything within 45 km (gaps at lakes / confluences)
        L=len(s[0])
        for e in (o,o+L-1):
            for r in (3,12,45):
                c=[j for j in T.query_ball_point(pts[e],r) if j<o or j>=o+L]
                if c: j=min(c,key=lambda j:np.hypot(*(pts[j]-pts[e])));adj[e].append(j);adj[j].append(e);break
        o+=L
    if mouth: m=T.query([v/1000 for v in P(*mouth)])[1]; start=[m]
    else: start=[int(np.argmax(pts[:,0]))]
    D=np.full(N,1e9);D[start]=0;hq=[(0.,start[0])]
    while hq:
        d,i=heapq.heappop(hq)
        if d>D[i]: continue
        for j in adj[i]:
            nd_=d+np.hypot(*(pts[i]-pts[j]))
            if nd_<D[j]: D[j]=nd_;heapq.heappush(hq,(nd_,j))
    bad=D>1e8;D[bad]=0
    mx=D[mainf].max();print(sid,N,'main length km',round(mx),'unreached',bad.sum(),{s[2] for s in segs})
    allp.append(pts);ally.append(np.stack([np.full(N,sid),np.where(mainf,1.,.45),mx-D],1))
p=np.concatenate(allp);a=np.concatenate(ally)
np.save('data/rivpts.npy',np.concatenate([p,a],1))
T=cKDTree(p);RW=24.
yy,xx=np.mgrid[0:H,0:W];best=np.full((H,W),255,np.uint8);idm=np.zeros((H,W),np.uint8);al=np.zeros((H,W),np.uint16)
import cv2
m=np.zeros((H,W),np.uint8)
for q in p:
    i,j=int(q[1]-Y0),int(q[0]-X0)
    if 0<=i<H and 0<=j<W: m[i,j]=1
near=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51)));I,J=np.nonzero(near)
qq=np.stack([J+.5+X0,I+.5+Y0],1);d,k=T.query(qq,k=6,workers=2)
wgt=a[k,1];eff=d/wgt**.0+np.where(wgt<1,3.,0)   # main stems win ties
b=eff.argmin(1);r=np.arange(len(b));dd=d[r,b];kk=k[r,b]
best[I,J]=np.clip(dd*10,0,255);idm[I,J]=(a[kk,0]+np.where(a[kk,1]<1,4,0)).astype(np.uint8);al[I,J]=np.clip(a[kk,2],0,65535)
best.tofile('data/rd.u8');idm.tofile('data/rid.u8');al.tofile('data/ral.u16')
cv2.imwrite('out/riv.png',np.dstack([(idm*30),255-best,(al/12).clip(0,255).astype(np.uint8)])[::-4,::4])
