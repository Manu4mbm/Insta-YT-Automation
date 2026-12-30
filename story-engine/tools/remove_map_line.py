import cv2,numpy as np,subprocess,sys
V='/mnt/user-data/uploads/BrahmaputraDocumentary_1.mp4'
F="scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=limited:flags=accurate_rnd+full_chroma_int,format=yuv420p"
W,H=1920,1080; S=W*H*3//2
P=np.array([(465,436.3),(465,433),(462,431),(460,427),(466,422),(467,418),(464,416),(467,412),(471,411),(475,408),(474,407.5),(468,406.7),(467,405),(472,402),(471,400),(468,399),(470,396),(475,392),(479,389.5),(484,388),(489,388),(495,389.5),(504,390.6),(511,392)],np.float32)
Q=np.array([(478,377),(485,380.5),(481,385),(476,388),(471,391),(467,393),(462,396),(459,400),(458.5,406),(457,413),(454,420),(451.5,426),(450.5,431),(456,434),(464,439),(471,439),(472,437)],np.float32)
sift=cv2.SIFT_create(6000,contrastThreshold=0.01); bf=cv2.BFMatcher()
ref=cv2.cvtColor(cv2.imread('w_1_37.png'),cv2.COLOR_BGR2GRAY)
m=np.zeros_like(ref); m[340:560,380:760]=255
k0,d0=sift.detectAndCompute(ref,m)
def H_to(g,guess,ylim):
    mm=np.zeros_like(g); x,y=guess; mm[max(0,int(y)-130):int(y)+190,max(0,int(x)-150):int(x)+330]=255
    if ylim[0]: mm[:ylim[0]]=0
    mm[ylim[1]:]=0
    k,d=sift.detectAndCompute(g,mm)
    if d is None or len(k)<20: return None,0
    q=[a for a,b in bf.knnMatch(d0,d,k=2) if a.distance<.78*b.distance]
    if len(q)<15: return None,len(q)
    M,i=cv2.findHomography(np.float32([k0[a.queryIdx].pt for a in q]),np.float32([k[a.trainIdx].pt for a in q]),cv2.RANSAC,1.5)
    return M,int(i.sum()) if i is not None else 0
def read(f0,f1):
    r=subprocess.Popen(['ffmpeg','-v','error','-ss',str(max(0,f0-.5)/30),'-i',V,'-frames:v',str(f1-f0),'-vf',F,'-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=S)
    while True:
        b=r.stdout.read(S)
        if len(b)<S: break
        yield np.frombuffer(b,np.uint8)
def run(name,f0,f1,seed,guess0,band):
    G=[b[:W*H].reshape(H,W).copy() for b in read(f0,f1)]; N=len(G); T=[None]*N
    for rng in(range(seed-f0,N),range(seed-f0-1,-1,-1)):
        guess=guess0; miss=0
        for i in rng:
            yl=band(i+f0); M,c=H_to(G[i],guess,yl)
            if M is not None and c>=12:
                p=cv2.perspectiveTransform(P[None],M)[0]; q=cv2.perspectiveTransform(Q[None],M)[0]
                if np.hypot(*(p.mean(0)-guess))<25+6*miss: T[i]=(p,q); guess=tuple(p.mean(0)); miss=0; continue
            miss+=1
    ok=[i for i in range(N) if T[i]]; print(name,N,'locked',len(ok),'range',ok[0]+f0,ok[-1]+f0)
    gaps=[i+f0 for i in range(ok[0],ok[-1]) if not T[i]]; print('  gaps inside',len(gaps),gaps[:8])
    A=np.array([np.r_[T[i][0],T[i][1]] for i in ok]); full=np.zeros((N,)+A.shape[1:])
    for a_ in range(A.shape[1]):
        for b_ in range(2): full[:,a_,b_]=np.interp(np.arange(N),ok,A[:,a_,b_])
    for side,idx in((-1,ok[:8]),(1,ok[-8:])):
        v=(A[ok.index(idx[-1])]-A[ok.index(idx[0])])/(idx[-1]-idx[0]); e=idx[0] if side<0 else idx[-1]
        for i in (range(0,e) if side<0 else range(e+1,N)):
            if abs(i-e)<=20: full[i]=A[ok.index(e)]+v*(i-e)
            else: full[i]=np.nan
    # light smoothing against jitter
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-qp','0','-preset','ultrafast','-color_range','tv','-colorspace','bt709',f'{name}.mkv'],stdin=subprocess.PIPE)
    d=0
    for i,b in enumerate(read(f0,f1)):
        a=b.copy(); n=i+f0
        if not np.isnan(full[i]).any(): fixf(a,full[i][:len(P)].astype(np.float32),full[i][len(P):].astype(np.float32),band(n)); d+=1
        w.stdin.write(a.tobytes())
    w.stdin.close(); w.wait(); print('  fixed frames',d)
def fixf(a,p,q_,yl):
    Y=a[:W*H].reshape(H,W); U=a[W*H:W*H*5//4].reshape(H//2,W//2); Vv=a[W*H*5//4:].reshape(H//2,W//2)
    def draw(pts,t):
        g=np.zeros((H,W),np.uint8); cv2.polylines(g,[np.int32(np.round(pts*8))],False,255,t,cv2.LINE_8,3); return g
    th=cv2.morphologyEx(Y,cv2.MORPH_TOPHAT,np.ones((5,5),np.uint8))
    sc=np.linalg.norm(p[0]-p[-1])/np.linalg.norm(P[0]-P[-1]); z=((draw(p,5 if sc>1.05 else 3)>0)&(th>4)).astype(np.uint8)*255
    k=cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))|draw(p,1)
    k[draw(q_,3)>0]=0; k[:yl[0]]=0; k[yl[1]:]=0
    if len(yl)>2: k[yl[2]:yl[3]]=0
    yy=slice(max(0,int(p[:,1].min())-20)//2*2,(int(p[:,1].max())+20)//2*2); xx=slice(max(0,int(p[:,0].min())-20)//2*2,(int(p[:,0].max())+20)//2*2)
    Y[yy,xx]=cv2.inpaint(Y[yy,xx].copy(),k[yy,xx],2,cv2.INPAINT_TELEA)
    kh=(cv2.resize(k,(W//2,H//2),interpolation=cv2.INTER_AREA)>90).astype(np.uint8)*255
    ys,xs=slice(yy.start//2,yy.stop//2),slice(xx.start//2,xx.stop//2)
    for C in(U,Vv): C[ys,xs]=cv2.inpaint(C[ys,xs].copy(),kh[ys,xs],2,cv2.INPAINT_TELEA)
if __name__=='__main__':
    J={'segA':(0,200,135,(640,375),lambda n:(374,1080) if n<186 else (0,1080)),
       'segB':(1030,1300,1110,(478,405),lambda n:(0,1080)),
       'segC':(5925,6410,6030,(570,325),lambda n:(0,1080) if n<6154 else (0,1080,335,339))}
    for k in sys.argv[1:]: run(k,*J[k])
