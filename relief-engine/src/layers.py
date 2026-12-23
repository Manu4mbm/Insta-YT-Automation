import numpy as np,cv2,math
from scipy import ndimage as nd
rng=np.random.default_rng(7)
W,H=3500,4100
n=2**8;x0,x1,y0,y1=169,202,91,125
lon=np.load('data/lon.npy');lat=np.load('data/lat.npy');h=np.fromfile('data/h.f32',np.float32).reshape(H,W)
S=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
for x in range(x0,x1+1):
    for y in range(y0,y1+1): S[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=cv2.imread(f'data/t/b_{x}_{y}.jpg')
u=(((lon+180)/360*n-x0)*256-.5).astype(np.float32);r=np.radians(lat);v=(((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5).astype(np.float32)
bm=cv2.remap(cv2.GaussianBlur(S,(0,0),.7),u,v,cv2.INTER_CUBIC)[...,::-1].astype(np.float32)
s2=np.fromfile('data/rgb.u8',np.uint8).reshape(H,W,3).astype(np.float32)
l2=s2.mean(2)+12;hf=np.clip(l2/cv2.GaussianBlur(l2,(0,0),6),.6,1.6)
land=np.fromfile('data/land.u8',np.uint8).reshape(H,W)
hf=np.where(land>127,hf,1)[...,None]
alb=np.clip(bm*(1+.75*(hf-1)),0,255)
def fbm(sc,oc=5,seed=0):
    g=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oc):
        q=g.standard_normal((int(H/sc*2**k)+4,int(W/sc*2**k)+4)).astype(np.float32);o+=a*cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.55
    return o/math.sqrt(t)
# sink mask: high ground joined to Tibet
hs=cv2.GaussianBlur(h,(0,0),7);hi=(hs>.42)&(lon>67.5)&(lat>24.5)&~((lat<27.2)&(lon>93.2))&~((lat<29.5)&(lon<70.8))&~((lon<76.8)&(lat<27))
lab,_=nd.label(hi);t=lab[np.argmin((lat-32)**2+(lon-88)**2)//W,np.argmin((lat-32)**2+(lon-88)**2)%W];core=lab==t
core=nd.binary_fill_holes(core)
d=nd.distance_transform_edt(~core).astype(np.float32);M=np.clip(1-d/28,0,1);M=M*M*(3-2*M)
wf=np.clip((lon-67.5)/3.5,0,1);M=(M*wf).astype(np.float32)
far=np.clip((43-lat)/2.5,0,1);M*=far.astype(np.float32)
M=cv2.GaussianBlur(M,(0,0),4)
# target surface once sunk
k=np.clip((lat-26)/14,0,1);Hs=.12+.75*k+.05*fbm(260,5,1)*(.3+k)
Hs=np.clip(Hs,.05,1.4).astype(np.float32)
# voronoi order, west to east along the arc
N=1500;P=np.stack([rng.uniform(0,W,N),rng.uniform(0,H,N)],1)
from scipy.spatial import cKDTree
wx=fbm(120,3,2)*9;wy=fbm(120,3,3)*9
yy,xx=np.mgrid[0:H:2,0:W:2]
_,idx=cKDTree(P).query(np.stack([(xx+wx[::2,::2]).ravel(),(yy+wy[::2,::2]).ravel()],1),workers=2);idx=idx.reshape(xx.shape)
ang=np.clip((lon[::2,::2]-68)/(99-68),0,1)
order=.72*ang+.28*rng.random(N)[idx]
order=cv2.resize(order.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST);order=cv2.GaussianBlur(order,(0,0),1.6)
# front distance F (km, + north) and alluvium A (km)
south=(~core)&((lat<35.5)&(lon>71)|(lat<33)); south&=~((lat>30)&(lon>97)); south&=~((lat>28.5)&(lon>96.5))
Fp=nd.distance_transform_edt(~south);Fn=nd.distance_transform_edt(~core);F=np.where(core,Fp,-Fn).astype(np.float32)
pen=(cv2.GaussianBlur(h,(0,0),6)>.24)&(lat<28.6)&(lon<93)&~core
lb,_=nd.label(pen);sz=nd.sum(pen,lb,np.arange(_+1));pen=np.isin(lb,np.nonzero(sz>20000)[0])&pen
pen|=(lat<21.4)|((lon<72.5)&(lat<24.0)&False)
dp=nd.distance_transform_edt(~pen);dc=nd.distance_transform_edt(~core)
A=np.where(core|pen,0,2.2*(dp/(dp+dc+1))**.8).astype(np.float32);A=np.maximum(A,np.where(core,1.9*np.clip(1-Fp/60,0,1),0));A=cv2.GaussianBlur(A,(0,0),6)
A*=np.clip((lon-66)/2,0,1)*np.clip((lat-21)/1.5,0,1)
# colours
lum=alb.mean(2,keepdims=True)
sea=(land<128)
f1=fbm(420,6,5)[...,None];f2=fbm(60,4,6)[...,None];kk=np.clip((lat-27.5)/9,0,1)[...,None]
g=np.array([92,104,58.]);t=np.array([176,150,104.]);dk=np.array([120,116,70.])
low=(g*(1-kk)+t*kk)*(1+.10*f1+.07*f2)+(dk-g)*np.clip(f1*.4,0,.6)*(1-kk)
low=np.clip(low,0,255)
M8=(np.clip(M,0,1)*255).round().astype(np.uint8)
np.clip(alb,0,255).astype(np.uint8).tofile('data/alb.u8');low.astype(np.uint8).tofile('data/low.u8')
M8.tofile('data/M.u8');(np.clip(order,0,1)*65535).astype(np.uint16).tofile('data/order.u16');Hs.tofile('data/Hs.f32')
F.astype(np.float32).tofile('data/F.f32');A.astype(np.float32).tofile('data/A.f32')
(np.clip(fbm(24,5,9)*.22+.5,0,1)*255).astype(np.uint8).tofile('data/nz.u8')
z=lambda a:cv2.resize(a[::-4,::4].astype(np.float32),(700,820))
col=lambda a:np.dstack([z(a)]*3)
cv2.imwrite('out/p2.jpg',np.vstack([np.hstack([z(alb)[...,::-1],z(low)[...,::-1]]),np.hstack([col(M*255),col(order*255)]),np.hstack([col(A*110),col(np.clip(F/8+128,0,255))])]))
