from tl import *
R=[]
for tgt,ds,yw,pt,sk in (((-1.9,-4.0,.1),18,16,22,.30),((-2.3,-3.0,.1),20,18,23,.24)):
    d=row(60);d.update(cam(tgt,ds,yw,pt,44));d.update(sink=sk,dust=.65,shx=0,shy=.05,mb=0,dofk=.3,sunI=2.8,amb=1.1,s0a=0,cloud=0,ind=.7);R.append(d)
write(R,'out/cv.txt')
