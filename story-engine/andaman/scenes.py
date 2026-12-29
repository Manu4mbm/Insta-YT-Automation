import sys;sys.path.insert(0,'src')
from base import *
TL=[('hook',0,3.42),('eez',3.42,11.10),('mal',11.10,18.02),('vol',18.02,21.98),('drain',21.98,27.66),('hist',27.66,36.48),('flag',36.48,42.76),('end',42.76,45.90)]
B,R_,P_=[pxf(k) for k in('bay','bar','pb')]
BL=dict(zt='eez.u8',vm='vm.u8');GOLD=(74,207,255);RED=(60,60,235)
AND,NIC,PB,IP=(92.85,12.6),(93.6,7.9),(92.74,11.66),(93.83,6.80)
START=(93.15,9.95,1720,38,-20)
class Bay(S):
    k='bay';lay=BL;ss=1.10
class Hook(Bay):
    # the islands stand there in gold, then sink on the words "na hote"
    def vn(s,t): return S01(np.clip((t-1.55)/.95,0,1))
    def cam(s,t): return key(B,[(0,*START),(1.5,93.1,10.1,1560,37,-17),(3.42,93.0,10.6,1900,42,-10)],t)
    def opt(s,t): return dict(cloud=.16,vn=s.vn(t),line=1.,ghost=1.,spec=.8)
    def draw(s,im,v,t):
        g=(1-ss(1.5,1.9,t));q=.5+.5*np.sin(t*6)
        for lo,la,r in((92.9,13.1,60),(92.8,12.2,60),(92.5,10.7,40),(93.0,8.1,34),(93.75,7.05,50)):
            p=v.pt(*B(lo,la))
            if p and g>0: add_sprite(im,glow(int(r*2.6),(30,95,130),2.),p[0],p[1],g*(.55+.35*q))
            u=t-1.75
            if p and 0<u<1.5:   # rings where the land went down
                for d in(0,.22,.44):
                    w=u-d
                    if 0<w<1: cv2.ellipse(im,(int(p[0]),int(p[1])),(int(r*(.6+2.6*w)),int(r*(.36+1.5*w))),0,0,360,(255,250,235),max(1,int(7*(1-w))),cv2.LINE_AA)
        tag(im,v,B(*AND),'anl',t+.3,150,1.,0,ss(1.45,1.7,t));tag(im,v,B(*NIC),'nil',t+.15,110,1.,0,ss(1.45,1.7,t),lim=(1290,1400))
    def top(s,im,t): shade(im,60,620,.30);pop(im,t+.30,'h1',230,s0=.95,over=1.);pop(im,t-1.93+.10,'h2',412,over=1.7,wob=1.2)
def raj():
    g=json.load(open('/home/claude/ne/ne_10m_admin_1_states_provinces.geojson'));f=[x for x in g['features'] if x['properties'].get('name')=='Rajasthan'][0]['geometry'];p=max((q[0] for q in(f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])),key=len);p=np.array(p)[:,:2];c=(p.max(0)+p.min(0))/2;return np.stack([(p[:,0]-c[0])*np.cos(np.radians(p[:,1])),p[:,1]-c[1]],1)[::6]
class Eez(Bay):
    foot='f2'
    def prep(s): s.raj=raj()
    def cam(s,t): return key(B,[(0,93.0,10.9,2050,44,-10),(1.2,92.4,10.7,2900,52,-4),(5.0,92.0,10.4,3150,55,0),(7.68,91.9,10.3,3000,55,4)],t)
    def z(s,t): a=s.T(4.45);return .02+.98*S01(np.clip((t-a)/1.5,0,1))
    def opt(s,t): lost=ss(s.T(8.43),s.T(8.75),t);g=np.array((.22,.74,1.));r=np.array((.20,.20,.95));return dict(cloud=.10,za=.95*ss(s.T(4.4),s.T(4.6),t),zt=s.z(t),zc=tuple(g*(1-lost)+r*lost),spec=.55,ghost=1.)
    def shape(s,lo,la,k,rot=0):
        x,y=B(lo,la);a=182.04*np.cos(0)/1;q=s.raj*a/np.cos(np.radians(la))*np.cos(0);e=back(k/.3,1.6);c_,s_=np.cos(rot),np.sin(rot);q=np.stack([q[:,0]*c_-q[:,1]*s_,q[:,0]*s_+q[:,1]*c_],1)*max(.05,e);return [(x+a_,y-b_) for a_,b_ in q]
    def draw(s,im,v,t):
        for i,(lo,la,w) in enumerate(((90.9,13.35,9.97),(92.2,6.75,10.32))):
            k=t-s.T(w)+.05
            if k>0:
                ground(im,v,s.shape(lo,la,k),(40,150,255) if i==0 else (70,120,240),.66*min(1,k/.15),(225,245,255),5);p=v.pt(*B(lo,la));put(im,spr('raj'),p[0],p[1],min(1,k*5)) if p else None
    def top(s,im,t):
        o=ss(s.T(6.42),s.T(6.55),t);s.head(im,'a0',t+.05,250,o);k=t-s.T(6.57)+.05;o2=ss(s.T(9.82),s.T(9.95),t)
        shade(im,60,560,.26*ss(0,.2,k))
        if k>0: s.head(im,'a1',k,262,o2);s.head(im,'a2',k-.6,402,o2)
        pop(im,t-s.T(9.97)+.02,'a3',290,over=1.8)
LANE=[(76.5,5.0),(80.6,5.55),(85,5.8),(90,6.0),(93.2,6.1),(95.0,6.12),(96.4,5.95),(97.6,5.6),(98.8,4.7),(100.2,3.5),(101.3,2.55),(102.4,1.8),(103.3,1.22),(103.95,1.15),(104.9,1.35)]
class Mal(Bay):
    foot='f3'
    def prep(s):
        p=np.array([B(*q) for q in LANE]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];s.L=d[-1];s.at=lambda x:(np.interp(x,d,p[:,0]),np.interp(x,d,p[:,1]))
    def cam(s,t): return key(B,[(0,93.2,9.6,2500,45,30),(1.4,95.6,6.9,1800,35,84),(4.2,96.2,6.35,1700,32,106),(6.92,95.9,6.5,1800,33,103)],t)
    def opt(s,t): return dict(cloud=.06,spec=.7)
    def draw(s,im,v,t):
        a=ss(.5,1.2,t);n=int(s.L/34)
        for w,sgn in((7,1),(-7,-1)):
            for i in range(n+1):
                q=(i*34+sgn*t*62+(17 if sgn<0 else 0))%s.L;x,y=s.at(q);x2,y2=s.at(min(s.L,q+4));dx,dy=x2-x,y2-y;L=np.hypot(dx,dy)+1e-6;x,y=x-dy/L*w,y+dx/L*w;p=v.pt(x,y,1)
                if p is None or not(-40<p[0]<W+40 and 300<p[1]<H+40): continue
                r=float(np.clip(p[2]*4.4,2.2,13));e=v.pt(x-sgn*dx/L*15,y-sgn*dy/L*15,1)
                if e: cv2.line(im,(int(e[0]*8),int(e[1]*8)),(int(p[0]*8),int(p[1]*8)),(200,190,150) if sgn>0 else (120,190,235),max(1,int(r*.5)),cv2.LINE_AA,3)
                add_sprite(im,glow(int(r*4.2),(70,130,170) if sgn<0 else (170,150,90),2.2),p[0],p[1],a);cv2.circle(im,(int(p[0]*8),int(p[1]*8)),int(r*8*.62*a),(170,230,255) if sgn<0 else (255,250,225),-1,cv2.LINE_AA,3) if a>.1 else None
        # the watch post on the southern tip: a sweeping radar that goes dark
        c=B(*IP);k=ss(s.T(12.0),s.T(12.4),t);dead=t-s.T(17.10);al=k*(1 if dead<0 else max(0,1-dead/.55)*(.4+.6*(np.sin(dead*60)>0)))
        if al>0:
            for r in(90,180,270): q=[v.pt(c[0]+r*np.cos(u),c[1]+r*np.sin(u),1) for u in np.linspace(0,2*np.pi,72)];q=np.int32([(p[0]*8,p[1]*8) for p in q if p]);o=im.copy();cv2.polylines(o,[q],True,(120,255,150),3,cv2.LINE_AA,3);cv2.addWeighted(o,.75*al,im,1-.75*al,0,im)
            for j in range(9): u0=t*2.4-j*.09;ground(im,v,[(c[0],c[1])]+[(c[0]+270*np.cos(u),c[1]+270*np.sin(u)) for u in np.linspace(u0,u0+.10,4)],(110,240,140),.34*al*(1-j/9))
        o=0;tag(im,v,B(*IP),'ip',t-.55,205,1.,0,ss(s.T(16.9),s.T(17.1),t));tag(im,v,B(95.6,4.9),'sum',t-1.1,70,.9,0,ss(3.4,3.7,t));tag(im,v,B(99.7,3.95),'mal',t-s.T(12.48)+.05,120,1.05)
        k=t-1.35
        if k>0:
            a_,b_=v.pt(*B(93.83,6.76),2),v.pt(*B(95.15,5.80),2)
            if a_ and b_: u=min(1,k/.4);e=(a_[0]+(b_[0]-a_[0])*u,a_[1]+(b_[1]-a_[1])*u);cv2.line(im,(int(a_[0]),int(a_[1])),(int(e[0]),int(e[1])),(20,14,8),13,cv2.LINE_AA);cv2.line(im,(int(a_[0]),int(a_[1])),(int(e[0]),int(e[1])),GOLD,6,cv2.LINE_AA);put(im,spr('d1'),float(np.clip((a_[0]+b_[0])/2+205,230,860)),(a_[1]+b_[1])/2+20,min(1,k*4))
    def top(s,im,t): s.head(im,'b0',t+.05,250);k=t-s.T(17.25);q=s.cam(t).pt(*B(*IP));pop(im,k,'off',q[1]-60,x=float(np.clip(q[0]+30,260,820)),over=2.,rot=-4) if k>0 and q else None
class Vol(S):
    k='bar';lay=dict(vm='vm.u8');foot='f4';ss=1.10
    def prep(s):
        w,h=map(int,open('data/bar/dim.txt').read().split());g=np.memmap('data/bar/g.f32',np.float32,'r',shape=(h,w,2));q=np.array(g[880:985,915:1025,0]);y,x=np.unravel_index(q.argmax(),q.shape);s.c=(955+0,935+0);sub=np.array(g[905:965,940:1000,0]);y,x=np.unravel_index(sub.argmax(),sub.shape);s.c=(940+x,905+y);s.z=float(sub.max())*.30;print('vent',s.c,s.z/.30)
        r=np.random.default_rng(8);s.lv=[(r.uniform(0,1.1),r.uniform(-1,1),r.uniform(.6,1.25),r.uniform(3,9)) for _ in range(260)];s.sm=[(r.uniform(0,2.6),r.uniform(-1,1),r.uniform(.8,1.3),r.uniform(0,6.3)) for _ in range(46)]
        # lava runs down the real slope
        hm=cv2.GaussianBlur(np.array(g[...,0]),(0,0),2.5);s.st=[]
        for a in(1.9,3.6):
            x,y=s.c[0]+6*np.cos(a),s.c[1]+6*np.sin(a);P=[(x,y)];vx,vy=np.cos(a),np.sin(a)
            for _ in range(150):
                i,j=int(x),int(y);gx=(hm[j,i+2]-hm[j,i-2])/4;gy=(hm[j+2,i]-hm[j-2,i])/4;n=np.hypot(gx,gy)+1e-6;vx=.72*vx-.28*gx/n;vy=.72*vy-.28*gy/n;n=np.hypot(vx,vy)+1e-6;vx/=n;vy/=n;x+=vx*1.6;y+=vy*1.6
                if hm[int(y),int(x)]<.5: break
                P.append((x,y))
            s.st.append([(a_,b_,float(hm[int(b_),int(a_)])*.30+1.2) for a_,b_ in P])
        N=r.random((9,9)).astype(np.float32);s.tx=[]
        for i in range(4):
            n=sum(cv2.resize(r.random((q,q)).astype(np.float32),(160,160),interpolation=cv2.INTER_CUBIC)*w for q,w in((4,.5),(8,.3),(18,.2)));y,x=np.mgrid[-80:80,-80:80]/80.;m=np.clip(1-np.hypot(x,y),0,1)**.8;s.tx.append((np.clip((n-.28)*2.6,0,1)*np.clip(m*1.7,0,1),n))
    def sink(s,t): return S01(np.clip((t-s.T(20.95))/.9,0,1))
    def cam(s,t): x,y=s.c;return key(None,[(0,x+20,y+60,1000,15,-26),(2.2,x,y+30,680,17,6),(3.96,x-10,y+30,800,20,26)],t)
    def opt(s,t): return dict(cloud=0,vn=s.sink(t)*.42,line=0,ghost=0,spec=.7,bright=.80,fog=3000)
    def grade(s,im,t): return cv2.LUT(im,np.stack([np.clip(np.arange(256)*a,0,255) for a in(.86,.90,1.04)],-1).astype(np.uint8)[None])
    def draw(s,im,v,t):
        dn=s.sink(t);z=s.z-dn*190;al=1-ss(.55,.95,dn);b=v.pt(*s.c,max(z,0))
        if not b: return
        f=b[2]
        if al>0:
            for (P) in s.st:
                n=int(len(P)*np.clip((t+.5)/1.9,0,1));Q=[v.pt(x,y,h-dn*190) for x,y,h in P[:n]];Q=[q for q in Q if q]
                if len(Q)>2 and dn<.5:
                    q=np.int32([(a[0]*8,a[1]*8) for a in Q]);g=np.zeros_like(im);cv2.polylines(g,[q],False,(10,70,235),int(9*f),cv2.LINE_AA,3);g2=cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25),(0,0),5*f),(W,H));cv2.addWeighted(im,1,g2,.9*al,0,im);cv2.polylines(g,[q],False,(90,190,255),max(2,int(3*f)),cv2.LINE_AA,3);im[:]=cv2.add(im,cv2.convertScaleAbs(g,alpha=al))
        # smoke, back to front
        for t0,u,sz,ph in s.sm:
            q=(t+3-t0)%2.6;y=b[1]-f*(26+150*q**.8);x=b[0]+f*(u*(10+34*q)+26*q*q*.6);r=f*(15+44*q)*sz;m,n=s.tx[int(ph)%4];S_=int(max(8,r*2));a_=cv2.resize(m,(S_,S_));n_=cv2.resize(n,(S_,S_));hot=np.exp(-q*2.3);col=np.stack([(52+96*n_)*(1-hot)+20*hot,(56+98*n_)*(1-hot)+88*hot,(62+100*n_)*(1-hot)+235*hot],-1);sp=np.dstack([col,a_*255*.80*min(1,q*5)*np.clip((2.6-q)/.9,0,1)]).clip(0,255).astype(np.uint8);put(im,sp,x,y,al)
        if al>0:
            add_sprite(im,glow(int(150*f),(14,70,200),1.9),b[0],b[1]-10*f,al*(.8+.2*np.sin(t*23)))
            for t0,u,sp_,r in s.lv:
                q=(t+2-t0)%1.1;x=b[0]+f*u*52*q*sp_;y=b[1]-f*(150*q*sp_-150*q*q);e=1-q/1.1;add_sprite(im,glow(int(max(3,r*f*.62)),(30+int(120*e),110+int(110*e),255),1.7),x,y,al*min(1,e*1.6))
        if dn>.3:
            k=(dn-.3)/.7
            for j in range(16): a=j/16*6.283;add_sprite(im,glow(int(60*f),(190,190,185),1.6),b[0]+f*np.cos(a)*(110+70*k),b[1]+f*(26+np.sin(a)*(30+22*k)),.17*np.sin(np.pi*min(1,k))**.7)
    def top(s,im,t): s.head(im,'c0',t+.05,250);s.head(im,'c2',t-s.T(19.29),378);tag_=None
class Drain(Bay):
    foot='f5';ss=1.08
    def lev(s,t): a=s.T(22.55);u=np.clip((t-a)/3.0,0,1);return -3600*(u*u*(3-2*u))**1.15
    def cam(s,t): return key(B,[(0,93.05,10.75,1950,37,-24),(1.2,93.15,10.5,1760,36,-26),(3.6,93.2,10.9,1800,36,-32),(5.68,93.2,11.2,1560,33,-37)],t)
    def opt(s,t): return dict(cloud=.12*(1-ss(.3,1.4,t)),dr=.036,spec=.8,line=.8,ghost=.6,lum=1.12)
    def draw(s,im,v,t):
        L=s.lev(t);a=ss(.1,.4,t);x0,x1,y0,y1=44,84,660,1200;o=im.copy();cv2.rectangle(o,(x0-7,y0-7),(x1+7,y1+7),(40,24,12),-1,cv2.LINE_AA);cv2.rectangle(o,(x0,y0),(x1,y1),(70,96,120),-1);y=int(y0+(y1-y0)*(-L)/3600)
        for q in range(x0,x1+1): cv2.line(o,(q,min(y1,max(y0,int(y+4*np.sin(q*.16+t*7))))),(q,y1),(236,176,40),1)
        for i in range(0,7): yy=int(y0+(y1-y0)*i/6);cv2.line(o,(x1-15,yy),(x1,yy),(255,255,255),2)
        cv2.addWeighted(o,a,im,1-a,0,im);put(im,spr('dep'),92,y0-40,a);put(im,spr(f'm{int(round(-L/100))}'),212,y,a)
    def top(s,im,t): o=ss(s.T(23.75),s.T(23.88),t);s.head(im,'w0',t-s.T(22.03)+.05,250,o);k=t-s.T(23.91)+.05;shade(im,60,600,.24*ss(0,.2,k));pop(im,k,'w1',235,over=1.5);pop(im,t-s.T(26.0)+.05,'w2',405,over=1.8);s.head(im,'w3',t-s.T(26.9),532)
class Hist(Bay):
    foot='f6'
    def cam(s,t): return key(B,[(0,91.4,14.6,3200,50,0),(3.0,90.9,15.0,3100,48,-4),(6.0,91.0,15.1,3000,48,0),(8.82,92.0,13.9,2150,44,8)],t)
    def opt(s,t): return dict(cloud=.14,spec=.6,bright=.92)
    def grade(s,im,t):   # old-photo tone for 1947
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);b=cv2.merge([cv2.convertScaleAbs(g,alpha=.72),cv2.convertScaleAbs(g,alpha=.92),cv2.convertScaleAbs(g,alpha=1.08)]);a=.52*ss(s.T(30.1),s.T(30.6),t);return cv2.addWeighted(im,1-a,b,a,0)
    def draw(s,im,v,t):
        c=B(92.9,11.9)
        for w,p0,h,col,kk,u in((31.62,(86.4,11.0),260,(235,140,60),'uk',0),(34.97,(90.3,23.7),300,(90,200,90),'pk',1)):
            k=(t-s.T(w)+.05)
            if k<=0: continue
            q=B(*p0);arc(im,v,q,c,min(1,k/.65),col,h)
            if u: tag(im,v,q,kk,k,-74,1.05,0,0,col,dx=170)
            else: e=back(k/.24,1.9);put(im,spr(kk),180,v.pt(*c)[1]-130,min(1,e*2),max(.05,e))
            if k>.62:
                p=v.pt(*c)
                for d in(0,.3,.6): r=((k-.62)*.9+d)%1;cv2.ellipse(im,(int(p[0]),int(p[1])),(int(30+130*r),int(20+80*r)),0,0,360,col,max(1,int(6*(1-r))),cv2.LINE_AA)
    def top(s,im,t): o=ss(s.T(30.2),s.T(30.35),t);s.head(im,'e0',t+.0,262,o);s.head(im,'e2',t-s.T(29.06),400,o);k=t-s.T(30.83)+.45;shade(im,60,520,.22*ss(0,.2,k));pop(im,k,'e1',262,over=1.8)
def flagtex(w=930,h=620):
    a=np.zeros((h,w,3),np.uint8);a[:h//3]=(45,140,248);a[h//3:2*h//3]=(240,246,248);a[2*h//3:]=(40,128,24);c=(150,62,18);x,y=w//2-34,h//2;R=int(h*.118)
    cv2.circle(a,(x,y),R,c,7,cv2.LINE_AA);cv2.circle(a,(x,y),10,c,-1,cv2.LINE_AA)
    for i in range(8): u=i*np.pi/4;cv2.line(a,(x,y),(int(x+R*np.cos(u)),int(y+R*np.sin(u))),c,4,cv2.LINE_AA)
    cv2.line(a,(x-int(R*1.25),y+R+10),(x+int(R*2.75),y+R+10),c,9,cv2.LINE_AA);cv2.line(a,(x,y),(x,y+R+8),c,7,cv2.LINE_AA);X=x+int(R*2.3);cv2.line(a,(X,y+R+8),(X,y+int(R*.05)),c,7,cv2.LINE_AA);cv2.circle(a,(X,y+int(R*.05)),13,c,4,cv2.LINE_AA);cv2.line(a,(x,y-R),(X,y+int(R*.05)-13),c,3,cv2.LINE_AA);cv2.line(a,(x,y+R),(X,y+int(R*.05)+13),c,3,cv2.LINE_AA);cv2.line(a,(X-24,y+int(R*.05)),(X+40,y+int(R*.05)),c,5,cv2.LINE_AA)
    n=np.random.default_rng(3).normal(0,3.2,(h,w,1));return np.clip(a+n,0,255).astype(np.uint8)
class Flag(S):
    k='pb';foot='f7';ss=1.10
    def prep(s): s.fx=flagtex();s.q=P_(92.7425,11.668)
    def cam(s,t):
        k=np.array([(0,980,26,-40),(2.6,820,20,-10),(6.28,740,17,14)],float);D,p,h=[float(np.interp(S01(t/6.28)*6.28,k[:,0],k[:,i])) for i in(1,2,3)];a,q=np.radians(h),np.radians(p);d=290*D/(1700*np.sin(q)+290*np.cos(q));w=270*D/1700;return View(s.q[0]+np.cos(a)*w+np.sin(a)*d,s.q[1]+np.sin(a)*w-np.cos(a)*d,D,p,h)
    def opt(s,t): return dict(cloud=.10,line=0,ghost=0,spec=1.1,sunrel=22,sunel=16,lum=1.08)
    def grade(s,im,t):   # sunrise
        y=np.linspace(0,1,H,dtype=np.float32)[:,None];g=np.exp(-((y-.36)/.16)**2);L=np.repeat((g*90).astype(np.uint8),W,1);im=cv2.LUT(im,np.stack([np.clip(np.arange(256)*a,0,255) for a in(.80,.95,1.10)],-1).astype(np.uint8)[None]);return cv2.add(im,cv2.merge([cv2.convertScaleAbs(L,alpha=.30),cv2.convertScaleAbs(L,alpha=.72),L]))
    def draw(s,im,v,t):
        g=F.LIB.ground(*map(float,s.q));a=v.pt(*s.q,g)
        if not a: return
        x,y0=a[0],a[1];hgt=640+50*np.clip(t/6,0,1);y1=y0-hgt;r=S01(np.clip((t+.15)/1.5,0,1))
        add_sprite(im,glow(360,(30,80,120),2.),x+180,y1+240,.8)
        for w,c in((17,(26,20,14)),(11,(150,170,186)),(4,(225,236,242))): cv2.line(im,(int(x)-(0 if w>4 else 2),int(y0)),(int(x)-(0 if w>4 else 2),int(y1)),c,w,cv2.LINE_AA)
        cv2.circle(im,(int(x),int(y1)-9),13,(26,20,14),-1,cv2.LINE_AA);cv2.circle(im,(int(x),int(y1)-9),10,(70,190,240),-1,cv2.LINE_AA)
        fw,fh=int(600*hgt/640),int(400*hgt/640);T_=cv2.resize(s.fx,(fw,fh),interpolation=cv2.INTER_AREA);p=70;yy,xx=np.mgrid[0:fh+2*p,0:fw+p].astype(np.float32);u=xx/fw;amp=30*np.clip(u*1.6,0,1);ph=xx/fw*7.2-t*8.2;dy=amp*np.sin(ph)+amp*.35*np.sin(ph*1.9+1.3+yy*.006)+26*u*u;sx=xx+10*u*np.sin(ph+.8);sy=yy-p-dy;im2=cv2.remap(T_,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);m=cv2.remap(np.full((fh,fw),255,np.uint8),sx,sy,cv2.INTER_LINEAR);sh=(1.0-.30*np.cos(ph)*np.clip(u*2,0,1))[...,None];im2=np.clip(im2*sh,0,255).astype(np.uint8);sp=np.dstack([im2,m]);top=y1+14+(1-r)*(hgt-fh-120);put(im,sp,x+(fw+p)/2+3,top+fh/2)
    def top(s,im,t): k=t-s.T(41.65)+.05;s.head(im,'g2',t-s.T(37.60)+.05,250,ss(s.T(40.85),s.T(41.0),t));s.head(im,'g3',t-s.T(39.80)+.05,398,ss(s.T(40.85),s.T(41.0),t));shade(im,60,560,.24*ss(0,.2,k));pop(im,k,'g1',235,over=1.8);pop(im,k-.35,'g2',428,over=1.6)
class End(Bay):
    def cam(s,t): return key(B,[(0,93.4,9.9,2150,46,-6),(1.8,93.4,9.9,1800,42,-12),(3.14,*START)],t)
    def opt(s,t): return dict(cloud=.16,spec=.8)
    def draw(s,im,v,t):
        o=ss(2.35,2.65,t)
        for i,(k,lo,la,u,dx) in enumerate([('pb',92.74,11.66,-40,-250),('ba',93.86,12.28,100,120),('sw',92.98,12.02,-20,300),('sh',93.05,11.83,-110,230),('ip2',93.83,6.76,170,-210)]): tag(im,v,B(lo,la),k,t-.15-i*.22,u,.92,0,o,dx=dx,lim=(1290,1400))
        g=ss(2.3,2.9,t)
        for lo,la,r in((92.9,13.1,60),(92.8,12.2,60),(92.5,10.7,40),(93.0,8.1,34),(93.75,7.05,50)):
            p=v.pt(*B(lo,la))
            if p: add_sprite(im,glow(int(r*2.6),(30,95,130),2.),p[0],p[1],g*.72)
    def top(s,im,t): o=ss(2.55,2.85,t);shade(im,60,600,.30*(1-o));s.head(im,'z1',t+.03,225,o);s.head(im,'z2',t-s.T(43.38)+.05,395,o)
ALL=dict(hook=Hook,eez=Eez,mal=Mal,vol=Vol,drain=Drain,hist=Hist,flag=Flag,end=End)
