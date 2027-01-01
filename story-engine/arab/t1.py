import sys;sys.path.insert(0,'src')
from base import *
from geo import pa
R=[]
def v(lo,la,z,dist,yaw,pitch,fov,**k):
    s=k.get('sea',0);ex=k.setdefault('ex',.22);x,y=pa(lo,la);d=cam((x,y,z-s*ex),dist,yaw,pitch,fov);d.update(ind=1,dim=0,sunaz=300,sunel=34,sunI=2.1,amb=.85,mb=0,cloud=0,dofk=.2);d.update(k);R.append(d)
v(69.5,16.5,0,25,12,62,52,sea=-4.15)
v(69.5,15.5,0,25,12,62,52,sea=0)
v(70.6,18.6,0,9.5,40,46,46,sea=-.125,ex=.5)
v(69.6,18.6,-.9,9,62,30,44,sea=-3.3,ex=.30)
v(72.6,11,-.4,10,12,38,44,sea=-3.0,ex=.28)
v(69.5,16.7,-.9,6.6,-28,34,44,sea=-4.5,ex=.36,ind=.5)
v(66.5,20.5,-.8,14,12,46,48,sea=-4.5,ex=.26)
v(63,6.5,-.9,12,-42,46,48,sea=-4.9,ex=.24)
write(R,'out/t1.txt')
