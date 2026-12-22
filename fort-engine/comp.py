import subprocess,numpy as np,cv2,sys
W,H,FPS,N=1080,1920,30,1176
# name,start,end,fadein,fadeout
OV=[('hook',-1,2.42,.01,.25),('code',2.95,4.85,.25,.2),('e1',5.45,8.0,.25,.22),('e2',8.2,11.1,.25,.22),('e3',11.3,14.85,.25,.2),
('t1',15.35,17.75,.25,.2),('t2',18.6,19.95,.2,.2),('t3',20.35,21.45,.2,.15),('t4',21.6,22.42,.18,.12),('name',22.9,27.4,.5,.5),('cta',31.25,39.3,.4,.2)]
im={}
for o in OV:
    a=cv2.imread(f'titles/{o[0]}.png',cv2.IMREAD_UNCHANGED);ys,xs=np.where(a[...,3]>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    c=a[y0:y1,x0:x1];rgb=cv2.cvtColor(c[...,:3],cv2.COLOR_BGR2RGB);im[o[0]]=(x0,y0,rgb,c[...,3])
def put(f,k,op,dy):
    x0,y0,rgb,al=im[k];y0=y0+dy;h=rgb.shape[0]
    if y0+h>H: h=H-y0
    al=cv2.convertScaleAbs(al[:h],alpha=op);A=cv2.merge([al,al,al]);r=f[y0:y0+h,x0:x0+rgb.shape[1]]
    fg=cv2.multiply(rgb[:h],A,scale=1/255.);bg=cv2.multiply(r,255-A,scale=1/255.);cv2.add(fg,bg,dst=r)
def titles(f,t):
    for k,a,b,fi,fo in OV:
        if a<=t<b:
            u=min(1,(t-a)/fi);v=min(1,(b-t)/fo);u=u*u*(3-2*u);op=min(u,v)
            if op>0: put(f,k,float(op),int(round((1-u)*22)))
open('scenes/list.txt','w').write(''.join(f"file '{c}.mp4'\n" for c in 'abcdef'))
rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','scenes/list.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','audio/mix.wav','-c:v','libx264','-preset','medium','-crf','17','-maxrate','22M','-bufsize','30M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
first=None
for i in range(N):
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: print('short',i);break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy();titles(f,i/FPS)
    if first is None: first=f.copy()
    k=i-(N-11)
    if k>=0:
        u=(k+1)/11;u=u*u*(3-2*u);x=int(W*u)
        f[:,:x]=first[:,:x]
        if 0<x<W:
            f[:,max(0,x-3):x+3]=255;g=f[:,max(0,x-28):min(W,x+28)];g[:]=cv2.add(g,np.full_like(g,38))
    wr.stdin.write(f.tobytes())
wr.stdin.close();wr.wait();print('ok',i+1)
