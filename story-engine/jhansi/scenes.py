from common import *
TL=[('hook',0,3.40),('build',3.40,9.95),('fort1',9.95,12.60),('roof',12.60,18.25),('point',18.25,19.95),('far',19.95,21.60),('squint',21.60,26.45),('far2',26.45,29.25),('crier',29.25,33.35),('book',33.35,35.70),('rani',35.70,40.75),('immortal',40.75,44.05),('map',44.05,47.0)]
class Hook(Scene):
    img='hook';dust=((120,190,255),46,(10,-12),8)
    def prep(s): s.f=[Fog(4,(120,175,225)),Fog(8,(110,165,215)),Fog(13,(100,150,205))];s.sw=Puppet(90,700,130,130,(90,860),.2)
    def anim(s,a,t): s.sw(a,1.0*np.sin(t*1.7));add_sprite(a,glow(420,(75,85,120),2),*U(135,302),.40+.05*np.sin(t*2));return a
    def shot(s,t): u=t/3.4;return dict(fx=lerp(560,500,u),fy=lerp(900,820,u),zoom=lerp(1.02,1.24,S01(u))+.10*(1-eo(t/.5)),px=lerp(-60,60,u),dz=.14*u)
    def over(s,im,t):
        s.f[0].draw(im,t,700,420,70,.62);s.f[1].draw(im,t,900,460,-60,.55);s.f[2].draw(im,t,1130,360,90,.34);birds(im,t,8,5,560,130,(40,60,92));return im
    def top(s,im,t):
        shade(im,130,600,.40);pop(im,t+.30,'h1',262,s0=.94,over=1.);w=CAP[0]['t'];k=t-w[5]+.10
        if k>0:   # the word itself comes out of the mist
            q=np.clip(k/.42,0,1);a=spr('h2')
            if q<1: b=cv2.GaussianBlur(a,(0,0),1+22*(1-q));put(im,b,540,428,q,1.06-.06*q)
            else: put(im,a,540,428)
        return im
class Build(Scene):
    img='build';dust=((130,190,235),70,(16,-12),10)
    def prep(s):
        s.m1=Puppet(104,890,90,130,(104,1010),.35);s.hm=Puppet(168,962,66,56,(130,985),.35);s.m2=Puppet(550,1075,80,110,(550,1160),.35);s.e1=Puppet(246,640,95,130,(246,740),.35);s.e2=Puppet(452,660,100,130,(452,760),.35);s.bk=Puppet(459,185,52,46,(455,45),.4);s.rp=Puppet(457,110,26,80,(455,45),.3);s.w=[Puppet(x,y,40,70,(x,y+50),.35) for x,y in((192,640),(455,840),(590,800))];g=np.random.default_rng(3);s.ch=[(175,972,g.uniform(-190,230),g.uniform(-420,-120),g.uniform(0,.5),g.uniform(2,6)) for _ in range(12)];s.pf=[(g.uniform(0,1080),g.uniform(900,1300),g.uniform(-90,90),g.uniform(-110,-20),g.uniform(-.6,6.4),g.uniform(60,140)) for _ in range(90)];s.fg=Fog(6,(150,185,215))
    def hit(s,t): u=(t*1.9)%1;return -17*(1-u)**2 if u>.18 else -17*(1-u/.18)
    def anim(s,a,t):
        b=np.sin(t*2*np.pi*1.9);h=s.hit(t);s.hm(a,h);s.m1(a,1.5*b);s.m2(a,3*np.sin(t*8));q=np.sin(t*3.3);s.e1(a,1.8*q,0,-5*abs(q));s.e2(a,1.8*np.sin(t*3.3+1),0,-5*abs(np.sin(t*3.3+1)));u=5*np.sin(t*1.5);s.rp(a,-u*.6);s.bk(a,u,0,-26*ss(3.6,6.2,t));[f(a,2.4*np.sin(t*5+i*2),0,3*np.sin(t*7+i)) for i,f in enumerate(s.w)];return a
    def shot(s,t):
        p=[(0,300,1330,1.75),(2.0,520,1010,1.52),(4.2,700,640,1.55),(6.55,540,905,1.06)];x=[q[0] for q in p];f=lambda i:float(np.interp(S01u(t,x),range(len(p)),[q[i] for q in p]));return dict(fx=f(1),fy=f(2),zoom=f(3),px=46*np.sin(t*.9-1),dz=.08,rot=.008*np.sin(t*1.1))
    def over(s,im,t):
        s.fg.draw(im,t,980,520,50,.16);puffs(im,s.pf,t,(100,135,170),.16);k=t%(1/1.9)
        for x,y,vx,vy,t0,r in s.ch:
            q=k-.02
            if q>0: X,Y=s.cam.pt(x,y,.6);z=s.cam.last[2];cv2.circle(im,(int(X+vx*q*z),int(Y+(vy*q+1500*q*q)*z)),max(1,int(r)),(215,225,230),-1,cv2.LINE_AA)
        return im
def S01u(t,x):
    i=int(np.clip(np.searchsorted(x,t,'right')-1,0,len(x)-2));return i+S01(np.clip((t-x[i])/(x[i+1]-x[i]),0,1))
class Fort1(Scene):
    img='fort';dust=((200,225,255),30,(8,-10),8)
    def prep(s):
        s.fl=Wave(520,262,572,318,'l',5,36,9);s.y=int(U(0,1078)[1]);s.gy2,s.gx2=np.mgrid[s.y:CH,0:SW].astype(np.float32);s.wm=(np.arange(SW)>U(135,0)[0]).astype(np.uint8)*255
    def anim(s,a,t):
        s.fl(a,t);w=cv2.remap(a,s.gx2+3*np.sin(s.gy2/6+t*4),s.gy2+4*np.sin(s.gx2/50+t*3+s.gy2/14),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);y1=int(U(0,1215)[1])-s.y;a[s.y:s.y+y1]=blend(a[s.y:s.y+y1].copy(),w[:y1],np.repeat(cv2.GaussianBlur(s.wm[None],(41,1),0),y1,0));return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(480,590,u),fy=lerp(1000,830,S01(u)),zoom=lerp(1.12,1.30,u),px=lerp(-56,56,u),dz=.10*u)
    def over(s,im,t): birds(im,t,10,3,470,140,(110,95,80));return im
    def top(s,im,t): k=t-(11.62-s.t0)+.06;shade(im,1240,1590,.30*ss(0,.2,k));pop(im,k,'bal',1405,over=1.7);return im
class Roof(Scene):
    img='roof';dust=((110,190,255),44,(8,-12),8)
    def prep(s):
        s.arm=Puppet(400,400,150,75,(255,425),.4);s.hh=Puppet(150,340,80,95,(170,440),.35);s.gh=Puppet(348,545,80,85,(300,640),.35);s.gb=Puppet(300,850,170,300,(300,1100),.2);s.cp=Wave(0,430,110,1000,'t',7,150,2.6);s.pl=Puppet(172,275,30,46,(172,310),.3);s.pg=Puppet(362,490,26,40,(362,520),.3);s.r=int(U(0,455)[1])
        s.f=Fog(5,(120,165,225))
    def anim(s,a,t):
        s.cp(a,t);s.gb(a,.5*np.sin(t*2.1),0,0,1,1+.006*np.sin(t*2.6));s.gh(a,-3+3.2*np.sin(t*1.6),2*np.sin(t*1.6));s.hh(a,2.0*np.sin(t*2.6),0,1.5*np.sin(t*5));s.arm(a,2.2*np.sin(t*2.2)-1.0,3*np.sin(t*2.2));s.pl(a,6*np.sin(t*3.4));s.pg(a,6*np.sin(t*3.4+1));add_sprite(a,glow(420,(35,80,165),2),*U(684,312),.45+.06*np.sin(t*2));return a
    def shot(s,t):
        u=S01(np.clip(t/3.2,0,1));v=S01(np.clip((t-3.2)/2.4,0,1));return dict(fx=lerp(lerp(560,520,u),440,v),fy=lerp(lerp(960,950,u),860,v),zoom=lerp(lerp(1.03,1.16,u),1.50,v)+.08*(1-eo(t/.4)),px=lerp(-70,60,t/s.dur),dz=.08,rot=.006*np.sin(t*1.1))
    def over(s,im,t): s.f.draw(im,t,560,380,46,.18);birds(im,t,7,9,430,110,(40,52,92));return im
    def top(s,im,t): put(im,spr('src1'),540,1500,.9*ss(.3,.6,t)*ss(3.4,3.0,t));return im
class Point(Roof):
    def anim(s,a,t): k=back(t/.35,2.4);s.cp(a,t+6);s.gh(a,-4*ss(.3,.7,t),5*ss(.3,.7,t));s.gb(a,.6*np.sin(t*2));s.hh(a,2.4*np.sin(t*3));s.arm(a,-3+3*k,14*k,0,1+.05*k,1+.03*k);s.pl(a,6*np.sin(t*3.4));s.pg(a,6*np.sin(t*3.4+1));add_sprite(a,glow(420,(35,80,165),2),*U(684,312),.45);return a
    def shot(s,t):
        u=S01(np.clip((t-.15)/.75,0,1));v=np.clip((t-1.12)/.58,0,1)**2.2;return dict(fx=lerp(400,690,u)+260*v,fy=lerp(690,600,u)-20*v,zoom=lerp(1.75,1.85,u)+1.2*v,px=lerp(30,60,u),dz=.10)
    def top(s,im,t): return im
class Far(Scene):
    img='far';dust=((90,170,255),40,(8,-10),8);z=(1.15,2.6)
    def prep(s): s.f=[Fog(3,(90,150,230)),Fog(9,(80,140,220))]
    def anim(s,a,t): add_sprite(a,glow(380,(30,75,160),2),*U(660,374),.42+.05*np.sin(t*2));return a
    def shot(s,t): u=S01(np.clip(t/1.45,0,1));return dict(fx=lerp(560,545,u),fy=lerp(900,600,u),zoom=lerp(1.12,2.5,u),px=lerp(-12,6,u),dz=.03,sy=lerp(960,900,u))
    def over(s,im,t): s.f[0].draw(im,t,820,420,60,.34);s.f[1].draw(im,t,980,400,-70,.30);birds(im,t,6,4,420,120,(40,60,110));return im
class Far2(Far):
    def shot(s,t): u=t/s.dur;return dict(fx=545+10*np.sin(t),fy=596,zoom=lerp(2.7,3.5,u),px=0,dz=.02,sy=1010)
    def over(s,im,t):
        x,y=s.cam.pt(360,387,0);b=np.zeros((H,W),np.uint8);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);yy=np.arange(H,dtype=np.float32);xx=np.arange(W,dtype=np.float32);mx=np.repeat((xx)[None],H,0)+(7*np.sin(yy/23+t*5)+4*np.sin(yy/61-t*3))[:,None];my=np.repeat(yy[:,None],W,1)+(4*np.sin(xx/47+t*4))[None];b=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);im[:]=cv2.GaussianBlur(b,(0,0),0.6+1.7*abs(np.sin(t*1.6)));s.f[0].draw(im,t,1000,420,90,.42);s.f[1].draw(im,t,1160,420,-90,.40);return im
    def top(s,im,t):
        shade(im,180,680,.38);pop(im,t-(26.59-s.t0)+.06,'ar1',340,over=1.6);k=t-(27.41-s.t0)+.05
        if k>0: q=np.clip(k/.45,0,1);a=spr('ar2');put(im,cv2.GaussianBlur(a,(0,0),1+16*(1-q)) if q<1 else a,540,520,q)
        return im
class Squint(Scene):
    img='squint';dust=((120,190,255),34,(8,-10),8)
    def prep(s):
        s.hd=Puppet(330,470,300,360,(330,820),.35);s.hn=Puppet(530,380,130,100,(640,470),.35);s.e1=Puppet(286,496,46,30,None,.35);s.e2=Puppet(396,468,44,32,None,.35);s.ir=Puppet(402,470,20,18,None,.45);s.mu=Puppet(324,602,150,62,None,.35);s.l=Puppet(235,600,60,46,(290,600),.3);s.r=Puppet(420,585,60,46,(365,595),.3);s.bw=Puppet(300,440,80,34,None,.3);s.pl=Puppet(262,110,50,75,(290,180),.25);s.hit=25.25-s.t0
    def anim(s,a,t):
        q=ss(.5,1.2,t);k=t-s.hit;s.pl(a,5*np.sin(t*3));s.e1(a,0,0,0,1,1-.42*q-.10*np.sin(t*9)*q);s.e2(a,0,0,2*q,1,1-.30*q*(1 if k<0 else 1-ss(0,.2,k)*1.6));s.ir(a,0,5*np.sin(t*2.2),0);s.bw(a,0,0,5*q);tw=np.sin(t*2*np.pi*(3.2 if (2.3<t<2.9 or k>0) else .8));s.l(a,7*tw*(.4+.6*q));s.r(a,-7*tw*(.4+.6*q));s.mu(a,0,0,0,1+.03*tw,1+.05*max(0,np.sin(t*17))*(k>0));s.hn(a,-2*np.sin(t*1.7),0,3*np.sin(t*2.4));s.hd(a,-2.4*np.sin(t*1.5)+(2.2*np.sin(k*16)*np.exp(-k*3) if k>0 else 0),6*q*np.sin(t*1.1),-3*np.sin(t*1.9));return a
    def shot(s,t):
        k=t-s.hit;u=S01(np.clip(t/2.4,0,1));e=eo(max(0,k)/.2);return dict(fx=lerp(520,505,u),fy=lerp(860,740,u)+60*e,zoom=lerp(1.06,1.42,u)-.20*e+.08*(1-eo(t/.35)),px=lerp(-56,50,t/s.dur),dz=.12,rot=-.02*u*(1-e))
    def top(s,im,t):
        k=t-s.hit+.05;shade(im,1240,1670,.36*ss(0,.15,k));pop(im,k,'jh',1400,rot=-4,over=2.2);pop(im,t-(25.77-s.t0)+.05,'j2',1555,over=1.4);return im
class Crier(Scene):
    img='crier';dust=((170,210,245),40,(10,-12),8)
    def prep(s):
        s.arm=Puppet(172,440,120,150,(216,572),.4);s.hd=Puppet(300,515,80,95,(290,600),.35);s.mo=Puppet(312,548,26,24,None,.4);s.dr=Puppet(335,790,125,130,None,.4);s.bd=Puppet(270,800,150,300,(300,1130),.25);s.wo=Puppet(600,640,75,120,(600,780),.35);s.k1=Puppet(522,830,60,90,(522,930),.35);s.k2=Puppet(648,835,62,90,(648,930),.35);s.p=Puppet(70,890,80,110,(70,1000),.35);s.fl=Wave(443,28,478,60,'l',4,30,9);s.sdf=Sdf(['m1','m2','m3']);s.t=[30.68-s.t0,31.64-s.t0,32.61-s.t0]
    def beat(s,t): u=(t*3.33)%1;return (1-u)**2
    def anim(s,a,t):
        b=s.beat(t);s.fl(a,t);s.arm(a,-6+20*b,0,8*b);s.dr(a,0,0,0,1-.025*b,1+.018*b);s.mo(a,0,0,3*abs(np.sin(t*8)),1+.05*np.sin(t*8),1+.22*abs(np.sin(t*8)));s.hd(a,3*np.sin(t*5.2),0,-3*b);s.bd(a,1.3*np.sin(t*10.4),0,-3*b);s.wo(a,2*np.sin(t*4),0,2*np.sin(t*5));s.k1(a,3*np.sin(t*6.1),0,-6*abs(np.sin(t*6.1)));s.k2(a,-3*np.sin(t*5.6+1),0,-6*abs(np.sin(t*5.6+1)));s.p(a,2.4*np.sin(t*4.6));return a
    def shot(s,t): u=t/s.dur;k=t-s.t[2];e=np.exp(-max(0,k)*6) if k>0 else 0;return dict(fx=lerp(480,560,u),fy=lerp(1080,900,S01(min(1,u*2.6))),zoom=lerp(1.38,1.07,S01(min(1,u*2.4)))+.07*e,px=lerp(-60,60,u),dz=.10)
    def over(s,im,t):
        x,y=s.cam.pt(335,790,.5);u=(t*3.33)%1
        if u<.6: L=np.zeros((620,620,3),np.uint8);cv2.circle(L,(310,310),int(130+170*u),(110,190,240),6,cv2.LINE_AA);add_sprite(im,L,x,y,.55*(1-u/.6))
        return im
    def top(s,im,t):
        k=t-s.t[0]+.06
        if k>0:
            shade(im,150,640,.50);i=0 if t<s.t[1]-.30 else 1;t1=s.t[1] if i==0 else s.t[2];u=0.
            if t>s.t[0]+.4 and i==0: u=S01(np.clip((t-(s.t[1]-.42))/.36,0,1))
            if i==1: u=S01(np.clip((t-(s.t[2]-.38))/.36,0,1)) if t>s.t[1]+.2 else 0;
            if i==1 and u==0 and t<s.t[1]: i,u=0,S01(np.clip((t-(s.t[1]-.42))/.36,0,1))
            g=0 if i==0 else u;c0=lerp(np.array((255,250,245.)),np.array((150,235,255.)),g);c1=lerp(np.array((220,212,225.)),np.array((30,150,245.)),g);q=back(k/.26,1.8);e=np.exp(-max(0,t-s.t[2])*4) if t>s.t[2]-.02 else 0;add_sprite(im,glow(520,(70,90,130),2),540,390,.25+.6*e+.3*np.sin(np.pi*u));put(im,s.sdf.sprite(i,u,c0,c1),540,390,min(1,q*1.6),max(.05,.8+.2*q)+.10*e)
        return im
class Book(Scene):
    img='book';dust=((110,200,255),70,(3,-20),8)
    def prep(s): s.k1=Puppet(441,615,66,85,(441,690),.35);s.k2=Puppet(549,620,50,75,(549,690),.35);s.c=[Puppet(189,214,85,50,(189,0),.4),Puppet(567,250,105,55,(567,0),.4),Puppet(261,304,50,30,(261,0),.4)];s.lm=Flame(65,390,60,260);s.fl=Puppet(362,285,28,24,(350,290),.3);s.hit=33.75-s.t0
    def anim(s,a,t): s.k1(a,2.2*np.sin(t*3));s.k2(a,-2.0*np.sin(t*2.6));[f(a,1.6*np.sin(t*1.5+i*1.7)) for i,f in enumerate(s.c)];s.fl(a,0,3*np.sin(t*7));s.lm(a,t);return a
    def shot(s,t): u=t/s.dur;k=t-s.hit;e=np.exp(-k*8) if k>0 else 0;return dict(fx=lerp(500,560,S01(u)),fy=lerp(1010,930,u)+14*e*np.sin(k*60),zoom=lerp(1.26,1.08,S01(u)),px=lerp(-70,60,u),dz=.08,rot=.012*np.sin(t*1.2))
    def top(s,im,t): stamp(im,t-s.hit+.04,470);return im
class Rani(Scene):
    img='rani';dust=((60,130,255),90,(26,-60),8)
    def prep(s):
        s.arm=Puppet(228,196,130,240,(298,385),.45);s.hd=Puppet(360,300,66,80,(362,390),.35);s.f=Wave(424,215,720,470,'l',15,150,7);s.cp=Wave(110,460,320,760,'r',10,120,6);s.hh=Puppet(520,440,110,150,(470,640),.35);s.leg=Puppet(610,720,130,150,(500,690),.35);s.body=Puppet(430,760,330,520,(390,1080),.25);s.tail=Wave(170,800,300,1010,'t',9,110,4);s.men=Puppet(180,960,200,90,(180,1040),.2);s.sm=[Fog(4,(70,90,130)),Fog(12,(60,80,120))];g=np.random.default_rng(5);s.em=[(g.uniform(0,1080),g.uniform(500,2100),g.uniform(30,150),g.uniform(-420,-160),g.uniform(3,8),g.uniform(0,6)) for _ in range(90)];s.hit=36.84-s.t0;q=SW/W;x0,x1=int(150*.75),int(330*.75);y1=int((250*1.5+PAD/q)/2);m=np.zeros_like(s.D);m[:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),9);s.D[:]=s.D*(1-m)+.36*m
    def anim(s,a,t):
        s.f(a,t);s.cp(a,t);s.tail(a,t);k=back(np.clip((t-.10)/.7,0,1),1.6);s.men(a,0,0,-7*abs(np.sin(t*6)));s.leg(a,3.2*np.sin(t*3.4),0,-4*np.sin(t*3.4));s.hh(a,2.2*np.sin(t*2.7));s.hd(a,1.2*np.sin(t*1.9));s.arm(a,-7+7*k+1.2*np.sin(t*2.4));s.body(a,-1.6+1.6*k+.9*np.sin(t*1.8),0,-6*np.sin(t*1.8));return a
    def shot(s,t):
        k=t-s.hit;e=np.exp(-max(0,k)*6) if k>0 else 0;u=S01(np.clip((t)/1.2,0,1));v=np.clip((t-1.2)/3.8,0,1);return dict(fx=lerp(lerp(420,560,u),540,v),fy=lerp(lerp(560,900,u),905,v)+12*e*np.sin(k*55),zoom=lerp(lerp(1.75,1.20,u),1.06,S01(v))+.08*e,px=lerp(-60,60,t/s.dur),dz=.10*u,rot=-.02+.03*t/s.dur)
    def over(s,im,t):
        s.sm[0].draw(im,t,1050,560,90,.34);s.sm[1].draw(im,t,300,460,-60,.20)
        for x,y,vx,vy,r,ph in s.em:
            X=(x+vx*t+20*np.sin(ph+t*4))%1120-20;Y=1960-((1960-y-vy*t)%2000);add_sprite(im,glow(r*2.2,(60,150,255),1.5),X,Y,.55+.45*np.sin(ph+t*9))
        x,y=s.cam.pt(262,34,.5);q=(t-.75)/.5
        if 0<q<1:
            for ax in(0,1): n=120;w=np.exp(-np.abs(np.arange(-n,n+1))/26.);v=np.exp(-(np.arange(-n,n+1)/2.4)**2);L=(np.outer(v,w) if ax==0 else np.outer(w,v))[...,None]*np.array((250,250,255));add_sprite(im,(L*np.sin(np.pi*q)).astype(np.uint8),x,y)
        return im
    def top(s,im,t): k=t-s.hit+.06;kk=t-(38.40-s.t0)+.05;shade(im,1200,1620,.34*ss(0,.15,k));
    def top(s,im,t):
        k=t-s.hit+.06;off=ss(38.40-s.t0-.22,38.40-s.t0-.05,t)
        if k>0 and off<1:
            shade(im,1230,1620,.34*(1-off));q=back(k/.24,2.0);put(im,spr('y1'),540,1420,min(1,q*2)*(1-off),max(.05,1.6-.6*q))
        return im
class Immortal:
    """the faint misty fort of the first shot clears into the real one"""
    def __init__(s,t0,t1): s.t0,s.dur=t0,t1-t0;s.h=Hook(t0,t1);s.f=Fort1(t0,t1);s.fg=[Fog(21,(150,190,225)),Fog(23,(140,185,225))]
    def frame(s,t):
        k=S01(np.clip((t-1.10)/1.05,0,1));h=s.h;a=h.anim(h.src.copy(),t);u=t/s.dur;A=None
        if k<1: A=np.ascontiguousarray(warp(a,h.cam.maps(fx=520,fy=lerp(760,700,u),zoom=lerp(1.45,1.6,u),px=20,dz=.05)));h.over(A,t)
        if k>0:
            f=s.f;b=f.anim(f.src.copy(),t);B=np.ascontiguousarray(warp(b,f.cam.maps(fx=lerp(580,560,u),fy=lerp(880,840,u),zoom=lerp(1.46,1.20,S01(np.clip((t-1.1)/2.2,0,1))),px=lerp(-50,40,u),dz=.06)));birds(B,t,10,3,470,140,(110,95,80));B=cv2.addWeighted(B,1,B,.10*np.exp(-max(0,t-1.7)*3),0)
        im=A if k<=0 else (B if k>=1 else cv2.addWeighted(A,1-k,B,k,0));m=np.sin(np.pi*np.clip((t-.6)/2.0,0,1))
        if m>.01: s.fg[0].draw(im,t,560,620,240,.85*m);s.fg[1].draw(im,t,900,620,-260,.80*m);add_sprite(im,glow(900,(120,150,170),1.8),540,900,.55*m)
        s.h.du.draw(im,t)
        if t<.09: im=cv2.convertScaleAbs(im,alpha=1+.4*(1-t/.09))
        caption(im,s.t0+t);return im
class End(Map):
    e2t=45.11;gold=(78.57,25.45)
    def cities(s): return [(74.80,34.08,.45,-46),(73.31,28.02,.10,-46),(77.21,28.61,.02,-46),(85.14,25.61,.22,-46),(91.74,26.14,.36,-46),(79.09,21.15,.30,-46),(72.83,21.17,.42,48),(78.49,17.39,.55,-46),(80.27,13.08,.62,-46),(76.27,9.93,.70,48),(88.36,22.57,.50,48),(78.57,25.45,-.3,-46)]
ALL=dict(hook=Hook,build=Build,fort1=Fort1,roof=Roof,point=Point,far=Far,squint=Squint,far2=Far2,crier=Crier,book=Book,rani=Rani,immortal=Immortal,map=End)
