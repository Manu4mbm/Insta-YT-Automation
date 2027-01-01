import subprocess,os,json,cv2,numpy as np
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:600;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:600;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;font-weight:700;src:url(mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:700;src:url(mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1080px}.row{width:1080px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}
.t1{font-family:R;font-size:114px;line-height:1.2;color:#fff;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 26px rgba(0,8,24,.85)}
.t2{font-family:R;font-size:122px;line-height:1.25;color:#ffc93c;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 26px rgba(0,8,24,.85)}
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
S={'title':(400,'<div class=t1>अगर अरब सागर का</div><div class=t2>पानी हट जाए, तो?</div>'),
'A':(330,'<div class=big style="font-size:112px">300 किमी का मैदान!</div><div class=s style="color:#fff">मुंबई के सामने, आज पानी के नीचे</div>'),
'B':(270,big('20,000 साल पहले','समंदर क़रीब 125 मीटर नीचे था')),
'C':(270,big('3 किमी की ढलान','मैदान के किनारे से समंदर के तल तक')),
'D':(270,big('लक्षद्वीप','डूबी हुई पर्वत-माला की चोटियाँ')),
'E':(270,big('तीन पहाड़, भारतीय नाम','रमन · पणिक्कर · वाडिया')),
'E2':(270,big('पहाड़ का नाम: रमन','सर सी. वी. रमन के सम्मान में')),
'F':(270,big('सिंधु का पंखा','हिमालय की मिट्टी, 1,500 किमी तक')),
'G':(270,big('यहाँ धरती फट रही है','कार्ल्सबर्ग रिज: भारत और अफ़्रीका के बीच')),
'H':(270,big('पैदल कहाँ जाएँगे?','लक्षद्वीप या दुबई? कमेंट में लिखिए')),
'src1':(60,'<div class=d>स्रोत: USGS; Chaubey व अन्य (NIO)</div>'),'src2':(60,'<div class=d>स्रोत: J. Earth System Science; IHO-IOC</div>'),'src3':(60,'<div class=d>स्रोत: Indus Fan, Springer; PB2002</div>'),
'disc':(60,'<div class=d>काल्पनिक दृश्य · ऊँचाई और गहराई बढ़ाकर दिखाई गई है</div>'),
'mum':(100,lab('मुंबई','rgba(6,18,40,.88)','rgba(255,255,255,.6)','#fff',50)),'km':(130,'<div class=c style="font-size:84px;color:#ffe15a">300 किमी</div>'),'km3':(130,'<div class=c style="font-size:84px;color:#ffe15a">3 किमी</div>'),
'lak':(100,lab('लक्षद्वीप','rgba(4,84,60,.92)','#7dffcf','#eafff7',52)),'ram':(100,lab('रमन','rgba(112,66,14,.94)','#ffd58a','#fff3dc',56)),'wad':(100,lab('वाडिया','rgba(6,18,40,.85)','rgba(255,255,255,.5)','#fff',44)),
'sin':(100,lab('सिंधु नदी','rgba(6,60,110,.88)','#7fd4ff','#eaf8ff',50)),'fan':(100,lab('हिमालय से आई मिट्टी','rgba(112,66,14,.92)','#ffd58a','#fff3dc',46)),
'bh':(110,lab('भारत &rarr;','rgba(4,84,60,.92)','#7dffcf','#eafff7',56)),'af':(110,lab('&larr; अफ़्रीका','rgba(120,72,0,.90)','#ffd36b','#fff6dc',56)),
'dub':(100,lab('दुबई · 1,940 किमी','rgba(120,72,0,.90)','#ffd36b','#fff6dc',44)),'lk2':(100,lab('लक्षद्वीप · 930 किमी','rgba(4,84,60,.92)','#7dffcf','#eafff7',44))}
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
