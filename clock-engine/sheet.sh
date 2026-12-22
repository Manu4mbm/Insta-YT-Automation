# sheet.sh scene W H spp cols frames...  -> out/sheet.jpg
cd /home/claude/jaipur; S=$1;W=$2;H=$3;P=$4;C=$5;shift 5;rm -f out/$S-*.ppm
for f in "$@";do ./rt bin/ $S $W $H $P $f $((f+1)) 1 out/$S- 2>&1 | grep -E "^f" ;done | awk '{a+=$3;b+=$5;c+=$7;n++}END{printf "avg trace %.2f filt %.2f post %.2f\n",a/n,b/n,c/n}'
python3 - $S $C <<'P'
import sys,glob;from PIL import Image,ImageDraw
fs=sorted(glob.glob(f'out/{sys.argv[1]}-*.ppm'));ims=[Image.open(f) for f in fs];c=int(sys.argv[2]);w,h=ims[0].size;r=-(-len(ims)//c);s=Image.new('RGB',(w*c,h*r))
for i,(f,im) in enumerate(zip(fs,ims)): ImageDraw.Draw(im).text((5,5),f[-9:-4],fill=(255,255,255));s.paste(im,((i%c)*w,(i//c)*h))
s.save(f'out/{sys.argv[1]}.jpg',quality=93)
P
