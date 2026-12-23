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
S={'title':(400,'<div class=t1>अगर हिमालय</div><div class=t2>ग़ायब हो जाए तो?</div>'),
'B':(270,sec(1,'ठंड की दीवार टूटी','मध्य एशिया की बर्फ़ीली हवा सीधी मैदानों में')),
'C':(270,sec(2,'मानसून बिगड़ा','यही पहाड़ दो हवाओं को अलग रखते हैं')),
'C2':(270,sec(2,'बारिश कमज़ोर','ठंडी, सूखी हवा नम हवा में घुस आई')),
'D':(270,sec(3,'नदियाँ','तीनों को पहाड़ों की बर्फ़ से पानी मिलता है')),
'D2':(270,sec(3,'धार पतली','बर्फ़ नहीं, तो गर्मियों में पानी कम')),
'E':(270,sec(4,'उपजाऊ मिट्टी','बड़ा हिस्सा नदियाँ पहाड़ों से लाई हैं')),
'F':(270,'<div class=h>हिमालय आज भी बढ़ रहा है</div><div class=s>अच्छी ख़बर</div>'),
'F2':(330,'<div class=big>5 सेंटीमीटर</div><div class=s style="font-size:50px;color:#fff">हर साल क़रीब इतना उत्तर खिसकता है भारत</div>'),
'src1':(60,'<div class=d>स्रोत: NCERT भूगोल</div>'),'src2':(60,'<div class=d>स्रोत: Boos &amp; Kuang, Nature, 2010</div>'),'src3':(60,'<div class=d>स्रोत: ICIMOD, 2024</div>'),'src4':(60,'<div class=d>स्रोत: NCERT भूगोल</div>'),'src5':(60,'<div class=d>स्रोत: USGS और AMNH</div>'),
'disc':(60,'<div class=d>काल्पनिक दृश्य · ऊँचाई बढ़ाकर दिखाई गई है</div>'),
'delhi':(90,lab('दिल्ली')),'jaipur':(90,lab('जयपुर')),'lucknow':(90,lab('लखनऊ')),'patna':(90,lab('पटना')),
'cold':(100,lab('ठंडी, सूखी हवा','rgba(20,74,140,.88)','#9fd2ff','#e8f5ff',50)),'warm':(100,lab('गर्म, नम हवा','rgba(150,66,8,.90)','#ffc07a','#fff3e2',50)),
'sindhu':(100,lab('सिंधु','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'ganga':(100,lab('गंगा','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'brahma':(100,lab('ब्रह्मपुत्र','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),
'soil':(100,lab('नदियों की लाई मिट्टी','rgba(112,66,14,.92)','#ffd58a','#fff3dc',50)),'plate':(100,lab('भारतीय प्लेट','rgba(44,40,52,.90)','#d8d0dc','#fff',46)),'him':(100,lab('हिमालय','rgba(6,18,40,.80)','rgba(255,255,255,.5)','#fff',50))}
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
