import sys;sys.path.insert(0,'src')
from base import *
from geo import pa
def sh(G,lo,la,km,dist,yaw,pitch,fov,**S):
    s=S.get('sea',0);ex=S.get('ex',.2);x,y=pa(G,lo,la);r=cam((x,y,max(0,km-s)*ex),dist,yaw,pitch,fov);r.update(ind=1,dim=0,ex=ex,sunaz=300,sunel=34,sunI=2.3,amb=.85,dofk=.1,mb=0,eg=3.,sky=.3);r.update(S);return r
V=dict(
 u1=('I',sh('I',87.6,14.0,-1,20,-10,46,36,sea=-3.0,ex=.28,hl=1.1,sunaz=60,sunel=40)),
 u2=('I',sh('I',88.6,13.2,-1,17.5,-20,40,36,sea=-3.0,ex=.28,hl=1.1,sunaz=60,sunel=40)),
 u3=('I',sh('I',86.8,13.6,-1,21,8,50,36,sea=-3.0,ex=.26,hl=1.1,sunaz=300,sunel=40)))
for k,(g,r) in V.items():
    write([r],f'out/tl_{k}.txt');print(k,g)
