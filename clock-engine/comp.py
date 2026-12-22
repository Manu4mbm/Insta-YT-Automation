import subprocess,numpy as np,cv2,sys;sys.path.insert(0,'src')
from tl import *
W,H=1080,1920;N=sum(NF.values());OUT=sys.argv[1]
GO={};o=0
for q in ['f2','f3','f4','f5','f6','f7','s8']: GO[q]=o+1;o+=NF[q]+2
# monument names: file, in, out (on the beat)
OV=[('hawa',5.0,8.05),('jantar',12.5,14.60),('palace',18.125,20.70),('albert',24.375,26.95),('nahar',30.625,33.20),('jal',36.875,39.45),('amer',43.125,45.40)]
im={}
for k,_,_ in OV:
    a=cv2.imread(f'titles/{k}.png',cv2.IMREAD_UNCHANGED);ys,xs=np.where(a[...,3]>2);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;c=a[y0:y1,x0:x1];im[k]=(x0,y0,cv2.cvtColor(c[...,:3],cv2.COLOR_BGR2RGB),c[...,3])
def title(f,t):
    for k,a,b in OV:
        if not a<=t<b: continue
        x0,y0,rgb,al=im[k];h,w=al.shape;u=min(1,(t-a)/.62);v=min(1,(b-t)/.28);x=np.arange(w,dtype=np.float32)/w
        e=u*u*(3-2*u);m=np.clip((e*1.35-x)/.30,0,1);m=m*m*(3-2*m)*v           # left-to-right reveal
        A=(al.astype(np.float32)*m[None]).astype(np.uint8);dy=int(round((1-e)*10));gl=np.exp(-((x-(e*1.35-.15))/.07)**2)*(1 if u<1 else 0)*.9
        c=np.minimum(rgb.astype(np.float32)*(1+gl[None,:,None]),255).astype(np.uint8);A3=cv2.merge([A,A,A]);r=f[y0+dy:y0+dy+h,x0:x0+w]
        cv2.add(cv2.multiply(c,A3,scale=1/255.),cv2.multiply(r,255-A3,scale=1/255.),dst=r)
import glob
PT={}
for p in glob.glob('scenes/*_patch_*.mp4'):
    n,s0=p.split('/')[-1][:-4].split('_patch_');PT[n]=(int(s0),p)
def rawsrc(a,cnt,tag):
    p=subprocess.Popen(['ffmpeg','-v','error']+a+['-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);c=0
    while c<cnt:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: print('short',tag,c);break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3).copy();c+=1
    p.stdout.close();p.wait()
def src(n):
    if n in GO: a=['-i','scenes/gm.mp4','-vf',f'trim=start_frame={GO[n]}:end_frame={GO[n]+NF[n]},setpts=PTS-STARTPTS']
    else: a=['-i',f'scenes/{n}.mp4']
    pat=None
    if n in PT:
        s0,p=PT[n];cn=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','));pat=(s0,s0+cn,rawsrc(['-i',p],cn,p))
    for c,f in enumerate(rawsrc(a,NF[n],n)):
        if pat and pat[0]<=c<pat[1]: f=next(pat[2])
        yield f
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','audio/mix.wav','-c:v','libx264','-preset','medium','-crf','18','-maxrate','13M','-bufsize','20M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
i=0;first=None
for n,_,_ in CUT:
    for f in src(n):
        if first is None: first=f.copy()
        title(f,i/FPS);k=i-(N-7)
        if k>=0:   # dissolve through the zoom into the opening sun, so the reel loops
            u=(k+1)/7;z=1+.35*(1-u);M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]);f=cv2.addWeighted(cv2.warpAffine(first,M,(W,H)),u,f,1-u,0)
        wr.stdin.write(f.tobytes());i+=1
wr.stdin.close();wr.wait();print('frames',i,'of',N)
