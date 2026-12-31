# cs.sh frames : full-size stills with overlays (global frame numbers)
python3 - $1 <<'P'
import sys,subprocess,os;sys.path.insert(0,'src')
from tl import FR
F=[int(x) for x in sys.argv[1].split(',')]
for n,d,_,a,b in FR:
    k=[f for f in F if a<=f<b]
    if not k: continue
    subprocess.run(['./drift',f'out/tl_{n}.txt','1080','1920','0','0','1','paths.bin','out/z_',','.join(str(f-a) for f in k)],env=dict(os.environ,DIR=d),stderr=subprocess.DEVNULL)
    for f in k: os.replace(f'out/z_{f-a:05d}.ppm',f'out/f_{f:05d}.ppm')
P
python3 src/comp.py still $1
python3 -c "
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'out/c_{int(i):05d}.jpg'),(540,960),interpolation=cv2.INTER_AREA) for i in '$1'.split(',')]
n=(len(I)+1)//2
while len(I)<2*n: I.append(I[0]*0)
cv2.imwrite('out/sheet.jpg',np.vstack([np.hstack(I[:n]),np.hstack(I[n:])]),[1,88])"
