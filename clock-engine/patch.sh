cd /home/claude/jaipur
until grep -q ALLDONE render.log; do sleep 5; done
for q in "s1 64 108" "s2 10 52" "s3 8 48"; do set -- $q
 ./rt bin/ $1 1080 1920 4 $2 $3 1 - 2>>render.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset ultrafast -crf 8 -pix_fmt yuv444p scenes/$1.ptmp.mp4 && mv scenes/$1.ptmp.mp4 scenes/$1_patch_$2.mp4; echo "patch $1 done $(date +%T)" >> render.log
done; echo PATCHDONE >> render.log
