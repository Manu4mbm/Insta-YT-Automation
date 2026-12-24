import sys,os,subprocess;sys.path.insert(0,'src')
from scenes import *
for n in sys.argv[1:]:
    S=ALL[n]();N=round(S.dur*30);tmp=f'out/seg/{n}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-threads','1',tmp],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(cv2.cvtColor(S.frame(i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close();assert p.wait()==0;os.replace(tmp,f'out/seg/{n}.mp4');print(n,N,flush=True)
