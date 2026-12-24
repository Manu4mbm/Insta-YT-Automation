from eng import *
from skimage.morphology import skeletonize
GOLD=((210,245,255),(70,165,240))
def u1(*p): return [U(*q) for q in p]
class Scene:
    n='';A=64;z=(1.035,1.10);dy=26;cy=1130;nmcol=GOLD;ny=318;capy=500;d0=.45;dz=.05;dustcol=(190,215,255);dn=34;big=6;dv=(6,-16);behind=True;swp=(.15,1.05)
    def __init__(s):
        s.src,s.D,s.m=load(s.n);s.dur=SC[s.n]['dur'];s.cam=Cam(s.D,s.d0,540,s.cy);s.nm=nm_sprite(s.n,*s.nmcol);s.nma=spr('nm_'+s.n)[:,:,3].astype(np.float32);s.dust=Dust(s.dn,s.dustcol,hash(s.n)%977 if 0 else sum(map(ord,s.n)),v=s.dv,big=s.big);s.W={w[0]:w[1] for w in SC[s.n]['words']};s.prep()
    def prep(s): pass
    def anim(s,t): return s.src
    def camp(s,t):
        u=t/s.dur;return dict(zoom=s.z[0]+(s.z[1]-s.z[0])*u+.13*(1-eo(t/.38)),px=s.A*(2*u-1),py=-s.A*.22*(2*u-1),dy=s.dy,rot=0,dz=s.dz*u)
    def mid(s,im,t): return im
    def over(s,im,t): return im
    def gain(s,t): return 1.
    def frame(s,t):
        src=s.anim(t);M=s.cam.maps(**s.camp(t));im=warp(src,M);s.M=M
        im=s.mid(im,t);s.name(im,t);im=s.over(im,t);s.dust.draw(im,t)
        if t<.10: im=cv2.convertScaleAbs(im,alpha=1+.55*(1-t/.10),beta=10*(1-t/.1))
        caption(im,s.n,t,s.capy);return im
    def name(s,im,t,a=1.):
        q=eo(t/.30);sp=shine(s.nm,s.nma,(t-.12)/.75);sc=1.10-.10*q
        if s.behind:
            lay=im[s.ny-150:s.ny+150].copy();put(lay,sp,540,150,a,sc);m=cv2.remap(s.m,s.M[0][s.ny-150:s.ny+150],s.M[1][s.ny-150:s.ny+150],cv2.INTER_LINEAR);im[s.ny-150:s.ny+150]=blend(lay,im[s.ny-150:s.ny+150].copy(),m)
        else: put(im,sp,540,s.ny,a,sc)
# ---------------------------------------------------------------- 1 slate
class Slate(Scene):
    n='slate';nmcol=((255,250,240),(200,215,170));dustcol=(235,240,240);dn=60;A=52;z=(1.02,1.10)
    def prep(s):
        cw,ch=860,1130;T=np.full((ch,cw),99.,np.float32);A=np.zeros((ch,cw),np.uint8);r=np.random.default_rng(2)
        def stroke(P,t0,t1,w=15):
            P=np.array(P,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=int(L[-1]/2)+2;q=np.linspace(0,L[-1],n);X=np.interp(q,L,P[:,0]);Y=np.interp(q,L,P[:,1])
            for i,(x,y) in enumerate(zip(X,Y)):
                tt=t0+(t1-t0)*i/n;m=np.zeros_like(A);x0,y0=int(x)-w,int(y)-w;b=A[max(0,y0):y0+2*w,max(0,x0):x0+2*w];yy,xx=np.mgrid[max(0,y0):max(0,y0)+b.shape[0],max(0,x0):max(0,x0)+b.shape[1]];v=np.clip((w/2-np.hypot(xx-x,yy-y))/1.6+.5,0,1)*255;TT=T[max(0,y0):y0+2*w,max(0,x0):x0+2*w];TT[(v>b)&(v>30)]=np.minimum(TT,tt)[(v>b)&(v>30)];b[:]=np.maximum(b,v)
            s.tip.append((t0,t1,X,Y))
        s.tip=[]
        # letters: centre line of the glyphs, drawn left to right
        g=spr('ch1')[:,:,3]>120;sk=skeletonize(g).astype(np.uint8);xs=np.where(sk.max(0))[0];x0,x1=xs[0],xs[-1];f=720/(x1-x0);ys=np.where(sk.max(1))[0]
        yy,xx=np.where(sk);X=70+(xx-x0)*f;Y=235+(yy-ys[0])*f*1.18
        rib=np.zeros_like(A)
        for a,b in zip(X,Y): cv2.circle(rib,(int(a*4),int(b*4)),int(12*4),255,-1,cv2.LINE_AA,2)
        rib=cv2.GaussianBlur(rib,(0,0),1);gx_=np.mgrid[0:ch,0:cw][1]
        ln=(gx_-70)/720.*1.5+.25;hit=rib>25;A[:]=np.maximum(A,rib);T[hit]=ln[hit];s.lx=(X,Y)
        # tablet status bar, already on the slate
        for i in range(4): cv2.rectangle(A,(60+i*26,120-(i+1)*17),(76+i*26,120),255,-1)
        cv2.rectangle(A,(690,56),(792,118),255,7,cv2.LINE_AA);cv2.rectangle(A,(795,74),(806,100),255,-1);cv2.rectangle(A,(704,70),(778,104),255,-1)
        p=spr('ch2')[:,:,3];xs=np.where(p.max(0)>30)[0];p=p[:,xs[0]:xs[-1]+1];A[35:35+p.shape[0],520:520+p.shape[1]]=np.maximum(A[35:35+p.shape[0],520:520+p.shape[1]],p)
        T[:150][A[:150]>10]=-1;cv2.line(A,(50,150),(810,150),190,3);T[146:155]=-1
        # child's drawing: hut, sun, tree
        o=690
        stroke([(170,o+330),(170,o+170),(400,o+170),(400,o+330),(170,o+330)],1.75,2.15);stroke([(140,o+180),(285,o+50),(430,o+180)],2.15,2.35);stroke([(255,o+330),(255,o+240),(320,o+240),(320,o+330)],2.35,2.52)
        a=np.linspace(0,2*np.pi,40);stroke(np.c_[620+48*np.cos(a),o+75+48*np.sin(a)],2.5,2.68)
        for i in range(8): c,q=np.cos(i*np.pi/4),np.sin(i*np.pi/4);stroke([(620+64*c,o+75+64*q),(620+92*c,o+75+92*q)],2.68+i*.02,2.70+i*.02,13)
        stroke([(560,o+330),(560,o+240)],2.84,2.9);stroke(np.c_[560+52*np.cos(a),o+195+46*np.sin(a)],2.9,3.02);stroke([(90,o+335),(780,o+335)],3.0,3.12)
        a=np.linspace(-1.9,4.75,60);stroke(np.c_[690+182*np.cos(a)*1.0-2,84+70*np.sin(a)],3.12,3.6,12)
        tex=cv2.GaussianBlur(r.random((ch,cw)).astype(np.float32),(0,0),1.1);tex=(tex-tex.min())/(tex.max()-tex.min());tex=np.clip((tex-.22)*3.4,.35,1);A=(A*tex*.96).astype(np.uint8)
        q=np.float32(u1((152,449),(573,434),(572,998),(137,995)));s.H=cv2.getPerspectiveTransform(np.float32([(0,0),(cw,0),(cw,ch),(0,ch)]),q)
        s.wA=cv2.warpPerspective(A,s.H,(SW,CH));s.wT=cv2.warpPerspective(T,s.H,(SW,CH),flags=cv2.INTER_NEAREST,borderValue=99);x=np.where(s.wA.max(0))[0];y=np.where(s.wA.max(1))[0];s.b=(x[0],y[0],x[-1]+1,y[-1]+1)
        s.w=np.full((s.b[3]-s.b[1],s.b[2]-s.b[0],3),(236,242,243),np.uint8);s.bat=cv2.perspectiveTransform(np.float32([[(740,87)]]),s.H)[0,0]
    def camp(s,t):
        c=Scene.camp(s,t);k=ss(2.92,3.35,t);c['zoom']=1.0+.045*min(t,3)/3+.13*(1-eo(t/.38))+.34*k+.05*ss(3.35,4.8,t);c['px']=70*np.sin((t-1.2)*1.15)*(1-.6*k);c['py']=-26*np.cos(t*1.1);c['rot']=.022*np.sin((t-.3)*1.25)*(1-k)-.02*k;c['dy']=26+78*k;s.cam.cx=540+110*k;s.cam.cy=1130-250*k;return c
    def tippos(s,t):
        X,Y=s.lx
        if .25<=t<=1.75: x=70+(t-.25)/1.5*720;k=np.abs(X-x)<14;p=(x,np.median(Y[k])+60*np.sin(t*38)) if k.any() else None
        else:
            p=None
            for a,b,X_,Y_ in s.tip:
                if a<=t<=b: i=min(len(X_)-1,int((t-a)/(b-a)*len(X_)));p=(X_[i],Y_[i])
        return None if p is None else cv2.perspectiveTransform(np.float32([[p]]),s.H)[0,0]
    def anim(s,t):
        a=s.src.copy();x0,y0,x1,y1=s.b;r=a[y0:y1,x0:x1];al=np.where(s.wT[y0:y1,x0:x1]<=t,s.wA[y0:y1,x0:x1],0).astype(np.uint8);r[:]=blend(r,s.w,al)
        if t>3.0: g=ss(3.0,3.25,t)*(.75+.25*np.sin(t*9));add_sprite(a,glow(210,(60,200,120),2.2),*s.bat,g*.55)
        p=s.tippos(t)
        if p is not None:
            g=np.random.default_rng(int(t*30))
            for _ in range(16): q=g.normal(0,1,2);add_sprite(a,glow(g.uniform(3,9),(200,205,205),1.5),p[0]+q[0]*22,p[1]+q[1]*20+12,g.uniform(.3,.9))
            add_sprite(a,glow(46,(120,125,125),2.4),*p,.55)
        return sweep(a,t,.1,1.2,None,.32)
# ---------------------------------------------------------------- 2 phone
class Phone(Scene):
    n='phone';nmcol=((225,235,255),(120,150,255));dustcol=(150,170,255);dy=10;A=58;swp=(0,1)
    def prep(s):
        p=255-cv2.cvtColor(cv2.imread('img/people.png'),cv2.COLOR_BGR2GRAY)[:646];p=cv2.resize(p,None,fx=1.06,fy=1.06,interpolation=cv2.INTER_CUBIC);p=np.concatenate([p,np.repeat(p[-12:-11],420,0)]);p=np.clip((p.astype(np.float32)-40)*1.35,0,255).astype(np.uint8)
        s.row=p;s.tab=int(U(0,846)[1]);d=cv2.resize(cv2.imread('dep/phone.png',-1).astype(np.float32)/65535,(SW,SH));d=np.concatenate([np.zeros((PAD,SW),np.float32),d]);o=(ss(.20,.27,d)*255).astype(np.uint8);s.obj=np.maximum(o,s.m)
        s.obj[s.tab+200:]=0
    def anim(s,t):
        a=s.src.copy();t2=s.W['पूरा']-.22
        ring=(t<1.18)*(1. if t>.03 else 0)
        if t>t2:
            for k,(sc,dl,dx,top,dark) in enumerate(((.86,.14,30,318,.55),(1.,0.,-6,352,1.))):
                q=back((t-t2-dl)/.42,1.6)
                if q<=0: continue
                r=s.row if sc==1 else cv2.resize(cv2.flip(s.row,1),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
                h,w=r.shape
                # every head bobs on its own
                xx=np.arange(w,dtype=np.float32);b=9*np.sin(xx/w*6*np.pi+k*2)*np.sin(t*9+xx/w*17)*ss(t2+.3,t2+.6,t)
                mx,my=np.meshgrid(xx,np.arange(h,dtype=np.float32));r=cv2.remap(np.ascontiguousarray(r),mx.astype(np.float32),(my+b[None]).astype(np.float32),cv2.INTER_LINEAR)
                top_y=U(0,top)[1];y=int(s.tab-(s.tab-top_y)*q);x=int(SW/2-w/2+dx);y1=min(s.tab,y+h);x0,x1=max(0,x),min(SW,x+w);r=r[:y1-y,x0-x:x1-x]
                if y1<=y: continue
                roi=a[y:y1,x0:x1];rim=cv2.GaussianBlur(r,(0,0),7);rim=cv2.subtract(r,rim);col=np.zeros_like(roi);col[:]=(16,8,44) if dark==1 else (22,12,84);col=cv2.add(col,cv2.merge([cv2.convertScaleAbs(rim,alpha=.35),cv2.convertScaleAbs(rim,alpha=.55),cv2.convertScaleAbs(rim,alpha=1.9)]));roi[:]=blend(roi,col,r)
            a=blend(a,s.src,s.obj) if True else a
        if ring:
            i=int(t*30);dx=(5,-6,4,-4)[i%4];dyy=(-7,2,-3,0)[i%4];an=(.9,-1.0,.7,-.8)[i%4];M=cv2.getRotationMatrix2D(U(390,700),an,1);M[0,2]+=dx;M[1,2]+=dyy
            a=blend(a,cv2.warpAffine(s.src,M,(SW,CH),flags=cv2.INTER_LINEAR),cv2.warpAffine(s.m,M,(SW,CH),flags=cv2.INTER_LINEAR))
        return sweep(a,t,1.25,2.3,s.m,.8)
    def over(s,im,t):
        if t<1.45:
            for sx,ux in((-1,215),(1,560)):
                x,y=s.cam.pt(ux,566,.3)
                for k in range(3):
                    u=(t*2.3+k/3)%1;g=np.sin(np.pi*u)*ss(1.45,1.1,t);r=int(46+185*u);lay=np.zeros((540,540,3),np.uint8);m=-90+sx*34;cv2.ellipse(lay,(270,270),(r,r),0,m-34,m+34,(90,190,255),10,cv2.LINE_AA);lay=cv2.add(lay,cv2.GaussianBlur(lay,(0,0),9));add_sprite(im,lay,x,y,g*.95)
        return im
# ---------------------------------------------------------------- 3 antenna
class Antenna(Scene):
    n='antenna';nmcol=((255,235,240),(255,170,190));dustcol=(255,190,170);dn=14;dy=70;A=44;ny=300;capy=480;big=4
    def prep(s):
        m=cv2.dilate(s.m,np.ones((9,9)));lo=cv2.resize(s.src,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);b=cv2.inpaint(lo,(cv2.resize(m,(SW//2,CH//2))>20).astype(np.uint8),7,cv2.INPAINT_TELEA);b=cv2.resize(cv2.GaussianBlur(b,(0,0),2),(SW,CH));mm=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7))),(0,0),3);s.bg=blend(s.src,b,mm)
        x,y=U(384,735);yy,xx=np.mgrid[0:CH,0:SW];pole=(xx>U(352,0)[0])&(xx<U(440,0)[0])&(yy>U(0,748)[1]);s.pole=np.where(pole,s.m,0).astype(np.uint8);s.boom=np.where(pole,0,s.m).astype(np.uint8);s.p=U(392,722);s.g=np.random.default_rng(4)
    def anim(s,t):
        a=s.bg.copy();ang=.0
        k=ss(.15,.5,t);w=.62*np.sin((t-.15)*3.9)*k*ss(2.6,2.1,t);c=np.cos(w);sh=np.sin(w)*.10
        px,py=s.p;M=np.float32([[c,0,px*(1-c)],[sh,1,-sh*px]]);a=blend(a,s.src,s.pole);a=blend(a,cv2.warpAffine(s.src,M,(SW,CH),flags=cv2.INTER_CUBIC),cv2.warpAffine(s.boom,M,(SW,CH)));return a
    def over(s,im,t):
        ta=s.W['आया'];g=ss(ta-.62,ta-.5,t)*ss(ta-.0,ta-.10,t)*.93+.55*ss(.10,.0,t)+.20*ss(ta+.02,ta+.0,t)*0
        if t>ta: g=.35*ss(ta+.35,ta,t)*(int(t*30)%3==0)
        if g>.01:
            r=np.random.default_rng(int(t*30)+9);n=r.integers(0,255,(480,270),np.uint8);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_NEAREST);n=cv2.convertScaleAbs(n,alpha=.85)
            sc=np.tile(np.array([255,255,150,150],np.uint8),480)[:,None];n=cv2.multiply(n,np.repeat(sc,W,1),scale=1/255)
            # torn, rolling picture under the noise
            sh=(np.sin(np.arange(H)/37.+t*60)*34*(r.random()+.4)).astype(np.float32);roll=int(t*2600)%H;mx=np.arange(W,dtype=np.float32)[None]+sh[:,None];my=np.repeat(((np.arange(H,dtype=np.float32)+roll)%H)[:,None],W,1);tr=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            y=int(roll*1.3)%H;st=cv2.addWeighted(tr,.55,cv2.merge([n]*3),.6,0);st[y:y+150]=cv2.convertScaleAbs(st[y:y+150],alpha=1.5);im=cv2.addWeighted(im,1-g,st,g,0)
        return im
# ---------------------------------------------------------------- 4 cassette
class Cassette(Scene):
    n='cassette';nmcol=((205,240,255),(60,175,250));dustcol=(120,205,255);dy=40;z=(.95,1.01);A=46
    def prep(s):
        s.pen=np.zeros((CH,SW),np.uint8);cv2.fillPoly(s.pen,[np.int32(u1((440,650),(452,656),(626,590),(712,576),(714,582),(642,632),(468,688),(452,684),(440,668)))],255,cv2.LINE_AA);s.pen=cv2.GaussianBlur(cv2.dilate(s.pen,np.ones((5,5))),(0,0),2)
        yy,xx=np.mgrid[0:CH,0:SW].astype(np.float32);s.y0=int(U(0,742)[1]);s.gx,s.gy=xx[s.y0:],yy[s.y0:];s.rp=np.clip((s.gy-s.y0)/260,0,1)**1.2
    def anim(s,t):
        a=s.src.copy();an=-330*t-40*(1-eo(t/.4))*1;rotpatch(a,U(466,651),59*K,an,4,s.pen,s.src,U(240,644));rotpatch(a,U(240,644),59*K,an*.72,4)
        i=t*2*np.pi*2.2;dx,dyy=5*np.cos(i),5*np.sin(i);M=np.float32([[1,0,dx],[0,1,dyy]]);x0,y0=map(int,U(430,560));x1,y1=map(int,U(720,700));w=cv2.warpAffine(s.src,M,(SW,CH))[y0:y1,x0:x1];p=cv2.warpAffine(s.pen,M,(SW,CH))[y0:y1,x0:x1];a[y0:y1,x0:x1]=blend(a[y0:y1,x0:x1],w,p)
        a[s.y0:]=cv2.remap(a,s.gx+s.rp*16*np.sin(t*7+s.gy/90),s.gy+s.rp*7*np.sin(t*5.5+s.gx/160),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        return sweep(a,t,.1,1.0,s.m,.55)
# ---------------------------------------------------------------- 5 surahi
class Surahi(Scene):
    n='surahi';nmcol=((255,250,240),(255,190,120));dustcol=(255,225,190);dv=(4,34);dn=44;dy=34;A=70
    def prep(s):
        g=np.random.default_rng(8);s.fg=Fog(3,(255,225,190));s.f2=Fog(6,(255,215,170));s.dr=[]
        for _ in range(26): s.dr.append((g.uniform(-.82,.82),g.uniform(0,1),g.uniform(.25,.6),g.uniform(4,8.5)))
        s.sp=[(g.uniform(150,560),g.uniform(1010,1060),g.uniform(-260,260),g.uniform(-900,-380),g.uniform(0,1.4),g.uniform(2.5,7)) for _ in range(46)]
    def prof(s,y):  # half width of the pitcher at height y
        return np.interp(y,[400,470,560,620,680,760,850,930,1000,1040],[38,34,40,62,130,196,212,204,160,118])
    def anim(s,t):
        a=s.src.copy()
        for q,p0,v,r in s.dr:
            y=560+((p0+v*t*(1+.6*np.sin(t*5+q*9)**2))%1)*470;hw=s.prof(y);x=325+q*hw;X,Y=U(x,y);X,Y=int(X),int(Y);R=r*1.15;x0,y0=X-16,Y-34;roi=a[y0:y0+60,x0:x0+32]
            m=np.zeros((60,32),np.uint8);cv2.ellipse(m,(16*8,34*8),(int(R*8),int(R*1.35*8)),0,0,360,255,-1,cv2.LINE_AA,3);cv2.line(m,(16,34),(16,8),95,max(2,int(R*.7)),cv2.LINE_AA);src=cv2.convertScaleAbs(np.roll(roi,-10,0),alpha=1.28,beta=14);roi[:]=blend(roi,src,m);add_sprite(a,glow(5,(255,250,240),1.1),X-R*.3,Y-R*.5,.95)
        return sweep(a,t,.15,1.15,s.m,.6)
    def over(s,im,t):
        tc=s.W['फ़ुल'];k=.55+.9*ss(tc-.1,tc+.25,t);s.fg.draw(im,t,1300,430,70,.42*k);s.f2.draw(im,t,1420,360,-95,.40*k)
        for x,y,vx,vy,t0,r in s.sp:
            q=(t-t0)
            if 0<q<1.1: X,Y=s.cam.pt(x,y,.8);X+=vx*q;Y+=vy*q+1300*q*q;add_sprite(im,glow(r*1.9,(255,235,215),1.1),X,Y,.95)
        if t>tc: add_sprite(im,glow(900,(120,60,20),1.6),540,1100,.75*np.exp(-(t-tc)*2.4))
        return im
# ---------------------------------------------------------------- 6 lantern
class Lantern(Scene):
    n='lantern';nmcol=((190,240,255),(50,170,250));dustcol=(90,190,255);dn=26;dy=96;A=66;z=(1.0,1.075);ny=296;capy=470;behind=True
    def prep(s):
        s.ton=s.W['प्रीमियम']-.06;s.mo=[]
        for (mx,my),w in(((137,698),44),((578,770),40)):
            x,y=map(int,U(mx,my));R=int(w*K*.72);roi=s.src[y-R:y+R,x-R:x+R].copy();g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY).astype(np.float32);al=(ss(34,72,cv2.GaussianBlur(g,(0,0),1))*255).astype(np.uint8);yy,xx=np.mgrid[-R:R,-R:R];al=(al*np.clip((R-np.hypot(xx,yy))/10,0,1)).astype(np.uint8);s.mo.append(np.dstack([roi,al]))
            msk=np.zeros(roi.shape[:2],np.uint8);cv2.circle(msk,(R,R),R-4,255,-1);s.src[y-R:y+R,x-R:x+R]=cv2.GaussianBlur(cv2.inpaint(roi,msk,5,cv2.INPAINT_TELEA),(0,0),3)
        s.dark=cv2.convertScaleAbs(s.src,alpha=.16);s.dark=cv2.add(cv2.multiply(s.dark,np.full_like(s.dark,(255,215,150)),scale=1/255),0)
        x0,y0=map(int,U(290,690));x1,y1=map(int,U(430,900));s.fb=(x0,y0,x1,y1);yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);s.fx,s.fy=xx,yy;cx=U(359,0)[0];s.fw=np.exp(-((xx-cx)/62)**2)*np.clip((U(0,868)[1]-yy)/250,0,1)*np.clip((yy-y0)/40,0,1)
        s.flm=cv2.GaussianBlur((np.exp(-((xx-cx)/44)**2)*255*np.clip((yy-U(0,725)[1])/40,0,1)).astype(np.uint8),(0,0),5)
    def lit(s,t):
        q=t-s.ton
        if q<0: return .0
        return np.clip(ss(0,.10,q)*.45+ss(.10,.38,q)*.60+.10*np.sin(q*31)*np.exp(-q*5),0,1.05)*(1+.045*np.sin(t*23)+.03*np.sin(t*37+1))
    def anim(s,t):
        l=s.lit(t)
        if l<=0:
            a=s.dark.copy();return a
        a=s.src.copy();x0,y0,x1,y1=s.fb;h=1+.10*np.sin(t*17)+.07*np.sin(t*29+1);yb=U(0,870)[1];my=yb-(yb-s.fy)/h;mx=s.fx+s.fw*(11*np.sin(t*13+s.fy/42)+6*np.sin(t*21+s.fy/23));wy=s.fy*(1-s.fw)+my*s.fw;a[y0:y1,x0:x1]=cv2.remap(s.src,mx.astype(np.float32),wy.astype(np.float32),cv2.INTER_LINEAR)
        l0=min(1,l);a=cv2.addWeighted(a,float(l0),s.dark,float(1-l0),0);add_sprite(a,glow(620,(20,85,170),2.2),*U(359,800),(l*.55+.10*np.sin(t*19)));return a
    def over(s,im,t):
        if t<s.ton:   # only a tiny ember of light from the street
            q=t;add_sprite(im,glow(420,(70,40,20),1.8),*s.cam.pt(359,560,.3),.6)
        l=s.lit(t)
        for i,sp in enumerate(s.mo):
            ph=t*(3.1+i*.6)+i*3.3;x,y=s.cam.pt(359,790,.3);X=x+(300+30*i)*np.cos(ph);Y=y+(-60+120*np.sin(ph*1.31+i));f=abs(np.sin(t*34+i));S=cv2.resize(sp,None,fx=.95,fy=.5+.5*f);M=cv2.getRotationMatrix2D((S.shape[1]/2,S.shape[0]/2),40*np.sin(ph*1.7),1);S=cv2.warpAffine(S,M,(S.shape[1],S.shape[0]));put(im,S,X,Y,min(1,max(0,l)))
        return im
    def name(s,im,t,a=1.):
        l=min(1,s.lit(t));Scene.name(s,im,t,.40+.60*l)
# ---------------------------------------------------------------- 7 fan
class Fan(Scene):
    n='fan';nmcol=((250,235,255),(215,130,250));dustcol=(230,190,255);dv=(-150,10);dn=40;dy=70;A=40;ny=300;capy=478;z=(.985,1.05)
    def prep(s):
        s.hx=U(616,0)[0];s.cyy=U(0,760)[1];g=np.random.default_rng(4);s.fg=Fog(12,(215,170,235));xx=np.arange(SW);s.mk=np.repeat((np.clip((U(646,0)[0]-xx)/30,0,1)*255).astype(np.uint8)[None],CH,0)
        # clean plate for the right side and for the area the fan uncovers
        s.bgx=cv2.GaussianBlur(s.src,(0,0),40)
    def ang(s,t): return .16-.66*np.cos(t*2*np.pi/1.2)
    def anim(s,t):
        a=s.ang(t);hx,cy=s.hx,s.cyy;L=hx+40;c,n=np.cos(a),np.sin(a);sc=1/(1-.30*n);pts0=np.float32([(hx,cy-700),(hx,cy+700),(hx-L,cy-700),(hx-L,cy+700)]);pts1=np.float32([(hx,cy-700),(hx,cy+700),(hx-L*c*sc,cy-700*sc),(hx-L*c*sc,cy+700*sc)]);M=cv2.getPerspectiveTransform(pts0,pts1)
        w=cv2.warpPerspective(s.src,M,(SW,CH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);s.mw=cv2.warpPerspective(s.m,M,(SW,CH));o=blend(s.src,w,s.mk);return cv2.convertScaleAbs(o,alpha=float(1+.16*n))
    def over(s,im,t):
        s.fg.draw(im,t,820,520,-420,.36);s.fg.draw(im,t+3,1080,420,-300,.28);return im
    def name(s,im,t,a=1.): m=s.m;s.m=s.mw;Scene.name(s,im,t,a);s.m=m
# ---------------------------------------------------------------- 8 marbles
class Marbles(Scene):
    n='marbles';nmcol=((200,240,255),(40,170,245));dustcol=(255,225,190);dy=20;A=70;swp=(0,1)
    def prep(s):
        def cut(cx,cy,r):
            x,y=U(cx,cy);R=int(r*K);p=s.src[int(y)-R:int(y)+R,int(x)-R:int(x)+R].copy();yy,xx=np.mgrid[-R:R,-R:R];al=(np.clip((R-2-np.hypot(xx+.5,yy+.5))/2.5,0,1)*255).astype(np.uint8);return p,al
        p,al=cut(519,861,91);h=cv2.cvtColor(p,cv2.COLOR_BGR2HSV);h[...,0]=(h[...,0].astype(int)+138)%180;h[...,1]=np.clip(h[...,1]*1.15,0,255).astype(np.uint8);p=cv2.convertScaleAbs(cv2.cvtColor(h,cv2.COLOR_HSV2BGR),alpha=1.12);s.ball=np.dstack([p,al]);s.fr=np.dstack(cut(276,921,130));s.hit=.86
        s.gl=[(236,826,.2),(322,985,.55),(560,820,.9),(140,800,.4),(270,700,1.1),(470,730,1.35),(80,760,.75)]
    def ballx(s,t):
        X1=486
        if t<s.hit: u=t/s.hit;return X1+430*(1-u)**1.25
        q=t-s.hit;return X1+34*(1-np.exp(-q*4))
    def anim(s,t):
        a=s.src.copy();q=max(0,t-s.hit);nud=-26*(1-np.exp(-q*5));rot=22*(1-np.exp(-q*3.5))
        if q>0:
            x,y=U(276,921);h,w=s.fr.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,1);f=cv2.warpAffine(s.fr,M,(w,h),flags=cv2.INTER_CUBIC);f[:,:,3]=s.fr[:,:,3];put(a,f,x+nud,y)
        bx=s.ballx(t);x,y=U(bx,966);r=s.ball.shape[0]/2*.93;h,w=s.ball.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),(bx-486)/84*57.3,.93);f=cv2.warpAffine(s.ball,M,(w,h),flags=cv2.INTER_CUBIC)
        rf=cv2.flip(f,0);fade=np.linspace(.62,0,h)[:,None];rf[:,:,3]=(rf[:,:,3]*fade).astype(np.uint8);put(a,rf,x,y+2*r-6)
        sh=np.zeros((90,int(3*r),4),np.uint8);cv2.ellipse(sh,(int(1.5*r),45),(int(.8*r),20),0,0,360,(0,0,0,235),-1);sh=cv2.GaussianBlur(sh,(0,0),9);put(a,sh,x,y+r-4);put(a,f,x,y);add_sprite(a,glow(16,(255,250,245),1.2),x-r*.32,y-r*.45);return a
    def over(s,im,t):
        def star(x,y,g,r):
            if g<=0: return
            for ax in(0,1):
                L=np.zeros((2*r+1,2*r+1,3),np.uint8);q=np.exp(-np.abs(np.arange(-r,r+1))/(r*.22));w=np.exp(-(np.arange(-r,r+1)/2.2)**2);k=np.outer(w,q) if ax==0 else np.outer(q,w);add_sprite(im,(k[...,None]*np.array((255,248,235))*min(1,g)).astype(np.uint8),x,y)
            add_sprite(im,glow(26,(200,190,170),1.6),x,y,min(1,g))
        for i,(x,y,t0) in enumerate(s.gl): X,Y=s.cam.pt(x,y,.6);star(X,Y,np.sin(np.pi*np.clip((t-t0)/.42,0,1)),70 if i%2 else 100)
        q=t-s.hit
        if 0<=q<.3: X,Y=s.cam.pt(400,945,.8);star(X,Y,1-q/.3,150);add_sprite(im,glow(240,(255,235,210),2),X,Y,.8*(1-q/.3))
        return im
# ---------------------------------------------------------------- 9 radio
class Radio(Scene):
    n='radio';nmcol=((190,230,255),(60,150,250));dustcol=(110,185,255);dy=30;A=52;behind=True
    def prep(s):
        s.hit=s.W['थप्पड़']+.30;q=np.int32(u1((410,676),(572,686),(572,778),(410,770)));g=np.zeros((CH,SW),np.uint8);cv2.fillPoly(g,[q],255);s.gl=cv2.GaussianBlur(g,(0,0),5)
        x0,y0=map(int,U(478,690));x1,y1=map(int,U(503,762));r=s.src[y0:y1,x0:x1];L=s.src[y0:y1,x0-(x1-x0):x0].copy();R=s.src[y0:y1,x1:2*x1-x0].copy();w=np.linspace(0,1,x1-x0)[None,:,None];r[:]=(cv2.flip(L,1)*(1-w)+cv2.flip(R,1)*w).astype(np.uint8);s.off=blend(s.src,cv2.convertScaleAbs(s.src,alpha=.13),s.gl)
        g=np.random.default_rng(3);s.puff=[(g.uniform(60,560),g.uniform(-420,420),g.uniform(-520,-120),g.uniform(6,24)) for _ in range(60)]
        def note(k):
            L=np.zeros((150,130),np.uint8)
            if k==0: cv2.ellipse(L,(42,118),(24,17),-20,0,360,255,-1,cv2.LINE_AA);cv2.line(L,(63,112),(63,22),255,7,cv2.LINE_AA);cv2.ellipse(L,(63,52),(34,30),0,-90,30,255,8,cv2.LINE_AA)
            else:
                for x in(30,96): cv2.ellipse(L,(x,120-(x>50)*8),(21,15),-20,0,360,255,-1,cv2.LINE_AA)
                cv2.line(L,(48,114),(48,34),255,7,cv2.LINE_AA);cv2.line(L,(114,106),(114,24),255,7,cv2.LINE_AA);cv2.line(L,(48,36),(114,26),255,14,cv2.LINE_AA)
            o=np.zeros((150,130,4),np.uint8);o[:]=(120,215,255,0);o[:,:,3]=L;return o
        s.nt=[note(0),note(1)]
    def camp(s,t):
        c=Scene.camp(s,t);q=t-s.hit
        if q>=0: e=np.exp(-q*7);c['rot']=.045*e*np.cos(q*42);c['dy']+=34*e*np.sin(q*48);c['px']+=70*e*np.sin(q*55);c['zoom']+=.05*e
        return c
    def anim(s,t):
        q=t-s.hit
        if q<0:
            f=.10+.10*(np.sin(t*70)>.6);return cv2.addWeighted(s.off,1-f,s.src,f,0)
        l=1. if q>.42 else (1. if int(q*30)%4 in(0,3) else .25);a=(s.src if l==1 else cv2.addWeighted(s.off,1-l,s.src,l,0)).copy()
        x=490+60*np.sin(q*5.2)*np.exp(-q*1.1);p0,p1=U(x,696),U(x-1,754);cv2.line(a,tuple(map(int,p0)),tuple(map(int,p1)),(30,40,245),5,cv2.LINE_AA);add_sprite(a,glow(34,(90,190,255),1.8),*p0,.9);add_sprite(a,glow(330,(20,80,160),2.2),*U(490,725),.45*l);return sweep(a,t,s.hit+.25,s.hit+1.25,s.m,.7)
    def over(s,im,t):
        q=t-s.hit
        if 0<=q<.9:
            for x,vx,vy,r in s.puff: X,Y=s.cam.pt(x,598+(x>300)*8,.4);add_sprite(im,glow(r*(1+q*2.2),(105,150,190),1.5),X+vx*q*(1-.4*q),Y+vy*q+420*q*q,.75*(1-q/.9))
        if 0<=q<.16:
            X,Y=s.cam.pt(300,580,.4);add_sprite(im,glow(560,(235,245,255),1.7),X,Y,.95*(1-q/.16))
            for k in range(14):
                a=k/14*2*np.pi+.2;r0,r1=90+q*1500,250+q*2600;cv2.line(im,(int(X+r0*np.cos(a)),int(Y+r0*np.sin(a))),(int(X+r1*np.cos(a)),int(Y+r1*np.sin(a))),(235,248,255),9,cv2.LINE_AA)
        if q>.35:
            X,Y=s.cam.pt(196,794,.4)
            for k in range(3):
                u=((q-.35)*1.5+k/3)%1
                if (q-.35)*1.5+k/3<k/3+.01: continue
                r=int(200+170*u);L=np.zeros((2*r+30,2*r+30,3),np.uint8);cv2.circle(L,(r+15,r+15),r,(70,160,245),6,cv2.LINE_AA);add_sprite(im,L,X,Y,.62*(1-u)*min(1,(q-.35)*4))
            for k,(x0,ph) in enumerate(((150,0.),(330,.3),(620,.55),(760,.15))):
                u=(q-.35-ph)/1.3
                if 0<u<1: put(im,s.nt[k%2],x0+40*np.sin(u*7+k),1000-430*u,np.sin(np.pi*u)*.95,.8+.35*(k%2))
        return im
# ---------------------------------------------------------------- 10 trunk
class Trunk(Scene):
    n='trunk';nmcol=((215,245,255),(80,180,245));dustcol=(90,190,255);dy=36;A=60;behind=False
    def prep(s):
        k=cv2.imread('img/key.png');k=cv2.resize(k,None,fx=1.0,fy=1.0,interpolation=cv2.INTER_CUBIC);v=k.max(2).astype(np.float32);a=ss(9,34,cv2.GaussianBlur(v,(0,0),.8));b=(v>20).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9)));cn,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(b);cv2.drawContours(f,[max(cn,key=cv2.contourArea)],-1,255,-1);f=cv2.GaussianBlur(cv2.erode(f,np.ones((3,3))),(0,0),1)
        # ring holes stay open
        hole=cv2.GaussianBlur(((cv2.GaussianBlur(v,(0,0),2)<14)&(np.arange(1280)[:,None]>500)).astype(np.uint8)*255,(0,0),1.2);al=np.clip(f.astype(int)-hole,0,255).astype(np.uint8);s.key=np.dstack([cv2.convertScaleAbs(k,alpha=1.12),al]);s.tk=s.W['चाबी...']-.10
        g=np.random.default_rng(9);s.up=[(g.uniform(60,640),g.uniform(0,1.8),g.uniform(150,420),g.uniform(2,6),g.uniform(0,6)) for _ in range(90)]
        x0,y0=map(int,U(30,590));x1,y1=map(int,U(690,690));s.gb=(x0,y0,x1,y1);r=s.src[y0:y1,x0:x1].astype(np.float32);w=np.clip((r[:,:,2]-r[:,:,0]-60)/120,0,1);s.gm=(cv2.GaussianBlur(w,(0,0),2)*255).astype(np.uint8)
    def anim(s,t):
        a=s.src.copy();x0,y0,x1,y1=s.gb;p=.55+.45*np.sin(t*4.4-1);r=a[y0:y1,x0:x1];g=cv2.convertScaleAbs(cv2.multiply(r,cv2.merge([s.gm]*3),scale=1/255),alpha=float(.35+.75*p));r[:]=cv2.add(r,g);add_sprite(a,cv2.resize(glow(300,(35,115,205),2.0),(1300,520)),*U(350,615),.35+.40*p);return sweep(a,t,.15,1.3,None,.35)
    def over(s,im,t):
        for x,t0,v,r,ph in s.up:
            q=(t+.6-t0)%1.8;X,Y=s.cam.pt(x,630,.4);X+=30*np.sin(ph+q*3);Y-=v*q;add_sprite(im,glow(r*2.2,(80,190,255),1.5),X,Y,np.sin(np.pi*q/1.8)*.95)
        q=t-s.tk
        if q>0:
            d=back(q/.42,1.3);an=17*np.exp(-q*1.0)*np.cos(q*6.3);h,w=1280,720;sc=1.17;CX,TOP=610,-300+(-1150)*(1-d);M=cv2.getRotationMatrix2D((w/2,-160),an,sc);M[0,2]+=CX-w/2;M[1,2]+=TOP+160;L=cv2.warpAffine(s.key,M,(W,1300),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
            sh=cv2.GaussianBlur(cv2.resize(L[:,:,3],(270,325)),(0,0),8);sh=cv2.resize(np.roll(np.roll(sh,8,0),9,1),(W,1300));k=np.zeros_like(im[:1300]);im[:1300]=blend(im[:1300],k,cv2.convertScaleAbs(sh,alpha=.5));im[:1300]=blend(im[:1300],L[:,:,:3].copy(),L[:,:,3])
            s.name2(im,t)
        return im
    def name2(s,im,t): put(im,s.nm,540,s.ny)
# ---------------------------------------------------------------- 11 scooter
class Scooter(Scene):
    n='scooter';nmcol=((225,250,240),(130,205,170));dustcol=(180,230,220);dy=36;A=46;behind=True
    def prep(s):
        x,y=map(int,U(249,561));R=30;r=s.src[y-R:y+R,x-R-6:x+R+6];m=np.zeros(r.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(6,10),(64,8),(60,30),(24,52),(8,50)])],255);r[:]=cv2.inpaint(r,m,6,cv2.INPAINT_TELEA)
        d=cv2.resize(cv2.imread('dep/scooter.png',-1).astype(np.float32)/65535,(SW,SH));obj=np.maximum(s.m,0);cn,_=cv2.findContours((obj>110).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(obj)
        for c in cn:
            if cv2.contourArea(c)>900: cv2.drawContours(f,[c],-1,255,-1)
        s.obj=np.maximum(cv2.GaussianBlur(cv2.erode(f,np.ones((5,5))),(0,0),1.3),np.where(f>0,obj,0).astype(np.uint8));s.obj=np.minimum(s.obj,np.maximum(obj,cv2.erode(f,np.ones((9,9)))))
        M=cv2.dilate(f,np.ones((41,41)));q=8;lo=cv2.resize(s.src,(SW//q,CH//q),interpolation=cv2.INTER_AREA);ml=(cv2.resize(M,(SW//q,CH//q))>10).astype(np.uint8);b=cv2.inpaint(lo,ml,9,cv2.INPAINT_TELEA);b=cv2.resize(cv2.GaussianBlur(b,(0,0),3),(SW,CH),interpolation=cv2.INTER_CUBIC);s.bg=blend(s.src,b,cv2.GaussianBlur(M,(0,0),14))
        hx,hy=U(276,492);yy,xx=np.mgrid[0:CH,0:SW];hm=(np.clip((41*K-np.hypot(xx-hx,yy-hy))/8,0,1)*255).astype(np.uint8);s.off=blend(s.src,cv2.convertScaleAbs(s.src,alpha=.30),hm);s.bgo=s.off;s.tl=s.W['झुकाओ...'];s.k1=s.W['किक']+.02;s.k2=s.W['मारो।']+.10
        g=np.random.default_rng(1);s.sm=[(g.uniform(0,1.2),g.uniform(60,260),g.uniform(-150,-30),g.uniform(60,150)) for _ in range(34)];s.hd=(276,492)
    def pose(s,t):
        L=.30*(back((t-.12)/(s.tl+.16),1.2)-ss(s.k1-.34,s.k1-.08,t));a=0.;dy=0;s.L=L
        for k in(s.k1,s.k2):
            q=t-k
            if 0<=q<.4: dy+=26*np.exp(-q*11)*np.cos(q*34);a+=-2.6*np.exp(-q*10)*np.sin(q*36)
        q=t-s.k2-.10
        if q>0: i=int(t*30);dy+=(2.6,-2.2,1.8,-2.8)[i%4];a+=(.16,-.18,.12,-.14)[i%4]
        return a,dy
    def anim(s,t):
        a,dy=s.pose(t);s.on=t>s.k2+.10;src=s.src if s.on else s.off;M=cv2.getRotationMatrix2D(U(345,1086),a,1);M[1,2]+=dy;yb=U(0,1070)[1];k=s.L;Q=np.array([[1,k,-k*yb],[-.05*k,1-.10*k,.10*k*yb+.05*k*U(345,0)[0]],[0,0,1]]);M=(np.vstack([M,[0,0,1]])@Q)[:2];M[0,2]+=230*s.L;s.MM=M;kb=float(ss(.0,.05,abs(k)));base=s.src if kb<.01 else (s.bg if kb>.99 else cv2.addWeighted(s.bg,kb,s.src,1-kb,0));im=blend(base if kb>=.01 or s.on else s.bgo,cv2.warpAffine(src,M,(SW,CH),flags=cv2.INTER_CUBIC),cv2.warpAffine(s.obj,M,(SW,CH)));
        # soft contact shadow
        s.mw=cv2.warpAffine(s.obj,M,(SW,CH))
        if s.on: h=M@np.array([*U(*s.hd),1]);k=min(1,(t-s.k2-.1)/.12);add_sprite(im,glow(430,(110,190,225),2.2),h[0],h[1],.95*k);add_sprite(im,glow(150,(200,240,255),1.6),h[0],h[1],.9*k)
        return sweep(im,t,.1,1.2,s.mw,.55)
    def over(s,im,t):
        q0=t-s.k2-.05
        if q0>0:
            X,Y=s.cam.pt(610,1010,.35)
            for t0,vx,vy,r in s.sm:
                q=q0-t0*.8
                if 0<q<1: add_sprite(im,glow(int((r*(.4+1.5*q))//12*12+12),(120,140,135),1.4),X+vx*q*1.3-30,Y+vy*q*1.4,.42*np.sin(np.pi*min(1,q)))
        return im
    def name(s,im,t,a=1.): m=s.m;s.m=s.mw;Scene.name(s,im,t,a);s.m=m
# ---------------------------------------------------------------- 12 charpai
class Charpai(Scene):
    n='charpai';nmcol=((255,245,235),(255,195,150));dustcol=(255,220,190);dn=0;big=0;dy=10;A=60;z=(1.02,1.12);behind=False;ny=318
    def prep(s):
        d=cv2.resize(cv2.imread('dep/charpai.png',-1).astype(np.float32)/65535,(SW,SH));d=np.concatenate([np.zeros((PAD,SW),np.float32),d]);y=np.arange(CH)[:,None];k=((d<.045)&(y<U(0,612)[1])).astype(np.uint8)*255;k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((7,7)));lum=cv2.cvtColor(s.src,cv2.COLOR_BGR2GRAY);s.sk=cv2.GaussianBlur(cv2.erode(k,np.ones((9,9))),(0,0),4)
        top=s.src[:int(U(0,585)[1])];s.sky=cv2.copyMakeBorder(top,300,700,400,400,cv2.BORDER_REFLECT_101);g=np.random.default_rng(7);s.tw=[(g.uniform(20,700),g.uniform(-60,560),g.uniform(0,6.3),g.uniform(3,9),g.uniform(3,8)) for _ in range(70)];s.lm=U(58,752)
    def anim(s,t):
        M=cv2.getRotationMatrix2D((400+SW/2,300+1300),-4.2*t,1.06);M[0,2]-=400;M[1,2]-=300;w=cv2.warpAffine(s.sky,M,(SW,CH),flags=cv2.INTER_LINEAR);a=blend(s.src,w,s.sk);add_sprite(a,glow(260,(25,95,175),2),*s.lm,.35+.14*np.sin(t*17)+.10*np.sin(t*27));return a
    def over(s,im,t):
        for x,y,ph,r,v in s.tw:
            g=max(0,np.sin(ph+t*v))**3
            if g>.05: X,Y=s.cam.pt(x,y,0.);add_sprite(im,glow(r*1.9,(255,245,230),1.3),X,Y,g)
        for t0,(x,y),(dx,dyy) in((.35,(960,640),(-560,190)),(s.W['तारों']+.02,(120,640),(820,150))):
            q=(t-t0)/.5
            if 0<q<1:
                hx,hy=x+dx*q,y+dyy*q
                for k in range(26): f=k/26;add_sprite(im,glow(3+7*(1-f),(255,250,240),1.2),hx-dx*.30*f*min(1,q*3),hy-dyy*.30*f*min(1,q*3),(1-f)**1.6*np.sin(np.pi*min(1,q*1.05))**.5)
                add_sprite(im,glow(34,(230,215,190),2),hx,hy,.9)
        return im
# ---------------------------------------------------------------- 13 roof
class Roof(Scene):
    n='roof';dustcol=(110,200,255);dn=40;dy=0;A=74;z=(1.13,1.02);dv=(10,-10)
    def __init__(s):
        s.src,s.D,s.m=load('roof');s.dur=SC['roof']['dur'];s.cam=Cam(s.D,.45,540,1150);s.dust=Dust(40,s.dustcol,77,v=s.dv,big=8);s.W={w[0]:w[1] for w in SC['roof']['words']}
        x0,y0=map(int,U(566,535));x1,y1=map(int,U(718,812));s.wb=(x0,y0,x1,y1);s.gy,s.gx=np.mgrid[y0:y1,x0:x1].astype(np.float32);s.wt=np.clip((s.gy-U(0,556)[1])/230,0,1)*np.clip((U(0,806)[1]-s.gy)/30,0,1)*np.clip((s.gx-x0)/40,0,1)
        # the sun spot, kites and birds
        s.ki=[(92,498,34,(40,60,190),0),(352,520,24,(150,90,40),1.2),(262,545,16,(40,130,220),2.1),(470,540,17,(90,50,150),3.2),(640,480,20,(60,130,60),4.1)]
        g=np.random.default_rng(3);s.bd=[(g.uniform(-160,40),g.uniform(0,150),g.uniform(0,6)) for _ in range(9)]
    def anim(s,t):
        a=s.src.copy();x0,y0,x1,y1=s.wb;a[y0:y1,x0:x1]=cv2.remap(s.src,s.gx+s.wt*13*np.sin(t*3.1+s.gx/80+s.gy/170),s.gy+s.wt*5*np.sin(t*2.6+s.gx/60),cv2.INTER_LINEAR);add_sprite(a,glow(620,(40,110,190),2.1),*U(194,470),.34+.05*np.sin(t*2));add_sprite(a,glow(170,(30,90,170),2),*U(674,960),.35+.10*np.sin(t*18));return a
    def over(s,im,t):
        for x,y,r,c,ph in s.ki:
            X,Y=s.cam.pt(x+12*np.sin(t*1.3+ph),y+9*np.sin(t*1.9+ph*2),0.);an=.35*np.sin(t*2.2+ph);R=lambda px,py:(int((X+px*np.cos(an)-py*np.sin(an))*8),int((Y+px*np.sin(an)+py*np.cos(an))*8))
            P=[]
            for k in range(26): f=k/25;P.append((int((X+f*(60-x*.25)+34*np.sin(f*3+t+ph)*f)*8),int((Y+r+f*f*420)*8)))
            cv2.polylines(im,[np.int32(P)],False,(70,110,165),1,cv2.LINE_AA,3);cv2.fillPoly(im,[np.int32([R(0,-r*1.15),R(r,0),R(0,r*1.15),R(-r,0)])],c,cv2.LINE_AA,3);cv2.fillPoly(im,[np.int32([R(0,-r*1.15),R(r,0),R(0,r*1.15)])],tuple(int(v*.72) for v in c),cv2.LINE_AA,3);cv2.fillPoly(im,[np.int32([R(0,r*1.05),R(r*.34,r*1.6),R(-r*.34,r*1.6)])],c,cv2.LINE_AA,3)
        for bx,by,ph in s.bd:
            X=210+bx*.7+t*52;Y=800+by*.35-t*12;f=np.sin(t*13+ph);w=11
            cv2.polylines(im,[np.int32([(X*8-w*8,(Y-7*f)*8),(X*8-w*3,(Y-1)*8),(X*8,Y*8),(X*8+w*3,(Y-1)*8),(X*8+w*8,(Y-7*f)*8)])],False,(30,45,80),3,cv2.LINE_AA,3)
        return im
    def frame(s,t):
        im=warp(s.anim(t),s.cam.maps(zoom=s.z[0]+(s.z[1]-s.z[0])*ss(0,1,t/s.dur*.5+.0)*2 if 0 else s.z[0]+(s.z[1]-s.z[0])*eo(t/s.dur),px=s.A*(2*t/s.dur-1),py=0,dy=0,rot=0,dz=0));im=s.over(im,t);s.dust.draw(im,t)
        if t<.24: im=cv2.convertScaleAbs(im,alpha=1+.5*(1-t/.24),beta=26*(1-t/.24))
        w=s.W;g=.50*ss(w['पुराना']-.1,w['पुराना']+.5,t);b=1-g*np.clip(1.25-np.arange(H)/760.,0,1)**.8;c=1-(1-b)[:,None]*np.array([.30,1.22,.86]);im=cv2.multiply(im,np.repeat((c.clip(0,1)*255).astype(np.uint8)[:,None],W,1),scale=1/255)
        q=eo((t-w['पुराना']+.1)/.4);put(im,spr('e0'),540,330+(1-q)*26,q,.94+.06*q)
        q=eo((t-w['स्टॉक']+.08)/.3);put(im,spr('e1'),540,505+(1-q)*20,q)
        tq=w['यादें'];q=eo((t-tq+.08)/.32);put(im,spr('e2'),540,650+(1-q)*22,q,.9+.1*q)
        q=eo((t-tq-.30)/.35);put(im,spr('q'),540,1010+(1-q)*20,q);return im
ALL=dict(slate=Slate,phone=Phone,antenna=Antenna,cassette=Cassette,surahi=Surahi,lantern=Lantern,fan=Fan,marbles=Marbles,radio=Radio,trunk=Trunk,scooter=Scooter,charpai=Charpai,roof=Roof)
