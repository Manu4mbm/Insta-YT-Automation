import subprocess,os,json,cv2,numpy as np
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:600;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:600;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;font-weight:700;src:url(mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:700;src:url(mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1080px}.row{width:1080px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}
.t1{font-family:R;font-size:132px;line-height:1.16;color:#fff;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 26px rgba(0,8,24,.85)}
.t2{font-family:R;font-size:142px;line-height:1.2;color:#ffc93c;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 26px rgba(0,8,24,.85)}
.h{font-family:R;font-size:98px;line-height:1.2;color:#fff;text-shadow:0 3px 0 rgba(3,10,24,.5),0 5px 22px rgba(0,8,24,.85);display:flex;align-items:center;gap:26px}
.n{font-family:M;font-weight:700;font-size:54px;line-height:1;width:84px;height:84px;border-radius:50%;background:#ffc93c;color:#0a1a33;display:inline-flex;align-items:center;justify-content:center;text-shadow:none;padding-top:4px}
.s{font-family:M;font-weight:600;font-size:46px;line-height:1.35;color:#ffd977;text-shadow:0 2px 12px rgba(0,8,24,.95),0 1px 3px rgba(0,8,24,.9)}
.big{font-family:R;font-size:150px;line-height:1.12;color:#ffc93c;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 26px rgba(0,8,24,.85)}
.c{font-family:M;font-weight:700;font-size:76px;line-height:1.3;color:#fff;white-space:nowrap;-webkit-text-stroke:12px rgba(4,12,28,.92);paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,8,24,.6)}.c b{color:#ffcf4a;font-weight:700}
.l{font-family:M;font-weight:700;font-size:44px;line-height:1.2;color:#fff;padding:7px 22px 5px;border-radius:14px;background:rgba(6,18,40,.80);border:2px solid rgba(255,255,255,.35)}
.d{font-family:M;font-weight:600;font-size:32px;line-height:1.4;color:#fff;-webkit-text-stroke:7px rgba(4,12,28,.78);paint-order:stroke fill}
</style>'''
def lab(t,bg='rgba(6,18,40,.80)',bd='rgba(255,255,255,.35)',c='#fff',fs=44): return f'<div class=l style="background:{bg};border-color:{bd};color:{c};font-size:{fs}px">{t}</div>'
sec=lambda n,h,s:f'<div class=h><span class=n>{n}</span>{h}</div><div class=s>{s}</div>'
big=lambda h,s:f'<div class=h>{h}</div><div class=s>{s}</div>'
S={'title':(400,'<div class=t1>अगर पश्चिमी घाट</div><div class=t2>ग़ायब हो जाएँ तो?</div>'),
'A':(270,big('बादलों की दीवार','अरब सागर का मानसून यहीं टकराता है')),
'B':(270,big('एक ज़िला, दो दुनिया','सतारा, महाराष्ट्र में साल भर की बारिश')),
'C0':(270,big('दीवार हटा दी','अब बादलों का क्या होगा?')),
'C':(270,sec(1,'तट की बारिश घटी','बादलों को ऊपर उठाने वाले पहाड़ नहीं रहे')),
'D':(270,sec(2,'दक्कन अब भी सूखा','बस ज़रा-सी ज़्यादा बारिश')),
'E':(270,sec(3,'नदियों को झटका','इनका जन्म ही इन पहाड़ों में होता है')),
'F':(330,'<div class=big>24.5 करोड़</div><div class=s style="font-size:50px;color:#fff">लोग इन घाटों की नदियों पर निर्भर हैं</div>'),
'G':(270,big('हिमालय से भी पुरानी','पश्चिमी घाट पहले बने, हिमालय बाद में')),
'H':(270,big('आप किस तरफ़ रहते हैं?','कमेंट में लिखिए')),
'src1':(60,'<div class=d>स्रोत: UNESCO विश्व धरोहर केंद्र</div>'),'src2':(60,'<div class=d>स्रोत: CGWB, सतारा ज़िला रिपोर्ट, 2013</div>'),'src3':(60,'<div class=d>स्रोत: Zhang &amp; Smith, Journal of Climate, 2018</div>'),'src4':(60,'<div class=d>स्रोत: WGEEP (गाडगिल समिति) रिपोर्ट, 2011</div>'),
'disc':(60,'<div class=d>काल्पनिक दृश्य · ऊँचाई बढ़ाकर दिखाई गई है</div>'),
'arab':(90,lab('अरब सागर','rgba(6,60,110,.80)','#7fd4ff','#eaf8ff',46)),'km':(100,lab('1,600 किमी','rgba(120,72,0,.90)','#ffd36b','#fff6dc',56)),
'mah':(100,lab('महाबलेश्वर')),'man':(100,lab('माण तालुका')),'mahv':(110,'<div class=c style="color:#8fdcff">क़रीब 6 मीटर</div>'),'manv':(110,'<div class=c style="color:#ffd9a0;font-size:64px">आधा मीटर</div>'),
'tat':(100,lab('पश्चिमी तट','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'dec':(100,lab('दक्कन','rgba(150,66,8,.90)','#ffc07a','#fff3e2',54)),
'god':(100,lab('गोदावरी','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'kri':(100,lab('कृष्णा','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'kav':(100,lab('कावेरी','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),
'wet':(100,lab('बारिश वाली','rgba(4,84,60,.92)','#7dffcf','#eafff7',54)),'drys':(100,lab('सूखी','rgba(150,66,8,.92)','#ffc07a','#fff3e2',54))}
caps=json.load(open('../audio/caps.json'))
for i,c in enumerate(caps):
    for k in range(len(c)): S[f'cap{i}_{k}']=(150,'<div class=c>'+' '.join((f'<b>{w[0]}</b>' if j==k else w[0]) for j,w in enumerate(c))+'</div>')
os.makedirs('s',exist_ok=True)
items=list(S.items());b=0
while items:
    h=0;take=[]
    while items and h+items[0][1][0]<9000: take.append(items.pop(0));h+=take[-1][1][0]
    open('p.html','w').write('<html>'+CSS+'<body>'+''.join(f'<div class=row style="height:{v[0]}px">{v[1]}</div>' for k,v in take)+'</body></html>')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size=1080,{h}','--virtual-time-budget=3000','--screenshot=p.png',f'file://{os.getcwd()}/p.html'],capture_output=True)
    im=cv2.imread('p.png',-1);assert im.shape[0]>=h,(im.shape,h);y=0
    for k,v in take: cv2.imwrite(f's/{k}.png',im[y:y+v[0]]);y+=v[0]
    b+=1
print(len(S),'sprites',b,'pages')
