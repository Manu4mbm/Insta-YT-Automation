from base import *
from geo import pa
import math,json,numpy as np
D.update(s0a=0,s0t=0)
_s=json.load(open('audio/segs.json'))
def m(t):
    a=0
    for x,y in _s['segs']:
        if t<=y: return (a+max(0,t-x))/_s['T']
        a+=y-x
    return a/_s['T']
FPS=30;END=m(52.80);NF=int(round((END+.55)*FPS));DUR=NF/FPS
HB=np.memmap('S/hB.f32',np.float32,'r',shape=(4100,3500))
def hat(lo,la,r=0):
    x,y=pa(lo,la);i=int(y*100+2050);j=int(x*100+1750);return float(HB[i-r:i+r+1,j-r:j+r+1].max())
def ez(x): x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
lin=lambda x:max(0,min(1,x));es=lambda x:(lambda e:.70*e+.30*lin(x))(ez(x));qi=lambda x:lin(x)**2.2;qo=lambda x:1-(1-lin(x))**2.4
def ky(K,t,e=ez):
    if t<=K[0][0]: return K[0][1]
    for (a,u,*_),(b,v,*w) in zip(K,K[1:]):
        if t<=b:
            k=(w[0] if w else e)((t-a)/(b-a)) if b>a else 1
            return u+(v-u)*k if not isinstance(u,tuple) else tuple(p+(q-p)*k for p,q in zip(u,v))
    return K[-1][1]
B=dict(shelf=m(2.78),slope=m(14.45),lak=m(19.12),sea3=m(24.3),ind=m(31.2),rift=m(38.35),end=m(46.58))
def mk(t,C,S,e=es):  # C keys: (t,(lon,lat,km,dist,yaw,pitch,fov)) ; km = height of the target above present sea level
    c=ky(C,t,e);d={}
    for k,v in S.items(): d[k]=ky(v,t) if isinstance(v,list) else v
    s=d.get('sea',0);ex=d.get('ex',.22);x,y=pa(c[0],c[1]);r=cam((x,y,(c[2]-s)*ex),*c[3:]);r.update(ind=1,dim=0,sunaz=300,sunel=34,sunI=2.1,amb=.85,cloud=0,dofk=.2,mb=.5);r.update(d);r['flowT']=t*.95;r['cT']=t*.5;return r
K0=(69.5,15.9,0,25.5,12,62,52)
def s1(t): return mk(t,[(0,K0),(B['shelf'],(69.6,16.2,0,23.5,14,58,52))],dict(ex=.22,sea=[(.22,0),(m(2.3),-4.2,lambda x:.35*lin(x)+.65*ez(x))]))
def s2(t):
    a,b=B['shelf'],B['slope'];return mk(t,[(a,(71.0,18.9,0,11.5,30,56,46)),(m(7.3),(70.8,18.7,0,9.6,40,46,46)),(b,(70.5,18.5,0,8.6,50,40,46))],dict(ex=.5,sea=[(a+.55,0),(m(6.95),-.125,lambda x:.5*lin(x)+.5*ez(x))]))
def s3(t):
    a,b=B['slope'],B['lak'];return mk(t,[(a,(70.3,18.9,-.2,8.6,56,34,46)),(m(16.2),(69.9,18.7,-.9,8.4,62,26,46)),(b,(69.6,18.5,-1.4,8.8,70,20,46))],dict(ex=.30,sea=[(a,-.125),(m(15.9),-.35),(m(18.3),-3.75,lambda x:.6*lin(x)+.4*ez(x))]))
def s4(t):
    a,b=B['lak'],B['sea3'];return mk(t,[(a,(72.4,12.6,-.4,12.5,2,48,44)),(m(21.4),(72.5,11.2,-.5,9.6,12,38,44)),(b,(72.5,10.8,-.6,8.2,22,32,44))],dict(ex=.28,sea=[(a,-.1),(m(22.6),-3.1,lambda x:.6*lin(x)+.4*ez(x))]))
def s5(t):
    a,b=B['sea3'],B['ind'];return mk(t,[(a,(69.7,16.5,-2.2,9.6,-10,46,44)),(m(28.4),(69.6,16.6,-2.3,6.9,-26,34,44)),(b,(69.35,16.9,-2.4,5.6,-34,28,44))],dict(ex=.36,sea=[(a,-3.0),(a+1.6,-4.6)],ind=.6))
def s6(t):
    a,b=B['ind'],B['rift'];return mk(t,[(a,(69.2,27.0,0,11.5,12,50,48)),(m(34.3),(67.4,22.6,-.6,13.0,8,48,48)),(b,(65.8,18.0,-2.0,17.5,6,54,50))],dict(ex=.24,sea=-4.75,s0a=[(a+.1,0),(a+.8,.30)],s0t=(t-a)*.17,sunI=1.75,amb=.78))
def s7(t):
    a,b=B['rift'],B['end'];return mk(t,[(a,(62.4,5.9,-3.0,13.5,-44,60,48)),(m(41.9),(62.3,6.1,-3.0,11.0,-42,52,48)),(b,(62.2,6.4,-3.0,13.5,-38,56,50))],dict(ex=.22,sea=-5.6,sunI=1.85,amb=.74))
def s8(t):
    a=B['end'];return mk(t,[(a,(66.2,17.2,0,30.5,2,64,52)),(DUR-1.25,(66.0,17.6,0,29.0,3,62,52)),(DUR,K0,ez)],dict(ex=.22,sea=[(a,-4.2),(DUR-.80,-4.2),(DUR-.02,0,lambda x:ez(x))]))
SC=[('1',s1,0,B['shelf']),('2',s2,B['shelf'],B['slope']),('3',s3,B['slope'],B['lak']),('4',s4,B['lak'],B['sea3']),('5',s5,B['sea3'],B['ind']),('6',s6,B['ind'],B['rift']),('7',s7,B['rift'],B['end']),('8',s8,B['end'],DUR)]
FR=[(n,f,int(round(a*FPS)),int(round(b*FPS))) for n,f,a,b in SC]
if __name__=='__main__':
    for n,f,a,b in FR: write([f(i/FPS) for i in range(a,b)],f'out/tl_{n}.txt')
    print(NF,round(DUR,2),{n:(a,b) for n,_,a,b in FR})
