import subprocess,os
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+20B9,U+25CC}
@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}
@font-face{font-family:M;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;color:#fff;font-family:M,Poppins,'Noto Color Emoji'}
.r{font-family:R,'Noto Color Emoji'}.a{position:absolute}
.sh{text-shadow:0 3px 6px rgba(0,0,0,.55),0 0 34px rgba(0,0,0,.55)}
.gold{text-shadow:none;background:linear-gradient(180deg,#fff3cf,#ffd277 55%,#f0a93c);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6)) drop-shadow(0 0 22px rgba(0,0,0,.45))}
.rule{height:5px;background:#ffcf73;border-radius:3px;box-shadow:0 2px 8px rgba(0,0,0,.5)}
.scr{position:absolute;left:0;right:0;pointer-events:none}
</style>'''
def era(y,name,what): return f'''<div class=scr style="top:960px;height:720px;left:-380px;right:120px;background:radial-gradient(closest-side,rgba(20,10,2,.62),rgba(20,10,2,.22) 60%,rgba(20,10,2,0) 100%)"></div>
<div class="a" style="left:76px;top:1118px"><div class="r gold" style="font-size:190px;line-height:1.02">{y}</div><div class=rule style="width:150px;margin:16px 0 18px"></div>
<div class="r sh" style="font-size:66px;line-height:1.25">{name}</div><div class=sh style="font-size:44px;line-height:1.4;font-weight:600;color:#fff1d6">{what}</div></div>'''
def tag(t,s): return f'''<div class=scr style="top:1210px;height:360px;left:-300px;right:380px;background:radial-gradient(closest-side,rgba(15,8,2,.60),rgba(15,8,2,.22) 60%,rgba(15,8,2,0) 100%)"></div><div class=a style="left:76px;top:1330px;display:flex;align-items:center;gap:26px"><div style="width:7px;height:118px;background:#ffcf73;border-radius:4px"></div><div><div class="r sh" style="font-size:76px;line-height:1.15">{t}</div><div class=sh style="font-size:38px;color:#fff1d6;line-height:1.35">{s}</div></div></div>'''
P={
'hook':'''<div class=scr style="top:60px;height:640px;left:-100px;right:-100px;background:radial-gradient(closest-side,rgba(6,14,40,.50),rgba(6,14,40,.22) 60%,rgba(6,14,40,0) 100%)"></div><div class="a r sh" style="left:0;right:0;top:250px;text-align:center;font-size:112px;line-height:1.16">ये ड्रोन वीडियो<br><span class=gold>नहीं है…</span></div>''',
'code':'''<div class="a r sh" style="left:0;right:0;top:238px;text-align:center;font-size:112px;line-height:1.16">हर पत्थर<br>Code से बना है</div><div class="a" style="left:0;right:0;top:530px;text-align:center;font-size:42px;color:#d6e6ff">असली नक्शे और असली पहाड़ की ऊँचाई पर</div><div class=a style="left:76px;top:1500px;font-size:25px;color:#b9cdf5;line-height:1.4">Map © OpenStreetMap contributors<br>Elevation: AWS Terrain Tiles</div>''',
'e1':era('1592','राजा मान सिंह प्रथम','आमेर महल का निर्माण शुरू'),
'e2':era('17वीं सदी','मिर्ज़ा राजा जय सिंह प्रथम','दीवान-ए-आम, गणेश पोल, शीश महल'),
'e3':era('18वीं सदी','सवाई जय सिंह द्वितीय','जलेब चौक… 1727 में राजधानी बनी जयपुर'),
't1':tag('सूरज पोल','शाही प्रवेश द्वार'),'t2':tag('जलेब चौक','जहाँ सेना परेड करती थी'),'t3':tag('गणेश पोल','महलों का दरवाज़ा'),'t4':tag('आराम बाग़','शीश महल के सामने'),
'name':'''<div class="a" style="left:0;right:0;top:150px;text-align:center"><div class="r sh" style="font-size:215px;line-height:1.12">आमेर</div><div class=sh style="font-size:44px;letter-spacing:9px;margin-top:-6px;font-weight:600">AMBER FORT, JAIPUR</div><div class=rule style="width:120px;margin:26px auto 18px"></div><div class=sh style="font-size:40px;color:#fff1d6">UNESCO विश्व धरोहर</div></div>''',
'cta':'''<div class=scr style="top:1130px;height:620px;left:-140px;right:-140px;background:radial-gradient(closest-side,rgba(4,5,18,.80),rgba(4,5,18,.22) 60%,rgba(4,5,18,0) 100%)"></div><div class="a" style="left:0;right:0;top:1290px;text-align:center"><div class="r sh" style="font-size:90px;line-height:1.2">अगला क़िला <span class=gold>कौन-सा?</span></div><div class=sh style="font-size:48px;margin-top:10px">Comment में लिखिए 👇</div><div class=sh style="font-size:36px;margin-top:20px;color:#ffdc96;letter-spacing:1px">@indiabybharat</div></div>''',
}
for k,h in P.items():
    open(f'{k}.html','w').write('<html>'+CSS+'<body>'+h+'</body></html>')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000','--window-size=1080,1920','--virtual-time-budget=1500',f'--screenshot={k}.png',f'file://{os.getcwd()}/{k}.html'],capture_output=True)
