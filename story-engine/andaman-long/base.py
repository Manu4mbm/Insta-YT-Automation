import math
D=dict(cx=0,cy=0,cz=0,tx=0,ty=0,tz=0,fov=42,sunaz=236,sunel=36,sunI=2.35,amb=.95,ox=0,oy=0,sea=0,sinkT=0,sink=0,plain=0,foam=0,wet=0,sky=.45,dust=0,cloud=0,cT=0,r1=0,r2=0,r3=0,r4=0,g1=1.1,g2=1.1,g3=1.1,rw=1,pulse=.6,flowT=0,ex=.2,ind=1,dim=.5,haze=60,mb=.5,dofz=50,dofk=0,expo=1.0,fade=1,shx=0,shy=0,eez=0,eezr=0,eezl=0,hl=0,eg=1.6)
def cam(t,dist,yaw,pitch,fov=42):
    y,p=math.radians(yaw),math.radians(pitch);f=(math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),-math.sin(p))
    return dict(cx=t[0]-f[0]*dist,cy=t[1]-f[1]*dist,cz=t[2]-f[2]*dist,tx=t[0],ty=t[1],tz=t[2],fov=fov,dofz=dist)
def write(rows,path):
    k=list(D);open(path,'w').write(' '.join(k)+'\n'+'\n'.join(' '.join(f'{(dict(D,**r))[q]:.6g}' for q in k) for r in rows)+'\n')
