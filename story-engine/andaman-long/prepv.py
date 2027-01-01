import numpy as np,cv2,math,json,pyproj,glob,re
from scipy import ndimage as nd
W,H=3500,4100;D='V';LON,LAT,R=93.858,12.278,.012
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fbm(sc,oc=5,seed=0):
    g=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oc):
        q=g.standard_normal((int(H/sc*2**k)+4,int(W/sc*2**k)+4)).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.55
    return o/math.sqrt(t)
P=pyproj.Proj(proj='laea',lat_0=LAT,lon_0=LON,ellps='WGS84');X0,Y0=-W/2*R,-H/2*R
gx,gy=np.meshgrid(((np.arange(W)+.5)*R+X0)*1000,((np.arange(H)+.5)*R+Y0)*1000);lon,lat=P(gx,gy,inverse=True)
def mos(d,pre,ext,z,fill=0):
    fs=glob.glob(f'{d}/{pre}_*.{ext}');xy=[tuple(map(int,re.findall(r'_(\d+)_(\d+)\.',f)[0])) for f in fs];x0=min(a for a,_ in xy);x1=max(a for a,_ in xy);y0=min(b for _,b in xy);y1=max(b for _,b in xy)
    S=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
    for x,y in xy: S[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=cv2.imread(f'{d}/{pre}_{x}_{y}.{ext}')
    n=2**z;u=((lon+180)/360*n-x0)*256-.5;r=np.radians(lat);v=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5
    return S,u.astype(np.float32),v.astype(np.float32)
el=lambda e:(e[...,2].astype(np.float32)*256+e[...,1]+e[...,0]/256-32768)/1000
S,u,v=mos('V/u','e','png',10);h10=cv2.remap(cv2.GaussianBlur(el(S),(0,0),1.0),u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);h10=cv2.GaussianBlur(h10,(0,0),9)
B='/home/claude/andaman/data/bar/t'
S,u,v=mos(B,'e','png',14);h14=cv2.remap(cv2.GaussianBlur(el(S),(0,0),.8),u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0);ok=(u>0)&(v>0)&(u<S.shape[1]-1)&(v<S.shape[0]-1)
ex=[f.split('.')[-1] for f in glob.glob(B+'/*') if not f.split('/')[-1].startswith('e_')];print(set(ex),set(f.split('/')[-1].split('_')[0] for f in glob.glob(B+'/*')))
pre=[f.split('/')[-1].split('_')[0] for f in glob.glob(B+'/*') if not f.split('/')[-1].startswith('e_')][0]
S,u,v=mos(B,pre,ex[0],14);c=cv2.remap(S,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[...,::-1].astype(np.float32);l=c.mean(2,keepdims=True);c=np.clip(l+(c-l)*1.35,0,255)
L=ok&(h14>.004);lb,n=nd.label(L);sz=nd.sum(L,lb,range(1,n+1));L=lb==1+int(np.argmax(sz));L=nd.binary_fill_holes(L);print('island km2',L.sum()*R*R,'top',h14[L].max(),'floor',h10.min(),h10[::500,::500].round(2))
dd=nd.distance_transform_edt(~L)*R  # km from shore
n1,n2,n3=fbm(330,6,3),fbm(90,5,4),fbm(28,4,9)
cyi,cxi=np.argwhere(L).mean(0);th=np.arctan2(np.arange(H)[:,None]-cyi,np.arange(W)[None]-cxi);rr=np.hypot(np.arange(H)[:,None]-cyi,np.arange(W)[None]-cxi)*R
gul=np.abs(np.sin(th*9+1.3*n1+.5*rr))**.8*ss(0,1.2,dd)*ss(11,3,dd)   # ravines running down the cone
sea=np.minimum(h10,-.004);pull=ss(1.6,0,dd);sea=sea*(1-pull)+np.minimum(-.02-dd*.62,0)*pull    # join the coarse depth grid to the shore
sea=sea+(.10*n1+.045*n2+.016*n3)*ss(.15,1.8,dd)-.13*gul
hs=np.minimum(sea,-.004-.02*np.minimum(1,dd));hl=np.maximum(h14+.004*n3*ss(.0,.1,h14),.006);hB=np.where(L,hl,hs).astype(np.float32);hB=np.where(np.abs(dd-.012)<.02,cv2.GaussianBlur(hB,(0,0),1.5),hB);hB=np.where(L,np.maximum(hB,.006),np.minimum(hB,-.003))
d=-hs;sl=np.hypot(*np.gradient(cv2.GaussianBlur(hs,(0,0),2.5)))/R
st=[(0,(150,120,84)),(.1,(128,98,70)),(.4,(104,78,62)),(.9,(86,66,58)),(1.5,(74,62,62)),(2.0,(60,58,68)),(2.8,(46,48,64))];x=np.array([s[0] for s in st]);sf=np.stack([np.interp(d+.08*n1,x,[s[1][k] for s in st]) for k in range(3)],-1)
sf*=(1+.10*n2+.07*n3)[...,None];rk=ss(.25,.9,sl)[...,None];sf=sf*(1-rk*.5)+np.array([78,62,54.])*rk*.5
al=cv2.GaussianBlur(L.astype(np.float32),(0,0),2.)[...,None];alb=np.clip(c*al*1.08+sf*(1-al),0,255).astype(np.uint8)
sd=np.where(L,nd.distance_transform_edt(L)-.5,-(nd.distance_transform_edt(~L)-.5));Z=np.zeros((H,W),np.float32);z8=np.zeros((H,W),np.uint8)
for n,a in {'hB.f32':hB.astype(np.float32),'albB.u8':alb,'albK.u8':alb,'low.u8':alb,'MB.f32':Z,'HsB.f32':Z,'hK.f32':Z,'ks.f32':Z-99,'M.f32':Z,'Hs.f32':Z,'PL.f32':Z,'order.f32':Z,'fr.f32':Z,'ind.u8':np.clip(sd*3+128,0,255).astype(np.uint8),'eez.u8':z8+255,'eezd.u8':z8,'rd.u8':z8+255,'rid.u8':z8,'ral.u16':z8.astype(np.uint16)}.items(): a.tofile(f'{D}/{n}')
json.dump(dict(lon=LON,lat=LAT,R=R),open(D+'/geo.json','w'));print(hB.min(),hB.max())
cv2.imwrite('out/p_V.jpg',cv2.resize(alb[::-1,:,::-1],(1050,1230),interpolation=cv2.INTER_AREA))
