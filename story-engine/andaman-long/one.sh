#!/bin/bash
# one.sh shot... : render just these shots
for n in "$@"; do [ -f scenes/$n.mp4 ] && continue
set -- $(grep "^$n " out/list); G=$2; c=$3; S=$4
DIR=$G STEP=$S ./long3 out/tl_$n.txt 1920 1080 0 $c 1 none - 2>out/r_$n.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 11 -colorspace bt709 -color_primaries bt709 -color_trc bt709 scenes/tmp_$n.mp4 && mv scenes/tmp_$n.mp4 scenes/$n.mp4; echo $n $(date +%T); done
