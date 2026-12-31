from tl import *
R=[]
for oy,tgt,ds,yw,pt in ((-760,(1.45,3.9,0),30,0,62),):
    d=scA1(1.9);d.update(cam(tgt,ds,yw,pt));d.update(oy=oy,ox=-12,sink=3,sinkT=1,foam=1,dust=.7,shx=0,shy=0,mb=0,cloud=0,sunI=2.6,sky=.8,dofk=.2);R.append(d)
write(R,'out/cv.txt')
