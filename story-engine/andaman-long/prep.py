# sea-floor diorama grid: prep.py OUTDIR lon0 lat0 R(km/cell) ; needs OUTDIR/t z8 tiles
import numpy as np,cv2,math,json,pyproj,sys,glob,re
from scipy import ndimage as nd
W,H=3500,4100;D=sys.argv[1];LON,LAT,R=map(float,sys.argv[2:5]);NZ=2**int(sys.argv[5]);G=json.load(open('/home/claude/himalaya/data/ne_10m_admin_0_countries_ind.geojson'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fbm(sc,oc=5,seed=0):
    g=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oc):
        q=g.standard_normal((int(H/sc*2**k)+4,int(W/sc*2**k)+4)).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.55
    return o/math.sqrt(t)
P=pyproj.Proj(proj='laea',lat_0=LAT,lon_0=LON,ellps='WGS84');X0,Y0=-W/2*R,-H/2*R
gx,gy=np.meshgrid(((np.arange(W)+.5)*R+X0)*1000,((np.arange(H)+.5)*R+Y0)*1000);lon,lat=P(gx,gy,inverse=True)
fs=glob.glob(D+'/t/e_*.png');xy=[tuple(map(int,re.findall(r'e_(\d+)_(\d+)',f)[0])) for f in fs];x0=min(a for a,_ in xy);x1=max(a for a,_ in xy);y0=min(b for _,b in xy);y1=max(b for _,b in xy)
def mos(pre,ext):
    S=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            a=cv2.imread(f'{D}/t/{pre}_{x}_{y}.{ext}');S[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    return S
def warp(S,n=NZ):
    u=((lon+180)/360*n-x0)*256-.5;r=np.radians(lat);v=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5
    return cv2.remap(S,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
e=mos('e','png').astype(np.float32);e=(e[...,2]*256+e[...,1]+e[...,0]/256-32768)/1000
h=warp(cv2.GaussianBlur(e,(0,0),.8 if NZ<4096 else 2.0));c=warp(mos('b','jpg'))[...,::-1].astype(np.float32);l=c.mean(2,keepdims=True);c=np.clip(l+(c-l)*1.4,0,255)
land=np.zeros((H,W),np.uint8);ind=np.zeros((H,W),np.uint8)
f=lambda lo,la:(lambda x,y:np.stack([(np.asarray(x)/1000-X0)/R-.5,(np.asarray(y)/1000-Y0)/R-.5],1))(*P(lo,la))
for g in G['features']:
    ge=g['geometry']
    for p in (ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]):
        for k,q in enumerate(p):
            q=np.array(q)[:,:2]
            if q[:,0].max()<LON-45 or q[:,0].min()>LON+45 or q[:,1].max()<LAT-40 or q[:,1].min()>LAT+40: continue
            p_=f(q[:,0].clip(LON-60,LON+60),q[:,1].clip(-60,75));z=[np.round(p_*16).astype(np.int32)]
            cv2.fillPoly(land,z,255 if k==0 else 0,cv2.LINE_AA,4)
            if g['properties'].get('ADM0_A3')=='IND': cv2.fillPoly(ind,z,255 if k==0 else 0,cv2.LINE_AA,4)
L=land>127
b=cv2.GaussianBlur(h,(0,0),6);a=cv2.GaussianBlur(h,(0,0),1.2);hl=np.maximum(b+.95*(a-b),.006)
hs=np.minimum(cv2.GaussianBlur(h,(0,0),1.3),-.004);hB=np.where(L,np.maximum(hl,.006),hs)
# painted sea floor: shelf sand -> slope ochre -> deep clay, with slope-dark rock and soft mottling
d=-hs;n1=fbm(150,6,11);n2=fbm(26,4,5);sl=np.hypot(*np.gradient(cv2.GaussianBlur(hs,(0,0),1.5)))/R   # km per km
def col(st):
    x=np.array([s[0] for s in st]);return np.stack([np.interp(d+.10*n1*np.minimum(1,d/.6),x,[s[1][k] for s in st]) for k in range(3)],-1)
sf=col([(0,(168,142,98)),(.06,(160,130,84)),(.14,(146,110,66)),(.6,(122,80,48)),(1.6,(98,68,52)),(2.6,(78,66,64)),(3.4,(62,64,76)),(4.4,(44,52,76)),(5.5,(30,38,64))])
sf*=(1+.07*n1+.05*n2)[...,None];rk=ss(.03,.16,sl)[...,None];sf=sf*(1-rk*.55)+np.array([92,70,56.])*rk*.55
al=cv2.GaussianBlur(L.astype(np.float32),(0,0),.8)[...,None];alb=np.clip(c*al+sf*(1-al),0,255).astype(np.uint8)
sd=lambda m:np.where(m,nd.distance_transform_edt(m)-.5,-(nd.distance_transform_edt(~m)-.5))
isl=(ind>127)&(lon>91.9)&(lon<94.6)&(lat>6.4)&(lat<13.95);MB=cv2.GaussianBlur(cv2.dilate(isl.astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),1.6).clip(0,1)
HsB=np.full((H,W),-.6,np.float32);ez8=np.full((H,W),255,np.uint8);ezd=np.zeros((H,W),np.uint8)
if NZ<4096:
    from scipy.spatial import cKDTree
    def v3(lo,la): a,b=np.radians(lo),np.radians(la);return np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)
    E_=json.load(open('/home/claude/himalaya/data/ne_10m_admin_0_countries_ind.geojson'));A_,O_=[],[]
    for g in E_['features']:
        ge=g['geometry'];I=g['properties'].get('ADM0_A3')=='IND'
        for q in (ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]):
            q=np.array(q[0])[:,:2]
            if q[:,0].max()<74 or q[:,0].min()>110 or q[:,1].max()<-4 or q[:,1].min()>28: continue
            t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];u=np.linspace(0,t[-1],max(len(q),int(t[-1]/.02)));q=np.stack([np.interp(u,t,q[:,0]),np.interp(u,t,q[:,1])],1)
            (A_ if I and q[:,0].min()>92 and q[:,1].max()<14.5 else O_).append(q)
    k=4;C=v3(lon[k//2::k,k//2::k],lat[k//2::k,k//2::k]);dA=cKDTree(v3(*np.concatenate(A_).T)).query(C)[0]*6371;dO=cKDTree(v3(*np.concatenate(O_).T)).query(C)[0]*6371
    up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
    Lk=cv2.resize((L&~isl).astype(np.float32),(W//k,H//k),interpolation=cv2.INTER_AREA)>.5
    s_=np.minimum(370.4-dA,(dO-dA)*.5);inn=(s_>0)&~Lk;print('zone km2',round(inn.sum()*(R*k)**2))
    sg=up(s_)/R;ez8=np.where(sg>0,np.clip(up(dA)/370.4*250,0,250),255);ez8=np.where(L&~isl,255,ez8).astype(np.uint8);ezd=np.clip(sg*3+128,0,255);ezd=np.where(L&~isl,0,ezd).astype(np.uint8)
Z=np.zeros((H,W),np.float32);z8=np.zeros((H,W),np.uint8)
for n,a in {'hB.f32':hB.astype(np.float32),'albB.u8':alb,'albK.u8':alb,'low.u8':alb,'MB.f32':MB.astype(np.float32),'HsB.f32':HsB,'hK.f32':Z,'ks.f32':Z-99,'M.f32':Z,'Hs.f32':Z,'PL.f32':Z,'order.f32':Z,'fr.f32':Z,'ind.u8':np.clip(sd(ind>127)*3+128,0,255).astype(np.uint8),'eez.u8':ez8,'eezd.u8':ezd,'rd.u8':z8+255,'rid.u8':z8,'ral.u16':z8.astype(np.uint16)}.items(): a.tofile(f'{D}/{n}')
json.dump(dict(lon=LON,lat=LAT,R=R),open(D+'/geo.json','w'));print(hB.min(),hB.max())
cv2.imwrite(f'out/p_{D}.jpg',cv2.resize(alb[::-1,:,::-1],(1050,1230),interpolation=cv2.INTER_AREA))
