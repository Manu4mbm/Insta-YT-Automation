import sys;from env import *
FPS=30
def sm(x): x=min(max(x,0),1);return x*x*(3-2*x)
def sm5(x): x=min(max(x,0),1);return x*x*x*(x*(6*x-15)+10)
def spl(keys,t):
    """catmull-rom (monotone time) over [(t,vec)]"""
    T=[k[0] for k in keys];X=[np.array(k[1],float) for k in keys]
    if t<=T[0]: return X[0]
    if t>=T[-1]: return X[-1]
    i=max(j for j in range(len(T)) if T[j]<=t);i=min(i,len(T)-2)
    def m(j):
        if j==0: return (X[1]-X[0])/(T[1]-T[0])*.6
        if j==len(T)-1: return (X[-1]-X[-2])/(T[-1]-T[-2])*.6
        return (X[j+1]-X[j-1])/(T[j+1]-T[j-1])
    h=T[i+1]-T[i];u=(t-T[i])/h;a,b=X[i],X[i+1]
    return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*b+(u**3-u*u)*h*m(i+1)
def envk(keys,t):
    if t<=keys[0][0]: return ENV[keys[0][1]]
    for (a,x),(b,y) in zip(keys[:-1],keys[1:]):
        if t<=b: return envmix(ENV[x],ENV[y],sm((t-a)/(b-a)) if len(keys)<3 else (t-a)/(b-a))
    return ENV[keys[-1][1]]
B1,B2,B3,B4,B5,B6=2.5,5.0,15.0,22.5,30.0,39.2   # boundaries; overwritten by beats.json if present
import os,json
if os.path.exists('beats.json'): B1,B2,B3,B4,B5,B6=json.load(open('beats.json'))
W1=.55
def frame(f):
    t=f/FPS
    if t<B2:   # lake level hero -> blueprint
        c=spl([(0,(64,252,2.6)),(B1,(58,238,3.6)),(B2+.3,(36,246,52))],t);l=spl([(0,(66,-30,35)),(B1,(60,-30,37)),(B2+.3,(8,-34,38))],t)
        w=min(max((t-1.7)/(B2+.6-1.7),0),1);c[2]=2.5+.25*t/B1+50*(w*w*(3-2*w))**1.25
        fov=spl([(0,(35,)),(B1,(34,)),(B2,(48,))],t)[0];e=ENV['morning'];bp=0
        if t>=B1: bp=sm((t-B1)/W1)
        return row(P3(*c),P3(*l),fov,e,t=t,bp=bp)
    if t<B3:   # construction
        d=B3-B2;k=lambda x:B2+x*d
        c=spl([(k(0),(-185,205,96)),(k(.30),(-150,212,88)),(k(.58),(-20,226,84)),(k(.84),(96,238,86)),(k(1.),(128,268,96))],t)
        l=spl([(k(0),(-128,-62,48)),(k(.30),(-108,-55,50)),(k(.58),(-24,-45,50)),(k(.84),(58,-45,45)),(k(1.),(46,-45,45))],t)
        fov=spl([(k(0),(46,)),(k(.6),(47,)),(k(1.),(50,))],t)[0]
        T=3.1;g=[0]*4;t0=t-B2-.05
        for i in range(3): g[i]=sm((t0-i*T)/(T*.92))
        g[3]=sm((t0-1.7*T)/(T*1.1));g=[1 if x>.999 else x for x in g]
        bp=1-sm((t-B2)/W1) if t<B2+W1 else 0;u=(t-B2)/d
        e=dict(envk([(B2,'day'),(B3,'after')],t));e['az']=122+40*u;e['el']=27+13*math.sin(u*3.1)
        return row(P3(*c),P3(*l),fov,e,t=t,gr=g,bp=bp,right=1 if 0<bp<1 else 0)
    if t<B4:   # FPV fly-through Suraj Pol
        d=B4-B3;k=lambda x:B3+x*d
        c=spl([(k(0),(108,84,42)),(k(.17),(84,36,55)),(k(.32),(71.6,2,56.6)),(k(.44),(71.5,-24,55.6)),(k(.54),(71.0,-46,56.6)),(k(.65),(60,-60,64)),(k(.77),(32,-61,78)),(k(.89),(4,-60,87)),(k(1.0),(-18,-60,92))],t)
        l=spl([(k(0),(74,-24,51)),(k(.17),(71.6,-30,56)),(k(.32),(71.5,-60,55.5)),(k(.44),(71,-84,55.5)),(k(.54),(54,-84,57)),(k(.65),(10,-64,62)),(k(.77),(-20,-57,66)),(k(.89),(-52,-63,60)),(k(1.0),(-96,-64,56))],t)
        fov=spl([(k(0),(56,)),(k(.35),(68,)),(k(.54),(76,)),(k(.8),(70,)),(k(1.),(66,))],t)[0]
        e=dict(ENV['morning']);e['az']=124;e['el']=36;e['ex']=.43;e['amb']=.52
        rl=.10*math.sin(max(0,min(1,(t-k(.47))/(d*.28)))*math.pi)
        return row(P3(*c),P3(*l),fov,e,roll=-rl,t=t)
    if t<B5:   # sunset -> night orbit
        u=(t-B4)/(B5-B4);a=math.radians(66-50*sm(u));R=285-30*u
        c=(-5-10*u+R*math.sin(a),-40+R*math.cos(a),98-34*sm(u));l=(22-44*u,-52,55-14*sm(u))
        D=B5-B4;e=dict(envk([(B4,'golden'),(B4+D*.24,'sunset'),(B4+D*.52,'dusk'),(B4+D*.84,'night')],t));e['az']=251
        return row(P3(*c),P3(*l),47+10*sm(u),e,t=t)
    u=(t-B5)/(B6-B5)   # night lake, fireworks
    c=spl([(0,(24,262,5.0)),(1,(62,250,2.8))],sm(u*.96));l=spl([(0,(24,-30,62)),(1,(48,-30,58))],sm(u*.96))
    return row(P3(*c),P3(*l),53-3*u,ENV['night'],t=t,fw=t-B5+1.0)
if __name__=='__main__':
    n=int(round(B6*FPS));R=[frame(f) for f in range(n)]
    for f in range(int(B3*FPS),int(B4*FPS)): R[f][43]=13
    for b in (B2,B3,B4,B5): R[int(round(b*FPS))-1][42]=1   # no blur across cuts
    R[-1][42]=1
    np.array(R,np.float32).tofile('../bin/shots.f32');print(n,'frames')
