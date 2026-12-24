from eng import *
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

def birds(im,t,n=9,seed=3,y0=560,sp=150,col=(38,34,52),box=(-420,500),size=1.):
    g=np.random.default_rng(seed)
    for i in range(n):
        x,y,ph,z=g.uniform(*box),g.uniform(-90,110),g.uniform(0,6.3),g.uniform(.7,1.5);X=x+t*sp*z+180;Y=y0+y-t*14;f=np.sin(t*(11+z*2)+ph);w=17*z*size
        cv2.polylines(im,[np.int32([((X-w)*8,(Y-.62*w*f)*8),((X-w*.4)*8,(Y-.10*w*(1+f))*8),(X*8,Y*8),((X+w*.4)*8,(Y-.10*w*(1+f))*8),((X+w)*8,(Y-.62*w*f)*8)])],False,col,max(2,int(3*z*size)),cv2.LINE_AA,3)
def stamp(im,k,y=400,x=540,sp='st'):
    """a red LOKKATHA stamp lands on cream paper"""
    if k<=0: return
    q=np.clip(k/.13,0,1);sc=lerp(2.3,1.,eo(q));L=np.zeros((270,640,4),np.uint8);L[:,:,:3]=(36,34,196);m=np.zeros((270,640),np.uint8);cv2.rectangle(m,(12,12),(627,257),255,11,cv2.LINE_AA);cv2.rectangle(m,(32,32),(607,237),255,3,cv2.LINE_AA);a=spr(sp)[:,220:860,3];m[25:245]=np.maximum(m[25:245],a)
    g=np.random.default_rng(1).random((68,160)).astype(np.float32);g=cv2.resize(cv2.GaussianBlur(g,(0,0),.8),(640,270));L[:,:,3]=(m*np.clip(.62+(g-.40)*3.2,.45,1)).astype(np.uint8);bg=np.zeros((270,640),np.uint8);cv2.rectangle(bg,(12,12),(627,257),255,-1);P=np.zeros((420,760,4),np.uint8);P[75:345,60:700]=L
    B=np.zeros((420,760,4),np.uint8);B[75:345,60:700,:3]=(200,232,246);B[75:345,60:700,3]=(bg*.93).astype(np.uint8);M=cv2.getRotationMatrix2D((380,210),7,1);put(im,cv2.warpAffine(B,M,(760,420)),x,y,min(1,q*1.5),sc);put(im,cv2.warpAffine(P,M,(760,420)),x,y,min(1,q*1.5),sc)
def pop(im,k,key,y,x=540,rot=0.,s0=.7,over=1.9,wob=0.,dur=.24):
    """title pops in with a small overshoot; wob = decaying wobble in degrees"""
    if k<=0: return
    q=back(k/dur,over);a=spr(key);r=rot+wob*np.sin(k*2*np.pi*1.7)*np.exp(-k*1.2)
    if abs(r)>.05: M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),r,1);a=cv2.warpAffine(a,M,(a.shape[1],a.shape[0]))
    put(im,a,x,y,min(1,q*2),max(.05,s0+(1-s0)*q))
_wc={}
class Wave:
    """cloth in the wind: travelling ripples, stronger away from the fixed edge"""
    def __init__(s,x0,y0,x1,y1,edge='l',amp=8,wl=70,sp=6.):
        (a,b),(c,d)=U(x0,y0),U(x1,y1);s.x0,s.y0,s.x1,s.y1=max(0,int(a)),max(0,int(b)),min(SW,int(c)),min(CH,int(d));yy,xx=np.mgrid[s.y0:s.y1,s.x0:s.x1].astype(np.float32);u=(xx-s.x0)/(s.x1-s.x0);v=(yy-s.y0)/(s.y1-s.y0);e={'l':u,'r':1-u,'t':v,'b':1-v}[edge];w=np.clip(e*1.25,0,1)*np.clip(np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))/.14,0,1);s.w=w*w*(3-2*w);s.ph=(xx if edge in 'lr' else yy)/(wl*K)*2*np.pi*(1 if edge in 'lt' else -1);s.h=edge in 'lr';s.amp=amp;s.sp=sp;s.xx,s.yy=xx,yy
    def __call__(s,im,t):
        d=s.w*s.amp*np.sin(s.ph-s.sp*t);e=s.w*s.amp*.35*np.sin(s.ph*1.7-s.sp*1.3*t);X,Y=(s.xx+e,s.yy+d) if s.h else (s.xx+d,s.yy+e);im[s.y0:s.y1,s.x0:s.x1]=cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
class Flame:
    def __init__(s,ux,uy,r=34,g=150): s.p=Puppet(ux,uy,r,r*1.7,(ux,uy+r*1.2),.3);s.u=(ux,uy);s.g=g
    def __call__(s,a,t):
        f=s.u[0];s.p(a,3*np.sin(t*9+f),2*np.sin(t*13+f),0,1+.07*np.sin(t*19+f),1+.13*np.sin(t*23+f*2));add_sprite(a,glow(s.g*K/1.75*1.6,(25,85,160),2.1),*U(*s.u),.40+.12*np.sin(t*17+f)+.06*np.sin(t*29+f))
class Sdf:
    """one word melts into the next"""
    def __init__(s,ks):
        from scipy.ndimage import distance_transform_edt as D
        s.d=[(lambda a:(D(a)-D(~a)).astype(np.float32))(spr(k)[:,:,3]>127) for k in ks]
    def sprite(s,i,u,c0,c1,edge=(20,14,40)):
        f=s.d[i] if u<=0 or i+1>=len(s.d) else s.d[i]*(1-u)+s.d[i+1]*u-2*np.sin(np.pi*u);al=np.clip(f*.9+.5,0,1);ed=np.clip((f+10)*.35,0,1);h,w=f.shape;y=np.linspace(0,1,h)[:,None,None];face=np.array(c0,float)*(1-y)+np.array(c1,float)*y;A=np.maximum(al,ed*.92);rgb=face*al[...,None]+np.array(edge,float)*(1-al[...,None]);return np.dstack([np.broadcast_to(rgb,(h,w,3)),A*255]).clip(0,255).astype(np.uint8)
class Map:
    e2t=48.59;gold=(77.21,28.61)
    def __init__(s,t0,t1):
        s.t0,s.dur=t0,t1-t0;g=json.load(open('/home/claude/himalaya/data/ne_10m_admin_0_countries_ind.geojson'));f=[x for x in g['features'] if 'India' in (x['properties'].get('ADMIN'),x['properties'].get('NAME'))][0]['geometry'];P=f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']]
        s.pr=lambda lo,la:(540+(np.asarray(lo)-82.6)*np.cos(np.deg2rad(23))*32.4,1003-(np.asarray(la)-22.4)*32.4*1.03)
        s.pts=[np.int32(np.stack(s.pr(*np.array(r[0]).T[:2]),1)*8) for r in P];m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,s.pts,255,cv2.LINE_AA,3);s.m=m;y,x=np.mgrid[0:H,0:W].astype(np.float32)
        bg=np.zeros((H,W,3),np.float32);r=np.hypot((x-540)/900,(y-950)/1150);bg[:]=np.array((78,40,22.));bg*=(1.25-.85*np.clip(r,0,1.2))[...,None];s.bg=bg.clip(0,255).astype(np.uint8)
        n=np.random.default_rng(2);tx=sum(cv2.resize(n.random((k*2,k)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((9,.5),(30,.3),(120,.2)));tx=(tx-tx.mean())/tx.std();u=np.clip((y-250)/1450,0,1)[...,None];fc=(np.array((92,176,244.))*(1-u)+np.array((52,112,214.))*u)*(1+.07*tx[...,None]);s.face=fc.clip(0,255).astype(np.uint8);s.ed=cv2.subtract(cv2.dilate(m,np.ones((5,5))),cv2.erode(m,np.ones((3,3))));s.gl=cv2.GaussianBlur(m,(0,0),26);s.sh=cv2.GaussianBlur(m,(0,0),16)
        s.ct=s.cities() if hasattr(s,'cities') else [(74.80,34.08,.55,-46),(73.31,28.02,.02,-46),(78.57,25.45,.10,-46),(85.14,25.61,.26,-46),(91.74,26.14,.40,-46),(79.09,21.15,.34,-46),(72.83,21.17,.48,48),(78.49,17.39,.62,-46),(80.27,13.08,.70,-46),(76.27,9.93,.80,48),(88.36,22.57,.56,48),(77.21,28.61,-.3,-46)];s.du=Dust(50,(120,200,255),91,v=(5,-14),big=8)
    def frame(s,t):
        im=s.bg.copy();im=cv2.add(im,cv2.merge([cv2.convertScaleAbs(s.gl,alpha=float(q*(.8+.2*np.sin(t*3)))) for q in(.10,.28,.50)]));k=eo(t/.35);dy=int(16);sh=np.roll(s.sh,dy,0);im=blend(im,np.zeros_like(im),cv2.convertScaleAbs(sh,alpha=.55))
        for d in range(14,0,-2): im=blend(im,np.full_like(im,(24,52,104)),np.roll(s.m,d,0)) if d in(14,8,2) else im
        im=blend(im,s.face,s.m);im=blend(im,np.full_like(im,(205,240,255)),s.ed)
        for i,(lo,la,t0,ly) in enumerate(s.ct):
            q=back((t-.12-t0)/.24,2.2)
            if q<=0: continue
            x,y=map(float,s.pr(lo,la));r=13*q;gold=abs(lo-s.gold[0])+abs(la-s.gold[1])<.02;c=(60,215,255) if gold else (255,255,255);p=((t-t0)*1.1)%1;cv2.circle(im,(int(x),int(y)),int(14+34*p),c,2,cv2.LINE_AA) if p<.6 else 0;add_sprite(im,glow(50,(60,120,190),2),x,y,.8);cv2.circle(im,(int(x),int(y)),max(1,int(r)),(30,24,60),-1,cv2.LINE_AA);cv2.circle(im,(int(x),int(y)),max(1,int(r*.68)),c,-1,cv2.LINE_AA);put(im,spr(f'c{i}'),min(max(x,130),950),y+ly,min(1,q),max(.05,q)*(1.08 if gold else .92))
        s.du.draw(im,t);z=1.05-.05*k+.02*t;M=np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]);im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if t<.09: im=cv2.convertScaleAbs(im,alpha=1+.4*(1-t/.09))
        shade(im,120,480,.35);q=eo((t+.02)/.25);put(im,spr('e1'),540,238,q);q=back((t-(s.e2t-s.t0)+.08)/.26,1.9)
        if q>0: put(im,spr('e2'),540,378,min(1,q*2),max(.05,.75+.25*q))
        caption(im,s.t0+t,1580);return im
