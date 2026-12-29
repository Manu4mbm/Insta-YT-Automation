import sys;sys.path.insert(0,'src')
from scenes import *
import base;base.ss=lambda *a:0.
F.layers('bay',**BL);v=key(B,[(0,93.2,12.9,1980,39,-30),(1,93.2,12.9,1980,39,-30)],0);a=np.ascontiguousarray(F.render('bay',v,3.,-1700,1.6,cloud=0,dr=.040,spec=.8,line=.8,ghost=.5,lum=1.16))
tag(a,v,B(92.9,12.9),'anl',1.1,110,1.15,dx=-150);tag(a,v,B(93.6,7.6),'nil',1.1,90,1.15,dx=190)
cv2.imwrite('hi/c1.png',a)
