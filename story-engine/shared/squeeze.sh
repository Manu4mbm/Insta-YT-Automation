#!/bin/sh
# squeeze.sh in.mp4 out.mp4 14000k : two-pass encode to a size the platforms accept, sound copied
A="-c:v libx264 -preset fast -b:v $3 -maxrate 26000k -bufsize 30000k -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile /tmp/$(basename $2 .mp4)"
ffmpeg -v error -y -i "$1" $A -pass 1 -an -f null /dev/null && ffmpeg -v error -y -i "$1" $A -pass 2 -c:a copy -movflags +faststart "$2"
