#!/bin/bash
# render.sh : every 3D shot of the long film, one file each (skips finished ones)
python3 src/tl.py >/dev/null
python3 -c "
import sys;sys.path.insert(0,'src')
from tl import M3
ST=dict(a1=4,a2=4,c1=3,c4=3,c5=4,c7=4,c10=4,d2=4,d5=5,m1=5,m2=5,b2=6)
for x in M3: print(x[0],x[1],x[3]-x[2],ST.get(x[0],10))" > out/list
while read n G c S; do [ -f scenes/$n.mp4 ] && continue
DIR=$G STEP=$S ./long3 out/tl_$n.txt 1920 1080 0 $c 1 none - 2>out/r_$n.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 11 -colorspace bt709 -color_primaries bt709 -color_trc bt709 scenes/tmp_$n.mp4 && mv scenes/tmp_$n.mp4 scenes/$n.mp4; echo $n $(date +%T)
done < out/list
echo finished
