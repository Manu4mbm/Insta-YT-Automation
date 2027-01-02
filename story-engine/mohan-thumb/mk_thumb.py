import subprocess,cv2,sys
from pathlib import Path
F='''@font-face{font-family:M;font-weight:800;src:url(mukta-latin-ext-800-normal.woff2);unicode-range:U+20A0-20CF}@font-face{font-family:M;font-weight:800;src:url(mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:M;font-weight:800;src:url(mukta-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}'''
def mk(name,rows,extra=''):
    h=f'''<html><meta charset=utf8><style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1920px;height:1080px;position:relative;overflow:hidden;background:#000;font-family:M;font-weight:800}}
img{{position:absolute;left:0;top:0;width:1920px;height:1080px;filter:saturate(1.12) contrast(1.06) brightness(1.10)}}
.g{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(4,6,26,.50),rgba(4,6,26,.10) 52%,transparent 62%)}}
.l{{position:absolute;white-space:nowrap;line-height:1;paint-order:stroke fill}}</style><body><img src=thumb_raw.png><div class=g></div>{rows}{extra}</body></html>'''
    Path(name+'.html').write_text(h);subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--window-size=1920,1240','--virtual-time-budget=4000',f'--screenshot={name}.png',f'file:///home/claude/mohan/{name}.html'],capture_output=True)
    a=cv2.imread(name+'.png')[:1080];cv2.imwrite(name+'.jpg',cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
st=lambda l,t,f,c,w=26:f'left:{l}px;top:{t}px;font-size:{f}px;color:{c};-webkit-text-stroke:{w}px #120404;text-shadow:0 14px 34px rgba(0,0,0,.85)'
d=lambda s,x:f'<div class=l style="{s}">{x}</div>'
tag=lambda l,t,f,x:f'<div class=l style="left:{l}px;top:{t}px;font-size:{f}px;color:#fff;background:#d01212;padding:{int(f*.2)}px {int(f*.28)}px {int(f*.02)}px;transform:rotate(-2.5deg);border-radius:12px;box-shadow:0 12px 34px rgba(0,0,0,.65);border:5px solid #fff">{x}</div>'
if __name__=='__main__':
    mk('t1',d(st(36,60,198,'#ffd21f',28),'₹300 की शादी')+tag(620,352,118,'₹180 क़र्ज़!'))
    mk('t2',d(st(44,40,132,'#fff',22),'100 साल पहले')+d(st(40,182,204,'#ffd21f',27),'₹300 की शादी')+tag(640,440,104,'₹180 क़र्ज़!'))
