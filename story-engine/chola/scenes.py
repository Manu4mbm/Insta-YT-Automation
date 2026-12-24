from common import *
import seamap as M
from seamap import px,XY,RT,R1,LEN0,LENT,View
TL=[('hook',0,3.42),('m1',3.42,6.68),('king',6.68,10.72),('port',10.72,12.98),('m2',12.98,17.08),('m2b',17.08,19.05),('night',19.05,21.98),('strait',21.98,29.25),('arrive',29.25,31.90),('caught',31.90,33.60),('m5',33.60,36.85),('wall',36.85,41.86),('m6',41.86,44.02),('wall2',44.02,48.10),('m7',48.10,51.6)]
# ------------------------------------------------ sprites that stand on the map
_sp={}
def sprite(n):
    if n in _sp: return _sp[n]
    a=cv2.imread(f'data/s_{n}.png',-1);k=640/a.shape[1];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    if n in('ship','junk'):   # foam where the hull meets the water, then 12 frames with moving sails
        h,w=a.shape[:2];al=a[:,:,3]>90;yb=np.where(al.any(0),h-1-al[::-1].argmax(0),0).astype(np.float32);yb=cv2.dilate(yb[None],np.ones((1,41)))[0];yb=cv2.blur(yb[None],(61,1))[0];y=np.arange(h)[:,None];r=np.random.default_rng(3).random((h//6+1,w//6+1)).astype(np.float32);r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC);d=yb[None]-y;f=np.clip(1-(d-12*r)/26,0,1)*(d>-6);f=np.clip(f*1.3*(.45+.9*r),0,1)[...,None];b=a.astype(np.float32);b[:,:,:3]=b[:,:,:3]*(1-f)+np.array((250,246,236.))*f;b[:,:,3:]*=np.clip((d[...,None]+2)/16,0,1);a=b.clip(0,255).astype(np.uint8)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32);F=[];top=np.clip(1-yy/(h*.55),0,1)**.7
        for i in range(12): q=i/12*2*np.pi;F.append(cv2.remap(a,(xx+top*4.*np.sin(yy/34-q)).astype(np.float32),(yy+top*5.*np.sin(xx/30-q)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT))
        _sp[n]=[[cv2.resize(f,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) if z<1 else f for f in F] for z in(1,.5,.25,.125)]
    else: _sp[n]=[[cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) if z<1 else a] for z in(1,.5,.25,.125)]
    return _sp[n]
def stand(im,n,X,Y,w,rot=0.,a=1.,dark=0.,ph=0.,foot=.93,flip=False):
    """sprite of width w px whose foot is at X,Y"""
    S=sprite(n);l=0
    while l<3 and w<S[l+1][0].shape[1]*1.05: l+=1
    s=S[l][int(ph*12)%len(S[l])];s=s[:,::-1] if flip else s;h,ww=s.shape[:2];k=w/ww;W2,H2=int(w*1.25)+4,int(h*k*1.25)+4
    if X<-W2 or X>W+W2 or Y<-H2 or Y>H+H2 or w<6: return
    A=cv2.getRotationMatrix2D((ww/2,h*foot),rot,k);A[0,2]+=W2/2-ww/2;A[1,2]+=H2*.92-h*foot;o=cv2.warpAffine(s,A,(W2,H2),flags=cv2.INTER_LINEAR)
    if dark>0: o[:,:,:3]=(o[:,:,:3]*np.array((1-.38*dark,1-.58*dark,1-.68*dark))).astype(np.uint8)
    put(im,o,X,Y-H2*.92+H2/2,a)
def pr(v,P):
    P=np.asarray(P,float);d=np.c_[P-v.C[:2],np.full(len(P),-v.C[2])];k=d@v.F;ok=k>v.dist*.04;kk=np.where(ok,k,1);return np.stack([v.W/2+(d@v.R)/kk*v.f,v.H/2-(d@v.U)/kk*v.f],1),v.f/kk,ok
def lane(im,v,R,a,b,t,col=(40,170,255),w=8.,dash=True):
    """glowing line on the sea between two points of a route"""
    a,b=int(max(0,a)),int(min(len(R)-1,b))
    if b-a<4: return
    st=max(2,int(v.dist/260));i=np.r_[np.arange(a,b,st),b];q,s,ok=pr(v,R[i]);s=s*v.dist/v.f;g=np.zeros((H//2,W//2),np.uint8);c=np.zeros((H,W),np.uint8);c2=np.zeros((H,W),np.uint8);q=q.clip(-3000,6000)
    for j in range(len(i)-1):
        if not(ok[j] and ok[j+1]): continue
        p0,p1=q[j],q[j+1]
        if max(p0[0],p1[0])<-60 or min(p0[0],p1[0])>W+60 or max(p0[1],p1[1])<-60 or min(p0[1],p1[1])>H+60: continue
        z=float(np.clip(s[j],.25,2.4));A,B=tuple(np.int32(p0*8)),tuple(np.int32(p1*8));cv2.line(g,tuple(np.int32(p0*4)),tuple(np.int32(p1*4)),255,max(1,int(w*z*1.1)),cv2.LINE_AA,3);cv2.line(c,A,B,255,max(1,int(round(w*z))),cv2.LINE_AA,3)
        if not dash or ((i[j]/(v.dist*.030)-t*5)%2)<1.1: cv2.line(c2,A,B,255,max(1,int(round(w*z*.42))),cv2.LINE_AA,3)
    g=cv2.resize(cv2.GaussianBlur(g,(0,0),9),(W,H));cv2.add(im,cv2.merge([cv2.convertScaleAbs(g,alpha=x/255*1.15) for x in col]),dst=im);im[:]=blend(im,np.full_like(im,col),c);im[:]=blend(im,np.full_like(im,(235,250,255)),c2)
_ft=None
def foamtex(t):
    global _ft
    if _ft is None: g=np.random.default_rng(2);_ft=sum(cv2.resize(g.random((a*2,a)).astype(np.float32),(W//2+64,H//2+64),interpolation=cv2.INTER_CUBIC)*w for a,w in((40,.30),(120,.35),(260,.35)));_ft=(np.clip((_ft-.30)/.42,0,1)**.8*255).astype(np.uint8)
    o=int(t*40)%64;return _ft[32:32+H//2,64-o-1:64-o-1+W//2]
class Fleet:
    """ships in formation on a route; off = (behind, side) in map px"""
    def __init__(s,R,off,n='ship',seed=1): g=np.random.default_rng(seed);s.R=R;s.off=off;s.n=n;s.ph=g.uniform(0,6.3,len(off));s.v=g.uniform(.85,1.15,len(off));dr=np.gradient(R,axis=0);dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-9;dr=cv2.blur(dr.astype(np.float64),(1,61));s.nr=np.stack([-dr[:,1],dr[:,0]],1);s.dr=dr
    def at(s,p):
        i=np.clip(p,0,len(s.R)-1);j=int(i);e=p-i;return s.R[j]+s.dr[j]*e,s.nr[j],s.dr[j]
    def draw(s,im,v,p,t,size,dark=0.,a=1.,wake=1.,flip=False,lamp=0.,rock=2.2):
        P=[];sw=size/v.f*v.dist   # world width of a ship that is `size` px wide at the aim point
        for j,(b,d) in enumerate(s.off):
            if p-b*sw<0 or p-b*sw>len(s.R)-2: continue
            c,n,dr=s.at(p-b*sw);P.append((c+n*d*sw,n,dr,j))
        if not P: return
        q,sc,ok=pr(v,[x[0] for x in P])
        if wake>0:
            m=np.zeros((H//2,W//2),np.uint8)
            for (c,n,dr,j),z,o in zip(P,sc,ok):
                if not o: continue
                Lw=sw*1.5
                for sd in(-1,1):
                    e=np.linspace(-.30,1,9);w0=c-dr*(e*Lw)[:,None]+n*sd*(np.maximum(0,e+.30)*Lw*.17+sw*.05)[:,None];wq,_,wo=pr(v,w0)
                    if not wo.all(): continue
                    for u in range(8): cv2.line(m,tuple(np.int32(wq[u].clip(-2000,4000)*4)),tuple(np.int32(wq[u+1].clip(-2000,4000)*4)),int(190*(1-u/8)**1.3),max(1,int(sw*z*.030)),cv2.LINE_AA,3)
                h0,_,ho=pr(v,[c-dr*sw*.42,c+dr*sw*.40])
                if ho.all(): cv2.line(m,tuple(np.int32(h0[0].clip(-2000,4000)*4)),tuple(np.int32(h0[1].clip(-2000,4000)*4)),120,max(1,int(sw*z*.045)),cv2.LINE_AA,3)
            m=cv2.resize(cv2.multiply(cv2.GaussianBlur(m,(0,0),1.8),foamtex(t),scale=1/255),(W,H));im[:]=blend(im,np.full_like(im,(245,240,225) if dark<.5 else (150,120,90)),cv2.convertScaleAbs(m,alpha=.80*wake*a))
        for i in np.argsort([x[1] for x in q]):
            if not ok[i]: continue
            w=sw*sc[i];J=P[i][3];ph=s.ph[J];stand(im,s.n,q[i][0],q[i][1]+w*.10+w*.018*np.sin(t*2.6*s.v[J]+ph),w,rock*np.sin(t*2.1*s.v[J]+ph),a,dark,(t*.9*s.v[J]+ph)%1,flip=flip)
            if lamp>0: add_sprite(im,glow(int(max(16,w*.42)//8*8+8),(30,110,220),1.8),q[i][0]-w*.28,q[i][1]-w*.42,lamp*(.75+.12*np.sin(t*11+ph)))
def tag(im,v,x,y,key,k,up=70,s=1.,line=True,c=(255,255,255)):
    """label on a pin above a map point"""
    if k<=0: return
    q=back(k/.24,2.);p,z,ok=pr(v,[(x,y)])
    if not ok[0]: return
    X,Y=p[0];u=up*min(1,k/.18)
    if line: cv2.line(im,(int(X*8),int(Y*8)),(int(X*8),int((Y-u+14)*8)),(20,16,40),7,cv2.LINE_AA,3);cv2.line(im,(int(X*8),int(Y*8)),(int(X*8),int((Y-u+14)*8)),c,3,cv2.LINE_AA,3)
    e=(k*.9)%1;cv2.circle(im,(int(X),int(Y)),int(8+34*e),c,2,cv2.LINE_AA) if e<.7 else 0;cv2.circle(im,(int(X),int(Y)),10,(24,20,54),-1,cv2.LINE_AA);cv2.circle(im,(int(X),int(Y)),6,(60,205,255),-1,cv2.LINE_AA);put(im,spr(key),X,Y-u-26*s,min(1,q*2),max(.05,q)*s)
def piece(im,v,x,y,n,k,size,t):
    """a building pops up on the map"""
    if k<=0: return
    q=back(k/.32,2.4);p,z,ok=pr(v,[(x,y)])
    if not ok[0]: return
    w=size/v.f*v.dist*z[0];sh=np.zeros((H//4,W//4),np.uint8);cv2.ellipse(sh,(int(p[0][0]/4),int((p[0][1]-w*.10)/4)),(max(1,int(w*.13*min(1,q))),max(1,int(w*.075*min(1,q)))),0,0,360,170,-1);im[:]=blend(im,np.zeros_like(im),cv2.resize(cv2.GaussianBlur(sh,(0,0),max(1,w*.01)),(W,H)));stand(im,n,p[0][0],p[0][1]+w*.10,w*max(.05,q),1.2*np.sin(k*9)*np.exp(-k*3))
def key(K,t):
    """camera keys: (time, lon, lat, dist, pitch, heading) with smooth easing between them"""
    K=np.array(K,float);t=np.clip(t,K[0,0],K[-1,0]);i=int(np.clip(np.searchsorted(K[:,0],t)-1,0,len(K)-2));u=S01((t-K[i,0])/(K[i+1,0]-K[i,0]));a,b=K[i,1:],K[i+1,1:];c=a+(b-a)*u;c[2]=np.exp(np.log(a[2])*(1-u)+np.log(b[2])*u);x,y=px(c[0],c[1]);return View(x,y,c[2],c[3],c[4])
class Sea:
    SS=1.3;sunrel=12;sunel=24
    def __init__(s,t0,t1): s.t0,s.dur=t0,t1-t0;s.du=Dust(40,(150,215,255),77,v=(20,-10),big=8);s.prep()
    def prep(s): pass
    def opt(s,t): return {}
    def draw(s,im,v,t): pass
    def top(s,im,t): pass
    def frame(s,t):
        v=s.cam(t);h=np.degrees(np.arctan2(v.F[0],-v.F[1]))+s.sunrel;e=np.radians(s.sunel);o=dict(sun=(np.sin(np.radians(h))*np.cos(e),-np.cos(np.radians(h))*np.cos(e),np.sin(e)),fog=max(2600,v.dist*3.2));o.update(s.opt(t));im=M.render(v,s.t0+t,s.SS,**o);im=np.ascontiguousarray(im);s.draw(im,v,t);s.du.draw(im,t)
        if t<.09: im=cv2.convertScaleAbs(im,alpha=1+.35*(1-t/.09))
        s.top(im,t);caption(im,s.t0+t);return im
form=lambda sp,rows:[(i*sp+(j%2)*sp*.5,(j-(rows-1)/2)*sp*.62) for i in range(4) for j in range(rows)]
class M1(Sea):   # across the Bay of Bengal in three seconds
    def prep(s): s.f=Fleet(RT,[(0,0),(.85,-.52),(.95,.50),(1.85,-.04),(1.9,-1.02),(2.0,.98),(2.85,.42),(2.8,-.60)])
    def p(s,t): return lerp(520,3650,S01(np.clip(t/3.2,0,1))**.92)
    def cam(s,t): u=S01(np.clip(t/3.2,0,1));return key([(0,82.2,10.2,1700,46,-4),(1.6,90.2,8.2,2600,52,-10),(3.26,98.3,4.4,2700,52,-14)],t)
    def opt(s,t): return dict(warm=.55,cloud=.52)
    def draw(s,im,v,t): lane(im,v,RT,0,s.p(t),t);tag(im,v,*px(80.9,15.6),'ind',t-.02,60,1.25);s.f.draw(im,v,s.p(t),s.t0+t,lerp(290,230,min(1,t/2)))
    def top(s,im,t): k=t-(4.92-s.t0)+.05;shade(im,170,520,.30*ss(0,.15,k));pop(im,k,'indo',350,over=1.8)
class M2(Sea):   # the port, then the empty ocean
    def p(s,t): return lerp(170,1150,S01(np.clip(t/4.1,0,1)))
    def prep(s): s.f=Fleet(RT,[(0,0),(.85,-.52),(.95,.50),(1.85,-.04),(1.9,-1.02),(2.0,.98),(2.85,.42),(2.8,-.60)])
    def cam(s,t): return key([(0,79.85,10.72,760,38,2),(1.15,80.35,10.6,900,42,0),(3.1,87.6,8.0,4300,60,-16),(4.1,88.0,7.8,4600,61,-18)],t)
    def opt(s,t): return dict(warm=.7-.3*ss(1,3,t),cloud=.70*ss(.6,2.4,t))
    def draw(s,im,v,t): lane(im,v,RT,0,s.p(t)-10,t);piece(im,v,*XY['thanj'],'temple',.6+t,330 if v.dist<900 else 330*900/v.dist+90,t);s.f.draw(im,v,s.p(t),s.t0+t,max(120,235*760/v.dist));tag(im,v,*XY['nagai'],'ngpl',.4+t if t<1.5 else 0,-150,1.25)
    def top(s,im,t):
        k=t-(14.08-s.t0)+.05
        if k>0: shade(im,190,640,.34*ss(0,.15,k));n=int(np.clip(k/1.25,0,1)*20)*100;q=back(k/.24,1.8);z=1+.10*np.exp(-max(0,k-1.25)*7) if k>1.25 else 1;put(im,spr(f'k{n}'),540,350,min(1,q*2),max(.05,.7+.3*q)*z);pop(im,k-.60,'km',500,over=1.5)
class M2b(Sea):  # close beside the flagship at dusk
    SS=1.3;sunel=9;sunrel=20
    def prep(s): s.f=Fleet(RT,[(-.1,.1),(.85,-.80),(1.15,.62),(1.9,-.15),(2.1,-1.5),(3.0,.5),(-1.0,-1.9),(.2,-2.3),(1.5,-2.9),(-.6,-3.6),(3.0,-3.2)],seed=4)
    def cam(s,t): p=lerp(1500,1560,t/1.97);x,y=RT[int(p)];lo=x/256+M.X0;return View(x+8,y-18,lerp(330,290,t/2),lerp(22,19,t/2),lerp(14,24,t/2))
    def opt(s,t): return dict(warm=1.,cloud=0,spec=1.2,fog=2300,wave=1.15)
    def draw(s,im,v,t): s.f.draw(im,v,lerp(1500,1560,t/1.97),s.t0+t,610,rock=2.8)
    def top(s,im,t): pop(im,t-(17.36-s.t0)+.05,'x1',330,x=300,over=1.9);pop(im,t-(18.24-s.t0)+.05,'x2',330,x=770,over=1.9)
class Strait(Sea):   # Nicobar, the empire, the trade road
    def prep(s): s.f=Fleet(RT,[(0,0),(.85,-.52),(.95,.50),(1.85,-.04),(1.9,-1.02),(2.0,.98),(2.85,.42),(2.8,-.60)]);s.j=Fleet(R1[::-1],[(0,0),(1.75,.1),(3.4,-.08),(5.1,.1),(6.8,0),(8.4,.1)],'junk',5);s.ts=24.20-s.t0;s.tr=26.65-s.t0
    def cam(s,t): return key([(0,92.7,8.0,1150,42,16),(1.35,93.9,7.0,1000,42,20),(2.75,101.6,2.6,4300,60,18),(4.0,101.2,3.2,4500,61,16),(7.27,102.0,4.2,5000,63,12)],t)
    def opt(s,t): return dict(warm=.5,cloud=.66-.44*ss(1.6,2.6,t),hl=ss(s.ts-.15,s.ts+.35,t)*(1-.45*ss(s.tr,s.tr+.8,t)))
    def draw(s,im,v,t):
        p=lerp(2080,2560,min(1,t/2.6));lane(im,v,RT,0,p,t)
        if t>s.tr-.2: k=eo((t-s.tr+.1)/1.7);lane(im,v,R1,0,len(R1)*k,t,(235,200,60),9)
        s.f.draw(im,v,p,s.t0+t,max(120,240*1000/v.dist));tag(im,v,*XY['nic'],'nic',(t-(22.84-s.t0)+.05) if t<1.95 else 0,150,.62);k=t-s.ts-.05;piece(im,v,*XY['pal'],'palace',k,250,t)
        if t>s.tr+.2: s.j.draw(im,v,3300+(t-s.tr)*190,s.t0+t,135,a=ss(s.tr+.2,s.tr+.6,t))
        k=t-s.tr-.1;q,_,_=pr(v,R1[::40]);vi=[i for i in range(len(q)) if 60<q[i][0]<W-60 and 200<q[i][1]<H-200];X0_,Y0_=q[vi[0]] if vi else (100,900);(put(im,spr('tr1'),max(170,X0_+70),Y0_-78,min(1,k/.15),1.15) if k>0 else None);e=t-(27.38-s.t0)+.05
        if e>0: q=back(e/.24,2);P,_,_=pr(v,[R1[-500]]);X=min(900,P[0][0]);Y=max(330,P[0][1]);put(im,spr('tr2'),X-20,Y-60,min(1,q*2),max(.05,q)*1.25);A=(int(X+70),int(Y+70));B=(int(X+96+8*np.sin(t*7)),int(Y-70-16*np.sin(t*7)));cv2.arrowedLine(im,A,B,(40,30,20),19,cv2.LINE_AA,tipLength=.38);cv2.arrowedLine(im,A,B,(235,215,90),10,cv2.LINE_AA,tipLength=.38)
    def top(s,im,t): k=t-s.ts+.05;off=ss(s.tr-.35,s.tr-.15,t);shade(im,170,520,.32*ss(0,.15,k)*(1-off));(pop(im,k,'srv',340,over=1.7) if off<=0 else put(im,spr('srv'),540,340,1-off));put(im,spr('apx'),540,1500,.85*ss(.4,.7,k)*(1-off))
class M5(Sea):   # down the strait to the capital
    def prep(s): s.f=Fleet(RT,[(0,0),(.9,-.22),(1.75,.2),(2.6,-.15),(3.5,.18),(4.3,-.1)]);s.ta=34.86-s.t0
    def p(s,t): return lerp(LEN0+330,LENT-70,S01(np.clip(t/2.7,0,1)))
    def cam(s,t): return key([(0,100.7,4.3,1700,48,-8),(1.3,103.5,-.7,1900,50,-14),(2.5,104.75,-3.1,1400,46,-12),(3.25,104.85,-3.2,1200,44,-10)],t)
    def opt(s,t): return dict(warm=.95,cloud=.40)
    def draw(s,im,v,t):
        lane(im,v,RT,0,s.p(t),t);piece(im,v,*XY['kedah'],'fort',1,190,t);piece(im,v,XY['pal'][0]-20,XY['pal'][1]+6,'palace',t-.9,430,t);s.f.draw(im,v,s.p(t),s.t0+t,200);k=t-(35.48-s.t0)
        if k>0:
            q,z,_=pr(v,[XY['pal']]);g=np.random.default_rng(7)
            for i in range(9): x,y=g.uniform(-190,170),g.uniform(-190,-20);a=min(1,k/.5)*(.55+.25*np.sin(t*17+i*2));add_sprite(im,glow(96,(20,90,220),1.7),q[0][0]+x,q[0][1]+y,a)
            puffs(im,[(q[0][0]+g.uniform(-170,150),q[0][1]-90,g.uniform(-20,40),-170,s.t0*0+(35.48-s.t0)+g.uniform(0,1.3),g.uniform(60,120)) for _ in range(16)],t,(70,90,130),.42)
    def top(s,im,t): k=t-s.ta+.05;shade(im,150,560,.32*ss(0,.15,k));pop(im,k,'pal',300,over=1.7);pop(im,k-.55,'pal2',415,over=1.5)
class M6(Sea):   # how many ships?
    sunel=13;sunrel=-14
    def prep(s): g=np.random.default_rng(12);s.f=Fleet(RT,[((i*92+(j%2)*46+g.uniform(-14,14))/62,((j-3)*74+g.uniform(-12,12))/62) for i in range(-6,11) for j in range(-14,7)],seed=8)
    def cam(s,t): p=lerp(1900,1950,t/2.16);x,y=RT[int(p)];return View(x-40,y-70,lerp(520,760,S01(t/2.16)),lerp(24,28,t/2.16),lerp(4,16,t/2.16))
    def opt(s,t): return dict(warm=1.,cloud=0,spec=1.3,fog=2500)
    def draw(s,im,v,t): s.f.draw(im,v,lerp(1900,1950,t/2.16),s.t0+t,62*1700/520*520/v.dist,rock=2.6)
    def top(s,im,t): shade(im,170,520,.30*ss(0,.15,t));pop(im,t-(42.24-s.t0)+.05,'q1',340,over=1.8)
class M7(Sea):   # the whole voyage
    def prep(s): s.f=Fleet(RT,[(i*1.12,(-.22,.2)[i%2]) for i in range(9)],seed=6)
    def cam(s,t): return key([(0,95.2,3.6,4700,58,-34),(3.5,94.2,3.9,5400,61,-31)],t)
    def opt(s,t): return dict(warm=.8,cloud=.55)
    def draw(s,im,v,t): lane(im,v,RT,0,LENT,t,w=9);piece(im,v,*XY['thanj'],'temple',1+t,240,t);piece(im,v,*XY['kedah'],'fort',1+t,170,t);piece(im,v,*XY['pal'],'palace',1+t,200,t);s.f.draw(im,v,4650+t*70,s.t0+t,132)
    def top(s,im,t): k=t-(49.18-s.t0)+.05;shade(im,170,520,.32*ss(0,.15,k));pop(im,k,'e1',340,over=1.7)
# ------------------------------------------------ painted scenes
class Hook(Scene):
    img='hook';dust=((140,210,255),50,(40,-16),9)
    def prep(s):
        s.sh=Puppet(345,560,330,360,(345,800),.35);s.sl=Wave(150,215,530,540,'t',7,120,3.4);s.fl=[Wave(246,158,342,205,'r',6,50,11),Wave(130,30,170,40,'l',2,30,9)];s.w1=Wave(0,760,720,1280,'t',11,150,2.4);s.o=[Puppet(75,600,90,130,(75,690),.3),Puppet(660,620,70,90,(660,690),.3)];g=np.random.default_rng(3);s.pf=[(g.uniform(180,640),g.uniform(700,800),g.uniform(-160,160),g.uniform(-300,-60),g.uniform(-.9,3.2),g.uniform(40,120)) for _ in range(70)]
    def anim(s,a,t):
        s.sl(a,t);s.fl[0](a,t);s.w1(a,t);w=np.sin(t*2.0);s.sh(a,2.4*w,0,-16*np.sin(t*2.0+.8),1,1);[f(a,3*np.sin(t*2.2+i*2),0,-9*np.sin(t*2.2+1+i*2)) for i,f in enumerate(s.o)];add_sprite(a,glow(460,(20,70,160),2),*U(636,544),.40+.06*np.sin(t*2));return a
    def shot(s,t): u=t/3.42;return dict(fx=lerp(520,560,u),fy=lerp(880,760,S01(u)),zoom=lerp(1.40,1.04,eo(u)),px=lerp(-60,50,u),dz=lerp(.24,.04,S01(u)),rot=.012*np.sin(t*2.0+1))
    def over(s,im,t):
        birds(im,t,8,5,420,140,(60,58,76));z=s.cam.last[2];puffs(im,[(*s.cam.pt(p[0],p[1],.8),p[2]*z,p[3]*z,p[4],p[5]*z) for p in s.pf],t,(200,190,165),.17);return im
    def top(s,im,t): shade(im,110,560,.40);pop(im,t+.30,'h1',250,s0=.94,over=1.);pop(im,t-2.01+.10,'h2',418,over=1.8,wob=1.5);return im
class King(Scene):
    img='king';dust=((120,200,255),44,(26,-14),8)
    def prep(s):
        s.hd=Puppet(330,270,130,210,(340,440),.35);s.ch=Puppet(345,620,230,330,(345,980),.25);s.cl=Wave(480,560,720,1240,'l',14,190,4.2);s.fl=[Puppet(480,470,60,80,(480,540),.3),Puppet(630,620,80,100,(630,700),.3),Puppet(60,460,60,90,(60,540),.3)];s.e=[Puppet(x,y,34,18,None,.35) for x,y in((311,303),(372,303))];s.pn=[Wave(700,330,720,420,'l',6,60,9)]
    def anim(s,a,t):
        s.cl(a,t);[f(a,2.2*np.sin(t*1.8+i*2),0,-5*np.sin(t*1.8+i)) for i,f in enumerate(s.fl)];s.ch(a,0,0,0,1,1+.010*np.sin(t*2.4));k=ss(2.6,3.0,t);s.hd(a,-1.6+2.6*k+.7*np.sin(t*1.5),2*np.sin(t*1.1),2*k);b=np.exp(-((t-1.3)/.055)**2);[f(a,0,0,0,1,1-.72*b) for f in s.e];add_sprite(a,glow(420,(20,70,150),2),*U(700,320),.36);return a
    def shot(s,t): u=t/s.dur;v=S01(np.clip((t-1.9)/.8,0,1));return dict(fx=lerp(560,520,v),fy=lerp(lerp(960,900,min(1,t/1.9)),735,v),zoom=lerp(lerp(1.02,1.08,min(1,t/1.9)),1.50,v)+.03*u,px=lerp(-60,60,u),dz=.12)
    def top(s,im,t):
        k=t-(7.54-s.t0)+.05;off=ss(8.75-s.t0,8.92-s.t0,t);shade(im,1210,1600,.36*ss(0,.15,k)*(1-off));(pop(im,k,'y25',1400,over=1.8) if off<=0 else put(im,spr('y25'),540,1400,1-off));k=t-(9.72-s.t0)+.05;shade(im,1230,1580,.36*ss(0,.15,k));pop(im,k,'raj',1405,over=1.7);return im
class Port(Scene):
    img='port';dust=((160,220,255),30,(10,-10),7)
    def prep(s):
        s.el=Puppet(150,720,120,130,(150,850),.3);s.tr=Puppet(88,705,34,70,(88,650),.3);s.sp=Puppet(560,560,190,300,(560,790),.3);s.sl=Wave(500,320,600,600,'l',6,90,3);s.w=Wave(330,850,720,1010,'l',5,60,2.6);s.g=Puppet(660,80,70,50,None,.35);s.m=[Puppet(x,y,34,56,(x,y+44),.35) for x,y in((52,960),(392,1130),(488,1120),(700,970),(230,680))];s.pl=[Puppet(40,270,70,90,(40,330),.2),Puppet(300,200,90,60,(300,250),.2)]
    def anim(s,a,t):
        s.sl(a,t);s.w(a,t);s.sp(a,1.6*np.sin(t*1.8),0,-6*np.sin(t*1.8+.7));s.el(a,1.3*np.sin(t*2.2),0,-4*abs(np.sin(t*2.2)));s.tr(a,7*np.sin(t*2.6));s.g(a,4*np.sin(t*5),40*t,10*np.sin(t*2));[f(a,3*np.sin(t*3+i*1.7),0,-3*abs(np.sin(t*3.4+i))) for i,f in enumerate(s.m)];[f(a,1.6*np.sin(t*1.6+i)) for i,f in enumerate(s.pl)];add_sprite(a,glow(360,(40,90,130),2),*U(690,190),.4);return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(400,640,S01(u)),fy=lerp(1180,860,S01(u)),zoom=lerp(1.52,1.16,S01(u)),px=lerp(70,-60,u),dz=lerp(.20,.04,u))
    def over(s,im,t): birds(im,t,7,8,380,150,(90,80,80));return im
    def top(s,im,t): k=t-(12.18-s.t0)+.05;shade(im,170,520,.32*ss(0,.15,k));pop(im,k,'ngp',340,over=1.7);return im
class Night(Scene):
    img='night';dust=((120,190,255),26,(8,-10),7)
    def prep(s):
        s.am=Puppet(320,400,130,170,(250,600),.35);s.hd=Puppet(165,520,110,120,(170,640),.35);s.by=Puppet(364,690,90,110,(364,800),.35);s.lp=Puppet(368,905,50,80,(368,830),.35);s.sl=Wave(0,0,150,420,'l',6,140,2.2);s.w=Wave(420,720,720,1010,'t',3,50,2.0);g=np.random.default_rng(5);s.st=[(g.uniform(150,720),g.uniform(-120,560),g.uniform(6,16),g.uniform(0,6.3),g.uniform(2,6)) for _ in range(70)];s.ln=[(551,728),(604,712),(650,700),(700,742)]
    def anim(s,a,t):
        s.sl(a,t);s.w(a,t);s.hd(a,1.5*np.sin(t*1.2));s.am(a,1.6*np.sin(t*1.2+.4));s.by(a,2.2*np.sin(t*1.5+1));s.lp(a,5*np.sin(t*1.9))
        for x,y,r,ph,w in s.st: add_sprite(a,glow(r,(255,225,190),1.5),*U(x,y),max(0,.35+.55*np.sin(ph+t*w)))
        X,Y=U(352,262);k=.75+.25*np.sin(t*5);add_sprite(a,glow(150,(170,130,80),2),X,Y,k);add_sprite(a,glow(34,(255,250,240),1.2),X,Y,1.)
        for dx,dy in((1,0),(0,1)): L=int(95*k);cv2.line(a,(int(X-dx*L),int(Y-dy*L)),(int(X+dx*L),int(Y+dy*L)),(255,245,225),2,cv2.LINE_AA);cv2.line(a,(int(X-dx*L*.5),int(Y-dy*L*.5)),(int(X+dx*L*.5),int(Y+dy*L*.5)),(255,255,250),4,cv2.LINE_AA)
        add_sprite(a,glow(230,(25,95,185),1.9),*U(368,905),.55+.08*np.sin(t*13));[add_sprite(a,glow(56,(25,95,185),1.9),*U(x,y),.55+.2*np.sin(t*9+i)) for i,(x,y) in enumerate(s.ln)];return a
    def shot(s,t): u=t/s.dur;v=S01(u);return dict(fx=lerp(620,500,v),fy=lerp(640,980,v),zoom=lerp(1.12,1.28,v),px=lerp(-60,60,u),dz=lerp(.02,.12,u),rot=.010*np.sin(t*1.5))
class Arrive(Scene):
    img='arrive';dust=((150,195,230),50,(20,-14),9)
    def prep(s):
        s.sl=[Wave(0,60,150,640,'t',9,170,2.6),Wave(76,70,200,200,'l',7,60,8)];s.sp=Puppet(110,520,190,480,(110,900),.2);s.w=[Puppet(x,y,r,q,(x,y+q*.9),.3) for x,y,r,q in((440,960,110,190),(270,1080,100,140),(80,1010,130,190),(640,1010,110,180),(150,860,60,110))];s.wa=Wave(200,640,720,820,'l',4,50,2.6);s.f=[Fog(5,(190,200,205)),Fog(9,(180,190,200))];s.fi=[(700,484),(552,470),(640,484),(500,560),(470,585)]
    def anim(s,a,t):
        s.wa(a,t);[f(a,t) for f in s.sl];s.sp(a,1.2*np.sin(t*1.7));[f(a,1.6*np.sin(t*2.0+i*1.2),2*np.sin(t*1.4+i),-5*np.sin(t*1.7+i*.4)) for i,f in enumerate(s.w)];add_sprite(a,glow(340,(40,90,150),2),*U(160,286),.42)
        for i,(x,y) in enumerate(s.fi): add_sprite(a,glow(78,(20,95,210),1.8),*U(x,y),.60+.25*np.sin(t*15+i*2))
        return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(470,620,S01(u)),fy=lerp(960,860,u),zoom=lerp(1.10,1.38,S01(u)),px=lerp(-60,60,u),dz=lerp(.02,.18,u),rot=.010*np.sin(t*1.7))
    def over(s,im,t): s.f[0].draw(im,t,640,360,90,.30);s.f[1].draw(im,t,1080,420,140,.22);birds(im,t,6,8,360,120,(60,62,70));return im
    def top(s,im,t): shade(im,150,620,.36*ss(0,.15,t));pop(im,t-(29.32-s.t0)+.08,'kad',310,over=1.7);pop(im,t-(30.34-s.t0)+.05,'ked',455,over=1.6);return im
class Caught(Scene):
    img='caught';dust=((140,205,245),46,(8,-12),8)
    def prep(s):
        s.kh=Puppet(244,420,74,90,(244,520),.35);s.kb=Puppet(240,680,110,250,(240,900),.25);s.c=Puppet(600,600,190,420,(600,1050),.2);s.ar=Puppet(500,440,110,60,(600,450),.35);s.g=[Puppet(100,430,70,110,(100,560),.3),Puppet(386,430,66,110,(386,560),.3)];s.el=Puppet(170,250,110,130,(170,370),.3);s.fl=Flame(440,330,20,110);g=np.random.default_rng(4);s.sk=[(g.uniform(10,230),g.uniform(960,1130),g.uniform(0,6.3),g.uniform(5,10)) for _ in range(26)]
    def anim(s,a,t):
        s.el(a,2*np.sin(t*2));s.g[0](a,1.2*np.sin(t*2));s.g[1](a,-1.2*np.sin(t*2.2));k=ss(.55,1.0,t);s.kb(a,.8*np.sin(t*1.6));s.kh(a,-3-6*k,0,5*k);s.c(a,1.0*np.sin(t*1.8));s.ar(a,2.5*np.sin(t*4)*np.exp(-t),-14*back(np.clip((t-.70)/.2,0,1)),0);s.fl(a,t)
        for x,y,ph,w in s.sk: g=max(0,np.sin(ph+t*w))**3;add_sprite(a,glow(22,(120,215,255),1.3),*U(x,y),g) if g>.05 else 0
        return a
    def shot(s,t): u=t/s.dur;return dict(fx=lerp(620,545,S01(u)),fy=lerp(980,900,u),zoom=lerp(1.10,1.34,S01(u)),px=lerp(50,-50,u),dz=lerp(.04,.16,u))
    def top(s,im,t): put(im,spr('svv'),540,1500,ss(.15,.35,t));return im
class Wall(Scene):
    lo=.62;img='wall';dust=((90,170,255),50,(4,-26),8);k=0
    def prep(s):
        s.fl=[Flame(x,1106,15,70) for x in(130,246,360,474,598)]
        rows=7;s.nm=[]
        for i in range(13):
            m=spr(f'n{i}')[:,:,3];xs=np.where(m.max(0)>20)[0];m=m[:,xs[0]:xs[-1]+1];c,r=i%2,i//2;x=(205 if c==0 else 515) if i<12 else 360;y=462+r*63;X,Y=U(x,y);s.nm.append((m,int(X-m.shape[1]/2),int(Y-m.shape[0]/2),s.tn(i)))
        if s.k:
            s.nm=[]
            for key_,y,at in(('c1',570,45.17),('c2',690,46.19),('c3',850,46.92)): m=spr(key_)[:,:,3];xs=np.where(m.max(0)>20)[0];m=m[:,xs[0]:xs[-1]+1];f=min(1,980/m.shape[1]);m=cv2.resize(m,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);X,Y=U(360,y);s.nm.append((m,int(X-m.shape[1]/2),int(Y-m.shape[0]/2),at-s.t0-.04))
    def tn(s,i): return 39.32-s.t0+i*.135
    def carve(s,a,m,x,y,k,dur=.22,hot=1.):
        """letters cut into the stone: dark inside, light on the lower edge, still glowing for a moment"""
        if k<=0: return
        h,w=m.shape;e=int(w*min(1,k/dur));q=m.copy();q[:,e:]=0;r=a[y:y+h+6,x:x+w+6]
        if r.shape[0]<h+6 or r.shape[1]<w+6: return
        P=lambda dx,dy:cv2.copyMakeBorder(q,dy,6-dy,dx,6-dx,cv2.BORDER_CONSTANT);r[:]=blend(r,np.full_like(r,(150,205,245)),cv2.convertScaleAbs(P(3,3),alpha=.60));r[:]=blend(r,(r*.0+np.array((16,26,48))).astype(np.uint8),cv2.convertScaleAbs(P(1,1),alpha=.90));g=hot*(s.lo+(1-s.lo)*np.exp(-max(0,k-dur)*2.2))
        if g>.03: r[:]=blend(r,np.full_like(r,(60,190,255)),cv2.convertScaleAbs(P(1,1),alpha=float(min(1,g))));add_sprite(a,glow(int(max(60,h*.9)//10*10),(20,80,170),1.8),x+e,y+h/2,.8*(1 if k<dur else max(0,g-s.lo)*.8))
    def anim(s,a,t):
        for i,(m,x,y,at) in enumerate(s.nm): s.carve(a,m,x,y,t-at,.45 if s.k else .22,1.)
        if s.k:
            k=t-(46.92-s.t0)
            if k>.4: m,x,y,_=s.nm[2];h,w=m.shape;r=a[y:y+h,x:x+w];r[:]=blend(r,np.full_like(r,(70,200,255)),cv2.convertScaleAbs(m,alpha=float(min(1,(k-.4)/.3)*(.80+.15*np.sin(t*5)))))
        [f(a,t) for f in s.fl];add_sprite(a,glow(620,(8,34,80),2),*U(360,1080),.50+.06*np.sin(t*7));return a
    def shot(s,t):
        u=t/s.dur
        if s.k: v=S01(np.clip(t/3.4,0,1));return dict(fx=540,fy=lerp(1360,1240,v),zoom=lerp(1.30,1.12,v),px=lerp(-46,46,u),dz=.06)
        v=S01(np.clip((t-1.5)/1.2,0,1));return dict(fx=lerp(700,540,v),fy=lerp(640,1290,v),zoom=lerp(1.40,1.12,v)-.0*u,px=lerp(-56,56,u),dz=.10)
    def top(s,im,t):
        if s.k: put(im,spr('mean'),540,1512,.95*ss(1.0,1.3,t));return im
        k=t-(38.12-s.t0)+.05;off=ss(39.05-s.t0,39.25-s.t0,t);shade(im,1230,1600,0);(pop(im,k,'thj',330,over=1.7) if off<=0 else put(im,spr('thj'),540,330,1-off)) if off<1 else None
        n=sum(t>=x[3] for x in s.nm)
        if n>0: e=t-s.nm[n-1][3];shade(im,120,430,.34);put(im,spr(f'd{n}'),540,285,1,1.+(.16 if n<13 else .30)*np.exp(-e*9))
        put(im,spr('src'),540,1512,.95*ss(2.6,2.9,t));return im
class Wall2(Wall): k=1
ALL=dict(hook=Hook,m1=M1,king=King,port=Port,m2=M2,m2b=M2b,night=Night,strait=Strait,arrive=Arrive,caught=Caught,m5=M5,wall=Wall,m6=M6,wall2=Wall2,m7=M7)
