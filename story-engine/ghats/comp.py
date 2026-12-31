# overlay titles, labels, captions on the base render. usage: comp.py out.mp4 | comp.py still f1,f2,..
import sys,json,math,subprocess,cv2,numpy as np,pyproj,glob
W,H=1080,1920;P=pyproj.Proj(proj='lcc',lat_1=9,lat_2=21,lat_0=15.2,lon_0=76.6,ellps='WGS84')
ll=lambda lo,la:tuple(v/5e4 for v in P(lo,la))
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
    st=c[0][1]-.06;en=(caps[i+1][0][1]-.06) if i+1<len(caps) else 47.35
    CS.append((st,min(en,c[-1][2]+.55),[w[1] for w in c]))
HEAD=[('title',-1,3.45,300),('A',4.6,10.9,262),('B',11.5,20.15,262),('C0',20.4,22.35,262),('C',22.6,25.25,262),('D',25.55,28.6,262),('E',28.95,35.1,262),('F',35.35,38.4,275),('G',39.5,42.95,262),('H',43.75,46.95,262)]
SRC=[('src1',4.6,10.9),('src2',11.5,20.15),('src3',21.9,28.6),('src4',28.95,38.4),('src1',39.5,42.95)]
GEO=[('arab',(70.9,13.6),.05,4.3,7.6,0),('tat',(73.55,15.6),.25,22.9,25.3,-6),('dec',(76.9,16.6),.35,25.7,28.5,0),
 ('god',(77.3,19.0),.4,31.5,38.2,-58),('kri',(77.0,16.35),.4,32.35,38.2,-58),('kav',(77.6,12.35),.4,33.0,38.2,-50),
 ('wet',(73.35,16.9),.3,45.3,47.1,-40),('drys',(77.1,16.4),.4,46.2,47.1,-10)]
SRCP=[(73.53,19.93),(73.66,17.92),(75.49,12.39)]
CR=[(77.35,8.35),(77.2,9),(77.1,10),(76.75,10.5),(76.5,11.3),(75.7,12),(75.15,13),(74.75,14),(74.25,15),(73.95,16),(73.75,17),(73.6,18),(73.6,19),(73.75,20),(73.95,20.9)]
Hx=np.fromfile('data/hs.f32',np.float32).reshape(4100,3500)
def hz(lo,la): x,y=ll(lo,la);return float(Hx[int((y+20.5)*100),int((x+17.5)*100)])
def gauge(im,x,yb,hh,o,wd=74,col=(255,196,92)):
    # a rain gauge standing on the map: glass tube, water, bright rim
    x=int(x);yb=int(yb);hm=int(max(hh)+34);y0=max(0,yb-hm-24);x0,x1=x-wd,x+wd;y1=min(H,yb+30)
    if x0<0 or x1>W: return
    r=im[y0:y1,x0:x1];ov=r.copy();w2=wd//2;c=wd;b=yb-y0;h=int(hh[0])
    cv2.ellipse(ov,(c,b),(w2+10,16),0,0,360,(30,20,10),-1,cv2.LINE_AA)
    cv2.rectangle(ov,(c-w2,b-h),(c+w2,b),col,-1,cv2.LINE_AA)
    for k in range(w2*2): ov[max(0,b-h):b,c-w2+k]=np.clip(np.array(col,np.float32)*(.62+.55*math.sin(math.pi*(k+3)/(w2*2+6)))+(26 if 8<k<18 else 0),0,255)
    cv2.ellipse(ov,(c,b),(w2,11),0,0,180,tuple(int(v*.7) for v in col),-1,cv2.LINE_AA);cv2.ellipse(ov,(c,b-h),(w2,11),0,0,360,tuple(int(min(255,v*1.12+20)) for v in col),-1,cv2.LINE_AA)
    r[:]=cv2.addWeighted(ov,o*.93,r,1-o*.93,0)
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
    # the wall traced along its crest
    o=fade(t,6.5,10.6)
    if o>0:
        k=e((t-6.5)/2.0)*(len(CR)-1);q=[]
        for i in range(int(k*10)+1):
            u=i/10;a=min(len(CR)-2,int(u));v=u-a;lo=CR[a][0]*(1-v)+CR[a+1][0]*v;la=CR[a][1]*(1-v)+CR[a+1][1]*v;x,y,z=proj(d,(*ll(lo,la),1.05));q.append((x,y))
        if len(q)>1:
            ov=im.copy();pt=[np.round(np.array(q)*8).astype(np.int32)]
            cv2.polylines(ov,pt,False,(20,24,60),18,cv2.LINE_AA,3);cv2.polylines(ov,pt,False,(74,207,255),10,cv2.LINE_AA,3);im[:]=cv2.addWeighted(ov,o,im,1-o,0)
        o2=fade(t,7.3,10.6)
        x,y,_=proj(d,(*ll(74.6,14.4),1.05));cen(im,'km',x+70,y-92,o2,.6+.4*back((t-7.3)/.35))
    # one district, two rain gauges
    for g,n,v,a,hh,cc,off in (((73.66,17.92),'mah','mahv',12.2,500,(255,190,84),0),((74.78,17.63),'man','manv',16.75,46,(150,205,245),0)):
        o=fade(t,a,20.2)
        if o>0:
            x,y,_=proj(d,(*ll(*g),hz(*g)*d['ex']));gr=e((t-(14.0 if n=='mah' else 18.7))/(1.5 if n=='mah' else .5))
            pin(im,x,y,o);h0=max(6,hh*gr)
            if gr>0 or n=='mah': gauge(im,x,y,(h0,hh),o)
            cen(im,n,min(W-190,max(190,x)),y+62,o,.6+.4*back((t-a)/.35))
            if gr>.05: cen(im,v,min(W-250,max(262,x+(0 if n=='mah' else 0))),y-h0-78,o*min(1,gr*3))
    for g,a in zip(SRCP,(31.3,32.2,32.9)):
        o=fade(t,a,38.2)
        if o>0:
            x,y,_=proj(d,(*ll(*g),hz(*g)*d['ex']));r=16+10*math.sin(t*5);ov=im.copy();cv2.circle(ov,(int(x),int(y)),int(r)+10,(74,207,255),5,cv2.LINE_AA);im[:]=cv2.addWeighted(ov,o,im,1-o,0);pin(im,x,y,o)
    for n,g,z,a,b,dy in GEO:
        o=fade(t,a,b)
        if o>0:
            x,y,_=proj(d,(*ll(*g),z));w=sp(n)[0].shape[1]/2+18;cen(im,n,min(W-w,max(w,x)),y+dy,o,.6+.4*back((t-a)/.35))
    for n,a,b,y in HEAD:
        o=fade(t,a,b,.22,.22)
        if n=='title' and t<.4: o=1
        if o>0: cen(im,n,W/2,y,o,1 if n=='title' and t<1 else .9+.1*back((t-a)/.35))
    if t>47.25: cen(im,'title',W/2,300,e((t-47.25)/.24))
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
    parts=sorted(glob.glob('scenes/p_*.mp4'));open('scenes/l.txt','w').write(''.join(f"file '{p.split('/')[1]}'\n" for p in parts))
    rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','scenes/l.txt','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','audio/final.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','18M','-bufsize','30M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','47.6',sys.argv[1]],stdin=subprocess.PIPE)
    f=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        wr.stdin.write(draw(np.frombuffer(b,np.uint8).reshape(H,W,3).copy(),f).tobytes());f+=1
    wr.stdin.close();wr.wait();print(f,'frames')
