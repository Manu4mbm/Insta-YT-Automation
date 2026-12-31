import numpy as np,cv2,math,json,pyproj,sys
from scipy import ndimage as nd
W,H=3500,4100;G=json.load(open('/home/claude/himalaya/data/ne_10m_admin_0_countries_ind.geojson'))
SUT=[(66.6,24.6),(66.5,25.6),(66.4,27),(66.5,29.5),(66.9,31),(68.5,33.5),(70,34.6),(71.5,35.3),(73.5,35.6),(75.5,35.2),(77.5,34.2),(79.5,32.6),(81.5,30.9),(84,29.6),(87,29.3),(90,29.35),(93,29.2),(95.2,29.9),(96.8,28.6),(97.2,27.5),(96,26.6),(95,25.5),(94.4,24),(93.9,22.5),(93.2,21),(92.4,20.3),(92,15),(90,4.5),(82,3),(75,5),(66,18),(64,22)]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rings(ge): return [q for p in (ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]) for q in p]
def fbm(sc,oc=5,seed=0):
    g=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oc):
        q=g.standard_normal((int(H/sc*2**k)+4,int(W/sc*2**k)+4)).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.55
    return o/math.sqrt(t)
def dens(P):
    o=[]
    for a,b in zip(P,P[1:]+P[:1]): o+=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,12,endpoint=False)]
    return np.array(o)
def masks(P,X0,Y0,R):
    f=lambda lo,la:(lambda x,y:np.stack([(np.asarray(x)/1000-X0)/R-.5,(np.asarray(y)/1000-Y0)/R-.5],-1))(*P(lo,la));SH=4
    fill=lambda m,q:cv2.fillPoly(m,[np.round(np.nan_to_num(q,nan=-9e4,posinf=9e4,neginf=-9e4).clip(-9e4,9e4)*(1<<SH)).astype(np.int32)],255,cv2.LINE_AA,SH)
    land=np.zeros((H,W),np.uint8);ind=land.copy();sub=land.copy()
    for g in G['features']:
        for q in rings(g['geometry']):
            q=np.array(q)[:,:2]
            if q[:,0].max()<12 or q[:,0].min()>142 or q[:,1].max()<-52 or q[:,1].min()>62: continue
            p=f(q[:,0].clip(5,150),q[:,1].clip(-60,70));fill(land,p)
            if g['properties'].get('ADM0_A3')=='IND': fill(ind,p)
    s=dens(SUT);fill(sub,f(s[:,0],s[:,1]));blk=((np.maximum(sub,ind)>127)&(land>127))
    return land,ind,blk
def sdist(m): return np.where(m,nd.distance_transform_edt(m)-.5,-(nd.distance_transform_edt(~m)-.5)).astype(np.float32)
def save(d,**k):
    for n,a in k.items(): a.tofile(f'{d}/{n}')
def mos(d,pre,x0,x1,y0,y1,ext):
    S=None
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            a=cv2.imread(f'{d}/t/{pre}_{x}_{y}.{ext}')
            if S is None: S=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
            S[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    return S
def el(a): a=a.astype(np.float32);return (a[...,2]*256+a[...,1]+a[...,0]/256-32768)/1000
def warp(S,n,x0,y0,lon,lat):
    u=((lon+180)/360*n-x0)*256-.5;r=np.radians(np.clip(lat,-80,80));v=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5
    return cv2.remap(S,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def pop(c,k): l=c.mean(2,keepdims=True);return np.clip(l+(c-l)*k,0,255)
if 'A' in sys.argv:
    R=2.5;X0,Y0=-4375.,-5125.;P=pyproj.Proj(proj='laea',lat_0=4,lon_0=78,ellps='WGS84')
    gx,gy=np.meshgrid(((np.arange(W)+.5)*R+X0)*1000,((np.arange(H)+.5)*R+Y0)*1000);lon,lat=P(gx,gy,inverse=True)
    h=warp(cv2.GaussianBlur(el(mos('A','e',70,113,39,84,'png')),(0,0),.9),128,70,39,lon,lat);c=warp(mos('A','b',70,113,39,84,'jpg'),128,70,39,lon,lat)[...,::-1].astype(np.float32)
    land,ind,blk=masks(P,X0,Y0,R);print('A',h.min(),h.max(),blk.mean())
    ks=sdist(blk);al=(land>127)&~blk;bs=sdist(al)
    deep=-3.1+.35*fbm(160,4,3)
    near=ss(260,120,-ks)*(1)                        # wipe today's shelf round India (cells)
    shelf=-(.03+3.0*ss(0,70,-bs)**1.1);sea=np.where(near>0,np.minimum(h,-.05)*(1-near)+np.maximum(deep,shelf)*near,np.minimum(h,-.02))
    p=np.where(al,np.maximum(h,.006),0).astype(np.float32);b=cv2.GaussianBlur(p,(0,0),7);a=cv2.GaussianBlur(p,(0,0),1.6);hl=np.maximum(b+.95*(a-b),.006)
    hB=np.where(al,hl,cv2.GaussianBlur(sea.astype(np.float32),(0,0),2))
    hi=(cv2.GaussianBlur(np.maximum(h,0),(0,0),4)>1.5)&(lon>70)&(lon<105)&(lat>26)&(lat<39.5);hi=nd.binary_opening(hi,iterations=2)
    MB=cv2.GaussianBlur(hi.astype(np.float32),(0,0),9);HsB=(.35+.22*fbm(120,5,8)).clip(.08,1.1)
    p=np.where(blk,np.maximum(h,.006),0).astype(np.float32);b=cv2.GaussianBlur(p,(0,0),6);a=cv2.GaussianBlur(p,(0,0),1.4);hK=np.where(blk,np.maximum(b+.95*(a-b),.006),0)
    g=(cv2.GaussianBlur(np.maximum(h,0),(0,0),2.5)>.42)&(lat>25.2)&(lon>66)&~((lon<77)&(lat<29));M=cv2.GaussianBlur(cv2.dilate((g&blk).astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),5)*blk
    Hs=(.10+.03*fbm(60,4,5)).clip(.02,.3)
    PB=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84');bx,by=PB(np.clip(lon,40,125),np.clip(lat,-5,60));pb=np.fromfile('B/PLs.f32',np.float32).reshape(H,W)
    PL=cv2.remap(cv2.GaussianBlur(pb,(0,0),1.5),(bx/1000+1750-.5).astype(np.float32),(by/1000+2050-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)*blk
    c=pop(c,1.4)
    rng=np.random.default_rng(4);N=1800;Q=np.stack([rng.uniform(0,W,N*3),rng.uniform(0,H,N*3)],1);from scipy.spatial import cKDTree
    yy,xx=np.mgrid[0:H:2,0:W:2];_,ix=cKDTree(Q).query(np.stack([xx.ravel(),yy.ravel()],1),workers=2)
    od=.70*np.clip((lon[::2,::2]-68)/29,0,1)+.30*rng.random(N*3)[ix].reshape(xx.shape);od=cv2.resize(od.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)
    lowc=np.clip(np.array([96,104,58.])*(1+.12*fbm(200,5,5)[...,None]+.10*fbm(40,4,6)[...,None]),0,255)
    z=np.zeros((H,W),np.uint8)
    save('A',**{'hB.f32':hB.astype(np.float32),'albB.u8':c.astype(np.uint8),'MB.f32':MB.astype(np.float32),'HsB.f32':HsB.astype(np.float32),'hK.f32':hK.astype(np.float32),'ks.f32':ks,'albK.u8':c.astype(np.uint8),'M.f32':M.astype(np.float32),'Hs.f32':Hs.astype(np.float32),'PL.f32':PL.astype(np.float32),'order.f32':cv2.GaussianBlur(od,(0,0),1.2),'low.u8':lowc.astype(np.uint8),'ind.u8':np.clip(sdist(ind>127)*3+128,0,255).astype(np.uint8),'rd.u8':z+255,'rid.u8':z,'ral.u16':z.astype(np.uint16)})
    q=lambda a:cv2.resize(a[::-4,::4].astype(np.float32),(700,820));col=lambda a:np.dstack([q(a)]*3)
    cv2.imwrite('out/pA.jpg',np.hstack([q(c)[...,::-1],col(np.clip(hB*60+128,0,255)),col(blk*255.),col(np.clip(hK*90,0,255)),col(M*255),col(PL*255),col(MB*255)]))
if 'B' in sys.argv:
    D='/home/claude/himalaya/data/';R=1.;X0,Y0=-1750.,-2050.;P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
    rf=lambda n,t:np.fromfile(D+n,t).reshape(H,W);lon=np.load(D+'lon.npy');lat=np.load(D+'lat.npy')
    land,ind,blk=masks(P,X0,Y0,R);hs=rf('hs.f32',np.float32);A=rf('A.f32',np.float32);M=rf('M.u8',np.uint8)/255.
    ks=sdist(blk);print('B',blk.mean(),A.max())
    M=np.where(blk,M,0);h0=rf('h.f32',np.float32)
    ridge=((lat<28.8)&(lon>74)&(lon<77.4)&(lat>24))*1.;ridge=cv2.GaussianBlur(ridge.astype(np.float32),(0,0),12)
    thar=cv2.GaussianBlur(((lat<28.5)&(lon<74.5)&(lon>69.8)&(lat>23)).astype(np.float32),(0,0),25)
    PL=np.clip(cv2.GaussianBlur(np.maximum(ss(.10,.55,A),ss(.25,.7,M)),(0,0),7)-ridge*1.0-.85*thar,0,1)*blk
    u=cv2.GaussianBlur(PL.astype(np.float32),(0,0),58)/np.maximum(.25,cv2.GaussianBlur(blk.astype(np.float32),(0,0),58))+.13*fbm(210,6,21);PL=ss(.44,.60,u);PL=np.maximum(PL,ss(.3,.8,M));i7=nd.distance_transform_edt(~(ks>7),return_distances=False,return_indices=True);PL=PL[i7[0],i7[1]];PL=cv2.GaussianBlur(PL.astype(np.float32),(0,0),4);PL.astype(np.float32).tofile('B/PLs.f32')
    core=(M>.5);dh=nd.distance_transform_edt(~core);dp=nd.distance_transform_edt(PL>.35);fr=dh/(dh+dp+1.);fr=np.where(core,0,fr).astype(np.float32);fr=fr[i7[0],i7[1]];fr=np.clip(cv2.GaussianBlur(fr,(0,0),7)+.05*fbm(90,4,22),0,1)
    ii=i7;FX=fr[ii[0],ii[1]].astype(np.float32);FX.tofile('B/fr.f32')
    save('B',**{'hB.f32':(-3.0+.3*fbm(300,4,3)).astype(np.float32),'albB.u8':np.zeros((H,W,3),np.uint8),'MB.f32':np.zeros((H,W),np.float32),'HsB.f32':np.zeros((H,W),np.float32),'hK.f32':np.where(blk,np.maximum(hs,.004),0).astype(np.float32),'ks.f32':ks,'albK.u8':pop(rf('alb.u8',np.uint8).reshape(-1)[:0].reshape(0,1,3) if 0 else np.fromfile(D+'alb.u8',np.uint8).reshape(H,W,3).astype(np.float32),1.25).astype(np.uint8),'M.f32':M.astype(np.float32),'Hs.f32':np.full((H,W),.10,np.float32),'PL.f32':PL.astype(np.float32),'order.f32':(rf('order.u16',np.uint16)/65535.).astype(np.float32),'low.u8':np.fromfile(D+'low.u8',np.uint8).reshape(H,W,3),'ind.u8':rf('ind.u8',np.uint8),'rd.u8':rf('rd.u8',np.uint8),'rid.u8':rf('rid.u8',np.uint8),'ral.u16':rf('ral.u16',np.uint16)})
    q=lambda a:cv2.resize(a[::-4,::4].astype(np.float32),(700,820));col=lambda a:np.dstack([q(a)]*3)
    cv2.imwrite('out/pB.jpg',np.hstack([col(blk*255.),col(M*255),col(PL*255),col(np.clip(ks/2+128,0,255))]))
if 'E' in sys.argv:
    R=.035;X0,Y0=-61.25,-71.75;P=pyproj.Proj(proj='laea',lat_0=27.97,lon_0=86.93,ellps='WGS84')
    gx,gy=np.meshgrid(((np.arange(W)+.5)*R+X0)*1000,((np.arange(H)+.5)*R+Y0)*1000);lon,lat=P(gx,gy,inverse=True)
    h=warp(cv2.GaussianBlur(el(mos('E','e',1514,1523,853,863,'png')),(0,0),.7),2048,1514,853,lon,lat);c=warp(mos('E','s',1514,1523,853,863,'jpg'),2048,1514,853,lon,lat)[...,::-1].astype(np.float32)
    i=np.unravel_index(h.argmax(),h.shape);print('E',h.min(),h.max(),lon[i],lat[i],(i[1]-1750)/100,(i[0]-2050)/100);h=cv2.GaussianBlur(h,(0,0),3.0)
    gy_,gx_=np.gradient(h,R);sl=np.hypot(gx_,gy_);rid_=1-np.abs(fbm(70,5,40));h=h+(.045*ss(.3,1.2,sl)*(rid_-.4)+.012*fbm(14,3,41)).astype(np.float32);n1=fbm(90,6,31);n2=fbm(18,4,32);cv=cv2.GaussianBlur(h,(0,0),9)-h
    big=cv2.GaussianBlur(h,(0,0),26);gb,ga=np.gradient(big,R);s2=np.hypot(ga,gb);cv=np.clip((cv2.GaussianBlur(h,(0,0),7)-h)*16,-1,1)
    snow=ss(.30,.70,ss(1.15,.62,.55*sl+.55*s2+.05*n2)+.42*cv+.05*n2)*ss(4.9,5.7,h+.18*n1)
    st=(.5+.5*np.sin(h*30+n1*3.5))[...,None];rock=np.array([92,82,76.])*(.80+.16*st)*(1+.13*n2[...,None]);yb=np.exp(-((h-8.25-.03*n1)/.10)**2)[...,None];rock=rock*(1-.6*yb)+np.array([196,158,92.])*.6*yb
    grass=np.array([92,98,62.])*(1+.12*n2[...,None]);g=ss(4.6,3.6,h+.2*n1)[...,None];c=rock*(1-g)+grass*g;c=c*(1-snow[...,None])+np.array([196,206,220.])*snow[...,None];c=np.clip(c,0,255)
    z=np.zeros((H,W),np.uint8);f=np.zeros((H,W),np.float32)
    save('E',**{'hB.f32':h.astype(np.float32),'albB.u8':c.astype(np.uint8),'MB.f32':f,'HsB.f32':f,'hK.f32':f,'ks.f32':f-9e3,'albK.u8':np.zeros((H,W,3),np.uint8),'M.f32':f,'Hs.f32':f,'PL.f32':f,'order.f32':f,'low.u8':np.zeros((H,W,3),np.uint8),'ind.u8':z,'rd.u8':z+255,'rid.u8':z,'ral.u16':z.astype(np.uint16)})
    cv2.imwrite('out/pE.jpg',np.hstack([cv2.resize(c[::-1,:,::-1].astype(np.uint8),(700,820)),cv2.cvtColor(cv2.resize((np.clip(h/8.9,0,1)*255).astype(np.uint8)[::-1],(700,820)),cv2.COLOR_GRAY2BGR)]))
