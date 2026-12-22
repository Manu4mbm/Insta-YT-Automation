cd /home/claude/amer; mkdir -p scenes
for s in "a 0 75" "b 75 150" "c 150 450" "d 450 675" "e 675 900" "f 900 1176"; do set -- $s
 [ -s scenes/$1.mp4 ] && continue
 ./rt bin/ bin/shots.f32 1080 1920 6 $2 $3 1 - 2>>render.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset ultrafast -crf 9 -pix_fmt yuv444p scenes/$1.tmp.mp4 && mv scenes/$1.tmp.mp4 scenes/$1.mp4; echo "scene $1 done $(date +%T)" >> render.log
done; echo ALLDONE >> render.log
