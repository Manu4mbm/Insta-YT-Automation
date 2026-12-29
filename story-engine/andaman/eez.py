# islands' own sea zone: within 200 nautical miles and nearer to the islands than to any other land (simple median line)
import numpy as np,cv2,json,sys;sys.path.insert(0,'src')
from dem import ext,pxf,G
from scipy.spatial import cKDTree
z,x0,x1,y0,y1=ext['bay'];W,H=(x1-x0+1)*256,(y1-y0+1)*256;px=pxf('bay');isl=np.zeros((H,W),np.uint8);oth=isl.copy()
for f in G['features']:
    ge=f['geometry'];I=f['properties'].get('ADM0_A3')=='IND'
    for p in(ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]):
        q=np.array(p[0])[:,:2]
        if q[:,0].max()<74 or q[:,0].min()>110 or q[:,1].max()<-4 or q[:,1].min()>28: continue
        X,Y=px(q[:,0].clip(60,125),q[:,1].clip(-15,45));P=np.int32(np.stack([X,Y],1)*16);m=isl if I and q[:,0].min()>92 and q[:,1].max()<14.5 else oth;cv2.fillPoly(m,[P],255,cv2.LINE_AA,4)
print('island px',(isl>127).sum());k=4;gy,gx=np.mgrid[0:H//k,0:W//k];n=2**z
def ll(x,y): return ((x*k+k/2)/256+x0)/n*360-180,np.degrees(np.arctan(np.sinh(np.pi*(1-2*((y*k+k/2)/256+y0)/n))))
def v(lo,la): a,b=np.radians(lo),np.radians(la);return np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)
def pts(m): m=cv2.resize(m,(W//k,H//k),interpolation=cv2.INTER_AREA);e=(m>8)&(cv2.erode((m>8).astype(np.uint8),np.ones((3,3)))==0);y,x=np.nonzero(e);return v(*ll(x,y))
lo,la=ll(gx,gy);C=v(lo,la);dA=cKDTree(pts(isl)).query(C)[0]*6371;dO=cKDTree(pts(oth)).query(C)[0]*6371
sea=(cv2.resize(cv2.max(isl,oth),(W//k,H//k),interpolation=cv2.INTER_AREA)<40)|(cv2.resize(isl,(W//k,H//k),interpolation=cv2.INTER_AREA)>0);inn=(dA<=370.4)&(dA<dO)&sea
cell=(360/n/256*k*111.32)**2*np.cos(np.radians(la))**2;print('area km2',round(float((cell*inn).sum())))
a=np.where(inn,np.clip(dA/370.4*250,0,250),255).astype(np.float32);b=cv2.resize(np.where(inn,dA/370.4*250,260).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR);b=np.where(b>=252,255,b);b.clip(0,255).astype(np.uint8).tofile('data/bay/eez.u8')
cv2.GaussianBlur(cv2.dilate(isl,np.ones((7,7))),(0,0),2.).tofile('data/bay/vm.u8')
raw=np.fromfile('data/bay/h.f32',np.float32).reshape(H,W)
for lo_,la_ in((92.8,12.2),(90.0,12.2),(91.5,12.2),(93.8,12.9),(95.2,11.0),(91.7,10.5),(92.2,8.5)): X,Y=map(int,px(lo_,la_));print(lo_,la_,round(float(raw[Y,X])))
