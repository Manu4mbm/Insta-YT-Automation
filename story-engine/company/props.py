import cv2,numpy as np
def key(n,c):
    a=cv2.imread(f'img/{n}.png')[...,:3].astype(np.float32);b,g,r=a[...,0],a[...,1],a[...,2]
    k=(b-np.maximum(g,r)) if c=='b' else (g-np.maximum(b,r));al=1-np.clip((k-18)/70,0,1);o=a.copy();lim=np.maximum(g,r) if c=='b' else np.maximum(b,r);j=0 if c=='b' else 1;o[...,j]=np.minimum(o[...,j],lim+6)
    al=cv2.GaussianBlur(al,(0,0),.7);y,x=np.where(al>.05);s=np.dstack([o,al*255]).clip(0,255).astype(np.uint8)[y.min():y.max()+1,x.min():x.max()+1];cv2.imwrite(f'hi/{n}.png',s);print(n,s.shape);return s
S=[key('ship','g'),key('cric','b'),key('chai','b'),key('train','b')]
a=cv2.imread('img/paper.png');cv2.imwrite('hi/paper.png',cv2.resize(a,(1240,2204),interpolation=cv2.INTER_CUBIC))
# a plain red wax seal with a ring pattern
n=420;y,x=np.mgrid[-n//2:n//2,-n//2:n//2].astype(np.float32);t=np.arctan2(y,x);R=np.hypot(x,y);rg=np.random.default_rng(2);ed=178+9*np.sin(t*3+1)+7*np.sin(t*5+2)+5*np.sin(t*9)+3*np.sin(t*17)
al=np.clip((ed-R)/2.5+.5,0,1);h=np.clip((ed-R)/26,0,1)**.5*14;h-=9*np.exp(-((R-128)/7)**2);h+=6*np.exp(-((R-112)/6)**2);h+=5*np.clip(np.cos(t*8)*1.6,-1,1)*np.exp(-((R-58)/26)**2);h+=7*np.exp(-(R/18)**2);h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.6)+cv2.GaussianBlur(rg.standard_normal((n,n)).astype(np.float32),(0,0),7)*9
gx=cv2.Sobel(h,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1)/8;nz=1/np.sqrt(gx*gx*5+gy*gy*5+1);l=np.array((-.55,-.62,.56));d=np.clip((-gx*2.2*l[0]-gy*2.2*l[1]+l[2])*nz,0,1.6);sp=np.clip(d-.86,0,1)**1.5*3.2;c=np.stack([30*d+150*sp,24*d+160*sp,205*d+90*sp],-1)
cv2.imwrite('hi/seal.png',np.dstack([c,al*255]).clip(0,255).astype(np.uint8))
o=np.full((560,2300,3),(90,60,40),np.uint8);X=10
for s in S+[cv2.imread('hi/seal.png',-1)]:
    f=min(500/s.shape[0],560/s.shape[1]);q=cv2.resize(s,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);m=q[...,3:]/255.;o[20:20+q.shape[0],X:X+q.shape[1]]=(o[20:20+q.shape[0],X:X+q.shape[1]]*(1-m)+q[...,:3]*m).astype(np.uint8);X+=q.shape[1]+20
cv2.imwrite('out/i.jpg',o)
