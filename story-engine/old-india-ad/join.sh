set -e; cd /home/claude/purana
for n in slate phone antenna cassette surahi lantern fan marbles radio trunk scooter charpai roof; do echo "file '$PWD/out/seg/$n.mp4'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i audio/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 36.6 out/purana-bharat.mp4
