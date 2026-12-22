# prev.sh step cols f0 f1
cd /home/claude/amer/src && python3 shots.py; cd .. && rm -rf prev && mkdir prev && ./rt bin/ bin/shots.f32 ${5:-270} ${6:-480} 3 ${3:-0} ${4:-2000} $1 prev/p 2>&1 | grep bake; cd prev && python3 - $2 <<'P'
import glob,sys;from PIL import Image,ImageDraw
fs=sorted(glob.glob('*.ppm'));c=int(sys.argv[1]);W=min(270,1980//c);ims=[Image.open(f) for f in fs];h=int(W*ims[0].size[1]/ims[0].size[0]);ims=[i.resize((W,h)) for i in ims];r=-(-len(ims)//c)
s=Image.new('RGB',(W*c,h*r))
for i,im in enumerate(ims): ImageDraw.Draw(im).text((4,4),f"{int(fs[i][1:6])/30:.1f}",fill=(255,255,255));s.paste(im,((i%c)*W,(i//c)*h))
s.save('../out/prev.jpg',quality=90)
P
