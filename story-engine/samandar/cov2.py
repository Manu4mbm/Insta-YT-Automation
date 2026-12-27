import sys;sys.path.insert(0,'src')
from scenes import *
import scenes;scenes.ss=lambda *a:0.
v=View(*I(81.6,26.0),7000,50,0);a=np.ascontiguousarray(F.render('ind',v,3.,66,1.7,cloud=.22,hl=1.,spec=.5,sunrel=14))
for k,lo,la,u,dx in(('mum',72.88,19.05,-50,60),('kol',88.36,22.56,-50,60),('che',80.24,13.06,60,110),('pat',85.14,25.6,-44,-40),('ahm',72.58,23.03,80,20)): tag(a,v,I(lo,la),'k_'+k,1.1,u,.86,dx=dx)
cv2.imwrite('hi/c1.png',a)
