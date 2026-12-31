from base import *
import math,json
_s=json.load(open('audio/segs.json'))
def m(t):
    a=0
    for x,y in _s['segs']:
        if t<=y: return (a+max(0,t-x))/_s['T']
        a+=y-x
    return a/_s['T']
FPS=30;END=m(50.99);NF=int(round((END+.45)*FPS));DUR=NF/FPS
def ez(x): x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
lin=lambda x:max(0,min(1,x));es=lambda x:(lambda e:.70*e+.30*lin(x))(ez(x));qi=lambda x:lin(x)**2.2;qo=lambda x:1-(1-lin(x))**2.4
def ky(K,t,e=ez):
    if t<=K[0][0]: return K[0][1]
    for (a,u,*_),(b,v,*w) in zip(K,K[1:]):
        if t<=b:
            k=(w[0] if w else e)((t-a)/(b-a)) if b>a else 1
            return u+(v-u)*k if not isinstance(u,tuple) else tuple(p+(q-p)*k for p,q in zip(u,v))
    return K[-1][1]
T=dict(his=m(17.0),ev=m(20.0),pl=m(28.95),hit=m(40.55));I=m(43.30)
K0=(.6,6.6,.0,21,6,46)
def shake(t,L):
    a=0
    for c,d,g in L:
        if c<t<c+d: u=(t-c)/d;a=max(a,g*min(1,(t-c)/.10)*(1-u)**1.5)
    r=lambda p:math.sin(t*61+p)*.6+math.sin(t*97+2*p)*.4
    return .0085*a*r(1),.005*a*r(4)
def mk(t,C,S,sh=()):
    c=ky(C,t,es);d=cam(c[:3],*c[3:]);
    for k,v in S.items(): d[k]=ky(v,t) if isinstance(v,list) else v
    d['shx'],d['shy']=shake(t,sh);d['flowT']=t*.95;d['cT']=t*.5;return d
def scA1(t):
    a=m(8.8);b=m(12.4)
    C=[(0,K0),(3.4,(.5,5.0,0,23.5,3,48)),(5.8,(.1,1.6,0,31,0,58)),(b-.3,(-.3,-.1,0,51,0,84)),(T['his'],(-.3,-.3,0,49.6,0,84))]
    return mk(t,C,dict(oy=[(.5,0),(3.4,-430,qi),(5.8,-1010,lin),(b-.3,-2080,qo)],ox=[(.5,0),(5.8,-40),(b-.3,-90)],sink=[(.6,0),(2.7,1.,lin),(3.8,3.,lin)],sinkT=[(.9,0),(4.4,1)],foam=[(.45,0),(1.0,1),(b-1.6,.8),(b,.10)],dust=[(0,1),(3.2,1),(4.5,.2)],cloud=[(3,0),(6.5,.55)],ex=.21,dim=[(0,.45)],dofk=.35),[(.5,2.6,1.)])
def scA2(t):
    a,b=T['his'],T['ev'];C=[(a,(2.2,10.2,.2,11.5,12,27)),(b,(2.8,10.6,.1,12.8,4,31))]
    return mk(t,C,dict(sink=[(a+.55,0),(a+2.0,1.,lin),(a+2.7,2.6,lin)],sinkT=[(a+.9,0),(a+2.6,.8)],dust=1,ex=.23,dim=.45,dofk=.5),[(a+.5,2.2,.8)])
def scE(t):
    a,b=T['ev'],T['pl'];s=ky([(a,9.0),(a+.35,8.72),(m(23.6),6.55,es),(m(25.2),5.2,es),(b,4.6)],t);z=(8.72-s)*.36
    C=[(a,(-.14,.55,.10,6.6,20,14)),(m(23.6),(-.12,.50,.40,7.2,28,13)),(b,(-.05,.42,.70,6.9,42,12))]
    d=mk(t,C,dict(sunel=30,sunaz=286,sunI=1.75,amb=.78,ind=0,dim=0,ex=.36,sky=.95,wet=[(a,1),(m(25),0)],dofk=.10));d['sea']=s;return d
def scB(t):
    a,b=T['pl'],T['hit'];c=m(31.8);p=m(36.4);q=m(40.1)
    C=[(a,(-.6,2.2,0,47,4,52)),(c-.2,(-.4,2.8,0,43,0,54)),(m(33.4),(.6,4.4,0,31,-6,50)),(p,(.8,4.1,0,28,-10,48)),(b,(.6,3.2,0,33,-4,52))]
    return mk(t,C,dict(ex=.30,dim=.40,sink=[(a+.25,0),(a+1.35,1.,lin),(a+1.9,2.8,lin)],r1=[(a,1.0),(a+1.2,1.0),(a+2.0,0)],r2=[(a,1.2),(a+1.3,1.2),(a+2.1,0)],r3=[(a,1.0),(a+1.2,1.0),(a+2.0,0)],rw=1.5,dust=[(a,.8),(a+3,.3)],plain=[(p+.9,0),(q-.35,1.,lin)],foam=0,dofk=.35),[(a+.3,1.6,.6)])
def scC(t):
    a=T['hit'];z=m(46.6)
    C=[(a,(.2,.6,0,33,0,58)),(I,(.7,7.6,0,21,8,42)),(I+1.6,(.8,8.6,.2,17.5,14,33)),(z,(.8,8.2,.2,18.5,12,36)),(z+1.8,(.6,6.8,0,22.5,4,46)),(DUR,K0)]
    return mk(t,C,dict(oy=[(a,-1050),(I,0,lambda x:.25*lin(x)+.75*lin(x)**2)],ox=[(a,-45),(I,0)],sink=[(I-.05,1.),(I+1.9,0,qo)],sinkT=[(I,1),(I+2.3,0,qo)],foam=[(a,.7),(I-.4,1.),(I+.9,0)],dust=[(a,0),(I-.1,0),(I,1.),(I+2.2,.4)],ex=[(a,.21),(I+1.2,.25),(z,.24),(DUR,.21)],dim=.45,cloud=[(a,.5),(I,.0)],sunI=[(I+.2,2.35),(I+1.6,2.75),(z,2.5),(DUR,2.35)],dofk=.35),[(I-.03,2.4,1.5)])
SC=[('A1','A',scA1,0,T['his']),('A2','A',scA2,T['his'],T['ev']),('E','E',scE,T['ev'],T['pl']),('B','B',scB,T['pl'],T['hit']),('C','A',scC,T['hit'],DUR)]
FR=[(n,d,f,int(round(a*FPS)),int(round(b*FPS))) for n,d,f,a,b in SC]
if __name__=='__main__':
    for n,d,f,a,b in FR: write([f(i/FPS) for i in range(a,b)],f'out/tl_{n}.txt')
    print(NF,round(DUR,2),{n:(a,b) for n,_,_,a,b in FR},'impact',round(I,2),[round(m(x),2) for x in (4.3,6.97,8.76,12.32,14.8,17.19,18.43,20.14,21.33,24.32,25.8,29.18,30.26,31.8,33.32,36.38,37.42,38.6,40.86,43.14,44.37,46.93,47.96,50.0)])
