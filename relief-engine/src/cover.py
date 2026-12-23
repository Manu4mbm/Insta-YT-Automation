from tl import *
R=[]
for (tx,ty,tz,ds,yw,pt),sk in (((-1.4,3.6,.2,49,6,34),.36),((-1.4,3.6,.2,49,6,34),.42)):
    d=row(20);d.update(cam((tx,ty,tz),ds,yw,pt,44));d.update(sink=sk,dust=.55,shx=0,shy=.085,mb=0,dofk=.4,sunI=2.5);R.append(d)
write(R,'out/cv.txt')
