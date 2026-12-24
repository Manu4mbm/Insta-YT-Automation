import sys,time;sys.path.insert(0,'src')
from scenes import *
# usage: still.py out.jpg scene:t,t,t scene:t...
O=[];sc=float(sys.argv[2])
for a in sys.argv[3:]:
    n,ts=a.split(':');t0=time.time();S=ALL[n]();t1=time.time()
    for t in ts.split(','): O.append(cv2.resize(S.frame(float(t)),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA))
    print(n,'prep',round(t1-t0,1),'frame',round((time.time()-t1)/len(ts.split(',')),2),flush=True)
k=int(np.ceil(2500/O[0].shape[1])) if len(O)*O[0].shape[1]>2500 else len(O);k=max(1,min(k,int(2500//O[0].shape[1])))
while len(O)%k: O.append(np.zeros_like(O[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+k]) for i in range(0,len(O),k)]),[1,90])
