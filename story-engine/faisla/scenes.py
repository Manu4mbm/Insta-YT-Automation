from common import *
TL=[('kagaz',0,6.27),('gaadi',6.27,10.10),('raja',10.10,17.88),('karachi',17.88,20.66),('rail',20.66,21.62),('anaj',21.62,22.62),('soch',22.62,24.50),('dastakhat',24.50,30.34),('menon',30.34,33.60),('revolver',33.60,38.40),('kagaz2',38.40,41.98),('kitab',41.98,49.95),('chuno',49.95,55.60)]
K2=1.5
def tshade(im,h,g):
    if g<.01: return
    a=(1-np.linspace(0,1,h)**1.6)*g;m=((1-a)*255).astype(np.uint8)[:,None];im[:h]=cv2.multiply(im[:h],np.repeat(np.repeat(m,im.shape[1],1)[...,None],3,2),scale=1/255)
def swap(im,t,t1,key,y):
    if t<t1: return True
    q=(t-t1)/.12
    if q<1: put(im,spr(key),540,y-30*q,1-q)
    return False
def say(im,t,rows,y=(215,365)):   # rows of (key,start,end), line slots
    for k,i,a,b in rows:
        if t>=a and swap(im,t,b,k,y[i] if isinstance(i,int) else i): pop(im,t-a,k,y[i] if isinstance(i,int) else i,over=1.5,s0=.8)
class Rain:   # streaks inside a window of the picture
    def __init__(s,x0,y0,x1,y1,n=90,seed=2,g=70):
        a=U(x0,y0);b=U(x1,y1);s.r=[int(a[0]),int(a[1]),int(b[0]),int(b[1])];q=np.random.default_rng(seed);s.p=[(q.uniform(0,1),q.uniform(0,1),q.uniform(1.6,2.8),q.uniform(18,46),q.uniform(.4,1)) for _ in range(n)];s.g=g
    def __call__(s,a,t):
        x0,y0,x1,y1=s.r;w=x1-x0;h=y1-y0;l=np.zeros((h,w),np.uint8)
        for x,y,v,L,b in s.p: X=(x-.10*t*v)%1*w;Y=((y+t*v)%1.15-.1)*h;cv2.line(l,(int(X),int(Y)),(int(X-L*.12),int(Y+L)),int(s.g*b),2,cv2.LINE_AA)
        a[y0:y1,x0:x1]=cv2.add(a[y0:y1,x0:x1],cv2.merge([l,(l*.9).astype(np.uint8),(l*.8).astype(np.uint8)]))
def bolt(t,ts): return max([0]+[max(np.exp(-(t-b)*16),.8*np.exp(-abs(t-b-.16)*22)) for b in ts if t>=b])
def lit(a,r,g):   # lightning in a window: only what is already light catches it, soft edges
    if g<.02: return
    x0,y0=map(int,U(*r[:2]));x1,y1=map(int,U(*r[2:]));h,w=a.shape[:2];x0=max(0,x0);y0=max(0,y0);x1=min(w,x1);y1=min(h,y1);p=a[y0:y1,x0:x1].astype(np.float32);L=p.max(2)
    n=90;fx=np.minimum(1,np.minimum(np.arange(x1-x0)+(1e6 if x0==0 else 0),(x1-x0-1-np.arange(x1-x0))+(1e6 if x1>=w-2 else 0))/n);fy=np.minimum(1,np.minimum(np.arange(y1-y0)+(1e6 if y0<260 else 0),(y1-y0-1-np.arange(y1-y0)))/n)
    m=(np.clip((cv2.GaussianBlur(L,(0,0),5)-26)/60,0,1)*fx[None]*fy[:,None])[...,None]*g;a[y0:y1,x0:x1]=np.clip(p*(1+1.25*m)+m*np.array((62,48,36),np.float32),0,255).astype(np.uint8)
class Kagaz(Scene):
    img='kagaz';dust=((90,170,240),30,(6,-10),8);tb=(0.02,2.60)
    def prep(s):
        s.hn=Puppet(405,745,110,70,(600,740),.35);s.g1=Puppet(125,480,70,190,(125,660),.3);s.g2=Puppet(522,500,70,190,(522,680),.3);s.r=Rain(200,240,455,640)
        v=s.src.max(2).astype(int);d=v-s.src.min(2);yy=np.arange(CH)[:,None];xx=np.arange(SW)[None];m=((v>120)&(d<130)&(yy>U(0,790)[1])&(yy<U(0,1012)[1])&(xx<U(620,0)[0])).astype(np.uint8)*255;s.pm=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))),(0,0),3)
        q=np.linspace(0,1,150);X=205+150*q+9*np.sin(q*34)*(1-.5*q);Y=944+16*q-15*np.sin(q*29+.6)*(1-.55*q)-5*np.sin(q*11);s.sg=[U(x,y) for x,y in zip(X,Y)];s.fl=[]
    def sign(s,a,q):
        n=int(len(s.sg)*np.clip(q,0,1));k=SW/720
        for i in range(1,n): w=max(2,int((2.0+1.4*np.sin(i*.55))*k));cv2.line(a,tuple(map(int,s.sg[i-1])),tuple(map(int,s.sg[i])),(38,22,16),w,cv2.LINE_AA)
        if n>20 and q>=1: p=[U(200,975),U(372,985)];cv2.line(a,tuple(map(int,p[0])),tuple(map(int,p[1])),(38,22,16),int(2*k),cv2.LINE_AA)
    sq=staticmethod(lambda t:(t-2.10)/.95)
    def anim(s,a,t):
        g=bolt(t,s.tb);lit(a,(60,230,560,665),g);s.r(a,t);s.sign(a,s.sq(t));add_sprite(a,glow(430,(20,80,160),2),*U(50,520),.30+.03*np.sin(t*9)+.02*np.sin(t*21));[f(a,.5*np.sin(t*1.2+i)) for i,f in enumerate((s.g1,s.g2))];s.hn(a,1.0*np.sin(t*2.1),-3+3*np.sin(t*1.7),2.5*np.sin(t*2.1))
        return sweep(a,t,.35,1.5,s.pm,.5,(1,1,1))
    def shot(s,t):
        k=S01(np.clip((t-1.55)/.75,0,1));b=S01(np.clip((t-3.60)/.8,0,1));z=lerp(lerp(1.06,1.75,k),1.16,b)+.05*(t/s.dur);return dict(fx=lerp(lerp(540,455,k),520,b),fy=lerp(lerp(960,1330,k),1000,b),zoom=z,px=lerp(-60,60,t/s.dur),dz=.10,sy=lerp(lerp(960,1010,k),985,b))
    def top(s,im,t): tshade(im,720,.30);h=t+.5;(swap(im,t,4.28,'h1',215) and pop(im,h,'h1',215,s0=.96,over=1.));(swap(im,t,4.28,'h2',375) and pop(im,h,'h2',375,s0=.95,over=1.,wob=1.));say(im,t,[('p1',0,4.40,99),('p2',1,5.35,99)],(225,385));put(im,spr('s4'),540,1530,.9*ss(.2,.5,t)*ss(2.1,1.8,t));return im
class Kagaz2(Kagaz):
    tb=(0.10,2.60);sq=staticmethod(lambda t:1)
    def shot(s,t): u=S01(t/s.dur);return dict(fx=lerp(560,470,u),fy=lerp(1165,1225,u),zoom=lerp(1.40,1.64,u),px=lerp(40,-40,t/s.dur),dz=.06,sy=lerp(885,960,u))
    def top(s,im,t): tshade(im,720,.30);say(im,t,[('q1',0,39.60-s.t0,99),('q2',1,41.02-s.t0,99)],(225,385));return im
class Gaadi(Scene):
    img='gaadi';dust=((190,170,150),10,(6,30),4)
    def prep(s):
        s.tr=[Puppet(110,200,170,260,(70,0),.2),Puppet(385,520,90,130,(385,640),.25)];s.lf=Puppet(90,1110,130,170,(60,1270),.25);s.car=Puppet(262,745,180,125,(262,825),.45);s.um=Puppet(640,470,125,90,(655,560),.35);s.gd=Puppet(655,720,80,210,(655,980),.3);s.lp=Puppet(680,185,50,110,(680,60),.35);s.r=Rain(0,0,719,1279,190,5,62);g=np.random.default_rng(4);s.rp=[(g.uniform(220,480),g.uniform(850,1250),g.uniform(0,1),g.uniform(.9,1.6)) for _ in range(46)];s.f=Fog(5,(120,120,120))
    def anim(s,a,t):
        [f(a,1.6*np.sin(t*2.2+i)) for i,f in enumerate(s.tr)];s.lf(a,1.8*np.sin(t*2.6));z=1+.055*t/s.dur;s.car(a,0,0,1.2*np.sin(t*17)+5*t,z,z);s.lp(a,2.2*np.sin(t*2));s.um(a,1.4*np.sin(t*2.3));s.gd(a,.4*np.sin(t*1.4));lit(a,(0,0,520,420),bolt(t,(.35,))*.8);s.r(a,t)
        for x in(203,318): add_sprite(a,glow(int(150+22*t),(120,205,255),2.2),*U(261+(x-261)*z,742+4*t),.55+.10*t+.05*np.sin(t*23))
        add_sprite(a,glow(240,(40,120,210),2),*U(680,200),.35+.04*np.sin(t*12))
        for x,y,p,v in s.rp:
            q=(t*v+p)%1;X,Y=U(x+30*np.sin(p*40+int(t*v+p)*2.1),y);cv2.ellipse(a,(int(X),int(Y)),(int(6+40*q),int(2+13*q)),0,0,360,tuple(int(c*(1-q)) +60 for c in(120,120,120)),1,cv2.LINE_AA) if q<.8 else None
        return a
    def shot(s,t): u=S01(t/s.dur);return dict(fx=lerp(520,455,u),fy=lerp(900,1000,u),zoom=lerp(1.05,1.30,u),px=lerp(-70,60,t/s.dur),dz=.20)
    def over(s,im,t): s.f.draw(im,t,820,360,50,.20);return im
    def top(s,im,t): tshade(im,620,.30);say(im,t,[('d1',0,.05,99)],(255,));return im
class Raja(Scene):
    img='raja';dust=((90,190,255),50,(30,-8),10)
    def prep(s): s.fe=Puppet(232,315,30,45,(232,360),.3);s.hd=Puppet(200,410,90,90,(210,500),.35);s.tl=Wave(0,500,175,1120,'t',13,300,3.2);s.sh=Wave(255,760,380,1230,'t',6,260,2.8);s.sk=Wave(60,960,300,1279,'t',5,300,2.4);s.cl=[Fog(5,(60,120,190)),Fog(8,(90,120,150))]
    def anim(s,a,t): s.tl(a,t);s.sh(a,t);s.sk(a,t);s.hd(a,1.0*np.sin(t*1.1));s.fe(a,6*np.sin(t*3.4));add_sprite(a,glow(560,(30,100,190),2),*U(563,375),.40+.05*np.sin(t*2));return a
    def shot(s,t):
        k=S01(np.clip((t-(14.55-s.t0))/2.2,0,1));u=t/s.dur;z=lerp(lerp(1.20,1.12,np.clip(t/4.4,0,1)),1.42,k);return dict(fx=lerp(lerp(500,530,np.clip(t/4.4,0,1)),690,k),fy=lerp(980/z,930,k),zoom=z,px=lerp(-22,22,u),dz=.05,sy=lerp(965,1130,k))
    def over(s,im,t): s.cl[0].draw(im,t,620,260,40,.18);s.cl[1].draw(im,t,980,300,-34,.14);birds(im,t,9,6,560,120,(40,50,90));return im
    def top(s,im,t): B=14.66-s.t0;tshade(im,640,.24);say(im,t,[('r2',0,11.55-s.t0,B),('r3',1,13.82-s.t0,B),('r4',0,14.80-s.t0,99),('r5',1,16.55-s.t0,99)],(205,350));return im
class Karachi(Scene):
    img='karachi';dust=((110,190,255),40,(14,-10),8)
    def prep(s): s.dh=Puppet(175,740,150,200,(175,900),.3);s.sl=Wave(70,500,265,850,'l',5,200,3);s.bo=[Puppet(x,y,40,40,(x,y+20),.35) for x,y in((390,770),(285,720))];s.cr=Puppet(660,420,50,120,(660,250),.3);s.m=[Puppet(155,1080,60,150,(155,1250),.3),Puppet(405,1020,50,120,(405,1130),.3),Puppet(545,960,40,90,(545,1040),.3),Puppet(335,1020,40,70,(335,1080),.3)];g=np.random.default_rng(3);s.gt=[(g.uniform(10,480),g.uniform(655,960),g.uniform(0,6.3),g.uniform(4,8),g.uniform(4,9)) for _ in range(90)];s.f=Fog(6,(60,70,80))
    def anim(s,a,t):
        for x,y,p,w,r in s.gt:
            b=max(0,np.sin(p+t*w))**3
            if b>.05 and x<(480 if y<800 else 330): add_sprite(a,glow(int(r*3),(90,180,255),1.6),*U(x,y),b*.8)
        add_sprite(a,glow(420,(30,110,210),2),*U(73,570),.35);s.sl(a,t);s.dh(a,1.5*np.sin(t*2.0),0,5*np.sin(t*2.4));[f(a,2*np.sin(t*2.6+i),0,4*np.sin(t*2.6+i)) for i,f in enumerate(s.bo)];s.cr(a,2.5*np.sin(t*1.8));[f(a,1.3*np.sin(t*3+i),0,-3*abs(np.sin(t*3+i))) for i,f in enumerate(s.m)];return a
    def shot(s,t): u=S01(t/s.dur);return dict(fx=lerp(470,620,u),fy=lerp(990,900,u),zoom=lerp(1.06,1.22,u),px=lerp(-22,22,u),dz=.05)
    def over(s,im,t): s.f.draw(im,t,640,240,60,.20);birds(im,t,7,4,520,170,(60,60,70));return im
    def top(s,im,t): tshade(im,640,.30);say(im,t,[('o0',0,1.42,99),('o1',1,1.50,99)],(200,340));put(im,spr('s2'),540,1530,.95*ss(1.5,1.8,t));return im
class Rail(Scene):
    img='rail';dust=((90,170,240),60,(60,-20),14)
    def prep(s): s.en=Puppet(352,790,150,210,(352,990),.45);s.cm=[Puppet(560+i*70,610-i*20,40,60,(560+i*70,665-i*20),.3) for i in range(3)];s.sm=Wave(250,200,719,560,'b',10,200,5);g=np.random.default_rng(2);s.st=[(g.choice((170,520)),g.uniform(860,960),g.uniform(0,1),g.uniform(-1,1)) for _ in range(26)]
    def anim(s,a,t): s.sm(a,t);z=1+.06*t;[f(a,2*np.sin(t*5+i)) for i,f in enumerate(s.cm)];s.en(a,0,1.5*np.sin(t*40),1.5*np.sin(t*33)+5*t,z,z);add_sprite(a,glow(int(210+70*t),(130,210,255),2.2),*U(362,672),.9);return a
    def shot(s,t): u=t/s.dur;return dict(fx=530,fy=lerp(1010,1060,u),zoom=lerp(1.08,1.28,u),px=lerp(-40,40,u),dz=.25)
    def over(s,im,t):
        z=s.cam.last[2]
        for x,y,p,d in s.st: q=(t*1.3+p)%1;X,Y=s.cam.pt(x,y,.8);add_sprite(im,glow(int((40+130*q)*z)//10*10+10,(120,150,180),1.5),X+d*150*q,Y-110*q*z,.12*np.sin(np.pi*q))
        return im
    def top(s,im,t): tshade(im,640,.24);put(im,spr('o0'),540,200);pop(im,t+.03,'o2',340,over=1.6);put(im,spr('s2'),540,1530,.95);return im
class Anaj(Scene):
    img='anaj';dust=((110,200,255),80,(10,-14),12)
    def prep(s): s.mn=Puppet(130,450,150,130,(60,560),.3);s.sk=Puppet(130,640,150,110,(40,560),.35);s.pr=[Puppet(430,690,70,140,(430,820),.3),Puppet(590,690,70,140,(590,820),.3)];g=np.random.default_rng(3);s.gr=[(g.uniform(130,255),g.uniform(0,1),g.uniform(-45,45),g.uniform(1.4,2.2),g.uniform(0,6)) for _ in range(330)]
    def anim(s,a,t):
        s.mn(a,1.6*np.sin(t*4));s.sk(a,1.4*np.sin(t*4));[f(a,1.5*np.sin(t*5+i),0,-4*abs(np.sin(t*5+i))) for i,f in enumerate(s.pr)];k=SW/720
        for x,p,d,v,r in s.gr: q=(t*v+p)%1;X,Y=U(x+d*q,665+40*abs(x-195)/60+250*q*q+30*q);cv2.ellipse(a,(int(X),int(Y)),(int(4.4*k/1.5),int(2.4*k/1.5)),np.degrees(r+t*9),0,360,(70+int(40*(r%1)),165+int(30*(r%1)),235),-1,cv2.LINE_AA)
        return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(500,440,u),fy=lerp(980,1040,u),zoom=lerp(1.10,1.28,u),px=lerp(-60,40,u),dz=.18)
    def top(s,im,t): tshade(im,640,.34);put(im,spr('o0'),540,200);pop(im,t+.03,'o3',340,over=1.6);put(im,spr('s2'),540,1530,.95);return im
class Soch(Scene):
    img='soch';dust=((90,160,230),30,(6,-10),8);tb=(1.15,)
    def prep(s): s.bd=Puppet(300,760,170,220,(300,1000),.3);s.hd=Puppet(265,545,95,90,(270,640),.35);s.fe=Puppet(320,485,30,45,(320,530),.3);s.lp=Flame(692,750,22,170);s.r=Rain(352,200,719,770,110,3,85);v=s.src.max(2).astype(int);yy=np.arange(CH)[:,None];xx=np.arange(SW)[None];f=lambda x0,y0,x1,y1:cv2.GaussianBlur(((v>105)&(yy>U(0,y0)[1])&(yy<U(0,y1)[1])&(xx>U(x0,0)[0])&(xx<U(x1,0)[0])).astype(np.uint8)*255,(0,0),3);s.m1=f(335,815,535,895);s.m2=f(515,840,655,905)
    def anim(s,a,t): lit(a,(345,190,719,770),bolt(t,s.tb)*.9);s.r(a,t);s.bd(a,0,0,-2.5*np.sin(t*1.5),1,1);s.hd(a,1.3*np.sin(t*1.2),0,2.5*np.sin(t*1.2));s.fe(a,3*np.sin(t*1.8));s.lp(a,t);add_sprite(a,glow(360,(25,90,170),2),*U(697,760),.35+.04*np.sin(t*11));return a
    def shot(s,t): u=S01(t/s.dur);return dict(fx=lerp(560,600,u),fy=lerp(930,960,u),zoom=lerp(1.10,1.24,u),px=lerp(-50,50,u),dz=.16)
class Chuno(Soch):
    tb=(.20,3.95)
    def anim(s,a,t): a=super().anim(a,t);a=sweep(a,t,1.10,1.9,s.m1,1.1,(1,1,1));return sweep(a,t,2.32,3.1,s.m2,1.4,(1,1,1))
    def shot(s,t): k=S01(np.clip((t-.6)/1.2,0,1));u=t/s.dur;z=lerp(1.14,1.30,k)+.05*u;return dict(fx=lerp(560,690,k),fy=lerp(930,1010,k),zoom=z,px=lerp(-50,50,u),dz=.12,sy=lerp(960,1050,k))
    def top(s,im,t): tshade(im,720,.34);say(im,t,[('z1',0,51.06-s.t0,99),('z2',1,52.28-s.t0,99)],(250,410));return im
class Dastakhat(Scene):
    img='dastakhat';dust=((150,215,255),70,(10,-12),12)
    def prep(s): s.hn=Puppet(230,730,170,130,(40,690),.4);s.b1=Puppet(210,300,120,260,(210,560),.25);s.b2=Puppet(640,330,90,260,(640,620),.25);g=np.random.default_rng(1);s.f=Fog(5,(90,130,160))
    def w(s,t): return ss(0,.3,t)*ss(4.2,3.8,t)
    def anim(s,a,t): add_sprite(a,glow(620,(60,120,180),2),*U(545,220),.34+.03*np.sin(t*2));g=s.w(t);s.hn(a,.8*np.sin(t*11)*g,(5*np.sin(t*5.3)+4*np.sin(t*13))*g,(3.5*np.sin(t*9.7))*g);s.b1(a,.4*np.sin(t*1.3));s.b2(a,.4*np.sin(t*1.5+1));return a
    def shot(s,t): k=S01(np.clip((t-3.6)/1.6,0,1));u=t/s.dur;return dict(fx=lerp(lerp(560,500,u),560,k),fy=lerp(lerp(930,1090,np.clip(t/3.4,0,1)),960,k),zoom=lerp(lerp(1.08,1.42,S01(np.clip(t/3.4,0,1))),1.10,k),px=lerp(-60,60,u),dz=.16)
    def over(s,im,t): s.f.draw(im,t,700,420,40,.16);return im
    def top(s,im,t): B=28.42-s.t0;tshade(im,660,.46);say(im,t,[('v1',0,.05,B),('v2',1,26.78-s.t0,B)],(215,365));return im
class Revolver(Scene):
    img='revolver';dust=((130,190,240),60,(10,-12),12)
    def prep(s): s.arm=Puppet(265,545,120,90,(200,600),.35);s.hd=Puppet(100,165,110,140,(100,330),.35);s.tl=Wave(0,420,80,1270,'t',6,340,2.6);s.mn=Puppet(540,650,90,150,(540,790),.35);s.mh=Puppet(535,605,45,55,(535,660),.35);s.fan=Puppet(545,100,120,40,(545,95),.3);s.pp=Puppet(625,875,90,80,(560,850),.3);v=s.src.max(2)
    def anim(s,a,t): add_sprite(a,glow(620,(70,120,170),2),*U(210,230),.30+.03*np.sin(t*2));s.fan(a,0,0,0,1+.10*np.sin(t*12),1);s.tl(a,t);s.hd(a,.5*np.sin(t*1.7));s.arm(a,.45*np.sin(t*6.5)+.25*np.sin(t*15),0,0);s.mn(a,0,0,-2*np.sin(t*1.6),1,1+.006*np.sin(t*1.6));s.mh(a,.9*np.sin(t*1.2)+(1.6*np.sin(t*9)*ss(2.8,3.0,t)*ss(4.6,4.3,t)));s.pp(a,2.5*np.sin(t*2.4));return a
    def shot(s,t):
        k=eo(t/.55);m=S01(np.clip((t-2.05)/.9,0,1));h=t-.80;e=np.exp(-max(0,h)*7) if h>0 else 0;z=lerp(lerp(2.02,1.20,k),1.72,m)+.03*np.sin(t*.9);return dict(fx=lerp(lerp(810,650,k),805,m)+10*e*np.sin(h*60),fy=lerp(lerp(900,905,k),915,m)+8*e*np.cos(h*52),zoom=z,px=lerp(-40,40,t/s.dur),dz=.14,sy=lerp(1080,lerp(1030,1080,m),k))
    def top(s,im,t): B=35.70-s.t0;tshade(im,700,.34);say(im,t,[('g1',0,.05,B),('g2',1,.80,B),('g3',0,36.40-s.t0,99),('g4',1,37.42-s.t0,99)],(215,370));put(im,spr('s1'),540,1530,.95*ss(.5,.8,t));return im
class Menon(Revolver):
    def shot(s,t): u=S01(t/s.dur);return dict(fx=lerp(830,812,u),fy=lerp(880,900,u),zoom=lerp(2.30,2.06,u),px=lerp(-16,16,u),dz=.05,sy=1080)
    def top(s,im,t): put(im,spr('s1'),540,1530,.95*ss(.15,.4,t));return im
class Kitab(Scene):
    img='kitab';dust=((90,180,245),50,(6,-12),9)
    def prep(s): s.mg=Puppet(310,792,95,60,(450,800),.4);s.pg=[Puppet(150,800,110,70,(250,830),.3),Puppet(370,800,110,70,(250,830),.3)];s.rp=Puppet(590,930,120,80,(700,930),.3);s.m=cv2.GaussianBlur((s.src.max(2)>120).astype(np.uint8)*255,(0,0),2);yy=np.arange(CH)[:,None];xx=np.arange(SW)[None];s.m1=(s.m*((yy>U(0,740)[1])&(yy<U(0,930)[1])&(xx<U(530,0)[0]))).astype(np.uint8);s.m2=(s.m*((yy>U(0,710)[1])&(yy<U(0,1040)[1])&(xx>U(395,0)[0])&((xx>U(530,0)[0])|(yy>U(0,860)[1])))).astype(np.uint8)
    def anim(s,a,t): add_sprite(a,glow(430,(25,95,180),2),*U(215,520),.36+.02*np.sin(t*13)+.02*np.sin(t*5));k=np.sin(t*.9);s.pg[1](a,0,0,-3*abs(np.sin(t*.8)));s.mg(a,1.0*k,16*k,5*np.cos(t*.9));s.rp(a,1.1*np.sin(t*1.4));a=sweep(a,t,1.05,2.0,s.m1,.7,(1,1,1));return sweep(a,t,4.3,5.3,s.m2,.8,(1,1,1))
    def shot(s,t): k=S01(np.clip((t-2.7)/1.3,0,1));u=t/s.dur;return dict(fx=lerp(lerp(470,430,u),760,k),fy=lerp(1100,1230,k),zoom=lerp(1.16+.10*u*2,1.36+.06*u,k),px=lerp(-50,50,u),dz=.14,sy=lerp(1040,1080,k))
    def top(s,im,t): B=44.72-s.t0;tshade(im,720,.34);say(im,t,[('k1',0,.10,B),('k2',1,43.05-s.t0,B),('k3',0,46.15-s.t0,99),('k4',1,48.44-s.t0,99)],(225,375));put(im,spr('s1'),540,1530,.95*ss(.15,.4,t)*ss(B,B-.2,t));put(im,spr('s3'),540,1530,.95*ss(46.2-s.t0,46.5-s.t0,t));return im
ALL=dict(kagaz=Kagaz,gaadi=Gaadi,raja=Raja,karachi=Karachi,rail=Rail,anaj=Anaj,soch=Soch,dastakhat=Dastakhat,menon=Menon,revolver=Revolver,kagaz2=Kagaz2,kitab=Kitab,chuno=Chuno)
