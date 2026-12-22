cd /home/claude/jaipur/src; for s in "$@"; do ../sheet.sh $s 270 480 3 7 0 18 36 60 90 125 $([ $s = s7 ] && echo 165 || echo 146); done; cd ../out; python3 - "$@" <<'P'
import sys;from PIL import Image
w=sys.argv[1:];s=Image.new('RGB',(1890,480*len(w)));[s.paste(Image.open(f'{x}.jpg'),(0,480*k)) for k,x in enumerate(w)];s.save('A.jpg',quality=92)
P
