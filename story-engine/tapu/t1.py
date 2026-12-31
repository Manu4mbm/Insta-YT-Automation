from base import *
D['mb']=0
R=[cam((0.6,7.2,0),22,8,44),dict(cam((0.6,6.5,0),24,6,46),oy=-260,ox=-20,sink=.5,dust=1,foam=1,sinkT=.3),dict(cam((0,1,0),32,4,58),oy=-1100,ox=-60,sink=3,sinkT=1,foam=.4),dict(cam((0,-3.5,0),58,0,80),oy=-2200,ox=-100,sink=3,sinkT=1)]
write(R,'out/t1.txt')
R=[dict(cam((-1,0,0),52,4,54),ex=.30,sink=0,r1=.9,r2=.9,r3=.9),dict(cam((0,4,0),36,4,50),ex=.30,sink=3,plain=.45),dict(cam((-1,1,0),46,4,54),ex=.30,sink=3,plain=1)]
write(R,'out/t2.txt')
R=[dict(cam((-.2,.2,2.4),15,20,16),ex=.36,sea=8.3,ind=0,dim=0,sunel=26),dict(cam((-.2,.2,2.2),15,24,16),ex=.36,sea=7.0,wet=1,ind=0,dim=0,sunel=26),dict(cam((-.2,.4,2.4),12,30,12),ex=.36,sea=4.0,ind=0,dim=0,sunel=26)]
write(R,'out/t3.txt')
