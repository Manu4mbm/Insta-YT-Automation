import numpy as np,cv2,math
from scipy import ndimage as nd
from scipy.spatial import cKDTree
rng=np.random.default_rng(11);W,H=3500,4100
lon=np.load('data/lon.npy');lat=np.load('data/lat.npy');h=np.fromfile('data/h.f32',np.float32).reshape(H,W)
bm=np.fromfile('data/bm.u8',np.uint8).reshape(H,W,3).astype(np.float32);s2=np.fromfile('data/s2.u8',np.uint8).reshape(H,W,3).astype(np.float32)
land=np.fromfile('data/land.u8',np.uint8).reshape(H,W);ind=(np.fromfile('data/ind.u8',np.uint8).reshape(H,W).astype(np.float32)-128)/3
def fbm(sc,oc=5,seed=0):
    g=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oc):
        q=g.standard_normal((int(H/sc*2**k)+4,int(W/sc*2**k)+4)).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.55
    return o/math.sqrt(t)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# colour: Blue Marble hue with Sentinel detail, greens and dry lands pushed apart
l2=s2.mean(2)+12;hf=np.clip(l2/cv2.GaussianBlur(l2,(0,0),14),.55,1.7);hf=np.where(land>127,hf,1)[...,None]
alb=np.clip((bm*.72+s2*.28)*(1+.85*(hf-1)),0,255)
lu=alb.mean(2,keepdims=True);alb=np.clip(lu+(alb-lu)*1.35,0,255)
# coast distance (km) measured from the Indian west coast
crest_lat=np.array([8.2,9,10,10.5,10.9,11.3,12,13,14,15,16,17,18,19,20,21,21.6]);crest_lon=np.array([77.35,77.2,77.1,76.75,76.6,76.5,75.7,75.15,74.75,74.25,73.95,73.75,73.55,73.6,73.75,74.0,74.0])
cl=np.interp(lat,crest_lat,crest_lon);dk=(lon-cl)*111*np.cos(np.radians(lat))  # km east (+) of the crest
# sink mask: from the coast to ~95 km east of the crest, full at the wall, fading into the plateau
M=ss(-70,-22,dk)*ss(150,28,dk)
s_wide=ss(9.6,10.6,lat)*0+1
M*=ss(7.9,8.35,lat)*ss(21.9,21.0,lat)
hills=ss(.0,.10,cv2.GaussianBlur(h,(0,0),10));M*=(land>127)
M=cv2.GaussianBlur((M*np.maximum(hills,.35)).astype(np.float32),(0,0),6)
# what is left once it is gone: a gentle rise from the shore to the plateau
hp=np.where(land>127,np.maximum(h,0),0).astype(np.float32);b=cv2.GaussianBlur(hp,(0,0),60)
far=np.clip((dk+60)/190,0,1);Hs=(.03+.44*far**1.2*ss(8,13,lat)+.10*far*(1-ss(8,13,lat)))+.018*fbm(160,5,1);Hs=np.minimum(Hs,hp*.6+.10+.32*far);Hs=np.clip(Hs,.012,.7).astype(np.float32)
# collapse order: south to north so the camera sees a wave run along the coast
N=5200;P=np.stack([rng.uniform(0,W,N),rng.uniform(0,H,N)],1);wx=fbm(90,3,2)*8;wy=fbm(90,3,3)*8
yy,xx=np.mgrid[0:H:2,0:W:2];_,idx=cKDTree(P).query(np.stack([(xx+wx[::2,::2]).ravel(),(yy+wy[::2,::2]).ravel()],1),workers=2);idx=idx.reshape(xx.shape)
order=.74*np.clip((lat[::2,::2]-8)/13.5,0,1)+.26*rng.random(N)[idx];order=cv2.GaussianBlur(cv2.resize(order.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST),(0,0),1.6)
# colour once sunk: coastal plain drying to deccan brown
f1=fbm(300,6,5)[...,None];f2=fbm(45,4,6)[...,None];t=np.clip((dk+40)/120,0,1)[...,None]
low=np.clip((np.array([98,96,56.])*(1-t)+np.array([116,92,62.])*t)*(1+.12*f1+.10*f2),0,255)
np.clip(alb,0,255).astype(np.uint8).tofile('data/alb.u8');low.astype(np.uint8).tofile('data/low.u8')
(np.clip(M,0,1)*255).round().astype(np.uint8).tofile('data/M.u8');(np.clip(order,0,1)*65535).astype(np.uint16).tofile('data/order.u16');Hs.tofile('data/Hs.f32')
dk.astype(np.float32).tofile('data/F0.f32');np.zeros((H,W),np.float32).tofile('data/F.f32');np.zeros((H,W),np.float32).tofile('data/A.f32');np.zeros((H,W),np.float32).tofile('data/Ab.f32')
(np.clip(fbm(24,5,9)*.22+.5,0,1)*255).astype(np.uint8).tofile('data/nz.u8')
# relief, kept crisp but without needles
p=np.where(hp>1.05,1.05+(hp-1.05)*.55,hp).astype(np.float32);a=cv2.GaussianBlur(p,(0,0),3.6);bb=cv2.GaussianBlur(p,(0,0),18);c=cv2.GaussianBlur(p,(0,0),8)
o=bb+1.2*(c-bb)+.70*(a-c)
o=np.where(land>=128,np.maximum(o*np.clip(land/255.,0,1),.004),np.minimum(cv2.GaussianBlur(h,(0,0),3),-.002));o.astype(np.float32).tofile('data/hs.f32');print('max',o.max())
z=lambda a:cv2.resize(a[::-4,::4].astype(np.float32),(700,820));col=lambda a:np.dstack([z(a)]*3)
cv2.imwrite('out/p2.jpg',np.hstack([z(alb)[...,::-1],z(low)[...,::-1],col(M*255),col(order*255),col(Hs*350),col(np.clip(dk/3+128,0,255))]))
