import subprocess,os,json,cv2,numpy as np
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:600;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:600;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;font-weight:700;src:url(mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:700;src:url(mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1080px}.row{width:1080px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}
.nm{font-family:R;line-height:1.25;color:#fff;white-space:nowrap}
.c{font-family:M;font-weight:700;font-size:80px;line-height:1.3;color:#fff;white-space:nowrap;-webkit-text-stroke:10px rgba(8,6,14,.80);paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,10,.6)}.c b{color:#ffcf4a;font-weight:700}
.e{font-family:R;font-size:150px;line-height:1.2;color:#fff;text-shadow:0 4px 0 rgba(60,20,4,.7),0 0 10px rgba(50,14,0,.8),0 6px 34px rgba(50,14,0,.95);white-space:nowrap}
.q{font-family:M;font-weight:700;font-size:62px;line-height:1.35;color:#fff;-webkit-text-stroke:9px rgba(40,14,4,.78);paint-order:stroke fill}
.ch{font-family:M;font-weight:600;color:#fff;white-space:nowrap}
</style>'''
NM=dict(slate='स्लेट प्रो',phone='लैंडलाइन मैक्स',antenna='एंटीना HD',cassette='कैसेट किट',surahi='सुराही एयर',lantern='लालटेन अल्ट्रा',fan='पंखा लाइट',marbles='कंचे गोल्ड',radio='ट्रांज़िस्टर टर्बो',trunk='संदूक सिक्योर',scooter='स्कूटर स्पोर्ट',charpai='चारपाई लक्स')
S={}
for k,v in NM.items(): S['nm_'+k]=(260,f'<div class=nm style="font-size:176px" data-fit=980>{v}</div>')
PH=dict(slate=['पेश है...','भारत का पहला टैबलेट।','चार्जिंग की ज़रूरत नहीं।'],phone=['एक घंटी...','और पूरा मोहल्ला हाज़िर।'],antenna=['छत से लाइव कनेक्शन।','आया क्या?'],cassette=['रिपेयर किट...','एक पेंसिल।'],surahi=['बिना बिजली...','फ़ुल कूलिंग।'],lantern=['लाइट गई?','प्रीमियम मोड चालू।'],fan=['मैनुअल ए_सी।','दादी एडिशन।'],marbles=['बचपन की असली करेंसी।'],radio=['थप्पड़ से चलने वाली','टेक्नोलॉजी।'],trunk=['दादी का लॉकर।','चाबी... पल्लू में।'],scooter=['पहले झुकाओ...','फिर किक मारो।'],charpai=['किंग साइज़ बेड।','तारों वाला पैकेज।'],roof=['पुराना भारत।','स्टॉक ख़त्म...','यादें अनलिमिटेड।'])
sc=json.load(open('../audio/scenes.json'));C={}
for n,ph in PH.items():
    ws=sc[n]['words'];i=0;L=[]
    for pi,p in enumerate(ph):
        toks=p.split();W=[]
        for tk in toks:
            parts=tk.split('_');assert [w[0] for w in ws[i:i+len(parts)]]==parts,(ws[i:i+len(parts)],parts)
            W.append((tk.replace('ए_सी।','AC').replace('।',''),ws[i][1]));i+=len(parts)
        L.append(W)
        if n!='roof':
            for k in range(len(W)): S[f'c_{n}_{pi}_{k}']=(150,'<div class=c>'+' '.join(f'<b>{w}</b>' if j==k else w for j,(w,_) in enumerate(W))+'</div>')
    assert i==len(ws),n;C[n]=[[t for _,t in w] for w in L]
json.dump(C,open('caps.json','w'))
S['e0']=(300,'<div class=e style="font-size:190px">पुराना भारत</div>')
S['e1']=(230,'<div class=e style="font-size:118px;color:#ffe9c4">स्टॉक ख़त्म</div>')
S['e2']=(260,'<div class=e style="font-size:140px;color:#ffd24d">यादें अनलिमिटेड</div>')
S['q']=(220,'<div class=q>आपके घर में इनमें से<br>क्या-क्या था? कमेंट में बताइए</div>')
S['ch1']=(520,'<div class=ch style="font-size:330px;line-height:1.45;word-spacing:40px">अ आ इ</div>')
S['ch2']=(110,'<div class=ch style="font-size:70px">100%</div>')
os.makedirs('s',exist_ok=True)
items=list(S.items());b=0
while items:
    h=0;take=[]
    while items and h+items[0][1][0]<9000: take.append(items.pop(0));h+=take[-1][1][0]
    open('p.html','w').write('<html>'+CSS+'<body>'+''.join(f'<div class=row style="height:{v[0]}px">{v[1]}</div>' for k,v in take)+'<script>document.fonts.ready.then(()=>{document.querySelectorAll("[data-fit]").forEach(e=>{let m=+e.dataset.fit,s=parseFloat(getComputedStyle(e).fontSize);e.style.display="inline-block";while(e.getBoundingClientRect().width>m){s-=2;e.style.fontSize=s+"px"}})})</script></body></html>')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size=1080,{h}','--virtual-time-budget=4000','--screenshot=p.png',f'file://{os.getcwd()}/p.html'],capture_output=True)
    im=cv2.imread('p.png',-1);assert im.shape[0]>=h,(im.shape,h);y=0
    for k,v in take: cv2.imwrite(f's/{k}.png',im[y:y+v[0]]);y+=v[0]
    b+=1
print(len(S),'sprites',b)
