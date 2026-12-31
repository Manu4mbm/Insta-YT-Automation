import math
D=dict(cx=0,cy=0,cz=0,tx=0,ty=0,tz=0,fov=40,sunaz=236,sunel=33,sunI=2.3,amb=.95,sink=0,sinkw=1,dust=0,snow=1,frostT=0,frostA=0,dry=0,cloud=0,cmix=0,cT=0,rain=0,
 r1=.55,r2=.55,r3=.55,r4=.22,g1=1.1,g2=1.1,g3=1.1,rw=1,rdry=0,pulse=.6,flowT=0,ex=.30,sed=1,sedg=0,plate=0,plT=0,ind=1,dim=.8,cut=-1.6,aon=0,ax=0,ay=0,az=0,haze=45,
 s0a=0,s0t=0,s1a=0,s1t=0,s2a=0,s2t=0,s3a=0,s3t=0,mb=.5,dofz=50,dofk=0,expo=1.0,fade=1,shx=0,shy=0)
def cam(t,dist,yaw,pitch,fov=40): # yaw 0 = looking north, + = camera moves to the west side (looks east)
    y,p=math.radians(yaw),math.radians(pitch);f=(math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),-math.sin(p))
    return dict(cx=t[0]-f[0]*dist,cy=t[1]-f[1]*dist,cz=t[2]-f[2]*dist,tx=t[0],ty=t[1],tz=t[2],fov=fov,dofz=dist)
def write(rows,path):
    k=list(D);open(path,'w').write(' '.join(k)+'\n'+'\n'.join(' '.join(f'{(dict(D,**r))[q]:.6g}' for q in k) for r in rows)+'\n')
