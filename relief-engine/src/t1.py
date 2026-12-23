from base import *
R=[];D["mb"]=0
R.append(cam((-1.2,4,0),56,0,46,42))
R.append(cam((-1,7,0),38,18,30,42))
R.append(dict(cam((-1,7,0),38,18,30,42),sink=.55,dust=1,flowT=.3))
R.append(dict(cam((0,4,0),40,8,42,42),sink=3,s0a=1,s0t=1.2,frostT=5,frostA=1,flowT=1))
R.append(dict(cam((0,5,0),40,-10,34,42),cloud=1,rain=1,s1a=1,s1t=1.3,s2a=1,s2t=1.3,flowT=1))
R.append(dict(cam((-1.6,3,-.6),30,62,16,42),aon=2,sedg=1,plate=1,s3a=1,s3t=.5,plT=1))
write(R,'out/t1.txt')
