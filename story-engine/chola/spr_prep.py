import cv2,numpy as np,onnxruntime as ort
seg=ort.InferenceSession('models/isnet.onnx',providers=['CPUExecutionProvider'])
for n in 's_ship s_fort s_temple s_palace s_junk'.split():
    im=cv2.imread(f'img/{n}.png').astype(np.float32);H,W=im.shape[:2]
    x=im[:,:,::-1]/255;q=seg.run(None,{seg.get_inputs()[0].name:(cv2.resize(x,(1024,1024))-.5).transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();q=(q-q.min())/(q.max()-q.min());q=cv2.resize(q,(W,H))
    y,z=np.mgrid[0:H,0:W].astype(np.float32);y/=H;z/=W;A=np.stack([np.ones_like(y),y,z,y*y,z*z,y*z],-1);b=(q<.03);b[60:-60,60:-60]&=cv2.erode(b.astype(np.uint8),np.ones((25,25)))[60:-60,60:-60]>0
    bg=np.stack([(A@np.linalg.lstsq(A[b][::50],im[...,c][b][::50],rcond=None)[0]) for c in range(3)],-1);d=np.abs(im-bg).max(2);sat=im.max(2)-im.min(2)
    a=np.clip((d-9)/26,0,1);inn=np.clip((q-.55)/.35,0,1);core=cv2.erode(inn,np.ones((3,3)));a=np.maximum(a,core);a*=(cv2.dilate((q>.04).astype(np.uint8),np.ones((9,9)))>0);a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.6)
    f=(im-bg*(1-a[...,None]))/np.maximum(a[...,None],.12);f=np.where(a[...,None]>.12,f,im).clip(0,255);ys,xs=np.where(a>.1);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    o=np.dstack([f,a*255])[y0:y1,x0:x1].astype(np.uint8);cv2.imwrite(f'data/{n}.png',o);print(n,o.shape)
S=[]
for n in 's_ship s_fort s_temple s_palace s_junk'.split():
    o=cv2.imread(f'data/{n}.png',-1);k=500/max(o.shape[:2]);o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);c=np.zeros((500,500,3),np.float32);c[:]=(120,90,20);h,w=o.shape[:2];a=o[:,:,3:]/255.;c[:h,:w]=c[:h,:w]*(1-a)+o[:,:,:3]*a;S.append(c)
cv2.imwrite('out/c.jpg',np.hstack(S))
