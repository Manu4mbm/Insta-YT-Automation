#!/bin/bash
# render.sh : full base render, one file per 150-frame part
for a in $(seq 0 150 1349); do b=$((a+150)); [ $b -gt 1350 ] && b=1350; o=scenes/p_$(printf %04d $a).mp4; [ -f $o ] && continue
./relief out/tl.txt 1080 1920 $a $b 1 data/paths.bin - 2>out/r_$a.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 9 -pix_fmt yuv444p scenes/tmp_$a.mp4 && mv scenes/tmp_$a.mp4 $o; done; echo done > out/render.done
