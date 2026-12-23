import numpy as np,cv2,math,json,pyproj
from scipy import ndimage as nd
Z=8;n=2**Z;x0,x1,y0,y1=169,202,91,125
Hm=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32);S=np.zeros(Hm.shape+(3,),np.uint8)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        a=cv2.imread(f'data/t/e_{x}_{y}.png').astype(np.float32);sl=(slice((y-y0)*256,(y-y0+1)*256),slice((x-x0)*256,(x-x0+1)*256))
        Hm[sl]=a[...,2]*256+a[...,1]+a[...,0]/256-32768
        S[sl]=cv2.imread(f'data/t/s_{x}_{y}.jpg')
P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
W,H=3500,4100;X0,Y0=-1750.,-2050.   # km, 1 km cells, row 0 = south
xs=(np.arange(W)+.5+X0)*1000;ys=(np.arange(H)+.5+Y0)*1000
gx,gy=np.meshgrid(xs,ys);lon,lat=P(gx,gy,inverse=True)
u=((lon+180)/360*n-x0)*256-.5
r=np.radians(lat);v=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256-.5
u=u.astype(np.float32);v=v.astype(np.float32);print('uv',u.min(),u.max(),v.min(),v.max(),Hm.shape)
Hb=cv2.GaussianBlur(Hm,(0,0),.8);Sb=cv2.GaussianBlur(S,(0,0),.7)
h=cv2.remap(Hb,u,v,cv2.INTER_CUBIC)/1000.;rgb=cv2.remap(Sb,u,v,cv2.INTER_AREA)[...,::-1]
print('h',h.min(),h.max(),'lat',lat.min(),lat.max(),'lon',lon.min(),lon.max())
np.save('data/lon.npy',lon.astype(np.float32));np.save('data/lat.npy',lat.astype(np.float32))
h.astype(np.float32).tofile('data/h.f32');rgb.astype(np.uint8).tofile('data/rgb.u8')
def ll2px(lo,la): X,Y=P(lo,la);return np.stack([np.asarray(X)/1000-X0-.5,np.asarray(Y)/1000-Y0-.5],-1)
# India (official outline, Natural Earth India view)
g=json.load(open('data/ne_10m_admin_0_countries_ind.geojson'))
I=[f for f in g['features'] if f['properties'].get('ADM0_A3')=='IND' or f['properties'].get('NAME')=='India'];print(len(I),[f['properties']['NAME'] for f in I])
def rings(ge): return [q for p in (ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]) for q in p]
ind=np.zeros((H,W),np.uint8);lin=np.zeros((H,W),np.uint8);SH=4
for f in I:
    pts=[np.round(ll2px(*np.array(q).T[:2])*(1<<SH)).astype(np.int32) for q in rings(f['geometry'])]
    cv2.fillPoly(ind,pts,255,cv2.LINE_AA,SH)
land=np.zeros((H,W),np.uint8)
for f in g['features']:
    b=np.array([p for q in rings(f['geometry']) for p in q])
    if b[:,0].max()<55 or b[:,0].min()>108 or b[:,1].max()<0 or b[:,1].min()>50: continue
    pts=[np.round(ll2px(np.clip(np.array(q).T[0],40,125),np.clip(np.array(q).T[1],-10,60))*(1<<SH)).astype(np.int64).clip(-2**24,2**24).astype(np.int32) for q in rings(f['geometry'])]
    for p in pts: cv2.fillPoly(land,[p],255,cv2.LINE_AA,SH)
din=nd.distance_transform_edt(ind>127);dout=nd.distance_transform_edt(ind<=127);sd=(np.where(ind>127,din-.5,-(dout-.5))).astype(np.float32)
# outline only where it is a land border or coast -> all, used as line
np.clip(sd*3+128,0,255).astype(np.uint8).tofile('data/ind.u8')   # signed km *3
land.tofile('data/land.u8');cv2.imwrite('out/ind.png',np.dstack([ind,land,ind])[::-4,::4])
cv2.imwrite('out/rgb.jpg',rgb[::-3,::3,::-1]);cv2.imwrite('out/h.png',(np.clip(h/8,0,1)[::-3,::3]*255).astype(np.uint8))
