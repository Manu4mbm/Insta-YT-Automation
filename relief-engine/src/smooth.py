import numpy as np,cv2
W,H=3500,4100
h=np.fromfile('data/h.f32',np.float32).reshape(H,W);land=np.fromfile('data/land.u8',np.uint8).reshape(H,W)
p=np.maximum(h,0);a=cv2.GaussianBlur(p,(0,0),2.1);b=cv2.GaussianBlur(p,(0,0),15);c=cv2.GaussianBlur(p,(0,0),5)
hi=np.clip((b-.5)/1.5,0,1)
o=b+(1.15*(c-b)+.62*(a-c))*(.62*hi+1*(1-hi))
o=np.where(land>=128,np.maximum(o*np.clip(land/255.,0,1),.004),np.minimum(cv2.GaussianBlur(h,(0,0),3),-.002))
o.astype(np.float32).tofile('data/hs.f32');print(o.max())
