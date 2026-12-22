cd /home/claude/jaipur; mkdir -p scenes
for s in s1 s2 s3 s4 s5 s6 s7 gm; do [ -s scenes/$s.mp4 ] && continue
 ./rt bin/ $s 1080 1920 4 0 99999 1 - 2>>render.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset ultrafast -crf 8 -pix_fmt yuv444p scenes/$s.tmp.mp4 && mv scenes/$s.tmp.mp4 scenes/$s.mp4; echo "scene $s done $(date +%T)" >> render.log
done; echo ALLDONE >> render.log
