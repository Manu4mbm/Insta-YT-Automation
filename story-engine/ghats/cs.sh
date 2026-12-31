# cs.sh frames : full-size stills with overlays
rm -f out/f_*.ppm; ./relief out/tl.txt 1080 1920 0 0 1 data/paths.bin out/f_ $1 2>&1 | awk '{s+=$2;n++}END{print n" frames, avg "s/n" s"}'
python3 src/comp.py still $1
python3 -c "
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'out/c_{int(i):05d}.jpg'),(540,960),interpolation=cv2.INTER_AREA) for i in '$1'.split(',')]
n=(len(I)+1)//2
while len(I)<2*n: I.append(I[0]*0)
cv2.imwrite('out/sheet.jpg',np.vstack([np.hstack(I[:n]),np.hstack(I[n:])]),[1,88])"
