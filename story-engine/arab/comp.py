# overlay titles, labels, captions on the base render. usage: comp.py out.mp4 | comp.py still f1,f2,..
import sys,json,math,subprocess,cv2,numpy as np,pyproj,glob
W,H=1080,1920;PA=pyproj.Proj(proj='laea',lat_0=4,lon_0=78,ellps='WGS84');PB=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
import os;sys.path.insert(0,'src')
from tl import FR,m,B as TB,NF,DUR,hat
from geo import pa
T=[None]*NF;WH=[None]*NF
for n,_,a,b in FR:
    L=open(f'out/tl_{n}.txt').read().split('\n');K=L[0].split()
    for k,l in enumerate([l for l in L[1:] if l]): T[a+k]=dict(zip(K,map(float,l.split())));WH[a+k]=n
SP={}
def sp(n):
    if n not in SP:
        a=cv2.imread(f'titles/s/{n}.png',-1);ys=np.nonzero(a[...,3].max(1))[0];xs=np.nonzero(a[...,3].max(0))[0];a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].astype(np.float32);al=a[...,3:]/255;SP[n]=(a[...,:3]*al,al,xs[0],ys[0])
    return SP[n]
def put(im,c,al,x,y,o=1.,s=1.):
    if o<=.003: return
    if abs(s-1)>.004: c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR);al=cv2.resize(al,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR)[...,None]
    h,w=c.shape[:2];x=int(round(x));y=int(round(y));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    r=im[y0:y1,x0:x1].astype(np.float32);cc=c[y0-y:y1-y,x0-x:x1-x];aa=al[y0-y:y1-y,x0-x:x1-x]
    im[y0:y1,x0:x1]=np.clip(r*(1-aa*o)+cc*o+.5,0,255).astype(np.uint8)
def cen(im,n,cx,cy,o=1,s=1):
    c,a,_,_=sp(n);put(im,c,a,cx-c.shape[1]*s/2,cy-c.shape[0]*s/2,o,s)
def proj(d,p):
    o=np.array([d['cx'],d['cy'],d['cz']]);t=np.array([d['tx'],d['ty'],d['tz']]);F=t-o;F/=np.linalg.norm(F);R=np.cross(F,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,F);r=np.array(p)-o;z=r@F;tf=math.tan(math.radians(d['fov']/2))
    return ((r@R)/z/(tf*W/H)-d['shx'])*.5*W+.5*W,.5*H-((r@U)/z/tf-d['shy'])*.5*H,z
e=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
back=lambda x:(lambda x:1+2.2*(x-1)**3+1.2*(x-1)**2)(max(0,min(1,x)))
def fade(t,a,b,i=.28,o=.25): return e((t-a)/i)*e((b-t)/o)
caps=json.load(open('audio/caps.json'));CS=[]
for i,c in enumerate(caps):
    st=c[0][1]-.06;en=(caps[i+1][0][1]-.06) if i+1<len(caps) else DUR-.25
    CS.append((st,min(en,c[-1][2]+.55),[w[1] for w in c]))
SL,LK,S3,IN,RF,EN=(TB[k] for k in ('slope','lak','sea3','ind','rift','end'))
HEAD=[('title',-1,m(4.2),300),('A',m(4.45),m(7.75),285),('B',m(9.75),SL-.05,262),('C',m(15.9),LK-.05,262),('D',m(19.6),S3-.05,262),('E',m(26.0),m(29.3),262),('E2',m(29.45),IN-.05,262),('F',m(32.5),RF-.05,262),('G',m(40.6),EN-.05,262),('H',m(47.4),DUR-.75,262)]
SRC=[('src1',m(4.45),LK-.1),('src2',S3+.2,IN-.1),('src3',IN+.3,EN-.1)]
def P3(d,lo,la,up=0,r=0,h=None): x,y=pa(lo,la);z=(hat(lo,la,r) if h is None else h)-d['sea'];return (x,y,max(0,z)*d['ex']+up)
import json as _j
RIFT=[np.array(f['geometry']['coordinates']) for f in _j.load(open('out/pb.json'))['features'] if f['properties'].get('Name')=='SO-IN' or f['properties'].get('Name')=='IN-SO']
RIFT=[r for r in RIFT if r[-1][1]<0][0];_d=np.r_[0,np.cumsum(np.hypot(*np.diff(RIFT,axis=0).T))];_q=np.linspace(0,_d[-1],700);RIFT=np.stack([np.interp(_q,_d,RIFT[:,0]),np.interp(_q,_d,RIFT[:,1])],1);RZ=[hat(a,b,2) if b>-3.5 else -3.5 for a,b in RIFT]
def pin(im,x,y,o):
    if o<=0 or not(16<x<W-16 and 16<y<H-16): return
    ov=im[max(0,int(y)-14):int(y)+14,max(0,int(x)-14):int(x)+14].copy();c=(int(x)-max(0,int(x)-14),int(y)-max(0,int(y)-14))
    cv2.circle(ov,c,10,(40,18,6),-1,cv2.LINE_AA);cv2.circle(ov,c,7,(60,201,255),-1,cv2.LINE_AA);r=im[max(0,int(y)-14):int(y)+14,max(0,int(x)-14):int(x)+14];r[:]=cv2.addWeighted(ov,o,r,1-o,0)
def line(im,a,b,o,col=(150,215,255)):
    x0,y0=int(min(a[0],b[0]))-6,int(min(a[1],b[1]))-6;x1,y1=int(max(a[0],b[0]))+6,int(max(a[1],b[1]))+6;x0,y0=max(0,x0),max(0,y0);r=im[y0:y1,x0:x1];ov=r.copy();q=lambda p:(int((p[0]-x0)*8),int((p[1]-y0)*8))
    cv2.line(ov,q(a),q(b),(30,14,6),8,cv2.LINE_AA,3);cv2.line(ov,q(a),q(b),col,4,cv2.LINE_AA,3);r[:]=cv2.addWeighted(ov,o,r,1-o,0)
def arrow(im,x,y,o,s=1.):
    if o<=0 or not(80<y<H-80 and 60<x<W-60): return
    p=np.array([[0,-46],[40,2],[16,2],[16,44],[-16,44],[-16,2],[-40,2]],np.float32)*s;R=70;x,y=int(x),int(y);r=im[y-R:y+R,x-R:x+R];ov=r.copy();q=((p+R)*8).astype(np.int32)
    cv2.polylines(ov,[q],True,(30,14,6),9,cv2.LINE_AA,3);cv2.fillPoly(ov,[q],(74,207,255),cv2.LINE_AA,3);r[:]=cv2.addWeighted(ov,o,r,1-o,0)
def lab_(im,d,n,p,t,a,b,dy=0,dx=0,ymax=9999):
    o=fade(t,a,b)
    if o<=0: return
    x,y,_=proj(d,p);w=sp(n)[0].shape[1]/2+18;cen(im,n,min(W-w,max(w,x+dx)),min(ymax,y+dy),o,.6+.4*back((t-a)/.35))
SCR=(np.concatenate([np.full(300,1.),np.linspace(1,0,260)])**1.3)[:,None,None].astype(np.float32)
def scrim(im,o):
    r=im[:560].astype(np.float32);im[:560]=(r*(1-SCR*.50*o)+np.array([44,22,6],np.float32)*SCR*.22*o).clip(0,255).astype(np.uint8)
def dash(im,A,B,k,o,col=(90,225,255),n=24,w=9,arc=0):
    ov=im.copy();P=lambda u:(A[0]+(B[0]-A[0])*u,A[1]+(B[1]-A[1])*u-arc*4*u*(1-u))
    for c,ww in (((24,14,8),w+8),(col,w)):
        for i in range(n):
            if i%2 or i/n>k: continue
            p0,p1=[tuple(int(q*8) for q in P(v)) for v in (i/n,min(k,(i+1)/n))];cv2.line(ov,p0,p1,c,ww,cv2.LINE_AA,3)
    im[:]=cv2.addWeighted(ov,o,im,1-o,0)
def head_(im,p,dx,dy,o,col=(90,225,255),s=1.):
    u=np.array([dx,dy],float);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);q=np.array([p+u*26*s,p-u*16*s+v*24*s,p-u*16*s-v*24*s]);ov=im.copy();cv2.polylines(ov,[(q*8).astype(np.int32)],True,(24,14,8),9,cv2.LINE_AA,3);cv2.fillPoly(ov,[(q*8).astype(np.int32)],col,cv2.LINE_AA,3);im[:]=cv2.addWeighted(ov,o,im,1-o,0)
def draw(im,f):
    scrim(im,1.)
    t=f/30;d=T[f];w=WH[f];A3=np.array
    if w in '23':
        M=proj(d,P3(d,72.82,18.95,.04));o=fade(t,TB['shelf']+.25,m(18.9));pin(im,M[0],M[1],o)
        if o>0: cen(im,'mum',min(W-140,M[0]+40),M[1]-58,o)
    if w=='2':
        a=m(5.0);E_=proj(d,P3(d,69.98,18.95,.03,h=-.08));o=fade(t,a,m(13.9))
        if o>0:
            k=e((t-a)/.9);dash(im,M[:2],E_[:2],k,o)
            if k>.97: head_(im,A3(E_[:2]),E_[0]-M[0],E_[1]-M[1],o)
            cen(im,'km',(M[0]+E_[0])/2,(M[1]+E_[1])/2+70,fade(t,a+.45,m(13.9)),.6+.4*back((t-a-.45)/.35))
    if w=='3':
        a=m(17.0);o=fade(t,a,LK)
        if o>0:
            x,y=pa(69.3,18.6);A_=proj(d,(x,y,(-.12-d['sea'])*d['ex']));B_=proj(d,(x,y,max(0,-3.15-d['sea'])*d['ex']));k=e((t-a)/.7);line(im,A_[:2],(A_[0]+(B_[0]-A_[0])*k,A_[1]+(B_[1]-A_[1])*k),o,(90,225,255))
            if k>.95: head_(im,A3(B_[:2]),0,1,o,s=.9);head_(im,A3(A_[:2]),0,-1,o,s=.9)
            cen(im,'km3',A_[0]+190,(A_[1]+B_[1])/2,fade(t,a+.35,LK),.6+.4*back((t-a-.35)/.35))
    if w=='4': lab_(im,d,'lak',P3(d,72.64,11.2,.05,20),t,m(19.5),S3,-60)
    if w=='5':
        lab_(im,d,'wad',P3(d,70.08,15.55,.03,20),t,m(27.3),IN,-50);lab_(im,d,'ram',P3(d,69.0,17.16,.03,20),t,m(30.45),IN,-60)
    if w=='6': lab_(im,d,'sin',P3(d,68.6,27.0,.05,3),t,IN+.25,m(32.6),0,150);lab_(im,d,'fan',P3(d,65.9,18.6,.05,3),t,m(34.6),m(38.1),0,0,1215)
    if w=='7':
        a=m(39.9);g=e((t-a)/1.0);P_=[]
        for (lo,la),z in zip(RIFT,RZ):
            x,y=pa(lo,la);q=proj(d,(x,y,max(0,z-d['sea'])*d['ex']*.75))
            if q[2]>.5 and -200<q[0]<W+200 and -200<q[1]<H+200: P_.append(q[:2])
        if g>0 and len(P_)>3:
            n=max(2,int(len(P_)*g));Q=(A3(P_[-n:])*8).astype(np.int32).reshape(-1,1,2);L_=np.zeros((H//2,W//2,3),np.float32);cv2.polylines(L_,[Q//2],False,(20,70,255),16,cv2.LINE_AA,3);L_=cv2.GaussianBlur(L_,(0,0),13)*1.5;cv2.polylines(L_,[Q//2],False,(60,150,255),5,cv2.LINE_AA,3);L_=cv2.GaussianBlur(L_,(0,0),1.1);cv2.polylines(L_,[Q//2],False,(190,240,255),2,cv2.LINE_AA,3)
            pu=.82+.18*math.sin(t*7);im[:]=np.clip(im+cv2.resize(L_,(W,H))*pu,0,255).astype(np.uint8)
        o=fade(t,m(43.2),EN);s_=18*math.sin(t*5)
        if o>0: cen(im,'bh',W*.76+s_,H*.52,o,.6+.4*back((t-m(43.2))/.35))
        o=fade(t,m(44.0),EN)
        if o>0: cen(im,'af',W*.22-s_,H*.52,o,.6+.4*back((t-m(44.0))/.35))
    if w=='8':
        b=DUR-.75;M=proj(d,P3(d,72.82,18.95,.04));o=fade(t,EN+.2,b);pin(im,M[0],M[1],o)
        for n,g,a,ar,dy,dx in (('lk2',(72.64,10.7),m(49.7),0,-112,-170),('dub',(56.4,25.0),m(50.5),150,-58,60)):
            o=fade(t,a,b)
            if o>0:
                q=proj(d,P3(d,*g,.05,6));dash(im,M[:2],q[:2],e((t-a)/.55),o,(90,225,255),22,8,ar);pin(im,min(W-20,max(20,q[0])),q[1],o);w_=sp(n)[0].shape[1]/2+16;cen(im,n,min(W-w_,max(w_,q[0]+dx)),q[1]+dy,o,.6+.4*back((t-a)/.35))
        o=fade(t,EN+.2,b);pin(im,M[0],M[1],o)
        if o>0: cen(im,'mum',min(W-130,M[0]+20),M[1]-56,o)
    for a in (TB['shelf'],SL,LK,S3,IN,RF,EN):
        if 0<=t-a<.12: im[:]=cv2.convertScaleAbs(im,alpha=1+(.06 if a==IN else .24)*(1-(t-a)/.12))
    for n,a,b,y in HEAD:
        o=fade(t,a,b,.22,.22)
        if n=='title' and t<.4: o=1
        if o>0: cen(im,n,W/2,y,o,1 if n=='title' and t<1 else .9+.1*back((t-a)/.35))
    if t>DUR-.45: cen(im,'title',W/2,300,e((t-DUR+.45)/.3))
    for n,a,b in SRC:
        o=fade(t,a,b)*.95
        if o>0: cen(im,n,W/2,1560,o)
    cen(im,'disc',W/2,1612,.85)
    for i,(a,b,ws) in enumerate(CS):
        if a<=t<b:
            k=max([j for j,w in enumerate(ws) if w-.05<=t] or [0]);o=min(1,(t-a)/.08+.35);c,al,_,_=sp(f'cap{i}_{k}');s=.88+.12*back((t-a)/.18);put(im,c,al,W/2-c.shape[1]*s/2,1432-c.shape[0]*s/2,o,s)
    return im
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in map(int,sys.argv[2].split(',')):
            im=cv2.imread(f'out/f_{f:05d}.ppm');cv2.imwrite(f'out/c_{f:05d}.jpg',draw(im,f),[1,93])
        sys.exit()
    parts=[f'scenes/s_{x[0]}.mp4' if os.path.exists(f'scenes/s_{x[0]}.mp4') else f'scenes/{x[0]}.mp4' for x in FR];open('scenes/l.txt','w').write(''.join(f"file '{p.split('/')[1]}'\n" for p in parts))
    rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','scenes/l.txt','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','audio/final.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','18M','-bufsize','30M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{DUR:.4f}',sys.argv[1]],stdin=subprocess.PIPE)
    f=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        wr.stdin.write(draw(np.frombuffer(b,np.uint8).reshape(H,W,3).copy(),f).tobytes());f+=1
    wr.stdin.close();wr.wait();print(f,'frames')
