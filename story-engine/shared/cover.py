"""python3 cover.py <project> <img> <fx> <fy> <zoom> <title-top-px> 'line1|size|colour' 'line2|size|colour' ...   (fx,fy in the 720x1280 picture) -> out/cover.jpg"""
import sys,os,subprocess,re,cv2
P,im,fx,fy,z,ty=sys.argv[1:7];fx,fy,z,ty=map(float,(fx,fy,z,ty));os.chdir(P);sys.path.insert(0,'src')
f=[x for x in os.listdir('hi') if x.startswith(im+'.')][0];a=cv2.imread('hi/'+f);s=a.shape[1]/720.;w=720/z*s;h=w*1920/1080
x0=min(max(0,fx*s-w/2),a.shape[1]-w);y0=min(max(0,fy*s-h/2),a.shape[0]-h);c=a[int(y0):int(y0+h),int(x0):int(x0+w)];cv2.imwrite('titles/cbg.png',cv2.resize(c,(1080,1920),interpolation=cv2.INTER_CUBIC))
css=re.search(r"CSS='''(.*?)'''",open('titles/mk.py').read(),re.S).group(1);L=''.join('<div class=t style="font-size:{1}px;color:{2};line-height:1.16">{0}</div>'.format(*l.split('|')) for l in sys.argv[7:])
G=f'<div style="position:absolute;left:0;top:0;width:1080px;height:{int(ty)+620}px;background:linear-gradient(rgba(12,6,10,.62),rgba(12,6,10,.46) 55%,rgba(12,6,10,0))"></div>' if ty<700 else f'<div style="position:absolute;left:0;top:{int(ty)-200}px;width:1080px;height:{2120-int(ty)}px;background:linear-gradient(rgba(12,6,10,0),rgba(12,6,10,.62) 32%,rgba(12,6,10,.80))"></div>'
open('titles/cv.html','w').write('<html>'+css+f'<body style="height:1920px;background:url(cbg.png);position:relative">{G}<div style="position:absolute;top:{int(ty)}px;left:0;width:1080px;text-align:center">{L}</div></body></html>')
subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--window-size=1080,1920','--virtual-time-budget=4000','--screenshot=titles/cv.png',f'file://{os.getcwd()}/titles/cv.html'],capture_output=True)
cv2.imwrite('out/cover.jpg',cv2.imread('titles/cv.png')[:1920],[1,93]);print('ok')
