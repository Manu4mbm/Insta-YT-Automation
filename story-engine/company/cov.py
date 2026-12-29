import sys;sys.path.insert(0,'src')
from scenes import *
v=key(I,[(0,81.2,25.3,7000,50,0),(1,81.2,25.3,7000,50,0)],0);F.layers('ind',**RD);a=F.render('ind',v,3.,0,1.6,cloud=.1,za=1.5,zt=1.,zc=CR,spec=.6);F.layers('ind',**RZ);b=np.ascontiguousarray(F.render('ind',v,3.,0,1.6,cloud=.1,ova=.95,zt=1.,spec=.6))
p=Paper(2.98,10.88);d=p.dl+165;m=(d<0);out=np.where(m[...,None],a,b).astype(np.uint8);sh=np.clip(1-(d-9)/60,0,1)*(d>0)*.55;out=(out*(1-sh[...,None])).astype(np.uint8);e=np.abs(d)<10;out[e]=(212,232,243);out=np.ascontiguousarray(cv2.GaussianBlur(out,(0,0),.5))
y0=560;out[:y0]=np.where((np.abs(d[:y0])<60)[...,None],np.where(m[:y0][...,None],a[:y0],b[:y0]),out[:y0]) if False else out[:y0]
cv2.imwrite('hi/c1.png',out)
