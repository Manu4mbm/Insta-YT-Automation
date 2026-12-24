from common import *
TL=[('hook',0,3.22),('rmap',3.22,6.20),('court1',6.20,7.72),('vow1',7.72,8.88),('court2',8.88,14.65),('vow2',14.65,16.05),('march',16.05,18.92),('meet',18.92,23.05),('cond1',23.05,25.20),('cond2',25.20,28.66),('shake',28.66,30.98),('city1',30.98,32.08),('tod',32.08,34.14),('city2',34.14,37.72),('now',37.72,42.50),('sign',42.50,47.6)]
W0={i:c for i,c in enumerate(CAP)}
class Hook(Scene):
    img='hook';dust=((110,190,255),46,(14,-10),8)
    def prep(s):
        s.h1=Puppet(261,395,110,130,(275,500),.35);s.h2=Puppet(474,440,110,130,(480,545),.35);s.b1=Puppet(200,820,190,320,(200,1180),.25);s.b2=Puppet(500,850,190,320,(500,1200),.25);s.pl=Puppet(240,262,44,62,(228,315),.25);s.cl=Wave(330,560,390,1200,'t',7,170,3);s.f=Fog(4,(90,150,230))
    def anim(s,a,t):
        s.cl(a,t);k=ss(1.65,1.95,t);s.b1(a,0,0,0,1,1+.007*np.sin(t*2.6));s.b2(a,0,0,0,1,1+.007*np.sin(t*2.6+1.4));s.h1(a,-2.5+5.2*k*(1-ss(2.5,2.9,t))+.8*np.sin(t*2));s.h2(a,2.5-5.2*k*(1-ss(2.5,2.9,t))+.8*np.sin(t*2+1));s.pl(a,5*np.sin(t*3.2));add_sprite(a,glow(380,(35,75,150),2),*U(527,234),.40+.05*np.sin(t*2));return a
    def shot(s,t): u=t/3.22;return dict(fx=lerp(500,560,u),fy=lerp(690,660,u),zoom=lerp(.96,1.05,u)+.12*(1-eo(t/.5)),px=lerp(-46,46,u),dz=.10*u,free=True)
    def over(s,im,t): s.f.draw(im,t,820,420,70,.20);return im
    def top(s,im,t): shade(im,120,560,.42);pop(im,t+.30,'h1',248,s0=.94,over=1.);w=CAP[0]['t'];pop(im,t-w[3]+.12,'h2',428,over=1.8,wob=2.0);return im
class RMap:
    """old-paper relief map: India, then down to Rajasthan, Jodhpur lights up"""
    def __init__(s,t0,t1):
        s.t0,s.dur=t0,t1-t0;g=json.load(open('/home/claude/ne/ne_10m_admin_0_countries_ind.geojson'));f=[x for x in g['features'] if 'India' in (x['properties'].get('ADMIN'),x['properties'].get('NAME'))][0]['geometry'];s.ind=[np.array(p[0])[:,:2] for p in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])]
        g=json.load(open('/home/claude/ne/ne_10m_admin_1_states_provinces.geojson'));f=[x for x in g['features'] if x['properties'].get('name')=='Rajasthan'][0]['geometry'];s.raj=[np.array(p[0])[:,:2] for p in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])]
        y,x=np.mgrid[0:H,0:W].astype(np.float32);r=np.hypot((x-540)/900,(y-950)/1150);b=np.zeros((H,W,3),np.float32);b[:]=np.array((78,40,22.));s.bg=(b*(1.25-.85*np.clip(r,0,1.2))[...,None]).clip(0,255).astype(np.uint8);n=np.random.default_rng(2);s.tx=sum(cv2.resize(n.random((k*2,k)).astype(np.float32),(W*2,H*2),interpolation=cv2.INTER_CUBIC)*w for k,w in((12,.45),(48,.32),(200,.23)));s.tx=(s.tx-s.tx.mean())/s.tx.std()
        fc=np.array((104,186,248.))*(1+.075*s.tx[...,None]);s.face=fc.clip(0,255).astype(np.uint8);fr=np.array((40,132,240.))*(1+.10*s.tx[...,None]);s.rf=fr.clip(0,255).astype(np.uint8);s.du=Dust(50,(120,200,255),91,v=(5,-14),big=8)
    def frame(s,t):
        u=S01(np.clip((t-.15)/1.5,0,1));S=33*(140/33.)**u;clo=lerp(82.6,73.6,u);cla=lerp(22.4,26.9,u);cy=lerp(980,900,u);rot=-.05*u+.03*np.sin(t);pr=lambda P:np.int32(np.stack(((lambda X,Y:(540+X*np.cos(rot)-Y*np.sin(rot)))((P[:,0]-clo)*np.cos(np.deg2rad(cla))*S,-(P[:,1]-cla)*S*1.03),(lambda X,Y:(cy+X*np.sin(rot)+Y*np.cos(rot)))((P[:,0]-clo)*np.cos(np.deg2rad(cla))*S,-(P[:,1]-cla)*S*1.03)),1).clip(-9000,9000)*8)
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[pr(p) for p in s.ind],255,cv2.LINE_AA,3);r=np.zeros((H,W),np.uint8);rp=[pr(p) for p in s.raj];cv2.fillPoly(r,rp,255,cv2.LINE_AA,3);im=s.bg.copy();sh=cv2.GaussianBlur(cv2.resize(m,(270,480)),(0,0),8);sh=cv2.resize(sh,(W,H));im=blend(im,np.zeros_like(im),cv2.convertScaleAbs(np.roll(sh,22,0),alpha=.55))
        ox,oy=int(lerp(420,300,u)),int(lerp(700,560,u));im=blend(im,s.face[oy:oy+H,ox:ox+W].copy(),m);k=ss(.5,1.4,t)
        if k>0:
            lift=int(16*k);sd=cv2.convertScaleAbs(np.roll(r,8,0),alpha=float(.55*k));im=blend(im,np.full_like(im,(20,44,92)),sd)
            for d in range(0,lift+1,2): im=blend(im,np.full_like(im,(22,66,140)) if d<lift-1 else s.rf[oy:oy+H,ox:ox+W].copy(),np.roll(r,-d,0)) if d in(0,lift//2,lift) or d>=lift-1 else im
            im=blend(im,s.rf[oy:oy+H,ox:ox+W].copy(),cv2.convertScaleAbs(np.roll(r,-lift,0),alpha=float(k)));L=[p-np.array([[0,lift*8]]) for p in rp];cv2.polylines(im,L,True,(215,245,255),3,cv2.LINE_AA,3)
        else: lift=0
        for lo,la,t1,key,c in((73.02,26.24,1.62,'cj',(255,255,255)),):
            q=back((t-t1)/.26,2.2)
            if q>0:
                x,y=(pr(np.array([[lo,la]]))[0]/8.);y-=lift
                for a in range(2): p=((t-t1)*.9+a*.5)%1;cv2.circle(im,(int(x),int(y)),int(18+80*p),(200,240,255),3,cv2.LINE_AA) if p<.8 else 0
                add_sprite(im,glow(150,(60,120,190),2),x,y,.9);cv2.circle(im,(int(x),int(y)),max(1,int(24*q)),(30,24,60),-1,cv2.LINE_AA);cv2.circle(im,(int(x),int(y)),max(1,int(16*q)),c,-1,cv2.LINE_AA);put(im,spr(key),x,y-84,min(1,q),max(.05,q))
        s.du.draw(im,t)
        if t<.09: im=cv2.convertScaleAbs(im,alpha=1+.4*(1-t/.09))
        caption(im,s.t0+t);return im
class Court(Scene):
    img='court';dust=((110,190,250),46,(5,-14),8);k=0
    def prep(s):
        s.kg=Puppet(577,275,95,110,(590,390),.35);s.kh=Puppet(486,350,62,62,(540,400),.35);s.kb=Puppet(600,450,130,160,(610,600),.25);s.bh=Puppet(330,590,95,115,(320,700),.35);s.uh=Puppet(130,520,125,130,(110,680),.35);s.hn=Puppet(178,700,75,75,(110,800),.35);s.pl=Puppet(310,452,45,60,(318,505),.25);s.ey=Puppet(345,618,46,24,None,.4);s.ct=[Puppet(x,y,45,55,(x,y+50),.35) for x,y in((25,345),(155,335),(245,350),(470,240))];s.fl=[Flame(105,245,22,90),Flame(320,295,22,90),Flame(700,1075,34,160)]
    def anim(s,a,t):
        T=t+5*s.k;L=abs(np.sin(T*2*np.pi*2.1));A=1. if (s.k==0 or t>1.4) else .25;s.kb(a,0,0,-5*L*A,1+.012*L*A,1);s.kg(a,3.2*np.sin(T*6.6)*A,0,-6*L*A);s.kh(a,9*np.sin(T*7.5)*A);W_=1. if (s.k==1 and t<2.3) else .3;s.uh(a,2.2*np.sin(T*4.2)*W_,3*np.sin(T*4.2)*W_);s.hn(a,2*np.sin(T*5)*W_);turn=ss(2.7,3.1,t) if s.k==1 else 0;s.bh(a,2.0*np.sin(T*3)*W_-3.4*turn,4*turn);s.ey(a,0,4*np.sin(T*2.4));s.pl(a,6*np.sin(T*3.1));[f(a,3*np.sin(T*4+i*1.3),0,-4*abs(np.sin(T*5+i))) for i,f in enumerate(s.ct)];[f(a,T) for f in s.fl];return a
    def shot(s,t):
        if s.k==0: u=t/s.dur;return dict(fx=lerp(800,820,u),fy=lerp(560,540,u),zoom=lerp(1.55,1.72,u),px=lerp(20,-20,u),dz=.06,sy=900)
        a=S01(np.clip((t-1.55)/.6,0,1));b=S01(np.clip((t-4.1)/.8,0,1));u=t/s.dur;return dict(fx=lerp(lerp(350,760,a),560,b),fy=lerp(lerp(940,600,a),800,b),zoom=lerp(lerp(1.52,1.60,a),1.10,b)+.03*np.sin(t),px=lerp(-50,50,u),dz=.08)
    def top(s,im,t):
        if s.k==0: off=ss(6.88-s.t0,6.98-s.t0,t);shade(im,1250,1560,.34);(pop(im,t-(6.28-s.t0)+.05,'nj',1405,over=1.6) if off<=0 else put(im,spr('nj'),540,1405,1-off))
        else: put(im,spr('src2'),540,1500,.9*ss(.3,.6,t)*ss(2.6,2.2,t))
        return im
class Court2(Court): k=1
class Vow(Scene):
    img='vow';dust=((80,160,255),60,(6,-46),8);k=0
    def prep(s):
        s.hd=Puppet(360,360,250,330,(360,690),.35);s.e1=Puppet(279,418,48,26,None,.35);s.e2=Puppet(424,414,48,26,None,.35);s.fs=Puppet(478,950,150,160,(420,1150),.35);s.fl=[Flame(52,392,34,150),Flame(668,390,34,150),Flame(127,524,20,90),Flame(591,535,20,90)];s.pl=Puppet(368,60,45,110,(372,140),.25);g=np.random.default_rng(3);s.em=[(g.uniform(0,1080),g.uniform(0,1900),g.uniform(-30,60),g.uniform(-320,-120),g.uniform(2.5,6),g.uniform(0,6)) for _ in range(60)]
    def anim(s,a,t):
        [f(a,t) for f in s.fl];s.pl(a,3*np.sin(t*2.8));q=ss(.1,.5,t);s.e1(a,0,0,2*q,1,1-.16*q);s.e2(a,0,0,2*q,1,1-.16*q);k=back(np.clip((t-.35)/.25,0,1),2.2) if s.k else 0;s.fs(a,0,0,-8*k,1+.06*k,1+.06*k);s.hd(a,1.0*np.sin(t*1.6),0,(4*q if s.k else 0),1,1);
        for x,y in((286,424),(430,420)): add_sprite(a,glow(26,(40,120,230),1.6),*U(x,y),(.5+.25*np.sin(t*15))*(1 if s.k else .4))
        return a
    def shot(s,t):
        u=t/s.dur
        if s.k: k=t-.42;e=np.exp(-max(0,k)*7) if k>0 else 0;return dict(fx=540+10*e*np.sin(k*60),fy=lerp(700,640,S01(u))+12*e*np.cos(k*55),zoom=lerp(1.25,1.60,S01(u)),px=lerp(-20,40,u),dz=.12)
        return dict(fx=lerp(520,560,u),fy=lerp(800,740,u),zoom=lerp(1.10,1.20,u)+.08*(1-eo(t/.3)),px=lerp(-46,46,u),dz=.10)
    def over(s,im,t):
        for x,y,vx,vy,r,ph in s.em: X=(x+vx*t+12*np.sin(ph+t*4))%1100-10;Y=(y+vy*t)%1960-20;add_sprite(im,glow(r*2.1,(50,140,255),1.5),X,Y,.5+.4*np.sin(ph+t*8))
        return im
    def top(s,im,t):
        if not s.k: shade(im,1250,1560,.34);pop(im,t-(7.85-s.t0)+.05,'nb',1405,over=1.7)
        return im
class Vow2(Vow): k=1
class March(Scene):
    img='march';dust=((110,190,255),80,(90,-10),14)
    def prep(s):
        s.hs=Puppet(380,840,130,260,(385,1080),.3);s.rd=Puppet(392,650,85,130,(395,800),.35);s.hh=Puppet(330,775,70,110,(360,850),.35);s.cm=Puppet(95,640,120,230,(100,860),.3);s.cp=Wave(420,770,560,880,'l',9,90,8);s.fl=[Wave(45,372,170,480,'l',10,70,9),Wave(228,572,300,625,'l',7,50,9),Wave(635,665,690,735,'l',6,40,9),Wave(545,535,580,570,'l',4,30,9)];s.r=[Puppet(x,y,60,110,(x,y+90),.3) for x,y in((545,800),(640,840),(235,680),(460,720))];s.f=[Fog(4,(110,175,240)),Fog(9,(100,165,235))];g=np.random.default_rng(4);s.pf=[(g.uniform(60,680),g.uniform(1030,1140),g.uniform(-40,170),g.uniform(-120,-20),g.uniform(-.8,2.8),g.uniform(40,110)) for _ in range(70)]
    def anim(s,a,t):
        w=t*2*np.pi*1.9;[f(a,t) for f in s.fl];s.cp(a,t);s.cm(a,1.8*np.sin(w*.6),4*np.sin(w*.6),-7*abs(np.sin(w*.6)));[f(a,1.6*np.sin(w*.9+i),0,-6*abs(np.sin(w*.9+i))) for i,f in enumerate(s.r)];s.hs(a,1.2*np.sin(w),0,-9*abs(np.sin(w)));s.hh(a,3.0*np.sin(w+.5));s.rd(a,1.6*np.sin(w+.9),0,-3*abs(np.sin(w+.7)));add_sprite(a,glow(520,(40,90,160),2),*U(544,428),.40+.05*np.sin(t*2));return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(600,540,u),fy=lerp(1120,900,S01(u)),zoom=lerp(1.45,1.05,S01(u)),px=lerp(70,-60,u),dz=lerp(.18,.04,u),rot=.006*np.sin(t*2))
    def over(s,im,t):
        s.f[0].draw(im,t,1120,520,220,.34);s.f[1].draw(im,t,760,360,150,.20);z=s.cam.last[2]
        puffs(im,[(*s.cam.pt(p[0],p[1],.5),p[2]*z,p[3],p[4],p[5]*z) for p in s.pf],t,(95,150,215),.26);return im
class Meet(Scene):
    img='meet';dust=((130,205,255),44,(12,-8),8)
    def prep(s):
        s.nh=Puppet(137,365,85,105,(140,470),.35);s.nb=Puppet(150,700,130,330,(150,1050),.2);s.bh=Puppet(572,360,80,100,(580,460),.35);s.ar=Puppet(470,492,95,60,(545,490),.35);s.bb=Puppet(610,680,130,330,(610,1080),.2);s.tr=[Puppet(210,130,230,150,(150,330),.2),Puppet(700,60,90,120,(720,200),.2)];s.gt=[Puppet(415,612,40,36,(430,640),.35),Puppet(478,592,36,34,(480,620),.35),Puppet(478,715,30,34,(478,740),.35)];s.cp=Wave(655,460,712,860,'t',6,130,2.6);s.hit=22.34-s.t0
    def anim(s,a,t):
        s.tr[0](a,.9*np.sin(t*1.5));s.tr[1](a,1.2*np.sin(t*1.7+1));s.cp(a,t);[f(a,5*np.sin(t*3+i*2),0,3*abs(np.sin(t*4+i))) for i,f in enumerate(s.gt)];s.bb(a,.5*np.sin(t*1.8));s.bh(a,2.4*np.sin(t*2.6));s.ar(a,5*np.sin(t*2.6));k=t-s.hit;s.nb(a,.4*np.sin(t*1.6));s.nh(a,1.4*np.sin(t*1.7)+(3*np.sin(k*7)*np.exp(-k*1.5) if k>0 else 0));return a
    def shot(s,t):
        a=S01(np.clip((t-.2)/1.8,0,1));k=S01(np.clip((t-(21.12-s.t0))/1.0,0,1));return dict(fx=lerp(lerp(700,560,a),270,k),fy=lerp(lerp(880,900,a),690,k),zoom=lerp(lerp(1.42,1.06,a),1.72,k),px=lerp(60,-50,t/s.dur),dz=.10)
    def over(s,im,t): birds(im,t,6,9,430,120,(70,62,60));return im
    def top(s,im,t): k=t-s.hit+.05;shade(im,1250,1570,.34*ss(0,.15,k));pop(im,k,'nn',1405,over=1.8);return im
class Cond(Scene):
    img='cond';dust=((140,210,255),36,(10,-8),8);k=0
    def prep(s):
        s.hd=Puppet(400,410,280,330,(400,760),.35);s.hn=Puppet(205,760,170,260,(180,1050),.35);s.fg=Puppet(215,650,70,130,(215,760),.35);s.b1=Puppet(395,375,70,34,None,.3);s.b2=Puppet(500,350,64,34,None,.3);s.mu=Puppet(385,520,170,70,None,.3);s.l=Puppet(275,500,75,60,(340,510),.3);s.r=Puppet(500,560,75,60,(440,535),.3);s.tr=Puppet(130,180,170,200,(130,420),.2);s.hit=25.26-23.05 if s.k==0 else 0.0
    def anim(s,a,t):
        s.tr(a,.8*np.sin(t*1.6));sp=np.sin(t*2*np.pi*3.1);s.b2(a,0,0,-8*ss(.2,.5,t)-3*np.sin(t*3));s.b1(a,0,0,4*ss(.2,.5,t));s.l(a,4*sp);s.r(a,-4*sp);s.mu(a,0,0,0,1+.02*sp,1+.05*max(0,sp));s.hd(a,1.8*np.sin(t*2.1),3*np.sin(t*1.4))
        if s.k: q=back(np.clip(t/.22,0,1),2.4);w=np.sin(t*2*np.pi*2.4)*ss(1.0,1.3,t);s.hn(a,5*w,0,-16*q+4*w,1+.09*q,1+.09*q)
        else: s.hn(a,1.5*np.sin(t*2.4),0,14-6*np.sin(t*1.2))
        return a
    def shot(s,t):
        u=t/s.dur
        if s.k==0: return dict(fx=lerp(600,570,u),fy=lerp(740,760,u),zoom=lerp(1.46,1.30,u)+.08*(1-eo(t/.3)),px=lerp(46,-30,u),dz=.10)
        e=np.exp(-t*6);v=S01(np.clip((t-.95)/2.2,0,1));return dict(fx=lerp(430,560,v)+14*e*np.sin(t*60),fy=lerp(960,820,v)+12*e*np.cos(t*55),zoom=lerp(1.52,1.12,v),px=lerp(-60,50,u),dz=lerp(.22,.10,v))
    def top(s,im,t):
        if s.k: off=ss(.80,.95,t); (shade(im,1230,1600,.36*(1-off)),put(im,spr('sh'),540,1410,min(1,(t+.05)/.1)*(1-off),max(.05,1.45-.45*back((t+.05)/.2,2.2)))) if off<1 else None
        return im
class Cond2(Cond): k=1
class Shake(Scene):
    img='shake';dust=((130,215,255),40,(8,-10),8)
    def prep(s):
        s.h1=Puppet(170,590,100,120,(170,710),.35);s.h2=Puppet(590,610,100,120,(590,720),.35);s.hn=Puppet(310,760,140,100,(310,760),.4);s.b1=Puppet(150,900,150,260,(150,1200),.2);s.b2=Puppet(590,920,150,260,(590,1200),.2);s.f=Wave(33,408,100,465,'l',6,40,9);g=np.random.default_rng(3);s.pt=[(g.uniform(-60,1140),g.uniform(-400,1900),g.uniform(-60,60),g.uniform(150,340),g.uniform(9,22),g.uniform(0,6.3),g.uniform(3,8),g.integers(0,3)) for _ in range(80)];s.ta=28.81-s.t0;s.tb=29.75-s.t0
    def anim(s,a,t): L=abs(np.sin(t*2*np.pi*2.0));s.f(a,t);s.b1(a,0,0,-4*L);s.b2(a,0,0,-4*abs(np.sin(t*2*np.pi*2.0+.6)));s.h1(a,2.8*np.sin(t*6.3),0,-6*L);s.h2(a,-2.8*np.sin(t*6.0+.5),0,-6*L);s.hn(a,0,0,10*np.sin(t*2*np.pi*2.0));add_sprite(a,glow(520,(40,95,150),2),*U(335,490),.40+.05*np.sin(t*2));return a
    def shot(s,t): u=t/s.dur;return dict(fx=540+20*np.sin(t),fy=lerp(1030,900,S01(min(1,u*1.6))),zoom=lerp(1.34,1.06,S01(min(1,u*1.6))),px=lerp(-60,60,u),dz=.10)
    def over(s,im,t):
        for x,y,vx,vy,r,ph,sp,c in s.pt:
            X=x+vx*t+24*np.sin(ph+t*2);Y=(y+vy*t+400)%2350-200;w=abs(np.cos(ph+t*sp));cv2.ellipse(im,(int(X),int(Y)),(int(r),max(2,int(r*.62*w)+1)),np.degrees(ph+t*sp*.4),0,360,[(20,140,250),(30,175,255),(40,100,235)][c],-1,cv2.LINE_AA)
        return im
    def top(s,im,t):
        shade(im,190,640,.42);a=s.t0+t
        for k,key,x in((t-s.ta+.05,'b1',285),(t-s.tb+.05,'b2',805)):
            if k>0: q=back(k/.24,1.9);sp=nm(key);put(im,sp,x,400,min(1,q*2),max(.05,.7+.3*q)*.86)
        k=t-(29.45-s.t0)+.05
        if k>0: q=back(k/.2,2);put(im,nm('plus'),545,392,min(1,q*2),max(.05,q)*.9)
        return im
_nm={}
def nm(k,c0=(170,238,255),c1=(35,150,245)):
    if k not in _nm:
        a=spr(k)[:,:,3];h,w=a.shape;ys=np.where(a.max(1)>40)[0];y=np.clip((np.arange(h)-ys[0])/(ys[-1]-ys[0]),0,1)[:,None,None];f=np.repeat(np.array(c0)*(1-y)+np.array(c1)*y,w,1);ed=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),1.2);sh=cv2.GaussianBlur(a,(0,0),16);A=np.maximum(np.maximum(a/255.,ed/255.*.90),sh/255.*.6);al=a[...,None]/255.;_nm[k]=np.dstack([(f*al+np.array((14,10,30))*(1-al)).clip(0,255),A*255]).astype(np.uint8)
    return _nm[k]
class City(Scene):
    img='city';dust=((130,205,255),50,(12,-8),8);k=0
    def prep(s): s.f=[Fog(5,(130,185,235)),Fog(9,(120,175,230))];s.cv=[Puppet(150+i*28,1165-i*17,20,24,None,.4) for i in range(7)]
    def anim(s,a,t): [f(a,0,0,-3*abs(np.sin(t*5+i))) for i,f in enumerate(s.cv)];add_sprite(a,glow(420,(10,30,110),2),*U(621,319),.30+.05*np.sin(t*2));return a
    def shot(s,t):
        u=t/s.dur
        if s.k==0: return dict(fx=lerp(560,540,u),fy=lerp(980,860,eo(u)),zoom=lerp(1.45,1.06,eo(u)),px=lerp(40,-20,u),dz=.10*(1-u))
        v=S01(u);return dict(fx=lerp(470,640,v),fy=lerp(1180,900,v),zoom=lerp(1.62,1.18,v),px=lerp(-60,60,u),dz=lerp(.24,.05,v))
    def over(s,im,t): s.f[0].draw(im,t+3*s.k,620,380,60,.20);birds(im,t+2*s.k,9,8,540,150,(44,58,96));return im
    def top(s,im,t):
        if s.k==0:
            shade(im,180,640,.12);u=np.clip((t+.05)/.30,0,1);k=t-.16   # the two names rush together and become one
            if u<1: a=1-u;put(im,nm('b1'),lerp(285,480,S01(u)),400,1-.6*u,.86);put(im,nm('b2'),lerp(805,600,S01(u)),400,1-.6*u,.86)
            if k>0: q=back(k/.26,2.0);e=np.exp(-k*4);add_sprite(im,glow(620,(60,60,150),2),540,400,.6*e);put(im,nm('bk'),540,400,min(1,q*2),max(.05,.7+.3*q))
        else:
            k=t-(37.25-s.t0)+.06;kk=t-(35.70-s.t0)+.05;shade(im,180,560,.14*ss(0,.2,kk));pop(im,kk,'ner',380,over=1.7)
        return im
class City2(City): k=1
class Tod(Scene):
    img='tod';dust=((110,190,250),44,(4,-10),8)
    def prep(s):
        s.fl=Flame(37,500,30,260);s.q=Puppet(215,620,85,85,(250,660),.4);s.h=Puppet(205,325,110,130,(210,440),.35);s.o=Puppet(625,330,110,130,(620,450),.35);s.a1=Puppet(468,520,60,70,(500,590),.35);s.a2=Puppet(665,525,60,70,(650,600),.35);c=np.float32(U(268,694)+U(385,640)+U(570,655)+U(480,740)).reshape(4,2);s.ln=[]
        g=np.random.default_rng(3)
        for i in range(7):
            v=.16+.10*i;p0=np.array(U(lerp(128,170,v)+18,lerp(708,622,1-v) if 0 else lerp(640,690,v)));p1=np.array(U(lerp(318,392,1-v),lerp(612,664,v) if 0 else lerp(632,676,v)));s.ln.append((p0,p1,g.uniform(0,6)))
        s.hit=0
    def anim(s,a,t):
        s.fl(a,t);w=np.sin(t*2*np.pi*3.2);s.q(a,3.5*w,6*np.sin(t*2.2)+3*w,2*w);s.h(a,1.6*np.sin(t*1.8));s.o(a,3.0*np.sin(t*3.4),0,2*np.sin(t*5));s.a1(a,8*np.sin(t*3.4),0,-6*np.sin(t*3.4));s.a2(a,-8*np.sin(t*3.4+.5),0,-6*np.sin(t*3.4+.5));return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(470,570,S01(u)),fy=lerp(860,790,u),zoom=lerp(1.42,1.16,S01(u)),px=lerp(-56,56,u),dz=.10)
    def top(s,im,t): put(im,spr('src1'),540,1500,.9*ss(.15,.4,t));return im
class Now(Scene):
    img='now';dust=((170,225,255),30,(8,-8),6)
    def prep(s):
        s.ch=Puppet(318,318,110,110,(290,440),.35);s.jw=Puppet(322,322,60,50,(290,320),.35);s.c2=Puppet(565,510,70,80,(550,610),.35);s.by=Puppet(462,590,75,90,(465,690),.35);s.ne=Puppet(230,480,90,150,(230,640),.2);s.ts=[Wave(20,600,330,850,'t',5,60,4)];s.bj=Puppet(360,850,280,110,(360,960),.3);s.kt=Puppet(610,75,45,45,None,.3);s.kr=Puppet(610,75,40,40,(610,75),.4);g=np.random.default_rng(6);s.fallb=[(g.uniform(250,830),g.uniform(0,.55),g.uniform(24,60),g.uniform(0,180),g.uniform(-320,320),g.uniform(0,1)) for _ in range(170)];s.hit=40.26-s.t0;s.hit2=41.08-s.t0
    def anim(s,a,t):
        s.ts[0](a,t);s.ne(a,1.0*np.sin(t*1.7));s.ch(a,3.4*np.sin(t*1.7),0,3*np.sin(t*2.2));s.jw(a,0,3*np.sin(t*6.5),0,1+.03*np.sin(t*6.5),1+.06*np.sin(t*6.5));s.c2(a,3*np.sin(t*1.9+1));s.by(a,2.6*np.sin(t*2.6),0,-2*abs(np.sin(t*3)));s.kt(a,10*np.sin(t*2.1),8*np.sin(t*1.7),6*np.sin(t*2.3));k=t-s.hit
        if -.3<k<1.6: s.bj(a,0,0,3*np.sin(k*26),1,1+.03*max(0,np.sin(k*7)))
        return a
    def shot(s,t):
        a=S01(np.clip((t-.2)/1.8,0,1));k=S01(np.clip((t-(40.04-s.t0)+.1)/.55,0,1));m=S01(np.clip((t-s.hit2)/.75,0,1));return dict(fx=lerp(lerp(lerp(640,560,a),540,k),500,m),fy=lerp(lerp(lerp(560,760,a),1220,k),790,m),zoom=lerp(lerp(lerp(1.50,1.28,a),1.62,k),1.34,m),px=lerp(-60,60,t/s.dur),dz=lerp(.06,.14,k))
    def over(s,im,t):
        k=t-s.hit+.12
        if k>0:
            z=s.cam.last[2]
            for x,t0,L,an,sp,c in s.fallb:
                q=k-t0*2.2
                if q<=0: continue
                X0,Y1=s.cam.pt(x/1080*330+195,838,.8);Y=-80+q*900+1500*q*q
                if Y<Y1+30*c: a=np.radians(an+sp*q);l=L*z*.42;p=(int(X0-l*np.cos(a)),int(Y-l*np.sin(a)));r=(int(X0+l*np.cos(a)),int(Y+l*np.sin(a)));cv2.line(im,p,r,(22,96,168),max(3,int(11*z*.7)),cv2.LINE_AA);cv2.line(im,(p[0],p[1]-2),(r[0],r[1]-2),(70,176,238),max(2,int(6*z*.7)),cv2.LINE_AA)
        return im
    def top(s,im,t): k=t-(37.84-s.t0)+.05;off=ss(39.4-s.t0,39.7-s.t0,t);shade(im,150,520,.30*ss(0,.2,k)*(1-off));(pop(im,k,'y1',330,over=1.7) if off<=0 else put(im,spr('y1'),540,330,1-off));return im
class Sign(Scene):
    img='sign';dust=((120,200,255),44,(10,-8),8)
    def prep(s):
        s.pk=Puppet(160,740,50,90,(165,850),.35);s.gt=Puppet(645,815,46,56,(660,870),.35);s.gl=Puppet(80,400,60,120,(75,350),.3);x0,y0=U(112,391);x1,y1=U(613,569);s.b=[int(v) for v in(x0,y0,x1,y1)];n=6;s.nm=[]
        for i in range(n):
            a=spr(f'g{i}')[:,:,3];xs=np.where(a.max(0)>20)[0];ys=np.where(a.max(1)>20)[0];a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];w,h=s.b[2]-s.b[0],s.b[3]-s.b[1];f=min(w*.86/a.shape[1],h*.62/a.shape[0]);a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC);C=np.zeros((h,w),np.uint8);yy,xx=(h-a.shape[0])//2,(w-a.shape[1])//2;C[yy:yy+a.shape[0],xx:xx+a.shape[1]]=a;s.nm.append(C)
        s.t=[43.77-s.t0+x for x in(-.05,.42,.86,1.28,1.68,2.12)]
    def anim(s,a,t):
        s.pk(a,2.6*np.sin(t*2.1),4*np.sin(t*2.1));s.gt(a,4*np.sin(t*3.2),0,3*abs(np.sin(t*4)));s.gl(a,4*np.sin(t*1.8));add_sprite(a,glow(380,(45,85,150),2),*U(496,648),.40);i=sum(t>=x for x in s.t)-1
        if i>=0:
            x0,y0,x1,y1=s.b;r=a[y0:y1,x0:x1];k=(t-s.t[i])/.17
            def draw(C,v,dst):
                h,w=C.shape;hh=min(h,max(2,int(h*v)));c=cv2.resize(C,(w,hh),interpolation=cv2.INTER_AREA);o=np.zeros_like(C);y=(h-hh)//2;o[y:y+hh]=c;dst[:]=blend(dst,np.full_like(dst,(14,18,26)),cv2.convertScaleAbs(o,alpha=.95))
            if k<1 and i>0 and k<.5: draw(s.nm[i-1],1-2*k,r)
            elif k<1: draw(s.nm[i],max(.05,back(np.clip(2*k-1,0,1),2.0) if i>0 else back(np.clip(k,0,1),2.0)),r)
            else: draw(s.nm[i],1,r)
        return a
    def shot(s,t): u=S01(np.clip(t/1.3,0,1));k=t-s.t[-1];e=.05*np.exp(-max(0,k)*5) if k>0 else 0;return dict(fx=540,fy=lerp(980,800,u)+10*np.sin(t*.8),zoom=lerp(1.30,1.10,u)+.03*t/5+e,px=lerp(-50,50,t/s.dur),dz=.06)
    def over(s,im,t): birds(im,t,7,4,360,120,(48,62,100));return im
    def top(s,im,t): shade(im,110,420,.30*ss(.7,1.0,t));pop(im,t-(43.47-s.t0)+.05,'e1',262,over=1.6);return im
ALL=dict(hook=Hook,rmap=RMap,court1=Court,vow1=Vow,court2=Court2,vow2=Vow2,march=March,meet=Meet,cond1=Cond,cond2=Cond2,shake=Shake,city1=City,tod=Tod,city2=City2,now=Now,sign=Sign)
