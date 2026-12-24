import numpy as np,cv2,json,math
from scipy import ndimage as nd
x0,x1,y0,y1=178,207,108,135;W,H=(x1-x0+1)*256,(y1-y0+1)*256;n=256
h=np.zeros((H,W),np.float32);bm=np.zeros((H,W,3),np.uint8)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        a=cv2.imread(f'data/t/e_{x}_{y}.png').astype(np.float32);s=(slice((y-y0)*256,(y-y0+1)*256),slice((x-x0)*256,(x-x0+1)*256));h[s]=a[...,2]*256+a[...,1]+a[...,0]/256-32768;bm[s]=cv2.imread(f'data/t/b_{x}_{y}.jpg')
def px(lo,la): lo=np.asarray(lo,float);la=np.radians(np.clip(np.asarray(la,float),-60,60));return ((lo+180)/360*n-x0)*256,((1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n-y0)*256
g=json.load(open('/home/claude/ne/ne_10m_admin_0_countries_ind.geojson'));land=np.zeros((H,W),np.uint8);india=np.zeros((H,W),np.uint8)
for f in g['features']:
    ge=f['geometry'];ps=ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']];isI=f['properties'].get('ADM0_A3')=='IND'
    for p in ps:
        q=np.array(p[0])[:,:2]
        if q[:,0].max()<66 or q[:,0].min()>116 or q[:,1].max()<-14 or q[:,1].min()>30: continue
        X,Y=px(q[:,0].clip(40,140),q[:,1].clip(-30,50));P=np.int32(np.stack([X,Y],1)*16);cv2.fillPoly(land,[P],255,cv2.LINE_AA,4)
        if isI: cv2.fillPoly(india,[P],255,cv2.LINE_AA,4)
L=land.astype(np.float32)/255;print(h.min(),h.max(),land.mean())
# land height for 3D
hl=np.where(land>100,np.maximum(h,8),0).astype(np.float32);hz=cv2.GaussianBlur(hl,(0,0),1.6)*.55+cv2.GaussianBlur(hl,(0,0),5)*.45;Z=(hz/611.)*13.*np.clip(1.25-hz/9000,.55,1.25)+land.astype(np.float32)/255*2.2;Z=np.where(land>60,Z,0).astype(np.float32)
Z=cv2.GaussianBlur(Z,(0,0),.9)
# hillshade (sun from upper left / north-west like the sprites)
def shade(z,k):
    gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8*k;gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8*k;nn=1/np.sqrt(gx*gx+gy*gy+1);l=np.array((-.55,-.45,.70));l/=np.linalg.norm(l);return ((-gx*l[0]-gy*l[1]+l[2])*nn).clip(0,1)
sh=shade(Z,1.0);sh2=shade(cv2.GaussianBlur(Z,(0,0),7),1.6);ao=1-np.clip((cv2.GaussianBlur(Z,(0,0),14)-Z)/22,0,.45)

d=np.where(land>100,0,np.minimum(h,-3)).astype(np.float32);del h;d=cv2.GaussianBlur(-d,(0,0),3.0);bs=shade(-cv2.GaussianBlur(d,(0,0),4)/70.,1.3)
dist=cv2.distanceTransform((land<128).astype(np.uint8),cv2.DIST_L2,5);din=cv2.distanceTransform((land>=128).astype(np.uint8),cv2.DIST_L2,5);bm=cv2.GaussianBlur(bm,(0,0),1.0);alb=np.zeros((H,W,3),np.uint8)
ks=np.log10([4,25,70,200,1000,3000,6000]);cs=np.array([(196,214,120),(178,186,72),(156,150,46),(128,112,30),(96,74,18),(74,52,14),(56,38,12)],float)/255;green=np.array((58,128,92.))/255;dry=np.array((92,170,205.))/255;rock=np.array((120,142,160.))/255
for y in range(0,H,512):
    s=slice(y,y+512);b=bm[s].astype(np.float32)/255;lum=b.mean(2,keepdims=True);b=np.clip(lum+(b-lum)*1.35,0,1)**.62;el=np.clip(hl[s]/2600,0,1)[...,None]
    dr=np.clip((lum-.20)/.22,0,1);sty=green*(1-dr)+dry*dr;sty=sty*(1-el**.8)+rock*el**.8;lc=(b*.50+sty*.50)*(.42+.62*sh[s][...,None]+.30*sh2[s][...,None])*ao[s][...,None]*1.02
    ld=np.log10(np.clip(d[s],4,6000));sea=np.stack([np.interp(ld,ks,cs[:,i]) for i in range(3)],-1).astype(np.float32)*(.62+.54*bs[s][...,None]);sea+=np.array((.16,.17,.06))*np.exp(-dist[s]/7)[...,None]
    l=L[s][...,None];C=lc*l+sea*(1-l);edge=np.exp(-((din[s]-1.2)/1.6)**2)*(land[s]>=128);C+=np.array((.30,.42,.46))*edge[...,None]*.55;alb[s]=(C.clip(0,1)*255).astype(np.uint8)
cv2.imwrite('out/map.jpg',cv2.resize(alb,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
mask=land;dq=np.clip(dist*4,0,255).astype(np.uint8)
np.dstack([alb,mask]).tofile('data/alb.u8');Z.tofile('data/z.f32');dq.tofile('data/dist.u8');np.save('data/india.npy',india[::4,::4]);print(W,H,Z.max())
# tileable noise: r=waves a, g=waves b, b=cloud fbm
rng=np.random.default_rng(5);N=1024
def til(c,seed):
    r=np.random.default_rng(seed).random((c,c)).astype(np.float32);k=N//c;p=np.pad(r,2,mode='wrap');q=cv2.resize(p,((c+4)*k,(c+4)*k),interpolation=cv2.INTER_CUBIC);return q[2*k:2*k+N,2*k:2*k+N]
w1=sum(til(c,i)*a for i,(c,a) in enumerate([(16,.5),(32,.35),(64,.22),(128,.12)]));w2=sum(til(c,i+9)*a for i,(c,a) in enumerate([(16,.3),(32,.4),(64,.3),(128,.2),(256,.1)]));cl=sum(til(c,i+20)*a for i,(c,a) in enumerate([(4,.55),(8,.42),(16,.26),(32,.16),(64,.09),(128,.05)]))
nz=lambda a:((a-a.min())/(a.max()-a.min()));np.dstack([nz(w1),nz(w2),nz(cl)]).astype(np.float32).tofile('data/noise.f32')
