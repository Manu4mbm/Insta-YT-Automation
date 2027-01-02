from common import *
TL=[('baraat',0,3.26),('gaon',3.26,5.97),('survey',5.97,10.74),('bahi',10.74,18.96),('mazdoor',18.96,27.38),('gehne',27.38,31.48),('tarazu',31.48,38.36),('sahukar',38.36,47.27),('dadi',47.27,52.63)]
def tshade(im,h,g):
    a=(1-np.linspace(0,1,h)**1.6)*g;m=((1-a)*255).astype(np.uint8)[:,None];im[:h]=cv2.multiply(im[:h],np.repeat(np.repeat(m,im.shape[1],1)[...,None],3,2),scale=1/255)
_C={}
def coin(r,w,ang):
    k=(int(r)//3*3,int(w*8),int(ang)%180//15)
    if k not in _C:
        R=k[0];n=4*R+8;c=n/2;yy,xx=np.mgrid[0:n,0:n].astype(np.float32);d=np.hypot(xx-c,yy-c)/(2*R);th=np.arctan2(yy-c,xx-c);v=168+52*np.cos(th+2.2)*(.35+.65*d);v=np.where((d>.80)&(d<.88),v-62,v);v=np.where(d>.88,v+18+14*np.sign(np.sin(th*26)),v);rel=np.exp(-((xx-c+.1*R)**2/(2*(.42*R)**2)+(yy-c)**2/(2*(.62*R)**2)));v=np.where(d<.78,v+46*rel-20*(np.hypot(xx-c-.25*R,yy-c-.1*R)<.55*R),v)
        a=np.zeros((n,n,4),np.uint8)
        for i,g in enumerate((.96,1.,1.02)): a[:,:,i]=np.clip(v*g,0,255)
        a[:,:,3]=np.clip((1-d)*2*R,0,1)*255;M=cv2.getRotationMatrix2D((c,c),k[2]*15,.5)@np.vstack([np.array([[1,0,0],[0,max(.12,(k[1]+.5)/8),c*(1-max(.12,(k[1]+.5)/8))]]),[0,0,1]]);_C[k]=cv2.warpAffine(a,M,(n,n),flags=cv2.INTER_AREA)
    return _C[k]
def swap(im,t,t1,key,y,**k): 
    """title goes away quickly at t1"""
    if t<t1: return True
    q=(t-t1)/.12
    if q<1: put(im,spr(key),540,y-30*q,1-q)
    return False
class Embers:
    def __init__(s,n,seed,col=(50,140,255),v=(-40,-210),box=(0,500,1080,1900)):
        g=np.random.default_rng(seed);s.e=[(g.uniform(box[0],box[2]),g.uniform(0,box[3]),g.uniform(-30,30)+v[0]*g.uniform(.4,1.2),v[1]*g.uniform(.5,1.4),g.uniform(2,5),g.uniform(0,6)) for _ in range(n)];s.c=col
    def __call__(s,im,t,g=1.):
        for x,y,vx,vy,r,ph in s.e: X=(x+vx*t+14*np.sin(ph+t*3))%1120-20;Y=(y+vy*t)%1960-20;add_sprite(im,glow(r*2.2,s.c,1.5),X,Y,g*(.45+.4*np.sin(ph+t*8)))
class Baraat(Scene):
    img='baraat';dust=((70,140,220),60,(26,-14),10)
    def prep(s):
        s.fl=[Flame(33,735,34,190),Flame(685,690,34,190),Flame(333,610,18,80),Flame(185,660,16,60),Flame(345,660,16,60),Flame(60,650,14,50),Flame(145,612,14,50)]
        s.hs=Puppet(500,860,110,260,(505,1130),.3);s.hh=Puppet(548,730,62,120,(520,860),.35);s.gr=Puppet(475,640,85,170,(470,800),.3);s.sh=Puppet(484,595,42,70,(484,540),.25)
        s.m=[Puppet(75,900,85,250,(70,1170),.25),Puppet(232,870,65,180,(232,1060),.25),Puppet(345,880,70,180,(345,1060),.25),Puppet(660,890,75,230,(660,1110),.25)];s.dr=Puppet(350,895,60,60,None,.35);s.ox=[Puppet(158,750,55,90,(158,850),.3),Puppet(330,735,45,70,(330,800),.3)];s.wm=[Puppet(565,345,35,60,(565,400),.3),Puppet(670,305,45,60,(670,350),.3)];s.bn=Wave(535,370,590,480,'t',5,60,5);s.f=[Fog(4,(50,95,170)),Fog(9,(45,85,160))];s.em=Embers(60,3)
    def anim(s,a,t):
        w=t*2*np.pi*1.7;[f(a,t) for f in s.fl];s.bn(a,t);[f(a,1.0*np.sin(w*.8+i)) for i,f in enumerate(s.ox)];[f(a,1.5*np.sin(t*2.4+i)) for i,f in enumerate(s.wm)]
        [f(a,1.4*np.sin(w+i*1.3),0,-7*abs(np.sin(w+i*1.3))) for i,f in enumerate(s.m)];s.dr(a,0,0,0,1+.02*abs(np.sin(w*2)),1+.03*abs(np.sin(w*2)))
        s.hs(a,.9*np.sin(w),0,-8*abs(np.sin(w)));s.gr(a,1.3*np.sin(w+.8),0,-7*abs(np.sin(w)));s.hh(a,2.6*np.sin(w+.5));s.sh(a,3.5*np.sin(w*.9+.4));return a
    def shot(s,t): u=t/3.1;return dict(fx=lerp(540,600,u),fy=lerp(960,930,u),zoom=lerp(1.02,1.14,u)+.10*(1-eo(t/.45)),px=lerp(-60,60,u),dz=.12*u)
    def over(s,im,t): s.f[0].draw(im,t,1180,560,60,.34);s.f[1].draw(im,t,760,380,-40,.20);s.em(im,t);return im
    def top(s,im,t): shade(im,120,620,.36);pop(im,t+.4,'h1',265,s0=.96,over=1.);pop(im,t+.4-.10,'h2',445,s0=.9,over=1.,wob=1.2);return im
class Gaon(Scene):
    img='gaon';dust=((120,200,255),40,(16,-8),8)
    def prep(s):
        s.ox=[Puppet(160,935,45,55,(160,990),.3),Puppet(225,945,55,60,(225,1000),.3)];s.mn=Puppet(72,940,28,80,(72,1005),.3);s.tr=[Puppet(130,660,140,200,(120,860),.2),Puppet(575,390,80,80,(575,480),.2)];s.tn=Wave(318,478,540,540,'b',5,90,3.5);s.cr=Puppet(425,560,90,40,(425,590),.3);s.fs=[Fog(5,(150,185,225)),Fog(8,(140,175,215))];s.mu=[Puppet(90+i*95,1180+10*(i%2),70,70,(90+i*95,1250),.25) for i in range(5)];s.wt=Puppet(405,1035,22,60,(405,980),.3);g=np.random.default_rng(3);s.sm=[(x,y,g.uniform(0,2.6)) for x,y in((82,455),(660,455),(595,690)) for _ in range(9)]
    def anim(s,a,t):
        add_sprite(a,glow(520,(30,90,170),2),*U(100,188),.42+.05*np.sin(t*2));s.tn(a,t);s.cr(a,0,3*np.sin(t*4),-3*abs(np.sin(t*5)));[f(a,.9*np.sin(t*1.6+i)) for i,f in enumerate(s.tr)];[f(a,1.5*np.sin(t*5+i),2*np.sin(t*2.5),-3*abs(np.sin(t*5+i))) for i,f in enumerate(s.ox)];s.mn(a,2*np.sin(t*5),2*np.sin(t*2.5));[f(a,2.0*np.sin(t*2.2+i*.8)) for i,f in enumerate(s.mu)];s.wt(a,0,2*np.sin(t*22),0,1+.10*np.sin(t*31),1);return a
    def shot(s,t): u=t/s.dur;v=S01(u);return dict(fx=lerp(500,590,v),fy=lerp(1020,860,v),zoom=lerp(1.20,1.42,v),px=lerp(-70,60,u),dz=.16*v)
    def over(s,im,t):
        s.fs[0].draw(im,t,330,260,50,.26);s.fs[1].draw(im,t,560,300,-40,.14);z=s.cam.last[2]
        for x,y,t0 in s.sm: q=((t+t0)%2.6)/2.6;X,Y=s.cam.pt(x,y,.35);add_sprite(im,glow(int((16+60*q)*z)//6*6+6,(150,165,185),1.6),X+q*40*z,Y-q*130*z,.22*np.sin(np.pi*q))
        birds(im,t,8,8,430,130,(60,70,110));return im
    def top(s,im,t): k=t-(5.3-s.t0)+.10;shade(im,150,620,.34*ss(0,.15,k));pop(im,k,'g1',300,over=1.8,wob=1.5);pop(im,k-.16,'g2',452,over=1.5);return im
class Survey(Scene):
    img='survey';dust=((130,205,255),54,(8,-14),10)
    def prep(s):
        s.ck=Puppet(125,540,95,120,(130,670),.35);s.hn=Puppet(160,800,70,50,(110,820),.35);s.tb=Puppet(555,230,120,150,(560,350),.35);s.hd=Puppet(505,525,85,65,(590,525),.35);s.hw=Puppet(372,370,62,110,(372,520),.3);s.ld=Puppet(415,420,22,110,(415,560),.25);s.w1=Puppet(70,380,80,140,(70,560),.3);s.w2=Puppet(255,385,55,130,(255,560),.3);s.gl=[Wave(445,0,475,500,'t',5,150,2.4),Wave(325,90,355,480,'t',5,150,2.6),Wave(620,0,660,170,'t',5,110,2.8)];s.fr=Flame(385,655,26,110);g=np.random.default_rng(6);s.st=[(g.uniform(310,500),g.uniform(500,560),g.uniform(0,2.4),g.uniform(.7,1.3)) for _ in range(22)]
    def anim(s,a,t):
        [f(a,t) for f in s.gl];s.fr(a,t);s.hw(a,2.2*np.sin(t*3.4));s.ld(a,5*np.sin(t*3.4));s.w1(a,1.1*np.sin(t*2.1),3*np.sin(t*1.1));s.w2(a,1.1*np.sin(t*1.9+1));wr=ss(2.0,2.4,t);s.hn(a,(2.2*np.sin(t*15))*(.35+wr),(4*np.sin(t*7)+5*((t*1.1)%1))*wr,0);s.ck(a,1.2*np.sin(t*1.7)+7*wr,0,5*wr);s.tb(a,1.8*np.sin(t*2.6),0,-2*abs(np.sin(t*2.6)));s.hd(a,4*np.sin(t*5.2),3*np.sin(t*5.2));return a
    def shot(s,t):
        k=S01(np.clip((t-1.95)/.7,0,1));u=t/s.dur;return dict(fx=lerp(lerp(640,600,u),330,k),fy=lerp(lerp(700,680,u),1010,k),zoom=lerp(lerp(1.06,1.14,u),lerp(1.45,1.62,u),k),px=lerp(-60,60,u),dz=.14,sy=lerp(960,820,k))
    def over(s,im,t):
        z=s.cam.last[2]
        for x,y,t0,q0 in s.st: q=((t*q0+t0)%2.4)/2.4;X,Y=s.cam.pt(x,y,.45);add_sprite(im,glow(int((26+90*q)*z)//8*8+8,(120,135,150),1.5),X+20*np.sin(q*5+x),Y-q*330*z,.20*np.sin(np.pi*q))
        return im
    def top(s,im,t): put(im,spr('src1'),540,1530,.95*ss(2.1,2.4,t)*ss(4.68,4.5,t));return im
class Bahi(Scene):
    img='bahi';dust=((110,190,250),34,(8,-10),8)
    def prep(s):
        s.fl=Flame(182,45,26,170)
        def ink(key,sc,rot):
            a=spr(key);x=np.where(a[:,:,3].max(0)>20)[0];y=np.where(a[:,:,3].max(1)>20)[0];a=a[y[0]:y[-1]+1,x[0]:x[-1]+1];p=40;b=np.zeros((a.shape[0]+2*p,a.shape[1]+2*p,4),np.uint8);b[:,:,:3]=a[a.shape[0]//2,a.shape[1]//2,:3]*0+np.array((16,20,106),np.uint8);b[p:-p,p:-p,3]=a[:,:,3];M=cv2.getRotationMatrix2D((b.shape[1]/2,b.shape[0]/2),rot,sc);return cv2.warpAffine(b,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_AREA)
        s.it=[('i1',210,470,.94,-4.5,10.82,.75),('i2',205,610,1.0,-4.5,11.99,.9),('i3',505,505,.94,-4.5,13.53,.6),('i4',500,645,1.0,-4.5,14.38,.7)];s.it=[(ink(k,sc,r),U(x,y),t0-s.t0,d) for k,x,y,sc,r,t0,d in s.it];s.t3=16.03-s.t0;g=np.random.default_rng(8);s.co=[(g.uniform(0,1080),g.uniform(-900,-60),g.uniform(-60,60),g.uniform(900,1500),g.uniform(0,.5),g.uniform(3,9),g.uniform(20,34)) for _ in range(46)]
    def anim(s,a,t):
        s.fl(a,t);add_sprite(a,glow(620,(28,70,130),2),*U(182,120),.26+.05*np.sin(t*9)+.03*np.sin(t*23))
        for sp,(x,y),t0,d in s.it:
            q=np.clip((t-t0)/d,0,1)
            if q>0:
                h,w=sp.shape[:2];m=np.clip((q*(w+60)-np.arange(w)-.25*np.arange(h)[:,None]+.12*h)/26.,0,1) if q<1 else 1.;b=sp.copy();b[:,:,3]=(b[:,:,3]*m*.90).astype(np.uint8);put(a,b,x,y)
        return a
    def shot(s,t):
        a=S01(np.clip((t-(13.43-s.t0))/.45,0,1));b=S01(np.clip((t-(15.5-s.t0))/.55,0,1));u=t/s.dur;k=t-s.t3;e=np.exp(-max(0,k)*7) if k>0 else 0
        return dict(fx=lerp(lerp(330,740,a),540,b)+12*e*np.sin(k*60),fy=lerp(lerp(860,890,a),1010,b)+10*e*np.cos(k*55),zoom=lerp(lerp(1.58,1.58,a),1.06,b)+.05*np.sin(t*.6),px=lerp(-40,46,u),dz=.06,rot=lerp(lerp(.03,-.02,a),0,b),sy=lerp(800,1010,b))
    def over(s,im,t):
        k=t-s.t3
        if k>0:
            for x,y,vx,vy,t0,sp,r in s.co:
                q=k-t0*.9
                if q<0: continue
                Y=y+vy*q*.9+500*q*q;X=x+vx*q
                if Y<1900: put(im,coin(r,abs(np.cos(q*sp+x)),np.degrees(q*2+x)),X,Y)
        return im
    def top(s,im,t):
        k=t-(15.6-s.t0);shade(im,110,640,.50*ss(0,.2,k));pop(im,k+.05,'k1',240,over=1.3);pop(im,t-s.t3,'k2',430,s0=1.5,over=1.2,wob=1.5);put(im,spr('src1'),540,1530,.95*ss(.2,.5,t)*ss(4.4,4.1,t));return im
class Mazdoor(Scene):
    img='mazdoor';dust=((120,190,240),90,(40,-10),16)
    def prep(s):
        s.arm=Puppet(140,470,130,260,(75,640),.25);s.hm=Puppet(165,420,60,170,(160,640),.35);s.hd=Puppet(285,620,90,90,(285,710),.35);s.bd=Puppet(250,760,150,170,(250,930),.25);s.ca=[Puppet(478,630,45,140,(478,790),.3),Puppet(395,620,35,100,(395,720),.3)];s.ox=Puppet(650,660,65,80,(650,740),.3);s.tr=Puppet(630,330,110,210,(640,560),.2);s.f=Fog(4,(110,160,205));s.h=[.62+1.07*i for i in range(8)];g=np.random.default_rng(5);s.ch=[(g.uniform(-.5,.5),g.uniform(-1,-.2),g.uniform(3,9),g.integers(0,8)) for _ in range(150)]
    def ph(s,t):   # hammer: slow lift, fast blow
        return 2.2*np.sin(t*1.9)-.6*np.sin(t*4.1)
    def anim(s,a,t):
        q=s.ph(t);s.tr(a,.9*np.sin(t*1.8));w=t*2*np.pi*1.2;[f(a,1.6*np.sin(w+i),2*np.sin(w*.5),-5*abs(np.sin(w+i))) for i,f in enumerate(s.ca)];s.ox(a,1.3*np.sin(w*.8));s.bd(a,0,0,.25*q,1,1-.0012*q);s.hd(a,.16*q+.8*np.sin(t*1.9),0,.5*q);s.arm(a,q);return a
    def shot(s,t):
        k=S01(np.clip((t-(23.54-s.t0))/.9,0,1));u=t/s.dur;e=0
        for h in s.h:
            pass
        return dict(fx=lerp(lerp(420,480,u),560,k),fy=lerp(900,900,k)+7*e,zoom=lerp(lerp(1.26,1.34,u),1.04,k),px=lerp(-60,60,u),dz=.14)
    def over(s,im,t):
        s.f.draw(im,t,760,420,70,.26);x,y=s.cam.pt(330,1000,.9);z=s.cam.last[2]
        for i in range(9):
            q=((t*.55+i/9)%1);add_sprite(im,glow(int((50+190*q)*z)//10*10+10,(120,150,178),1.5),x+(i%3-1)*50*z+70*q,y-190*q*z,.20*np.sin(np.pi*q))
        return im
    def top(s,im,t):
        A=21.12-s.t0;B=23.59-s.t0;tshade(im,760,.42)
        if swap(im,t,B-.08,'m1',232): pop(im,t-A,'m1',232,over=1.4)
        if swap(im,t,B-.08,'m2',410): pop(im,t-(22.43-s.t0),'m2',410,over=1.9,wob=1.5)
        pop(im,t-B,'m3',212,over=1.4);pop(im,t-(25.11-s.t0),'m4',370,over=1.9,wob=1.2);pop(im,t-(26.2-s.t0),'m5',530,over=1.8);put(im,spr('m6'),540,652,ss(26.54-s.t0,26.74-s.t0,t));return im
class Gehne(Scene):
    img='gehne';dust=((110,190,250),40,(6,-14),8)
    def prep(s):
        s.sc=Puppet(600,470,130,140,(590,380),.3);s.pn=Puppet(500,520,50,45,(500,400),.3);s.p2=Puppet(655,540,45,45,(655,420),.3);s.gs=Puppet(545,250,120,160,(545,420),.3);s.wm=Puppet(190,340,110,140,(170,520),.3);s.hn=Puppet(215,450,45,70,(225,540),.35);s.fl=[Flame(240,112,26,150),Flame(372,420,34,160)];s.jh=[Puppet(85,905,50,70,(85,830),.25),Puppet(170,940,55,75,(170,860),.25)]
        m=cv2.inRange(cv2.cvtColor(s.src,cv2.COLOR_BGR2HSV),(10,70,120),(34,255,255));yy=np.arange(CH)[:,None];m=(m*(yy>U(0,710)[1])).astype(np.uint8);s.gm=cv2.GaussianBlur(m,(0,0),2);pts=np.argwhere((s.gm>200)&(s.src.max(2)>215));g=np.random.default_rng(4);p=pts[g.choice(len(pts),60)];s.gt=[(x,y,g.uniform(0,6.3),g.uniform(3,6),g.uniform(20,46)) for y,x in p]
    def anim(s,a,t):
        [f(a,t) for f in s.fl];add_sprite(a,glow(420,(20,60,120),2),*U(372,420),.30+.07*np.sin(t*11));s.gs(a,.9*np.sin(t*1.8));s.sc(a,1.3*np.sin(t*2.6));s.pn(a,0,0,5*np.sin(t*2.6));s.p2(a,0,0,-5*np.sin(t*2.6));s.wm(a,1.1*np.sin(t*1.6));s.hn(a,2*np.sin(t*3));[f(a,3*np.sin(t*3+i)) for i,f in enumerate(s.jh)]
        a=sweep(a,t,.9,1.9,s.gm,1.0,(1,1,1));a=sweep(a,t,2.6,3.5,s.gm,1.0,(1,1,1))
        for x,y,ph,w,r in s.gt:
            b=max(0,np.sin(ph+t*w))**9
            if b>.05: R=int(r*b*1.4);add_sprite(a,glow(r*.9,(150,215,255),2.4),x,y,b);cv2.line(a,(x-R,y),(x+R,y),(225,245,255),2,cv2.LINE_AA);cv2.line(a,(x,y-R),(x,y+R),(225,245,255),2,cv2.LINE_AA)
        return a
    def shot(s,t): k=S01(np.clip((t-.95)/1.3,0,1));u=t/s.dur;return dict(fx=lerp(560,430,k),fy=lerp(700,1230,k),zoom=lerp(1.16,1.40,k)+.05*u,px=lerp(-60,60,u),dz=.12,sy=lerp(960,1020,k))
    def top(s,im,t): A=28.93-s.t0;shade(im,140,620,.46*ss(A-.1,A+.1,t));pop(im,t-A,'a1',300,over=1.7);pop(im,t-(30.35-s.t0),'a2',470,over=1.8,wob=1.2);put(im,spr('src2'),540,1530,.95*ss(.25,.5,t));return im
class Tarazu(Scene):
    img='tarazu';dust=((60,170,255),60,(4,-22),14)
    def prep(s):
        s.fl=[Flame(55,735,22,110),Flame(55,940,16,70)];s.pn=Puppet(590,760,150,170,(590,590),.3);s.cn=Puppet(135,800,130,140,(135,590),.3);s.bm=Puppet(360,565,290,60,(360,565),.5);s.hit=37.43-s.t0;g=np.random.default_rng(7);s.sp=[(g.uniform(-1,1),g.uniform(-1.5,-.3),g.uniform(3,8),g.uniform(0,.25)) for _ in range(120)]
        m=cv2.inRange(cv2.cvtColor(s.src,cv2.COLOR_BGR2HSV),(10,80,130),(34,255,255));xx=np.arange(SW)[None];yy=np.arange(CH)[:,None];m=(m*((xx>U(430,0)[0])&(yy>U(0,690)[1])&(yy<U(0,960)[1]))).astype(np.uint8);s.gm=cv2.GaussianBlur(m,(0,0),2);pts=np.argwhere((s.gm>200)&(s.src.max(2)>210));p=pts[g.choice(len(pts),40)];s.gt=[(x,y,g.uniform(0,6.3),g.uniform(3,6),g.uniform(20,44)) for y,x in p]
    def anim(s,a,t):
        [f(a,t) for f in s.fl];k=ss(1.0,1.6,t);b=np.sin(t*3)*np.exp(-max(0,t-1.3)*.8);d=(8*k+5*b);s.pn(a,0,0,d);s.cn(a,0,0,-d);s.bm(a,1.2*k+.6*b);add_sprite(a,glow(520,(18,80,160),2),*U(590,790),.26+.06*np.sin(t*3)+.45*ss(4.5,5.9,t))
        a=sweep(a,t,1.5,2.5,s.gm,1.0,(1,1,1));a=sweep(a,t,4.4,5.3,s.gm,1.1,(1,1,1))
        for x,y,ph,w,r in s.gt:
            q=max(0,np.sin(ph+t*w))**9
            if q>.05: R=int(r*q*1.4);add_sprite(a,glow(r*.9,(150,215,255),2.4),x,y+d,q);cv2.line(a,(x-R,int(y+d)),(x+R,int(y+d)),(225,245,255),2,cv2.LINE_AA);cv2.line(a,(x,int(y+d-R)),(x,int(y+d+R)),(225,245,255),2,cv2.LINE_AA)
        return a
    def shot(s,t): k=S01(np.clip((t-3.3)/1.5,0,1));u=t/s.dur;h=t-s.hit;e=np.exp(-max(0,h)*7) if h>0 else 0;return dict(fx=lerp(540,770,k)+12*e*np.sin(h*60),fy=lerp(1050,1180,k)+10*e*np.cos(h*55),zoom=lerp(1.04,1.32,k)+.04*np.sin(t*.7),px=lerp(-50,50,u),dz=.10,sy=lerp(1060,1232,k))
    def over(s,im,t):
        h=t-s.hit+.02
        if h>0:
            x,y=s.cam.pt(590,790,.6);add_sprite(im,glow(700,(60,150,230),2),x,y,.8*np.exp(-h*4))
            for vx,vy,r,t0 in s.sp:
                q=h-t0*.3
                if 0<q<1.3: add_sprite(im,glow(r*2.4,(70,190,255),1.5),x+vx*620*q,y+vy*900*q+700*q*q,1-q/1.3)
        return im
    def top(s,im,t):
        C=34.95-s.t0;shade(im,100,600,.30)
        if swap(im,t,C-.02,'s1',240): pop(im,t-.12,'s1',240,over=1.3)
        if swap(im,t,C-.02,'s2',400): pop(im,t-(33.09-s.t0),'s2',400,over=1.9,wob=1.2)
        pop(im,t-C-.05,'s3',240,over=1.3);n0=36.26-s.t0
        if t>=n0:
            i=min(12,int((t-n0)/(s.hit-n0)*12)) if t<s.hit else 12
            if i<12: put(im,spr(f'n{i}'),540,425,1,.86+.01*i)
            else: pop(im,t-s.hit+.06,'n12',425,s0=1.35,over=1.4,wob=1.4)
        put(im,spr('src3'),540,1530,.95*ss(1.2,1.5,t));return im
class Sahukar(Scene):
    img='sahukar';dust=((120,160,200),30,(8,-8),8)
    def prep(s):
        s.ln=Puppet(402,575,34,62,(402,520),.3);s.fl=[Flame(402,575,22,140),Flame(690,830,26,110)];s.mn=Puppet(465,560,75,210,(465,770),.25);s.hd=Puppet(465,425,45,55,(465,480),.35);s.fm=Puppet(150,560,110,120,(140,680),.3);s.bd=Puppet(130,720,170,180,(130,900),.25);s.tt=Wave(0,210,118,520,'t',8,120,2.2);s.sd=Puppet(640,390,70,120,(640,520),.25);s.f=Fog(6,(70,70,80))
    def anim(s,a,t):
        sw=np.sin(t*2.3);s.tt(a,t);s.sd(a,0,10*sw,3*np.sin(t*9),1+.03*np.sin(t*7),1+.03*np.sin(t*7));s.mn(a,.5*np.sin(t*1.3));s.hd(a,1.2*np.sin(t*1.1));s.ln(a,5*sw);[f(a,t) for f in s.fl];add_sprite(a,glow(460,(20,62,120),2),*U(402,575),.44+.06*np.sin(t*10)+.04*np.sin(t*27));s.bd(a,.35*np.sin(t*1.4),0,-2*np.sin(t*1.4));s.fm(a,1.0*np.sin(t*1.1)-2.5*ss(5.9,7.0,t),0,5*ss(5.9,7.0,t));return a
    def shot(s,t):
        u=t/s.dur
        if t<3.36: v=t/3.36;return dict(fx=lerp(690,690,v),fy=lerp(900,760,v),zoom=lerp(1.30,1.62,v),px=lerp(-50,40,v),dz=.14)
        v=(t-3.36)/(s.dur-3.36);return dict(fx=lerp(430,540,S01(v)),fy=lerp(980,960,S01(v)),zoom=lerp(1.32,1.06,S01(v)),px=lerp(70,-50,v),dz=.12,sy=lerp(1130,975,S01(v)))
    def over(s,im,t): s.f.draw(im,t,1050,520,36,.26);return flash(im,.0)
    def top(s,im,t):
        A=41.76-s.t0;C=44.31-s.t0;D=45.71-s.t0;shade(im,110,640,.42*ss(A-.1,A+.1,t))
        for k,y,t0 in(('b1',205,A),('b2',355,A+.05),('b3',492,43.25-s.t0)):
            if swap(im,t,C-.06,k,y): pop(im,t-t0,k,y,over=1.6)
        pop(im,t-C,'c1',280,over=1.5);pop(im,t-D,'c2',470,s0=1.3,over=1.4,wob=1.);put(im,spr('src2'),540,1530,.95*ss(A+.2,A+.5,t)*ss(C+.1,C-.1,t));return im
class Dadi(Scene):
    img='dadi';dust=((120,190,240),46,(6,-8),10)
    def prep(s): s.ph=Puppet(315,600,140,120,(315,700),.4);s.gp=Puppet(190,330,100,140,(200,480),.3);s.gr=Puppet(590,330,110,160,(600,520),.3);s.gm=Puppet(50,380,110,230,(40,700),.3);s.h1=Puppet(390,740,70,130,(370,900),.3);s.cu=Wave(620,0,719,380,'t',5,200,1.6)
    def anim(s,a,t): s.cu(a,t);add_sprite(a,glow(420,(25,70,120),2),*U(380,360),.28+.03*np.sin(t*3));s.gp(a,1.0*np.sin(t*1.5),0,1.5*np.sin(t*1.5));s.gr(a,1.2*np.sin(t*1.2+1));s.gm(a,.7*np.sin(t*1.3+2));s.ph(a,.9*np.sin(t*1.6),0,2*np.sin(t*1.6));return a
    def shot(s,t): u=S01(t/s.dur);z=lerp(1.36,1.27,u);return dict(fx=lerp(455,500,u),fy=966/z,zoom=z,px=lerp(-60,60,t/s.dur),dz=.08)
    def top(s,im,t): shade(im,110,620,.44);pop(im,t-.10,'e1',185,over=1.4);pop(im,t-1.10,'e2',325,over=1.8,wob=1.2);return im
ALL=dict(baraat=Baraat,gaon=Gaon,survey=Survey,bahi=Bahi,mazdoor=Mazdoor,gehne=Gehne,tarazu=Tarazu,sahukar=Sahukar,dadi=Dadi)
