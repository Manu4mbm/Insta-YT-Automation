# overlay titles, labels, captions on the base render. usage: comp.py out.mp4 | comp.py still f1,f2,..
import sys,json,math,subprocess,cv2,numpy as np,pyproj,glob
W,H=1080,1920;PA=pyproj.Proj(proj='laea',lat_0=4,lon_0=78,ellps='WGS84');PB=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
import os;sys.path.insert(0,'src')
from tl import FR,m,T as TT,I as HIT,NF,DUR
T=[None]*NF;WH=[None]*NF
for n,dr,_,a,b in FR:
    L=open(f'out/tl_{n}.txt').read().split('\n');K=L[0].split()
    for k,l in enumerate([l for l in L[1:] if l]): T[a+k]=dict(zip(K,map(float,l.split())));WH[a+k]=n
pa=lambda lo,la:tuple(v/2.5e5 for v in PA(lo,la));pb=lambda lo,la:tuple(v/1e5 for v in PB(lo,la))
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
HEAD=[('title',-1,3.25,300),('A',3.62,5.75,275),('B',7.2,14.6,262),('C',15.0,17.35,262),('D',17.75,21.0,262),('D2',21.2,TT['pl']-.05,262),('E',25.35,27.4,262),('E2',27.65,31.35,262),('F',31.65,35.05,262),('G',36.0,38.3,275),('H',38.55,40.45,262),('I',40.85,DUR-.55,262)]
SRC=[('src1',7.2,17.35),('src2',17.75,24.85),('src3',25.35,35.05),('src1',36.0,40.45)]
TRI=cv2.imread('trilo.png');TRI=cv2.resize(TRI[0:720,260:980],(400,400),interpolation=cv2.INTER_AREA)
YY,XX=np.mgrid[0:400,0:400];TA=np.clip(196-np.hypot(XX-199.5,YY-199.5),0,1)[...,None]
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
def lab_(im,d,n,p,t,a,b,dy=0,dx=0):
    o=fade(t,a,b)
    if o<=0: return
    x,y,_=proj(d,p);w=sp(n)[0].shape[1]/2+18;cen(im,n,min(W-w,max(w,x+dx)),y+dy,o,.6+.4*back((t-a)/.35))
SCR=(np.concatenate([np.full(300,1.),np.linspace(1,0,260)])**1.3)[:,None,None].astype(np.float32)
def scrim(im,o):
    r=im[:560].astype(np.float32);im[:560]=(r*(1-SCR*.50*o)+np.array([44,22,6],np.float32)*SCR*.22*o).clip(0,255).astype(np.uint8)
def draw(im,f):
    scrim(im,1.)
    t=f/30;d=T[f];w=WH[f];O=(d['ox']*.01,d['oy']*.01)
    if w=='A1':
        a,b=8.0,14.45;lab_(im,d,'asia',(*pa(99,25.5),.1),t,a-.6,b)
        q=pa(79,19);lab_(im,d,'ind',(q[0]+O[0],q[1]+O[1],.1),t,a-.4,b,78)
        o=fade(t,10.0,b)
        if o>0:
            u=pa(77.0,36.6);A=proj(d,(u[0]+O[0]*.0+.0,u[1]-2.4,0));B=proj(d,(u[0]+O[0],u[1]+O[1]+.45,0));k=e((t-10.0)/.9);n=22;ov=im.copy()
            for i in range(n):
                if i%2 or i/n>k: continue
                p0,p1=[(int((B[0]+(A[0]-B[0])*v)*8),int((B[1]+(A[1]-B[1])*v)*8)) for v in (i/n,min(k,(i+1)/n))]
                cv2.line(ov,p0,p1,(24,14,8),17,cv2.LINE_AA,3);cv2.line(ov,p0,p1,(90,225,255),9,cv2.LINE_AA,3)
            for (x,y,_),g in ((A,1),(B,-1)):
                if g==1 and k<.98: continue
                h=np.array([[0,-30],[26,14],[-26,14]],np.float32)*(1 if g==1 else -1)+(x,y);cv2.polylines(ov,[(h*8).astype(np.int32)],True,(24,14,8),9,cv2.LINE_AA,3);cv2.fillPoly(ov,[(h*8).astype(np.int32)],(90,225,255),cv2.LINE_AA,3)
            im[:]=cv2.addWeighted(ov,o,im,1-o,0);cen(im,'km',(A[0]+B[0])/2+10,(A[1]+B[1])/2-4,fade(t,10.55,b),.6+.4*back((t-10.55)/.35))
    if w=='A2': lab_(im,d,'him',(*pa(84.5,28.3),1.7),t,TT['his']+.05,TT['his']+.95,-30)
    if w=='E':
        lab_(im,d,'eve',(-.14,.59,max(.05,(8.73-d['sea'])*.36)),t,18.35,TT['pl']-.05,-74)
        o=fade(t,22.55,TT['pl']+.2,.2,.05)
        if o>0:
            s_=.55+.45*back((t-22.55)/.4);cx,cy=735,1085;a_=proj(d,(-.14,.59,max(.05,(8.73-d['sea'])*.36)));line(im,(a_[0]+14,a_[1]+16),(cx-70,cy-190*s_),o,(120,215,255))
            r=int(200*s_);t_=cv2.resize(TRI,(2*r,2*r),interpolation=cv2.INTER_AREA).astype(np.float32);al=cv2.resize(TA.astype(np.float32),(2*r,2*r))[...,None]
            ov=im.copy();cv2.circle(ov,(cx,cy),r+12,(30,16,8),-1,cv2.LINE_AA);cv2.circle(ov,(cx,cy),r+7,(120,215,255),-1,cv2.LINE_AA);R_=ov[cy-r:cy+r,cx-r:cx+r];R_[:]=(R_*(1-al)+np.clip(t_*1.25,0,255)*al).astype(np.uint8);im[:]=cv2.addWeighted(ov,o,im,1-o,0)
            cen(im,'tri',cx-10,cy+r+8,o,s_);cen(im,'chi',cx-10,cy+r+58,o)
    if w=='B':
        lab_(im,d,'gan',(*pb(81.8,26.4),.12),t,TT['pl']+.1,26.75,-46);lab_(im,d,'mai',(*pb(81.5,26.6),.1),t,27.7,31.3,0)
        for n,g,a in(('lko',(80.95,26.85),31.75),('pat',(85.14,25.6),32.25)):
            o=fade(t,a,35.0)
            if o>0: x,y,_=proj(d,(*pb(*g),.06));pin(im,x,y,o);lab_(im,d,n,(*pb(*g),.06),t,a,35.0,-54)
    if w=='C' and t<HIT+.35 and t>=HIT-.02: im[:]=cv2.convertScaleAbs(im,alpha=1+.55*(1-(t-HIT)/.35),beta=70*(1-(t-HIT)/.35))
    for a,_,_ in ((TT['his'],0,0),(TT['ev'],0,0),(TT['pl'],0,0),(TT['hit'],0,0)):
        if 0<=t-a<.12: im[:]=cv2.convertScaleAbs(im,alpha=1+.35*(1-(t-a)/.12))
    for n,a,b,y in HEAD:
        o=fade(t,a,b,.22,.22)
        if n=='title' and t<.4: o=1
        if o>0: cen(im,n,W/2,y,o,1 if n=='title' and t<1 else .9+.1*back((t-a)/.35))
    if t>DUR-.35: cen(im,'title',W/2,300,e((t-DUR+.35)/.24))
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
    parts=[f'scenes/{n}.mp4' for n,*_ in FR];open('scenes/l.txt','w').write(''.join(f"file '{p.split('/')[1]}'\n" for p in parts))
    rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','scenes/l.txt','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','audio/final.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','18M','-bufsize','30M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{DUR:.4f}',sys.argv[1]],stdin=subprocess.PIPE)
    f=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        wr.stdin.write(draw(np.frombuffer(b,np.uint8).reshape(H,W,3).copy(),f).tobytes());f+=1
    wr.stdin.close();wr.wait();print(f,'frames')
