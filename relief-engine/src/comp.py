# overlay titles, labels, captions on the base render. usage: comp.py out.mp4 | comp.py still f1,f2,..
import sys,json,math,subprocess,cv2,numpy as np,pyproj,glob
W,H=1080,1920;P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
ll=lambda lo,la:tuple(v/1e5 for v in P(lo,la))
L=open('out/tl.txt').read().split('\n');K=L[0].split();T=[dict(zip(K,map(float,l.split()))) for l in L[1:] if l]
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
    st=c[0][1]-.06;en=(caps[i+1][0][1]-.06) if i+1<len(caps) else 44.75
    CS.append((st,min(en,c[-1][2]+.55),[w[1] for w in c]))
HEAD=[('title',-1,3.25,300),('B',4.25,10.35,262),('C',11.05,20.35,262),('C2',20.75,22.35,262),('D',22.75,26.5,262),('D2',26.75,28.3,262),('E',28.95,33.95,262),('F',35.0,38.2,262),('F2',38.5,42.7,285)]
SRC=[('src1',5,10.35),('src2',12.3,22.3),('src3',22.9,28.3),('src4',30.4,34.0),('src5',35.4,42.6)]
GEO=[('delhi',(77.21,28.61),.05,5.3,10.2,-58),('jaipur',(75.79,26.91),.05,5.6,10.2,-58),('lucknow',(80.95,26.85),.05,5.9,10.2,-58),('patna',(85.14,25.6),.05,6.2,10.2,-58),
 ('cold',(85.5,34.2),1.6,14.9,20.35,-10),('warm',(77.6,22.2),.2,15.6,20.5,0),
 ('sindhu',(71.6,31.6),.05,23.6,28.1,0),('ganga',(81.6,26.6),.05,24.35,28.1,-52),('brahma',(92.4,26.6),.05,24.95,28.1,-56)]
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
def draw(im,f):
    t=f/30;d=T[f]
    for n,g,z,a,b,dy in GEO:
        o=fade(t,a,b)
        if o>0:
            x,y,_=proj(d,(*ll(*g),z));w=sp(n)[0].shape[1]/2+18
            if n in('delhi','jaipur','lucknow','patna','ganga','brahma'): pin(im,x,y,o)
            cen(im,n,min(W-w,max(w,x)),y+dy,o,.6+.4*back((t-a)/.35))
    o=fade(t,31.7,34.1)
    if o>0:
        a=proj(d,(-1.6,4.15,-.40));b=(a[0]+150,a[1]+235);k=e((t-31.7)/.35);line(im,a,(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k),o);cen(im,'soil',min(W-225,b[0]),b[1]+30,o)
    o=fade(t,38.9,42.6)
    if o>0: a=proj(d,(-1.6,-.9,-.95));b=(min(W-185,a[0]-10),a[1]+190);line(im,a,b,o,(225,215,235));cen(im,'plate',b[0],b[1]+26,o)
    o=fade(t,35.2,42.7)
    if o>0:
        x,y,_=proj(d,(*ll(83.3,28.85),2.1));cen(im,'him',x-14,y-92,o)
    o=fade(t,36.0,42.5)
    if o>0:
        for i,(lo,la) in enumerate(((81.0,30.1),(87.2,27.95),(90.2,28.0))):
            x,y,_=proj(d,(*ll(lo,la),2.1));ph=((t*1.1+i*.33)%1);arrow(im,x-(24 if i==0 else 0),y-30-70*ph,o*math.sin(math.pi*ph),.9)
    for n,a,b,y in HEAD:
        o=fade(t,a,b,.22,.22)
        if n=='title' and t<.4: o=1
        if o>0: cen(im,n,W/2,y,o,1 if n=='title' and t<1 else .9+.1*back((t-a)/.35))
    if t>44.72: cen(im,'title',W/2,300,e((t-44.72)/.24))
    for n,a,b in SRC:
        o=fade(t,a,b)*.95
        if o>0: cen(im,n,W/2,1568,o)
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
    parts=sorted(glob.glob('scenes/p_*.mp4'));open('scenes/l.txt','w').write(''.join(f"file '{p.split('/')[1]}'\n" for p in parts))
    rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','scenes/l.txt','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','audio/final.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','18M','-bufsize','30M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','45',sys.argv[1]],stdin=subprocess.PIPE)
    f=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        wr.stdin.write(draw(np.frombuffer(b,np.uint8).reshape(H,W,3).copy(),f).tobytes());f+=1
    wr.stdin.close();wr.wait();print(f,'frames')
