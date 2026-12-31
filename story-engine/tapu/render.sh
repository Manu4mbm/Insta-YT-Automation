#!/bin/bash
# render.sh : one file per scene
python3 - <<'P' > out/list
import sys;sys.path.insert(0,'src')
from tl import FR
for n,d,_,a,b in FR: print(n,d,b-a)
P
while read n d c; do [ -f scenes/$n.mp4 ] && continue
B=./drift; [ $n = E ] && B=./ever; DIR=$d $B out/tl_$n.txt 1080 1920 0 $c 1 paths.bin - 2>out/r_$n.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 9 -pix_fmt yuv444p scenes/tmp_$n.mp4 && mv scenes/tmp_$n.mp4 scenes/$n.mp4; done < out/list; ls -la scenes
