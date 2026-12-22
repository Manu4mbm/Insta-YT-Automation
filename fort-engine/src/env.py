import numpy as np, math
from mesh import U,VV,sd as S
K=44
def sun(az,el):
    a,e=math.radians(az),math.radians(el);return [math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]
# sunDir3 sunCol3 zen3 hor3 glow3 cloud cc3 star amb night fog ex sat
def E(az,el,sc,ze,ho,gl,cl,cc,star,amb,ng,fog,ex,sat=1.12): return dict(az=az,el=el,sc=sc,ze=ze,ho=ho,gl=gl,cl=cl,cc=cc,star=star,amb=amb,ng=ng,fog=fog,ex=ex,sat=sat)
ENV=dict(
 morning=E(118,17,(4.5,3.05,1.75),(.135,.36,.95),(1.08,1.02,.94),(1.9,1.0,.42),.9,(2.0,1.55,1.15),0,.40,0,.00030,.44,1.04),
 day    =E(132,38,(4.4,3.6,2.6),(.12,.36,1.02),(.92,1.12,1.32),(1.0,.8,.5),.72,(2.1,2.0,1.9),0,.38,0,.00022,.40,1.08),
 after  =E(200,30,(4.4,3.3,2.1),(.12,.35,.98),(1.0,1.08,1.18),(1.2,.85,.45),.75,(2.1,1.85,1.6),0,.38,0,.00026,.42),
 golden =E(246,9,(4.6,2.45,1.0),(.13,.23,.50),(1.0,.64,.38),(2.2,1.0,.32),.85,(1.25,.70,.42),0,.75,.12,.00024,.56),
 sunset =E(247,2.2,(2.6,.95,.28),(.13,.22,.52),(.92,.50,.27),(2.0,.72,.22),.95,(.95,.42,.26),.03,.85,.45,.00026,.74),
 dusk   =E(250,-5,(0,0,0),(.024,.060,.20),(.24,.19,.24),(.75,.30,.11),.85,(.20,.13,.17),.35,.9,.85,.00030,1.35),
 night  =E(255,-14,(0,0,0),(.0065,.0125,.046),(.022,.028,.072),(0,0,0),.55,(.020,.022,.045),1.0,1.0,1.0,.00028,1.65),
)
def envmix(a,b,t):
    r={}
    for k in a: r[k]=tuple(np.array(a[k])*(1-t)+np.array(b[k])*t) if isinstance(a[k],tuple) else a[k]*(1-t)+b[k]*t
    return r
def row(cam,look,fov,e,roll=0,gr=(1,1,1,1),bp=0,rev=1,t=0,fw=-1,right=0,cut=0):
    v=np.zeros(K,np.float32);v[0:3]=cam;v[3:6]=look;v[6]=fov;v[7]=roll;v[8:11]=sun(e['az'],e['el']);v[11:14]=e['sc'];v[14:17]=e['ze'];v[17:20]=e['ho'];v[20:23]=e['gl'];v[23]=e['cl'];v[24:27]=e['cc'];v[27]=e['star'];v[28]=e['amb'];v[29]=e['ng'];v[30]=e['fog'];v[31]=e['ex'];v[32:36]=gr;v[36]=bp;v[37]=rev;v[38]=t;v[39]=fw;v[40]=e['sat'];v[41]=right;v[42]=cut;return v
def P3(s,d,z): p=S(s,d);return np.array([p[0],p[1],z])
