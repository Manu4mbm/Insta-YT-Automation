from eng import *
TL=[('hook',0,3.12),('city1',3.12,5.80),('sage',5.80,8.92),('snake',8.92,14.20),('sage2',14.20,17.05),('order',17.05,19.80),('dig',19.80,21.08),('tip',21.08,24.50),('panic',24.50,25.60),('refix',25.60,29.82),('gossip',29.82,32.42),('morph',32.42,35.80),('book',35.80,39.72),('slab',39.72,44.42),('today',44.42,47.60),('map',47.60,50.50)]
lerp=lambda a,b,u:a+(b-a)*u
S01=lambda u:u*u*(3-2*u)
class Scene:
    img='';dust=((190,215,255),34,(6,-16),6)
    def __init__(s,t0,t1):
        s.t0,s.dur=t0,t1-t0;s.src,s.D,s.m=load(s.img);s.cam=Cam(s.D);c,n,v,b=s.dust;s.du=Dust(n,c,sum(map(ord,s.img)),v=v,big=b);s.prep()
    def prep(s): pass
    def anim(s,a,t): return a
    def shot(s,t): return {}
    def over(s,im,t): return im
    def top(s,im,t): return im
    def frame(s,t):
        a=s.anim(s.src.copy(),t);s.M=s.cam.maps(**s.shot(t));im=np.ascontiguousarray(warp(a,s.M));im=s.over(im,t);s.du.draw(im,t)
        if t<.09 and s.t0>0: im=cv2.convertScaleAbs(im,alpha=1+.40*(1-t/.09),beta=8*(1-t/.09))
        im=s.top(im,t);caption(im,s.t0+t);return im
def puffs(im,pts,t,col=(95,135,175),g=.5):
    for X,Y,vx,vy,t0,r in pts:
        q=t-t0
        if 0<q<1.1: add_sprite(im,glow(int(r*(.5+1.6*q)//8*8+8),col,1.5),X+vx*q*(1-.35*q),Y+vy*q,g*np.sin(np.pi*min(1,q/1.1)))
class Hook(Scene):
    img='hook';dust=((120,190,255),40,(10,-14),8)
    def prep(s):
        y=np.arange(CH)[:,None];m=np.where((np.arange(SW)[None]>U(290,0)[0])&(np.arange(SW)[None]<U(416,0)[0])&(y<U(0,1092)[1]),s.m,0).astype(np.uint8);s.ob=np.where(m>12,np.clip(m.astype(int)*1.15,0,255),0).astype(np.uint8);s.bg=inpaint_big(s.src,s.ob,13,4,3);g=np.random.default_rng(2);s.pf=[(530+g.uniform(-70,70),0,g.uniform(-260,260),g.uniform(-120,-20),g.uniform(0,2.8),g.uniform(26,64)) for _ in range(46)]
    def ang(s,t): return 5.2*np.sin(2*np.pi*1.22*t)*(.55+.45*ss(1.2,1.7,t))*(1-.35*ss(2.3,3.1,t))
    def anim(s,a,t):
        M=cv2.getRotationMatrix2D(U(353,1090),-s.ang(t),1);M[1,2]+=3*abs(np.sin(2*np.pi*1.22*t));return blend(s.bg.copy(),cv2.warpAffine(s.src,M,(SW,CH),flags=cv2.INTER_CUBIC),cv2.warpAffine(s.ob,M,(SW,CH)))
    def shot(s,t): u=t/3.12;return dict(fx=540,fy=785-15*u,zoom=.95+.045*u+.10*(1-eo(t/.5)),px=44*(2*u-1),dz=.05*u,free=True)
    def over(s,im,t):
        X,Y=s.cam.pt(353,1082,.5);puffs(im,[(p[0]-530+X,Y,*p[2:]) for p in s.pf],t,(60,95,140),.24);return im
    def top(s,im,t):
        shade(im,150,640,.42);w=[c for c in CAP[0]['t']]
        q=eo((t+.25)/.25);put(im,spr('h1'),540,262,q,.93+.07*q);q=back((t-w[5]+.16)/.30,1.8)
        if q>0: a=spr('h2');r=2.2*np.sin(2*np.pi*1.22*(t-w[5]))*np.exp(-(t-w[5])*.9);M=cv2.getRotationMatrix2D((540,120),r,1);put(im,cv2.warpAffine(a,M,(1080,240)),540,424,min(1,q*1.5),max(.05,.75+.25*q))
        return im
class City1(Scene):
    img='city';dust=((150,205,255),44,(12,-8),8)
    def prep(s): s.f1=Fog(5,(200,200,235));s.f2=Fog(9,(190,190,230));s.w=(383,695)
    def shot(s,t): u=S01(min(1,t/s.dur));return dict(fx=lerp(540,570,u),fy=lerp(900,1010,u),zoom=lerp(1.02,1.62,u),px=lerp(-30,20,u),dz=lerp(0,.30,u))
    def birds(s,im,t,n=9,seed=3,y0=560,sp=150,col=(38,34,52)):
        g=np.random.default_rng(seed)
        for i in range(n):
            x,y,ph,z=g.uniform(-420,500),g.uniform(-90,110),g.uniform(0,6.3),g.uniform(.7,1.5);X=x+t*sp*z+180;Y=y0+y-t*14;f=np.sin(t*(11+z*2)+ph);w=17*z
            cv2.polylines(im,[np.int32([((X-w)*8,(Y-.62*w*f)*8),((X-w*.4)*8,(Y-.10*w*(1+f))*8),(X*8,Y*8),((X+w*.4)*8,(Y-.10*w*(1+f))*8),((X+w)*8,(Y-.62*w*f)*8)])],False,col,max(2,int(3*z)),cv2.LINE_AA,3)
    def over(s,im,t):
        s.f1.draw(im,t,560,420,60,.30);s.f2.draw(im,t,900,460,-80,.20);s.birds(im,t);X,Y=s.cam.pt(s.w[0],s.w[1],.35);add_sprite(im,glow(150,(60,150,235),2.2),X,Y,.55*ss(1.2,2.2,t));return im
class Sage(Scene):
    img='sage';dust=((130,205,255),44,(8,-12),8);close=False
    def prep(s):
        s.king=Puppet(150,300,105,125,(150,430));s.sg=Puppet(490,440,95,110,(500,560));s.arm=Puppet(528,735,70,110,(500,640));s.f1=Puppet(333,95,75,55,(290,95));s.f2=Puppet(556,155,50,50,(540,155));s.body=Puppet(165,640,150,260,(165,1040));s.bd=Puppet(480,640,60,110,(480,540))
    def anim(s,a,t):
        T=t+(5 if s.close else 0);s.f1(a,0,5*np.sin(T*5),4*np.sin(T*7.3),1+.05*np.sin(T*6));s.f2(a,0,4*np.sin(T*5.6+1),3*np.sin(T*8));s.body(a,.6*np.sin(T*1.7),0,0,1,1+.006*np.sin(T*2.4));s.king(a,-3.2+4.2*S01(np.clip((t-.2)/1.0,0,1))+1.1*np.sin(T*2.1) if not s.close else 2.6*np.sin(T*2.0))
        s.sg(a,2.6*np.sin(T*4.3)*(.4+.6*np.sin(T*1.3)**2),0,2*np.sin(T*4.3));s.arm(a,0,3*np.sin(T*5.4),7*np.sin(T*5.4));s.bd(a,1.6*np.sin(T*3.1));return a
    def shot(s,t):
        u=t/s.dur
        if s.close: v=S01(min(1,u*1.1));return dict(fx=lerp(330,520,v),fy=lerp(590,560,v),zoom=lerp(1.62,1.30,v),px=lerp(50,-40,u),sy=900,dz=.05)
        return dict(fx=lerp(560,500,S01(u)),fy=lerp(880,800,u),zoom=lerp(1.05,1.26,u)+.10*(1-eo(t/.4)),px=lerp(-60,50,u),dz=.10*u)
    def over(s,im,t):
        X,Y=s.cam.pt(500,120,0);add_sprite(im,glow(700,(45,80,165),2.1),X,Y,.36+.06*np.sin(t*2)+(.35*ss(1.3,2.2,t) if s.close else 0));return im
    def top(s,im,t):
        if not s.close: put(im,spr('src1'),540,1500,.9*ss(.2,.5,t))
        return im
class Sage2(Sage): close=True
class Snake(Scene):
    img='snake';dust=((210,235,120),70,(3,-12),10)
    def prep(s):
        s.hood=Puppet(355,850,215,250,(355,1010),.25);s.head=Puppet(355,790,100,90,(355,860),.4);s.eyes=[(316,790),(393,790)];s.f1=Fog(7,(170,190,60));s.f2=Fog(11,(150,170,50));s.cr=[(165,462,60),(480,430,60),(265,1140,50),(505,1125,55),(610,1120,50),(170,1160,45)];g=np.random.default_rng(6);s.dr=[(g.uniform(40,680),g.uniform(470,620),g.uniform(0,5.2),g.uniform(2,4.5)) for _ in range(34)];s.soil=[(g.uniform(300,420),g.uniform(120,460),g.uniform(-60,60),g.uniform(0,3.4),g.uniform(2,6)) for _ in range(50)]
        yy=np.arange(CH);s.ref=int(U(0,1205)[1]);s.gy2,s.gx2=np.mgrid[s.ref:CH,0:SW].astype(np.float32)
    def anim(s,a,t):
        b=np.sin(t*1.9);s.hood(a,1.3*np.sin(t*1.15),0,0,1+.028*b,1+.016*b);s.head(a,2.2*np.sin(t*1.15+.4),5*np.sin(t*1.15),3*b)
        for x,y,r in s.cr: add_sprite(a,glow(r*3.2,(150,175,30),2),*U(x,y),.45+.35*np.sin(t*2.6+x))
        for x,y in s.eyes:
            X,Y=U(x+2.6*np.sin(t*1.15),y+1.4*b);g=.35+.65*ss(3.0,3.9,t);add_sprite(a,glow(92,(30,150,235),2.2),X,Y,(.75+.25*np.sin(t*5))*g);add_sprite(a,glow(26,(150,235,255),1.5),X,Y,.75*g)
        k=(t-3.35)%1.5 if t>3.35 else 9   # tongue
        if k<.42:
            L=44*np.sin(np.pi*k/.42)*K/1.75;X,Y=U(355,836);w=5*np.sin(k*52);p=[(X,Y),(X+w*.4,Y+L*.6),(X+w,Y+L)];cv2.polylines(a,[np.int32(p)],False,(48,40,190),6,cv2.LINE_AA)
            for q in(-1,1): cv2.line(a,tuple(map(int,p[-1])),(int(X+w+q*L*.30),int(Y+L*1.42)),(48,40,190),5,cv2.LINE_AA)
        a[s.ref:]=cv2.remap(a,s.gx2+5*np.sin(s.gy2/7+t*6),s.gy2+3*np.sin(s.gx2/40+t*4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);return a
    def shot(s,t):
        p=S01(np.clip((t-.10)/3.05,0,1));q=S01(np.clip((t-3.15)/.7,0,1));r=np.clip((t-3.9)/1.4,0,1);fy=lerp(500,1060,p);z=lerp(1.95,1.62,p);fx=532
        fy=lerp(fy,1215,q);z=lerp(z,1.20,q)+.24*S01(r);return dict(fx=fx,fy=fy+30*r,zoom=z,px=30*np.sin(t*1.1),dz=.06,rot=.012*np.sin(t*1.4))
    def over(s,im,t):
        s.f1.draw(im,t,980,520,60,.35*ss(2.2,3.4,t));s.f2.draw(im,t,1260,460,-70,.40*ss(2.2,3.4,t))
        for x,y,t0,r in s.dr:
            q=(t+3-t0)%2.2;X,Y=s.cam.pt(x,y+600*q*q*.5,.3)
            if 0<Y<H: add_sprite(im,glow(r*2.2,(240,235,170),1.2),X,Y,.8)
        for x,y,vx,t0,r in s.soil:
            q=t-t0
            if 0<q<.9:
                X,Y=s.cam.pt(x+vx*q,y+420*q*q,.5)
                if 0<Y<H: cv2.circle(im,(int(X),int(Y)),int(r*1.2),(38,60,92),-1,cv2.LINE_AA)
        return im
class Order(Scene):
    img='order';dust=((140,200,255),34,(26,-8),8)
    def prep(s): s.hand=Puppet(262,790,190,190,(262,790),.45);s.head=Puppet(452,235,170,230,(452,430),.35);s.brow=Puppet(486,232,55,34,None,.3);s.sash=Puppet(140,1090,230,150,(420,1090),.2);s.f1=Puppet(66,95,60,50,(40,95));s.f2=Puppet(182,232,50,45,(160,232));s.hit=19.03-s.t0
    def anim(s,a,t):
        k=t-s.hit;s.f1(a,0,5*np.sin(t*5.5),4*np.sin(t*7));s.f2(a,0,4*np.sin(t*5+1),3*np.sin(t*8));s.sash(a,1.8*np.sin(t*3.3),0,9*np.sin(t*3.3+.8));s.brow(a,0,0,-9*ss(.35,.65,t)*ss(1.6,1.3,t));s.head(a,-2.6*ss(.2,.7,t)+3.2*ss(s.hit-.15,s.hit,t)+.8*np.sin(t*2.3))
        g=.10*ss(s.hit-.35,s.hit-.1,t);z=1-g if k<0 else 1-.10+.26*back(k/.22,2.2);s.hand(a,0,0,(-14*g/.10 if k<0 else 16*min(1,k/.15)),z,z);return a
    def shot(s,t):
        k=t-s.hit;u=t/s.dur;z=lerp(1.03,1.13,u);fy=lerp(930,900,u);fx=560;dz=.06
        if k>0: e=np.exp(-k*6);z+=.22*eo(k/.18);fy=lerp(900,980,eo(k/.2))+30*e*np.sin(k*60);fx=lerp(560,500,eo(k/.2))+24*e*np.cos(k*52);dz=.06+.26*eo(k/.18)
        return dict(fx=fx,fy=fy,zoom=z,px=lerp(-46,30,u),dz=dz,rot=.0 if k<0 else .02*np.exp(-k*6)*np.sin(k*44))
    def top(s,im,t):
        k=t-s.hit+.02
        if k>0:
            im=flash(im,.55*np.exp(-k*14));q=back(k/.20,2.6);j=9*np.exp(-k*5);M=cv2.getRotationMatrix2D((540,165),-5+1.5*np.sin(k*40)*np.exp(-k*6),1);shade(im,1230,1640,.40);put(im,cv2.warpAffine(spr('khodo'),M,(1080,330)),540+j*np.sin(k*70),1420+j*np.cos(k*63),1,max(.05,1.5-.5*q))
        return im
class Dig(Scene):
    img='dig';dust=((110,170,215),70,(30,-20),14)
    def prep(s):
        s.p=Sway(351,840,0,70,150);s.w1=Puppet(110,800,150,190,(130,930),.3);s.w2=Puppet(625,960,170,220,(690,1100),.3);s.l=Puppet(120,630,170,90,None,.3);s.r=Puppet(620,630,150,90,None,.3);g=np.random.default_rng(8);s.cl=[(g.uniform(230,470),g.uniform(800,930),g.uniform(-420,420),g.uniform(-900,-250),g.uniform(-.3,1.1),g.uniform(4,15)) for _ in range(80)];s.pf=[(g.uniform(150,950),g.uniform(1150,1420),g.uniform(-160,160),g.uniform(-190,-40),g.uniform(-.6,1.1),g.uniform(60,150)) for _ in range(44)]
    def anim(s,a,t):
        p=np.sin(t*2*np.pi*1.9);u=eo(t/s.dur);s.p(a,-2.0*u+1.0*p,26*u+5*p);s.w1(a,4.5*p,0,6*p);s.w2(a,-4.5*np.sin(t*2*np.pi*1.9+.9),0,6*p);s.l(a,0,-9*max(0,p));s.r(a,0,9*max(0,p));return a
    def shot(s,t): u=t/s.dur;return dict(fx=540+8*np.sin(t*41),fy=lerp(1090,850,S01(u))+9*np.sin(t*47),zoom=lerp(1.32,1.10,u),px=lerp(-60,50,u),dz=.10,rot=.006*np.sin(t*37))
    def over(s,im,t):
        puffs(im,s.pf,t,(80,120,160),.34)
        for x,y,vx,vy,t0,r in s.cl:
            q=t-t0
            if 0<q<1.0:
                X,Y=s.cam.pt(x,y,.4);X+=vx*q;Y+=vy*q+1500*q*q;R=int(r*(1+.5*q));cv2.ellipse(im,(int(X),int(Y)),(R,int(R*.72)),q*420+r*30,0,360,(42,66,104),-1,cv2.LINE_AA);cv2.ellipse(im,(int(X-R*.2),int(Y-R*.25)),(int(R*.55),int(R*.35)),q*420+r*30,0,360,(70,104,150),-1,cv2.LINE_AA)
        return im
class Tip(Scene):
    img='tip';dust=((120,120,190),60,(4,-26),12)
    def prep(s):
        s.rv=22.70-s.t0;s.fallt=s.rv+.42;f=s.src.astype(np.float32);g=f.mean(2,keepdims=True);r=np.clip((f[:,:,2]-np.maximum(f[:,:,0],f[:,:,1])-14)/50,0,1);s.red=(cv2.GaussianBlur(r,(0,0),3)*255).astype(np.uint8);s.dark=blend(s.src,(g*np.array([.62,.52,.50])).clip(0,255).astype(np.uint8),s.red)
        x,y=map(int,U(353,700));R=62;s.x,s.y,s.R=x,y,R;roi=s.src[y-R:y+R,x-R:x+R];yy,xx=np.mgrid[-R:R,-R:R];al=np.clip((30-np.hypot(xx,(yy-2)*.72))/7,0,1);s.dp=np.dstack([roi,(al*255).astype(np.uint8)]).copy();m=np.zeros((2*R,2*R),np.uint8);cv2.ellipse(m,(R,R+8),(32,50),0,0,360,255,-1);m[:R-34]=0;s.nod=s.src.copy();s.nod[y-R:y+R,x-R:x+R]=blend(roi,cv2.GaussianBlur(cv2.inpaint(roi,m,7,cv2.INPAINT_TELEA),(0,0),2),cv2.GaussianBlur(m,(0,0),3))
        g=np.random.default_rng(3);s.sp=[(g.uniform(-240,240),g.uniform(-760,-260),g.uniform(3,9)) for _ in range(26)]
    def anim(s,a,t):
        k=t-s.rv;g=ss(-.05,.28,k)
        base=s.nod if t>s.fallt else s.src
        a=base.copy() if g>=1 else (s.dark.copy() if g<=0 else cv2.addWeighted(base,float(g),s.dark,float(1-g),0))
        if k>0: add_sprite(a,glow(760,(24,14,150),1.9),*U(355,985),(.40+.14*np.sin(t*6))*g);add_sprite(a,glow(330,(30,20,190),2),*U(355,560),(.32+.10*np.sin(t*6+1))*g)
        return a
    def shot(s,t):
        k=t-s.rv
        if k<0: u=S01(np.clip(t/s.rv,0,1));return dict(fx=530,fy=lerp(330,900,u),zoom=lerp(1.75,1.62,u),px=lerp(-40,10,u),dz=.10)
        u=S01(np.clip((k-.25)/1.1,0,1));return dict(fx=535,fy=lerp(900,1010,u),zoom=lerp(1.62,1.08,u)+.10*np.exp(-k*9),px=lerp(10,50,u),dz=.10,rot=.012*np.sin(k*30)*np.exp(-k*5))
    def over(s,im,t):
        q=t-s.fallt;F=.52
        if 0<=q<F: X,Y=s.cam.pt(353,700,.45);X2,Y2=s.cam.pt(353,985,.2);Y+=(Y2-Y)*(q/F)**2;st=1+.6*q/F;z=s.cam.last[2]*.857;put(im,cv2.resize(s.dp,None,fx=z*(1-.15*q/F),fy=z*st),X,Y,1);add_sprite(im,glow(90,(40,30,200),2),X,Y,.7)
        k=q-F
        if k>0:
            X,Y=s.cam.pt(353,985,.2)
            for r0 in(0,.12,.24):
                e=k-r0
                if 0<e<.8: L=np.zeros((260,760,3),np.uint8);cv2.ellipse(L,(380,130),(int(30+420*e),int(9+120*e)),0,0,360,(90,80,255),max(1,int(9*(1-e/.8))),cv2.LINE_AA);add_sprite(im,L,X,Y,1-e/.8)
            for vx,vy,r in s.sp:
                if k<.7: add_sprite(im,glow(r*2.2,(70,50,245),1.2),X+vx*k,Y+vy*k+1300*k*k,1-k/.7)
            im=flash(im,.26*np.exp(-k*7),(30,20,170))
            # two old eyes open far below
            o=ss(.12,.42,k)*(1-(ss(.62,.68,k)-ss(.72,.78,k)))
            if o>.02:
                for sx in(-1,1):
                    ex,ey=X+sx*92*s.cam.last[2],Y+6;L=np.zeros((160,220,3),np.uint8);cv2.ellipse(L,(110,80),(50,int(max(1,25*o))),sx*11,0,360,(40,190,255),-1,cv2.LINE_AA);cv2.ellipse(L,(110,80),(6,int(max(1,23*o))),0,0,360,(0,10,30),-1,cv2.LINE_AA);L=cv2.add(L,cv2.convertScaleAbs(cv2.GaussianBlur(L,(0,0),17),alpha=.9));add_sprite(im,L,ex,ey,.95)
        return im
class Panic(Scene):
    img='panic';dust=((90,90,230),40,(4,-60),8)
    def prep(s):
        s.hd=Puppet(360,470,330,430,(360,900),.35);s.e1=Puppet(300,454,30,24,None,.45);s.e2=Puppet(434,454,30,24,None,.45);s.mo=Puppet(360,660,95,80,None,.4);d=cv2.resize(cv2.imread('dep/panic.png',-1).astype(np.float32)/65535,(SW,SH));d=np.concatenate([np.zeros((PAD,SW),np.float32),d]);s.sky=cv2.GaussianBlur((ss(.16,.08,d)*255).astype(np.uint8),(0,0),4);g=np.random.default_rng(5);s.sw=[(g.choice([g.uniform(150,240),g.uniform(480,580)]),g.uniform(300,470),g.uniform(-160,160),g.uniform(-420,-120),g.uniform(-.2,.9),g.uniform(6,12)) for _ in range(26)]
    def anim(s,a,t):
        s.e1(a,0,6*np.sin(t*39),3*np.sin(t*31));s.e2(a,0,6*np.sin(t*39),3*np.sin(t*31));s.mo(a,0,0,0,1+.05*np.sin(t*26),1+.09*np.sin(t*26));s.hd(a,2.1*np.sin(t*2*np.pi*6.5),6*np.sin(t*2*np.pi*6.5),-10*eo(t/.2)+3*np.sin(t*20))
        f=max(np.exp(-abs(t-.16)*22),np.exp(-abs(t-.62)*22))
        if f>.05: L=cv2.cvtColor(s.sky,cv2.COLOR_GRAY2BGR);a=cv2.add(a,cv2.convertScaleAbs(cv2.multiply(L,np.full_like(L,(235,205,190)),scale=1/255),alpha=float(.55*f)))
        return a
    def shot(s,t): k=eo(t/.22);return dict(fx=540+6*np.sin(t*50),fy=lerp(980,860,k)+5*np.sin(t*43),zoom=lerp(1.75,1.22,k)+.10*t,px=30*np.sin(t*4),dz=.16)
    def over(s,im,t):
        for x,y,vx,vy,t0,r in s.sw:
            q=t-t0
            if 0<q<.8: X,Y=s.cam.pt(x,y,.6);X+=vx*q;Y+=vy*q+1300*q*q;add_sprite(im,glow(r*2,(255,225,190),1.1),X,Y,.95)
        return im
class Refix(Scene):
    img='refix';dust=((110,180,240),50,(14,-14),10)
    def prep(s):
        s.p=Sway(338,1078,0,82,170);s.a1=Puppet(190,700,150,260,(120,960),.3);s.a2=Puppet(470,720,140,240,(560,960),.3);s.hm=Puppet(465,905,95,80,(560,940),.35);s.hd=Puppet(505,850,80,80,(540,920),.35);s.tk=[Puppet(47,455,40,45,(47,500),.3),Puppet(92,508,30,35,(92,540),.3)];g=np.random.default_rng(4);s.pf=[(0,0,g.uniform(-280,280),g.uniform(-150,-20),g.uniform(0,4.0),g.uniform(26,70)) for _ in range(54)]
    def beat(s,t): return max(0,np.sin(t*2*np.pi*2.0))
    def anim(s,a,t):
        am=lerp(1.1,1.5,min(1,t/1.5))+2.0*ss(2.6,3.2,t);w=2*np.pi*.95*t;g=am*np.sin(w);s.g=g;s.p(a,g,0);s.a1(a,1.8*np.sin(w-.4),4*np.sin(w-.4));s.a2(a,1.8*np.sin(w-.4),4*np.sin(w-.4));b=s.beat(t);s.hm(a,-13*b,0,0);s.hd(a,3*b);[f(a,0,0,0,1+.12*np.sin(t*19+i),1+.16*np.sin(t*23+i*2)) for i,f in enumerate(s.tk)];return a
    def shot(s,t):
        u=t/s.dur;k=S01(np.clip((t-1.55)/.5,0,1));return dict(fx=lerp(540,520,u),fy=lerp(1010,905,k)-20*u,zoom=lerp(1.30,1.05,k)+.05*u,px=lerp(-50,45,u),dz=.08,rot=.010*np.sin(t*1.9)*k)
    def over(s,im,t):
        X,Y=s.cam.pt(338,1075,.5);puffs(im,[(X+p[2]*.25,Y,*p[2:]) for p in s.pf],t,(80,125,170),.36)
        for x,y in((47,455),(92,508)): X,Y=s.cam.pt(x,y,.1);add_sprite(im,glow(120,(40,120,220),2),X,Y,.5+.2*np.sin(t*21+x))
        return im
class Gossip(Scene):
    img='gossip';dust=((130,205,255),44,(8,-12),8)
    def prep(s): s.a=Puppet(205,500,130,150,(215,640),.35);s.b=Puppet(405,545,95,130,(405,700),.35);s.c=Puppet(560,510,105,130,(590,640),.35);s.bel=Puppet(225,760,170,170,None,.3);s.hand=Puppet(90,745,75,65,(130,770),.35);s.tas=[Puppet(150,95,50,120,(150,0),.2),Puppet(62,300,45,110,(62,190),.2)];s.fl=[(440,970),(465,962),(630,1130),(500,975)];s.hit=30.92-s.t0
    def anim(s,a,t):
        L=np.abs(np.sin(t*2*np.pi*2.3));s.a(a,3.6*np.sin(t*7.2),0,-9*L);s.bel(a,0,0,-5*L,1+.018*L,1+.02*L);s.hand(a,6*np.sin(t*7.2+1));s.b(a,2.4*np.sin(t*9+.7),0,-5*np.abs(np.sin(t*8.5)));s.c(a,2.2*np.sin(t*4.1),5*np.sin(t*4.1));[f(a,3*np.sin(t*1.9+i)) for i,f in enumerate(s.tas)];return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(520,560,u),fy=lerp(960,820,S01(min(1,u*1.6))),zoom=lerp(1.34,1.10,S01(min(1,u*1.5))),px=lerp(-60,55,u),dz=.10)
    def top(s,im,t):
        k=t-s.hit
        if k>-.05:
            shade(im,130,620,.52);q=back((k+.05)/.22,2);put(im,spr('k1'),540,275,min(1,q*2),max(.05,q));k2=t-(31.48-s.t0)
            if k2>-.05: q=back((k2+.05)/.22,2.2);r=8*np.sin(k2*2*np.pi*1.7)*np.exp(-k2*1.1);M=cv2.getRotationMatrix2D((180,60),r,1);put(im,cv2.warpAffine(spr('k2'),M,(1080,250)),540,455,min(1,q*2),max(.05,q))
        return im
class Morph(City1):
    def prep(s):
        City1.prep(s);from scipy.ndimage import distance_transform_edt as D
        def sd(k): a=spr(k)[:,:,3]>127;return (D(a)-D(~a)).astype(np.float32)
        s.a,s.b=sd('m1'),sd('m2');s.t1=33.58-s.t0;s.t2=34.54-s.t0;s.t3=35.10-s.t0
    def shot(s,t): u=S01(min(1,t/s.dur));return dict(fx=lerp(600,540,u),fy=lerp(1010,820,u),zoom=lerp(1.30,1.04,u),px=lerp(40,-40,u),dz=lerp(.18,.02,u))
    def over(s,im,t):
        s.f1.draw(im,t+4,760,420,60,.30);s.f2.draw(im,t+4,1060,460,-80,.20);s.birds(im,t,11,8,700,170);return im
    def top(s,im,t):
        k=t-s.t1
        if k>-.08:
            shade(im,170,820,.34);u=S01(np.clip((t-s.t2)/(s.t3-s.t2+.05),0,1));f=s.a*(1-u)+s.b*u-2.0*np.sin(np.pi*u);q=back((k+.08)/.28,1.8);al=np.clip(f*.9+.5,0,1);ed=np.clip((f+9)*.35,0,1);h,w=f.shape;y=np.linspace(0,1,h)[:,None,None]
            c0=np.array((255,250,245.)) *(1-u)+np.array((150,235,255.))*u;c1=np.array((215,205,225.))*(1-u)+np.array((30,150,245.))*u;face=c0*(1-y)+c1*y;A=np.maximum(al,ed*.92);rgb=(face*al[...,None]+np.array((20,14,40.))*(1-al[...,None]));sp=np.dstack([np.broadcast_to(rgb,(h,w,3)),A*255]).clip(0,255).astype(np.uint8)
            e=np.exp(-max(0,t-s.t3)*4) if t>s.t3-.02 else 0;add_sprite(im,glow(620,(85,90,135),2),540,500,.30*q+.8*e+.35*np.sin(np.pi*u));put(im,sp,540,500,min(1,q*1.6),max(.05,.8+.2*q)+.10*e)
            if u>0:
                g=np.random.default_rng(12)
                for i in range(46):
                    q2=t-s.t2-g.uniform(0,.55);x,y_,vx,vy,r=g.uniform(200,880),g.uniform(400,600),g.uniform(-150,150),g.uniform(-240,60),g.uniform(4,11)
                    if 0<q2<1: add_sprite(im,glow(r*1.8,(120,215,255),1.4),x+vx*q2,y_+vy*q2+120*q2*q2,1-q2)
        return im
class Book(Scene):
    img='book';dust=((110,200,255),70,(3,-20),8)
    def prep(s): s.k=Puppet(145,790,110,190,(150,980),.3);s.sn=Puppet(480,700,75,110,(500,830),.3);s.sn2=Puppet(430,680,45,45,(480,700),.35);s.p=Sway(405,900,60,40,90);s.fl=[Puppet(x,y,34,30,(x-12,y),.3) for x,y in((292,462),(692,512),(765 if 0 else 610,620))];s.lm=(5,140);s.hit=36.79-s.t0
    def anim(s,a,t):
        s.k(a,1.8*np.sin(t*2.6));s.sn(a,2.4*np.sin(t*2.1),4*np.sin(t*2.1));s.p(a,.7*np.sin(t*1.7+.6));[f(a,0,3*np.sin(t*6+i),2*np.sin(t*8+i)) for i,f in enumerate(s.fl)];add_sprite(a,glow(620,(30,85,150),2),*U(20,170),.35+.05*np.sin(t*9));return a
    def shot(s,t):
        u=t/s.dur;k=t-s.hit;e=np.exp(-max(0,k)*8) if k>0 else 0;return dict(fx=lerp(620,520,S01(u)),fy=lerp(1010,930,u)+14*e*np.sin(k*60),zoom=lerp(1.30,1.08,S01(u)),px=lerp(70,-60,u),dz=.08,rot=.012*np.sin(t*1.2))
    def top(s,im,t):
        k=t-s.hit+.04
        if k>0:
            q=np.clip(k/.13,0,1);sc=lerp(2.3,1.,eo(q));L=np.zeros((270,640,4),np.uint8);L[:,:,:3]=(36,34,196);m=np.zeros((270,640),np.uint8);cv2.rectangle(m,(12,12),(627,257),255,11,cv2.LINE_AA);cv2.rectangle(m,(32,32),(607,237),255,3,cv2.LINE_AA);a=spr('st')[:,220:860,3];m[25:245]=np.maximum(m[25:245],a)
            g=np.random.default_rng(1).random((68,160)).astype(np.float32);g=cv2.resize(cv2.GaussianBlur(g,(0,0),.8),(640,270));L[:,:,3]=(m*np.clip(.62+(g-.40)*3.2,.45,1)).astype(np.uint8);bg=np.zeros((270,640),np.uint8);cv2.rectangle(bg,(12,12),(627,257),255,-1);P=np.zeros((420,760,4),np.uint8);P[75:345,60:700]=L
            B=np.zeros((420,760,4),np.uint8);B[75:345,60:700,:3]=(200,232,246);B[75:345,60:700,3]=(bg*.93).astype(np.uint8);M=cv2.getRotationMatrix2D((380,210),7,1);put(im,cv2.warpAffine(B,M,(760,420)),540,400,min(1,q*1.5),sc);put(im,cv2.warpAffine(P,M,(760,420)),540,400,min(1,q*1.5),sc)
        return im
class Slab(Scene):
    img='slab';dust=((120,200,245),56,(4,-10),8)
    def prep(s):
        cw,ch=760,2050;quad=np.float32([U(222,247),U(484,242),U(484,950),U(222,955)]);s.H=cv2.getPerspectiveTransform(np.float32([(0,0),(cw,0),(cw,ch),(0,ch)]),quad);s.L=[];Y=dict(s1=560,s2=720,s3=900,s4=1090)
        for k in('s1','s2','s3','s4','s3a'):
            a=spr(k)[:,:,3];x0,x1=(212,868) if k in('s3','s3a') else (250,826);a=a[:,x0:x1];a=cv2.resize(a,(700,int(a.shape[0]*700/a.shape[1])),interpolation=cv2.INTER_AREA);C=np.zeros((ch,cw),np.uint8);y=Y[k[:2]];C[y:y+a.shape[0],30:730]=a;s.L.append(cv2.warpPerspective(C,s.H,(SW,CH),flags=cv2.INTER_AREA))
        s.hi=s.L.pop();s.x0,s.x1=U(222,0)[0],U(484,0)[0];s.t1=[.15,.55,.95,1.35];s.hit=43.68-s.t0;g=np.random.default_rng(3);s.ch=[(g.uniform(0,1),g.uniform(0,1.9),g.uniform(-160,160),g.uniform(-220,40),g.uniform(2,6)) for _ in range(90)];s.fl=Puppet(43,695,30,60,(43,740),.3)
        s.yl=[(247+(Y[k]+60)/ch*705) for k in('s1','s2','s3','s4')]
    def anim(s,a,t):
        s.fl(a,0,2*np.sin(t*13),0,1+.05*np.sin(t*17),1+.09*np.sin(t*21));add_sprite(a,glow(520,(25,80,150),2),*U(43,690),.40+.09*np.sin(t*15)+.05*np.sin(t*23));m=np.zeros((CH,SW),np.uint8);xs=np.arange(SW)
        for L,t0 in zip(s.L,s.t1):
            u=(t-t0)/.62
            if u<=0: continue
            c=(np.clip((s.x0+u*(s.x1-s.x0+30)-xs)/12,0,1)*255).astype(np.uint8);m=cv2.max(m,cv2.multiply(L,np.repeat(c[None],CH,0),scale=1/255))
        y0,y1=int(U(0,380)[1]),int(U(0,720)[1]);x0,x1=int(s.x0),int(s.x1);r=a[y0:y1,x0:x1];n=m[y0:y1,x0:x1]
        dk=cv2.convertScaleAbs(r,alpha=.34);lt=cv2.convertScaleAbs(r,alpha=1.30,beta=22);r[:]=blend(r,lt,cv2.convertScaleAbs(np.roll(np.roll(n,2,0),2,1),alpha=.75));r[:]=blend(r,dk,n)
        k=ss(s.hit-.10,s.hit+.18,t)
        if k>0: h=s.hi[y0:y1,x0:x1];r[:]=blend(r,np.full_like(r,(90,205,255)),cv2.convertScaleAbs(h,alpha=float(.95*k)));g=cv2.GaussianBlur(h,(0,0),11);r[:]=cv2.add(r,cv2.merge([cv2.convertScaleAbs(g,alpha=float(q*k)) for q in(.03,.20,.42)]))
        return a
    def shot(s,t):
        u=S01(np.clip(t/3.3,0,1));k=S01(np.clip((t-s.hit+.15)/.45,0,1));return dict(fx=lerp(lerp(560,530,u),508,k),fy=lerp(lerp(900,860,u),880,k),zoom=lerp(lerp(1.10,1.62,u),1.85,k),px=lerp(-70,40,t/s.dur),dz=.05,rot=-.012+.012*u)
    def over(s,im,t):
        for a,t0,vx,vy,r in s.ch:
            q=t-t0-.15
            if 0<q<.7:
                li=min(3,int(t0/.48));X,Y=s.cam.pt(222+262*(((t0-.40*li)/.62)%1),s.yl[li],.4);cv2.circle(im,(int(X+vx*q),int(Y+vy*q+900*q*q)),int(r),(120,165,200),-1,cv2.LINE_AA)
        return im
    def top(s,im,t):
        k=t-s.hit+.05
        if k>0: q=back(k/.22,1.8);shade(im,1230,1590,.35);put(im,spr('big'),540,1405,min(1,q*2),max(.05,.7+.3*q))
        put(im,spr('src2'),540,1545,.9*ss(.4,.8,t));return im
class Today(Scene):
    img='today';dust=((255,240,225),16,(6,-8),0)
    def prep(s):
        s.pp=[Puppet(105,945,70,130,(105,1060),.3),Puppet(195,955,55,130,(195,1060),.3),Puppet(562,940,60,140,(562,1070),.3),Puppet(632,950,50,130,(632,1070),.3),Puppet(520,1020,35,80,(520,1080),.3)];y=np.arange(CH)[:,None];x=np.arange(SW)[None];d=cv2.resize(cv2.imread('dep/today.png',-1).astype(np.float32)/65535,(SW,SH));d=np.concatenate([np.zeros((PAD,SW),np.float32),d]);m=((x>U(353,0)[0])&(x<U(400,0)[0])&(y>U(0,520)[1])&(y<U(0,1000)[1])&(d>.17)).astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);s.out=np.zeros((CH,SW),np.uint8);s.c=[max(cn,key=cv2.contourArea)] if cn else []
        cv2.drawContours(s.out,s.c,-1,255,7,cv2.LINE_AA);s.gl=cv2.GaussianBlur(s.out,(0,0),13);g=np.random.default_rng(3);s.pg=[(g.uniform(250,900),g.uniform(380,980),g.uniform(120,260)*g.choice([-1,1]),g.uniform(0,6.3),g.uniform(.8,1.5)) for _ in range(9)];s.hit=44.74-s.t0
    def anim(s,a,t):
        [f(a,1.1*np.sin(t*2.2+i*1.7),0,1.5*np.sin(t*3+i)) for i,f in enumerate(s.pp)];k=ss(s.hit,s.hit+.3,t)*(.75+.25*np.sin(t*7))
        if k>0:
            y0,y1=int(U(0,490)[1]),int(U(0,1030)[1]);x0,x1=int(U(300,0)[0]),int(U(455,0)[0]);r=a[y0:y1,x0:x1];g=s.gl[y0:y1,x0:x1];o=s.out[y0:y1,x0:x1];r[:]=cv2.add(r,cv2.merge([cv2.convertScaleAbs(g,alpha=float(q*k)) for q in(.2,1.3,1.9)]));r[:]=blend(r,np.full_like(r,(110,220,255)),cv2.convertScaleAbs(o,alpha=float(k)))
        return a
    def shot(s,t):
        u=S01(np.clip(t/1.0,0,1));v=S01(np.clip((t-1.0)/2.2,0,1));return dict(fx=lerp(lerp(420,560,u),520,v),fy=lerp(lerp(620,1080,u),930,v),zoom=lerp(lerp(1.45,1.50,u),1.03,v),px=lerp(60,-50,t/s.dur),dz=lerp(.12,.02,v))
    def over(s,im,t):
        for x,y,v,ph,z in s.pg:
            X=(x+v*t)%1300-110;Y=y-26*t+14*np.sin(t*2+ph);f=np.sin(t*17+ph);w=20*z;sg=1 if v>0 else -1
            cv2.fillPoly(im,[np.int32([((X-w*.2)*8,Y*8),((X-w*.9)*8,(Y-w*.95*f)*8),((X+w*.25)*8,(Y-w*.12)*8)])],(120,112,108),cv2.LINE_AA,3);cv2.fillPoly(im,[np.int32([((X-w*.1)*8,Y*8),((X+w*.8)*8,(Y-w*.95*f)*8),((X+w*.35)*8,(Y+w*.05)*8)])],(168,160,155),cv2.LINE_AA,3);cv2.ellipse(im,(int(X),int(Y)),(int(w*.55),int(w*.18)),0,0,360,(140,132,126),-1,cv2.LINE_AA);cv2.circle(im,(int(X+sg*w*.55),int(Y-w*.10)),int(w*.17),(105,98,96),-1,cv2.LINE_AA)
        return im
class Map:
    def __init__(s,t0,t1):
        s.t0,s.dur=t0,t1-t0;g=json.load(open('/home/claude/himalaya/data/ne_10m_admin_0_countries_ind.geojson'));f=[x for x in g['features'] if 'India' in (x['properties'].get('ADMIN'),x['properties'].get('NAME'))][0]['geometry'];P=f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']]
        s.pr=lambda lo,la:(540+(np.asarray(lo)-82.6)*np.cos(np.deg2rad(23))*32.4,1003-(np.asarray(la)-22.4)*32.4*1.03)
        s.pts=[np.int32(np.stack(s.pr(*np.array(r[0]).T[:2]),1)*8) for r in P];m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,s.pts,255,cv2.LINE_AA,3);s.m=m;y,x=np.mgrid[0:H,0:W].astype(np.float32)
        bg=np.zeros((H,W,3),np.float32);r=np.hypot((x-540)/900,(y-950)/1150);bg[:]=np.array((78,40,22.));bg*=(1.25-.85*np.clip(r,0,1.2))[...,None];s.bg=bg.clip(0,255).astype(np.uint8)
        n=np.random.default_rng(2);tx=sum(cv2.resize(n.random((k*2,k)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((9,.5),(30,.3),(120,.2)));tx=(tx-tx.mean())/tx.std();u=np.clip((y-250)/1450,0,1)[...,None];fc=(np.array((92,176,244.))*(1-u)+np.array((52,112,214.))*u)*(1+.07*tx[...,None]);s.face=fc.clip(0,255).astype(np.uint8);s.ed=cv2.subtract(cv2.dilate(m,np.ones((5,5))),cv2.erode(m,np.ones((3,3))));s.gl=cv2.GaussianBlur(m,(0,0),26);s.sh=cv2.GaussianBlur(m,(0,0),16)
        s.ct=[(74.80,34.08,.55,-46),(73.31,28.02,.02,-46),(78.57,25.45,.10,-46),(85.14,25.61,.26,-46),(91.74,26.14,.40,-46),(79.09,21.15,.34,-46),(72.83,21.17,.48,48),(78.49,17.39,.62,-46),(80.27,13.08,.70,-46),(76.27,9.93,.80,48),(88.36,22.57,.56,48),(77.21,28.61,-.3,-46)];s.du=Dust(50,(120,200,255),91,v=(5,-14),big=8)
    def frame(s,t):
        im=s.bg.copy();im=cv2.add(im,cv2.merge([cv2.convertScaleAbs(s.gl,alpha=float(q*(.8+.2*np.sin(t*3)))) for q in(.10,.28,.50)]));k=eo(t/.35);dy=int(16);sh=np.roll(s.sh,dy,0);im=blend(im,np.zeros_like(im),cv2.convertScaleAbs(sh,alpha=.55))
        for d in range(14,0,-2): im=blend(im,np.full_like(im,(24,52,104)),np.roll(s.m,d,0)) if d in(14,8,2) else im
        im=blend(im,s.face,s.m);im=blend(im,np.full_like(im,(205,240,255)),s.ed)
        for i,(lo,la,t0,ly) in enumerate(s.ct):
            q=back((t-.12-t0)/.24,2.2)
            if q<=0: continue
            x,y=map(float,s.pr(lo,la));r=13*q;gold=i==11;c=(60,215,255) if gold else (255,255,255);p=((t-t0)*1.1)%1;cv2.circle(im,(int(x),int(y)),int(14+34*p),c,2,cv2.LINE_AA) if p<.6 else 0;add_sprite(im,glow(50,(60,120,190),2),x,y,.8);cv2.circle(im,(int(x),int(y)),max(1,int(r)),(30,24,60),-1,cv2.LINE_AA);cv2.circle(im,(int(x),int(y)),max(1,int(r*.68)),c,-1,cv2.LINE_AA);put(im,spr(f'c{i}'),min(max(x,130),950),y+ly,min(1,q),max(.05,q)*(1.08 if gold else .92))
        s.du.draw(im,t);z=1.05-.05*k+.02*t;M=np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]);im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if t<.09: im=cv2.convertScaleAbs(im,alpha=1+.4*(1-t/.09))
        shade(im,120,480,.35);q=eo((t+.02)/.25);put(im,spr('e1'),540,238,q);q=back((t-(48.59-s.t0)+.08)/.26,1.9)
        if q>0: put(im,spr('e2'),540,378,min(1,q*2),max(.05,.75+.25*q))
        caption(im,s.t0+t,1580);return im
ALL=dict(hook=Hook,city1=City1,sage=Sage,snake=Snake,sage2=Sage2,order=Order,dig=Dig,tip=Tip,panic=Panic,refix=Refix,gossip=Gossip,morph=Morph,book=Book,slab=Slab,today=Today,map=Map)
