import sys;sys.path.insert(0,'src')
from base import *
TL=[('hook',0,2.98),('paper',2.98,10.88),('realm',10.88,18.02),('money',18.02,26.76),('fun',26.76,31.95),('rival',31.95,39.55),('line',39.55,42.62),('end',42.62,48.30)]
I=pxf('ind');RD=dict(zt='red.u8');RZ=dict(zt='rz.u8',ov='realm.u8');GD=dict(zt='gold.u8')
CR=(.16,.13,.86);START=(80.6,19.6,6700,46,-5)
yr2z=lambda y:np.interp(y,[1600,1639,1690,1757,1800,1857,1900],[-4,0,30,60,130,238,250])/254.
PROP={}
def prop(n):
    if n not in PROP: PROP[n]=cv2.imread(f'hi/{n}.png',-1)
    return PROP[n]
def stand(im,sp,x,y,h,a=1.,rot=0.,flip=False,shadow=True,sx=1.):
    """a prop standing with its foot at (x,y), h px tall"""
    f=h/sp.shape[0];q=cv2.resize(sp,(max(2,int(sp.shape[1]*f*sx)),max(2,int(h))),interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC);q=q[:,::-1].copy() if flip else q
    if abs(rot)>.05:
        p=int(max(q.shape[:2])*.22);q=cv2.copyMakeBorder(q,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0));M=cv2.getRotationMatrix2D((q.shape[1]/2,q.shape[0]-p),rot,1);q=cv2.warpAffine(q,M,(q.shape[1],q.shape[0]));y=y+p
    if shadow:
        w=int(q.shape[1]*.95);sh=np.zeros((90,w+60,4),np.uint8);cv2.ellipse(sh,((w+60)//2,45),(max(4,w//2),22),0,0,360,(0,0,0,150),-1,cv2.LINE_AA);sh[...,3]=cv2.GaussianBlur(sh[...,3],(0,0),11);put(im,sh,x+8,y-6-(0 if abs(rot)<=.05 else int(max(sp.shape[0]*f,sp.shape[1]*f)*.22)),a)
    put(im,q,x,y-q.shape[0]/2,a)
def poof(im,x,y,k,n=16,r=170,seed=1):
    if not 0<k<1: return
    g=np.random.default_rng(seed)
    for i in range(n):
        a,d,s=g.uniform(0,6.283),g.uniform(.3,1.),g.uniform(.6,1.2);add_sprite(im,glow(int(r*.62*s*(.5+k)),(150,170,185),1.5),x+np.cos(a)*r*d*eo(k),y+np.sin(a)*r*.8*d*eo(k)-40*k,.34*(1-k)**1.4)
class Ind(S):
    k='ind';ss=1.08
def year(im,y,a):
    q=int(round(y/10)*10);q=1857 if y>=1852 else min(1850,max(1600,q));put(im,spr('rule'),860,1130,a);put(im,spr(f'k{q}'),860,1210,a)
class Hook(Ind):
    # the whole map is Company red; it is sucked back into the coast and gone
    lay=RD
    def y(s,t): return float(np.interp(t,[0,1.05,2.25,9],[1860,1857,1600,1600]))
    def cam(s,t): return key(I,[(0,*START),(1.1,80.9,19.8,6200,45,-3),(2.98,81.6,20.4,5300,43,3)],t)
    def opt(s,t): return dict(cloud=.14,za=1.5 if t<2.25 else 0,zt=1. if t<1. else yr2z(s.y(t)),zc=CR,spec=.7)
    def top(s,im,t): shade(im,60,620,.30);pop(im,t+.30,'h1',228,s0=.95,over=1.);pop(im,t-1.30,'h2',402,over=1.7,wob=1.1);year(im,s.y(t),1-ss(2.35,2.6,t))
def smo(K_,t,w=.28): return float(np.mean([lin(K_,t+q) for q in np.linspace(-w,w,15)]))
class Paper(S):
    foot='f2';k='ind'
    def prep(s):
        s.img=cv2.imread('hi/paper.png');g=np.random.default_rng(5);y=np.arange(H);j=np.cumsum(g.normal(0,2.4,H));j-=np.linspace(j[0],j[-1],H);j=cv2.GaussianBlur(j.astype(np.float32)[None],(0,0),1.2)[0]+22*np.sin(y/210.+1)+9*np.sin(y/57.);x=np.arange(W)[None];d=x-(540+j[:,None]);s.dl=d.astype(np.float32)
    def base(s,t):
        z=smo([(0,1.0),(.2,1.005),(1.6,1.12),(2.9,1.33),(3.5,1.36),(4.3,1.20),(5.6,1.08),(6.9,1.10)],t);z=float(z);q=1240/1080;cx=620;cy=smo([(0,1060),(.2,1062),(1.6,1200),(2.9,1470),(3.5,1480),(4.3,1330),(5.6,1130),(6.9,1130)],t);k=t-s.T(6.15);sh=14*np.exp(-max(0,k)*9)*np.sin(k*70) if 0<k<.6 else 0;M=np.float32([[q/z,0,cx-540*q/z+sh],[0,q/z,cy-960*q/z+sh*.6]]);im=cv2.warpAffine(s.img,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);s.M=M
        fl=1+.05*np.sin(t*9)+.035*np.sin(t*17+1);im=cv2.convertScaleAbs(im,alpha=1.16*fl)
        if k>-.16:   # the seal lands
            e=np.clip((k+.16)/.16,0,1);sc=lerp(2.6,1.,eo(e));x,y=(640-M[0,2])/M[0,0],(1788-M[1,2])/M[1,1]
            if e>=1:
                h=np.zeros((420,420,4),np.uint8);cv2.circle(h,(210,214),150,(0,0,0,170),-1);h[...,3]=cv2.GaussianBlur(h[...,3],(0,0),16);put(im,h,x+8,y+14,1.,z)
            put(im,prop('seal'),x,y,min(1,e*2),.62*sc*z)
            if 0<k<.5:
                g=np.random.default_rng(3)
                for _ in range(26): a,v_=g.uniform(0,6.283),g.uniform(150,520);add_sprite(im,glow(int(g.uniform(5,13)),(40,90,255),1.8),x+np.cos(a)*v_*k,y+np.sin(a)*v_*k+500*k*k,1-k*2)
        return im
    def frame(s,t):
        im=s.base(min(t,s.T(9.80)));k=(t-s.T(9.74))/1.05
        if k>0:   # torn from top to bottom, the map is behind it
            F.layers('ind',**RZ);v=key(I,[(0,80.2,20.6,6300,50,-6),(1.2,80.2,20.7,5900,50,-5)],k*1.05);bg=np.ascontiguousarray(F.render('ind',v,s.t0+t,0,1.0,cloud=.12,spec=.6));out=bg;r=np.clip(k*2.2,0,1);cut=int(H*eo(r)) if r<1 else H;o=eo(np.clip((k-.22)/.78,0,1))
            y=np.arange(H)[:,None];done=(y<cut)
            for sgn in(-1,1):
                m=(s.dl<0) if sgn<0 else (s.dl>=0);rag=np.abs(s.dl)<7;L=im.copy();L[rag&done]=(205,226,238);a=np.where(m,255,0).astype(np.uint8);A=np.dstack([L,a]);dx=sgn*(o*820+16*r);M=cv2.getRotationMatrix2D((540+sgn*300,H),-sgn*16*o,1);M[0,2]+=dx;M[1,2]+=260*o*o
                q=cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0));sh=cv2.GaussianBlur(cv2.resize(q[...,3],(W//4,H//4)),(0,0),7);sh=cv2.resize(sh,(W,H));out=blend(out,np.zeros_like(out),cv2.convertScaleAbs(sh,alpha=.45));out=blend(out,q[...,:3].copy(),q[...,3])
            im=np.ascontiguousarray(out)
        s.du.draw(im,t);shade(im,60,500,.34*(1-ss(.55,.9,k)))
        s.head(im,'a1',t+.12,238,ss(s.T(6.95),s.T(7.08),t));s.head(im,'a2',t-s.T(4.79)+.05,370,ss(s.T(6.95),s.T(7.08),t));pop(im,t-s.T(7.11)+.05,'a3',250,over=1.5) if t<s.T(8.9) else s.head(im,'a3',9,250,ss(s.T(8.9),s.T(9.03),t))
        q=t-s.T(9.74)+.05;pop(im,q,'a4',262,over=1.9,rot=-3) if q>0 else None
        put(im,spr(s.foot),540,1530,.88*(1-ss(0,.3,k)));caption(im,s.t0+t);return im
class Realm(Ind):
    lay=RZ;foot='f3'
    def cam(s,t): return key(I,[(0,80.2,20.7,5900,50,-5),(3.2,79.6,18.6,5500,48,-2),(5.3,78.6,16.9,5200,46,2),(7.14,79.2,18.6,5500,48,5)],t)
    def z(s,t): return float(np.interp(s.t0+t,[11.70,13.9,14.62,15.1,15.34,15.8,16.05,16.6,16.84,17.25,17.31,17.8],[0,.152,.164,.313,.325,.474,.486,.636,.648,.797,.809,.98]))
    def opt(s,t): return dict(cloud=.06,ova=.95,zt=s.z(t),spec=.6)
    def draw(s,im,v,t):
        for k,w,lo,la,u in(('mar',14.70,76.3,21.2,90),('niz',15.40,78.4,17.4,84),('mys',16.11,76.4,13.2,84),('sik',16.90,74.9,31.4,-60),('awa',17.37,81.4,26.9,86)): tag(im,v,I(lo,la),k,t-s.T(w)+.06,u,1.,0,0,(255,255,255))
    def top(s,im,t): s.head(im,'b0',t+.05,250)
class Money(Ind):
    lay=GD;foot='f4'
    def prep(s): g=np.random.default_rng(6);s.p=[(g.uniform(71,88),g.uniform(10,30),g.uniform(0,1),g.uniform(.7,1.3),g.uniform(-1,1)) for _ in range(150)]
    def sh(s,t): return float(np.interp(np.interp(s.t0+t,[22.95,24.45],[1700,1950]),[1700,1820,1870,1913,1950],[24.4,16.,12.1,7.5,4.2]))   # Maddison's benchmark years
    def cam(s,t): return key(I,[(0,80.4,20.4,6900,54,4),(4.6,80.6,20.6,6100,50,0),(8.74,79.8,21.4,5400,47,-6)],t)
    def opt(s,t): return dict(cloud=.08,za=1.55*ss(.15,.7,t),zt=.02+.98*S01(np.clip((t-.2)/1.1,0,1)) if s.t0+t<22.9 else s.sh(t)/24.4,zc=(.10,.66,1.0),spec=.6)
    def draw(s,im,v,t):
        T0=s.t0+t;f=ss(22.8,23.1,T0)*(1-ss(24.6,25.4,T0))
        if f<=0: return
        a=I(60,19.5)
        for lo,la,ph,sp,wb in s.p:   # gold leaving over the western sea
            u=((T0-22.8)*.62*sp+ph)%1.;x0,y0=I(lo,la);x=x0+(a[0]-x0)*u;y=y0+(a[1]-y0)*u+wb*240*np.sin(np.pi*u);p=v.pt(x,y,20+300*u*(1-u))
            if p and -30<p[0]<W+30: add_sprite(im,glow(int(17+6*np.sin(ph*40+T0*9)),(40,170,255),2.),p[0],p[1],f*min(1,u*6));cv2.circle(im,(int(p[0]),int(p[1])),4,(170,240,255),-1,cv2.LINE_AA) if f>.6 else None
    def top(s,im,t):
        T0=s.t0+t;o=ss(19.0,19.12,T0);s.head(im,'c0',t+.05,250,o);k=T0-19.13
        if k<=0: return
        y=1700 if T0<22.83 else int(round(np.interp(T0,[22.95,24.45],[1700,1950])/10)*10);p=int(round(s.sh(t)));shade(im,40,640,.28*ss(0,.2,k));put(im,spr(f'y{y}'),540,178,min(1,k*5))
        q=T0-20.73+.05
        if q>0: e=back(q/.24,1.8);b=1+.16*np.exp(-max(0,T0-24.5)*6)*(T0>24.5);put(im,spr(f'p{p}'),540,372,min(1,e*2),max(.05,.7+.3*e)*b)
        s.head(im,'c1',T0-19.95,548)
class Fun(Ind):
    foot='f5'
    def cam(s,t): return key(I,[(0,79.2,20.2,4600,45,-8),(2.6,79.0,20.4,4300,43,0),(5.19,77.6,20.0,3700,40,8)],t)
    def opt(s,t): return dict(cloud=.10,spec=.6)
    def draw(s,im,v,t):
        T0=s.t0+t
        def item(n,x,y,h,a,b,seed):
            k=T0-a
            if k<=0: return
            q=T0-b
            if q<=.12: e=back(k/.26,2.);stand(im,prop(n),x,y,max(4,h*e),min(1,k*8)*(1-ss(0,.12,q)),2.4*np.sin(k*9)*np.exp(-k*2.2))
            if 0<=q: poof(im,x,y-h*.45,q/.6,26,h*.42,seed)
        item('cric',540,1190,600,27.44,28.04,1);item('chai',540,1170,470,28.22,29.30,2)
        k=T0-29.60
        if k>0:   # the late train
            P=[I(a,b) for a,b in((68.2,19.6),(73.2,19.2),(77.5,20.4),(82,21.2),(88.5,22.4),(96,23.4))];d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(P),axis=0).T))];g=np.linspace(0,d[-1],90);L=[v.pt(np.interp(q,d,[p[0] for p in P]),np.interp(q,d,[p[1] for p in P]),v.C[2]*0+12) for q in g];L=[(p[0],p[1]) for p in L if p]
            a_=min(1,k*5)
            y0=1130;cv2.line(im,(-10,y0+6),(W+10,y0+6),(20,16,12),16,cv2.LINE_AA);cv2.line(im,(-10,y0+3),(W+10,y0+3),(150,165,180),6,cv2.LINE_AA)
            for i in range(-1,24): x=int(i*50-(t*0)%50);cv2.rectangle(im,(x,y0+10),(x+26,y0+22),(28,44,70),-1)
            tr=prop('train');w=1180;x=lerp(-620,452,1-(1-np.clip(k/1.9,0,1))**2.2);h=w*tr.shape[0]/tr.shape[1];q=cv2.resize(tr,(w,int(h)),interpolation=cv2.INTER_AREA);put(im,q,x,y0-h/2+4+1.5*np.sin(k*26))
            g=np.random.default_rng(2)
            for i in range(26):
                b=i*.10
                if k>b: u=k-b;xx=lerp(-620,452,1-(1-np.clip(b/1.9,0,1))**2.2)+w*.436;r=18+66*u;m=glow(int(r),(150,152,155),1.4);add_sprite(im,m,xx-26*u+10*np.sin(i*7),y0-h-10-120*u**.8,.42*np.exp(-u*1.5))
    def top(s,im,t):
        T0=s.t0+t;s.head(im,'d0',t+.05,250,ss(27.24,27.36,T0));shade(im,60,560,.2);s.head(im,'d1',T0-27.40,262,ss(28.05,28.15,T0));s.head(im,'d2',T0-28.16,262,ss(29.36,29.48,T0));s.head(im,'d3',T0-29.62,250);s.head(im,'d4',T0-30.3,396)
class Rival(Ind):
    foot='f6'
    def cam(s,t): return key(I,[(0,78.0,16.6,5400,46,0),(2.6,77.6,15.0,4700,42,6),(5.2,78.6,14.6,4400,41,-3),(7.6,78.6,14.9,4500,42,-8)],t)
    def opt(s,t): return dict(cloud=.12,spec=.9,bright=.90)
    def grade(s,im,t): return cv2.LUT(im,np.stack([np.clip(np.arange(256)*a,0,255) for a in(1.04,.95,.90)],-1).astype(np.uint8)[None])
    def draw(s,im,v,t):
        T0=s.t0+t
        for key_,w,A,Z,col,dx,up in(('por',35.41,(67.6,10.2),(73.2,15.2),(70,200,90),-10,150),('dut',37.64,(90.6,12.4),(82.4,15.9),(50,140,255),40,150),('fra',38.07,(87.6,6.6),(80.9,11.1),(255,140,70),70,120)):
            k=T0-32.25
            if k<=0: continue
            u=float(S01(np.clip(k/(w+.75-32.25),0,1)));lo,la=A[0]+(Z[0]-A[0])*u,A[1]+(Z[1]-A[1])*u;p=v.pt(*I(lo,la),2);q=v.pt(*I(lo-(Z[0]-A[0])*.16,la-(Z[1]-A[1])*.16),2)
            if not p: continue
            h=270*(p[2]/.38)**.8;a=min(1,k*4);fl=Z[0]<A[0]
            for j in range(9): add_sprite(im,glow(int(54+7*j),(150,120,80),1.6),p[0]+(1 if fl else -1)*(j*24-60),p[1]-8+j*3,.24*a*(1-j/9)*(1-.6*u))
            stand(im,prop('ship'),p[0],p[1]+4*np.sin(t*3+w),h,a,2.*np.sin(t*2.2+w),fl,False)
            # pennant in the company's colour
            mx,my=p[0]+(1 if fl else -1)*h*.055,p[1]-h*1.0;W_=[(mx+(1 if fl else -1)*(-r*62),my+6*np.sin(r*4-t*9)-(12 if 0 else 0)) for r in np.linspace(0,1,9)];Q=[(x,y-13) for x,y in W_]+[(x,y+13*(1-i/9)) for i,(x,y) in list(enumerate(W_))[::-1]];cv2.fillPoly(im,[np.int32([(x*8,y*8) for x,y in Q])],col,cv2.LINE_AA,3)
            c=v.pt(*I(*Z));g=T0-w-.75
            if g>0 and c:
                for d in(0,.33,.66): r=(g*.8+d)%1;cv2.ellipse(im,(int(c[0]),int(c[1])),(int(30+120*r),int(17+66*r)),0,0,360,col,max(1,int(6*(1-r))),cv2.LINE_AA)
            e=T0-w+.02;put(im,spr(key_),float(np.clip(p[0]+dx,190,W-190)),p[1]-h-52,min(1,e*6),max(.05,back(e/.24,1.8))) if e>0 else None
    def top(s,im,t): T0=s.t0+t;s.head(im,'e0',t+.0,262,ss(34.12,34.24,T0));shade(im,60,440,.2);pop(im,T0-34.26+.02,'e1',262,over=1.8)
class Line(Ind):
    foot='f7'
    def prep(s): s.L=json.load(open('data/line.json'))
    def cam(s,t): return key(I,[(0,81.0,23.6,7300,53,-4),(1.6,81.0,24.2,6700,51,0),(3.07,80.8,23.8,6500,51,3)],t)
    def opt(s,t): return dict(cloud=.08,spec=.6,line=1-.0*t)
    def draw(s,im,v,t):
        T0=s.t0+t;k=np.clip((T0-39.75)/.95,0,1);a=1-ss(41.75,42.3,T0);fl=.8+.2*np.sin(T0*9)
        g=np.zeros_like(im);c=[]
        for q in(x for L in s.L.values() for x in L):
            n=int(len(q)*k)
            P=[v.pt(*I(*p),14) for p in q[:n]];P=[p for p in P if p]
            if len(P)>1: c.append(np.int32([(np.clip(p[0],-3000,5000)*8,np.clip(p[1],-3000,5000)*8) for p in P]))
        if c and a>0:
            cv2.polylines(g,c,False,(30,40,255),20,cv2.LINE_AA,3);b=cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25),(0,0),7),(W,H));im[:]=cv2.add(im,cv2.convertScaleAbs(b,alpha=1.5*a*fl));o=im.copy();cv2.polylines(o,c,False,(20,20,60),13,cv2.LINE_AA,3);cv2.polylines(o,c,False,(120,140,255),6,cv2.LINE_AA,3);cv2.addWeighted(o,a,im,1-a,0,im)
        if a<1:   # sparks where it dissolves
            r=np.random.default_rng(4);u=np.clip((T0-41.75)/.9,0,1)
            for q in c:
                for p in q[::5]: add_sprite(im,glow(int(r.uniform(8,20)),(60,90,255),2.),p[0]/8+r.normal(0,34)*u,p[1]/8-90*u*r.uniform(.3,1.3),(1-u)*.9)
    def top(s,im,t): T0=s.t0+t;shade(im,60,500,.2);pop(im,T0-40.62+.05,'g1',250,over=1.8);s.head(im,'g2',T0-41.5,402)
class End(Ind):
    lay=RD;foot='f8'
    def cam(s,t): return key(I,[(0,80.4,21.2,5600,51,4),(2.4,80.4,20.6,6000,50,0),(5.68,*START)],t)
    def yr(s,t): return float(np.interp(s.t0+t,[46.9,47.95],[1600,1860]))
    def opt(s,t): r=s.t0+t>46.9;return dict(cloud=.14,za=1.5 if r else 0,zt=min(1.,float(yr2z(s.yr(t)))) if s.yr(t)<1858 else 1.,zc=CR,spec=.7)
    def draw(s,im,v,t):
        T0=s.t0+t;a=ss(43.0,43.6,T0)*(1-ss(46.5,46.9,T0))
        if a>0:   # question marks of light over the map
            for i,(lo,la) in enumerate(((77.2,28.6),(72.9,19.1),(88.4,22.6),(80.2,13.1),(75.8,26.9),(78.5,17.4),(85.1,25.6),(77.6,13.),(72.6,23.),(91.7,26.2))):
                p=v.pt(*I(lo,la),8)
                if p: q=.5+.5*np.sin(T0*5+i*1.7);add_sprite(im,glow(int(40+16*q),(50,150,220),2.),p[0],p[1],a*(.5+.5*q));cv2.circle(im,(int(p[0]),int(p[1])),5,(190,240,255),-1,cv2.LINE_AA)
    def top(s,im,t): T0=s.t0+t;o=ss(46.75,47.0,T0);shade(im,60,600,.3*(1-o)*ss(44.9,45.1,T0));year(im,s.yr(t),ss(46.85,47.0,T0)*(1-ss(48.05,48.25,T0)*0));s.head(im,'z1',T0-45.03+.05,228,o);s.head(im,'z2',T0-45.65+.05,402,o)
ALL=dict(hook=Hook,paper=Paper,realm=Realm,money=Money,fun=Fun,rival=Rival,line=Line,end=End)
