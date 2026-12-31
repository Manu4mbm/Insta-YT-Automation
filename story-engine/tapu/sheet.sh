# sheet.sh DIR params W H cols frames out
rm -f out/k_*.ppm; DIR=$1 ./drift $2 $3 $4 0 0 1 paths.bin out/k_ $6 2>&1 | awk '{s+=$2;n++}END{print n" frames, avg "s/n" s"}'
python3 - $5 $6 $7 <<'P'
import cv2,numpy as np,sys
c=int(sys.argv[1]);I=[cv2.imread(f'out/k_{int(i):05d}.ppm') for i in sys.argv[2].split(',')]
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,90])
P
