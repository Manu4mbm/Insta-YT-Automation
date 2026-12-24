import sys,subprocess;sys.path.insert(0,'src')
from scenes import TL
import os
out=sys.argv[1];open('out/list.txt','w').write(''.join(f"file '{os.getcwd()}/out/seg/{n}.mp4'\n" for n,_,_ in TL))
subprocess.run(f'ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i audio/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t {TL[-1][2]} {out}',shell=True,check=True)
print(subprocess.run(f'ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -show_entries format=duration,size -of default=nk=1 {out}',shell=True,capture_output=True,text=True).stdout.split(),'expected',round(TL[-1][2]*30))
