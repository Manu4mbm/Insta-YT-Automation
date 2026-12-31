# peninsular India on a 500 m grid: 1750 x 2050 km, one unit = 50 km
import numpy as np,cv2,math,json,pyproj
from scipy import ndimage as nd
P=pyproj.Proj(proj='lcc',lat_1=9,lat_2=21,lat_0=15.2,lon_0=76.6,ellps='WGS84')
W,H=3500,4100;X0,Y0=-875.,-1025.;RES=.5
n9=512;x0,x1,y0,y1=347,380,218,249
Hm=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32);S=np.zeros(Hm.shape+(3,),np.uint8)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        a=cv2.imread(f'data/t/e_{x}_{y}.png').astype(np.float32);sl=(slice((y-y0)*256,(y-y0+1)*256),slice((x-x0)*256,(x-x0+1)*256))
        Hm[sl]=a[...,2]*256+a[...,1]+a[...,0]/256-32768;S[sl]=cv2.imread(f'data/t/s_{x}_{y}.jpg')
xs=((np.arange(W)+.5)*RES+X0)*1000;ys=((np.arange(H)+.5)*RES+Y0)*1000
gx,gy=np.meshgrid(xs,ys);lon,lat=P(gx,gy,inverse=True)
def uv(n,x0,y0):
    u=((lon+180)/360*n-x0)*256-.5;r=np.radians(lat);v=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5;return u.astype(np.float32),v.astype(np.float32)
u,v=uv(512,x0,y0);print('uv',u.min(),u.max(),v.min(),v.max(),Hm.shape,'lat',lat.min(),lat.max(),'lon',lon.min(),lon.max())
h=cv2.remap(cv2.GaussianBlur(Hm,(0,0),.8),u,v,cv2.INTER_CUBIC)/1000.
s2=cv2.remap(cv2.GaussianBlur(S,(0,0),.8),u,v,cv2.INTER_CUBIC)[...,::-1]
bx0,bx1,by0,by1=173,190,109,124
B=np.zeros(((by1-by0+1)*256,(bx1-bx0+1)*256,3),np.uint8)
for x in range(bx0,bx1+1):
    for y in range(by0,by1+1): B[(y-by0)*256:(y-by0+1)*256,(x-bx0)*256:(x-bx0+1)*256]=cv2.imread(f'data/t/b_{x}_{y}.jpg')
u,v=uv(256,bx0,by0);bm=cv2.remap(cv2.GaussianBlur(B,(0,0),.7),u,v,cv2.INTER_CUBIC)[...,::-1]
np.save('data/lon.npy',lon.astype(np.float32));np.save('data/lat.npy',lat.astype(np.float32));h.astype(np.float32).tofile('data/h.f32')
s2.astype(np.uint8).tofile('data/s2.u8');bm.astype(np.uint8).tofile('data/bm.u8')
def ll2px(lo,la): X,Y=P(lo,la);return np.stack([(np.asarray(X)/1000-X0)/RES-.5,(np.asarray(Y)/1000-Y0)/RES-.5],-1)
g=json.load(open('data/ne_10m_admin_0_countries_ind.geojson'))
I=[f for f in g['features'] if f['properties'].get('ADM0_A3')=='IND' or f['properties'].get('NAME')=='India']
def rings(ge): return [q for p in (ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]) for q in p]
ind=np.zeros((H,W),np.uint8);SH=4
for f in I: cv2.fillPoly(ind,[np.round(ll2px(*np.array(q).T[:2])*(1<<SH)).astype(np.int32) for q in rings(f['geometry'])],255,cv2.LINE_AA,SH)
land=np.zeros((H,W),np.uint8)
for f in g['features']:
    b=np.array([p for q in rings(f['geometry']) for p in q])
    if b[:,0].max()<55 or b[:,0].min()>100 or b[:,1].max()<0 or b[:,1].min()>45: continue
    for q in rings(f['geometry']):
        q=np.array(q);cv2.fillPoly(land,[np.round(ll2px(np.clip(q[:,0],40,115),np.clip(q[:,1],-10,50))*(1<<SH)).astype(np.int64).clip(-2**24,2**24).astype(np.int32)],255,cv2.LINE_AA,SH)
din=nd.distance_transform_edt(ind>127);dout=nd.distance_transform_edt(ind<=127);sd=np.where(ind>127,din-.5,-(dout-.5)).astype(np.float32)
np.clip(sd*3+128,0,255).astype(np.uint8).tofile('data/ind.u8');land.tofile('data/land.u8')
z=lambda a:cv2.resize(a[::-4,::4],(700,820))
cv2.imwrite('out/p.jpg',np.hstack([z(bm[...,::-1].copy()),z(s2[...,::-1].copy()),cv2.cvtColor((np.clip(z(h)/2.2,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR),np.dstack([z(ind),z(land),z(ind)])]))
