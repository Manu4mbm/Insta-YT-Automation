#!/bin/bash
# render2.sh : remaining scenes with the fast in-between mode
while read n c; do [ -f scenes/$n.mp4 ] && continue
case $n in 6|7) S=6;; *) S=4;; esac
DIR=S STEP=$S ../andl/long out/tlx_$n.txt 1080 1920 0 $c 1 paths.bin - 2>out/r_$n.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 9 -pix_fmt yuv444p scenes/tmp_$n.mp4 && mv scenes/tmp_$n.mp4 scenes/$n.mp4
done < out/list
echo finished
