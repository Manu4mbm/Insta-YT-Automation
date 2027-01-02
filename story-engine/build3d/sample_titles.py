import subprocess,sys
D='/home/claude/samandar/titles'
T=[('kailasa','k_grade.png','कैसे बना?','ऊपर से नीचे','बना मंदिर!','कैलाश मंदिर, एलोरा','#ffcf4a','50% 50%'),
   ('faisla','story.png','एक फ़ैसला','ख़ाली काग़ज़,','शर्तें आप लिखिए','जोधपुर, अगस्त 1947','#ffcf4a','50% 50%'),
   ('shaadi','shaadi.png','100 साल पहले','1926 में शादी','का खर्च कितना?','भाग 5','#ffb13d','50% 50%')]
for n,im,tag,a,b,sub,c,pos in T:
    open(n+'.html','w').write(f'''<!DOCTYPE html><meta charset=utf8><style>
@font-face{{font-family:R;src:url(file://{D}/rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}}@font-face{{font-family:R;src:url(file://{D}/rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}}
@font-face{{font-family:M;font-weight:700;src:url(file://{D}/mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}}@font-face{{font-family:M;font-weight:700;src:url(file://{D}/mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:#000}}
img{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;object-position:{pos}}}
.g{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,8,20,.72) 0,rgba(6,8,20,.35) 24%,rgba(0,0,0,0) 40%,rgba(0,0,0,0) 78%,rgba(4,4,10,.66) 100%)}}
.h{{position:absolute;top:150px;width:1080px;text-align:center;font-family:R;font-size:148px;line-height:1.16;color:#fff;text-shadow:0 8px 30px rgba(0,0,0,.75)}}.h b{{font-weight:400;color:{c}}}
.k{{position:absolute;bottom:250px;width:1080px;text-align:center;font-family:M;font-weight:700;font-size:50px;color:#fff;text-shadow:0 4px 16px rgba(0,0,0,.9)}}
.k span{{background:{c};color:#1a1005;text-shadow:none;padding:6px 26px 2px;border-radius:12px;margin-right:22px}}
</style><body><img src="file:///home/claude/look/{im}"><div class=g></div><div class=h>{a}<br><b>{b}</b></div><div class=k><span>{tag}</span>{sub}</div>''')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--window-size=1080,1920','--virtual-time-budget=5000',f'--screenshot={n}_f.png',f'file:///home/claude/look/{n}.html'],capture_output=True)
