import sys,os,subprocess;sys.path.insert(0,'src')
from scenes2 import *
TT={n:(a,b) for n,a,b in TL}
for n in sys.argv[1:]:
    a,b=TT[n];S=ALL[n](a,b);f0,f1=round(a*30),round(b*30);tmp=f'out/seg/{n}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','18','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-threads','1',tmp],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(cv2.cvtColor(S.frame(f/30-a),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close();assert p.wait()==0;os.replace(tmp,f'out/seg/{n}.mp4');print(n,f1-f0,flush=True)
