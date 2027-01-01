import subprocess,os,json,cv2,numpy as np,sys
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:600;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:600;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;font-weight:700;src:url(mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:700;src:url(mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1920px}.row{width:1920px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}
.T{font-family:R;font-size:138px;line-height:1.2;color:#fff;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 30px rgba(0,8,24,.9)}.T b{font-weight:400;color:#ffc93c}
.H{font-family:R;font-size:96px;line-height:1.22;color:#fff;text-shadow:0 3px 0 rgba(3,10,24,.55),0 5px 26px rgba(0,8,24,.9)}.H b{font-weight:400;color:#ffc93c}
.N{font-family:R;font-size:168px;line-height:1.1;color:#ffc93c;text-shadow:0 4px 0 rgba(3,10,24,.55),0 6px 30px rgba(0,8,24,.9)}
.S{font-family:M;font-weight:600;font-size:46px;line-height:1.36;color:#fff;text-shadow:0 2px 14px rgba(0,8,24,1),0 1px 4px rgba(0,8,24,1)}.S b{color:#ffd977}
.L{font-family:M;font-weight:700;font-size:40px;line-height:1.25;color:#fff;padding:7px 22px 5px;border-radius:13px;background:rgba(6,18,40,.84);border:2px solid rgba(255,255,255,.38);white-space:nowrap}
.g{background:rgba(4,84,60,.92);border-color:#7dffcf;color:#eafff7}.y{background:rgba(112,66,14,.94);border-color:#ffd58a;color:#fff3dc}.r{background:rgba(140,18,24,.94);border-color:#ff9a9a;color:#fff}.b{background:rgba(6,60,110,.90);border-color:#7fd4ff;color:#eaf8ff}
.s{font-family:M;font-weight:600;font-size:27px;line-height:1.4;color:#fff;-webkit-text-stroke:6px rgba(4,12,28,.72);paint-order:stroke fill;white-space:nowrap}
.C{font-family:M;font-weight:700;font-size:42px;line-height:1.3;color:#fff;background:rgba(6,18,40,.80);border-left:10px solid #ffc93c;border-radius:10px;padding:9px 30px 6px 24px;white-space:nowrap}.C i{font-style:normal;color:#ffc93c;margin-right:14px}
.X{font-family:M;font-weight:700;font-size:44px;line-height:1.25;color:#fff;background:rgba(122,14,22,.90);border-radius:12px;padding:10px 30px 7px 26px;white-space:nowrap;border:2px solid rgba(255,160,160,.55)}.X i{font-style:normal;color:#ffb3b3;margin-right:12px}
.K{width:840px;text-align:left;font-family:M;font-weight:600;font-size:40px;line-height:1.38;color:#10223c;background:#f6efdd;border-radius:18px;padding:30px 38px 28px;box-shadow:0 18px 50px rgba(0,0,0,.55)}.K h3{font-family:R;font-weight:400;font-size:58px;line-height:1.2;margin-bottom:12px}.K p{margin:10px 0 0 0;padding-left:34px;position:relative}.K p:before{content:"";position:absolute;left:4px;top:20px;width:15px;height:15px;border-radius:50%;background:#c98a12}
.st{font-family:R;font-size:150px;line-height:1.15;color:#ff4438;border:12px solid #ff4438;border-radius:22px;padding:6px 44px 0;transform:rotate(-9deg);text-shadow:0 0 24px rgba(0,0,0,.5);box-shadow:0 0 0 3px rgba(0,0,0,.25),inset 0 0 0 3px rgba(0,0,0,.25);background:rgba(20,4,4,.28)}
.P{width:700px;background:#ece3cf;color:#1c1a17;padding:26px 34px 30px;box-shadow:0 18px 60px rgba(0,0,0,.65);transform:rotate(-2.2deg);text-align:center}.P .m{font-family:M;font-weight:600;font-size:27px;border-top:3px solid #1c1a17;border-bottom:3px solid #1c1a17;padding:5px 0 2px;margin-bottom:16px;display:flex;justify-content:space-between}.P .hd{font-family:R;font-size:84px;line-height:1.14}.P .ln{height:10px;background:#1c1a17;opacity:.22;margin:13px 0 0}
.G{width:900px;background:#f2dfae;color:#2a2013;padding:26px 40px 30px;box-shadow:0 18px 60px rgba(0,0,0,.65);transform:rotate(1.4deg);text-align:left}.G .m{font-family:M;font-weight:700;font-size:32px;letter-spacing:.02em;border-bottom:3px dashed #7d6b45;padding-bottom:8px;margin-bottom:16px;display:flex;justify-content:space-between}.G .hd{font-family:R;font-size:74px;line-height:1.2}
.pp{width:330px;height:440px;background:#12254d;border:3px solid #d8b45a;border-radius:20px;color:#e9c76c;font-family:M;font-weight:700;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;box-shadow:0 20px 60px rgba(0,0,0,.6);transform:rotate(7deg)}.pp .o{width:130px;height:130px;border:7px solid #e9c76c;border-radius:50%;position:relative}.pp .o:before{content:"";position:absolute;inset:10px 36px;border:5px solid #e9c76c;border-radius:50%}.pp .o:after{content:"";position:absolute;left:0;right:0;top:54px;height:5px;background:#e9c76c}
.sb{font-family:M;font-weight:700;font-size:62px;color:#fff;background:#e01b24;border-radius:20px;padding:16px 54px 8px;box-shadow:0 10px 34px rgba(0,0,0,.5)}
.f{width:200px;height:150px;border:6px solid #fff;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.55);background-size:100% 100%}
.ic{width:190px;height:190px;border-radius:50%;background:rgba(6,18,40,.88);border:5px solid #ffc93c;display:flex;align-items:center;justify-content:center}.icl{font-family:M;font-weight:700;font-size:38px;color:#fff;margin-top:8px;text-shadow:0 2px 12px rgba(0,8,24,1),0 0 5px rgba(0,8,24,1)}
</style>'''
S={}
def a(n,h,x): S[n]=(h,x)
L=lambda t,c='',fs=40:f'<div class="L {c}" style="font-size:{fs}px">{t}</div>'
def lab(n,t,c='',fs=40): a(n,96,L(t,c,fs))
def head(n,h,s='',H='H'): a(n,(190 if H=='H' else 230)+(74 if s else 0),f'<div class={H}>{h}</div>'+(f'<div class=S>{s}</div>' if s else ''))
def num(n,h,s): a(n,300,f'<div class=N>{h}</div><div class=S>{s}</div>')
def chap(n,i,t): a(n,90,f'<div class=C><i>{i}</i>{t}</div>')
def src(n,t): a(n,52,f'<div class=s>स्रोत: {t}</div>')
def note(n,t): a(n,52,f'<div class=s>{t}</div>')
# notes
note('n_ai','चित्रण');note('n_sim','काल्पनिक दृश्य');note('n_ex','ऊँचाई और गहराई बढ़ाकर दिखाई गई है');note('n_zone','समुद्री क्षेत्र मोटे तौर पर दिखाया गया है');note('n_flag','आज के झंडे, सिर्फ़ पहचान के लिए');note('n_para','चित्रण · बात का सार, मूल शब्द नहीं')
src('s_adm','अंडमान-निकोबार प्रशासन, At a Glance 2025');src('s_geo','UNESCO; Allen व अन्य, Geological Society of America');src('s_bar','Down To Earth; GSI');src('s_sea','अंडमान-निकोबार प्रशासन; Invest India');src('s_78','भारत-इंडोनेशिया-थाईलैंड समझौता, 22 जून 1978 (UN)')
src('s_mal','मलेशिया समुद्री विभाग; US EIA (2025)');src('s_six','PIB, 1 मई 2026; AFPC');src('s_cmd','IDSA Journal of Defence Studies');src('s_cho','Cambridge University Press');src('s_dan','Lex, डेनमार्क का विश्वकोश');src('s_jail','UNESCO tentative list; Investigative Genetics')
src('s_43','The News Minute; भारत सरकार, Utsav');src('s_47','Live History India; Historic Alleys');src('s_coco','Andrew Selth, City University of Hong Kong');src('s_sen','PIB, 5 फ़रवरी 2019');src('s_04','University of Colorado (Bilham)');src('s_port','राज्यसभा में उत्तर, 22 दिसंबर 2026 (BW Businessworld)');src('s_gov','PIB, 1 मई 2026; Mongabay India');src('s_cri','PTI / ThePrint, 27 अक्टूबर 2025')
# 1
lab('isl','अंडमान-निकोबार','g',44);a('x1',96,'<div class=X><i>&minus;</i>836 टापू</div>');a('x2',96,'<div class=X><i>&minus;</i>6 लाख वर्ग किमी समंदर</div>');a('x3',96,'<div class=X><i>&minus;</i>सबसे व्यस्त समुद्री रास्ते की चौकी</div>');a('x4',96,'<div class=X><i>&minus;</i>इकलौता सक्रिय ज्वालामुखी</div>')
num('y47','1947','में ये सच में <b>होते-होते बचा</b> था');lab('uk','ब्रिटेन: अपने पास रखना चाहता था','b',42);lab('pk','पाकिस्तान के लिए भी दावा','g',42)
a('title',420,'<div class=T>अगर अंडमान-निकोबार</div><div class=T><b>भारत के न होते, तो?</b></div>')
# 2
head('q1','भारत का सबसे दक्षिणी सिरा?');lab('kk','कन्याकुमारी?','',46);lab('ip','इंदिरा पॉइंट','g',48);a('no',200,'<div class=st style="font-size:96px;transform:rotate(-6deg);background:rgba(20,4,4,.78)">जी नहीं!</div>');lab('k150','150 किमी और दक्षिण','y',42)
lab('svp','श्री विजय पुरम <span style="font-weight:600;font-size:32px">(पोर्ट ब्लेयर)</span>','g',44);lab('che','चेन्नई','',42);lab('bkk','बैंकॉक','',42);lab('sea14','समंदर के रास्ते क़रीब 1,400 किमी','y',40);lab('d1360','1,360 किमी','',44);lab('d870','870 किमी','y',50);lab('sum','सुमात्रा (इंडोनेशिया)','',42);lab('gn','ग्रेट निकोबार','g',42);a('k150b',130,'<div class=H style="font-size:84px;color:#ffe15a">क़रीब 150 किमी</div>')
a('c836',300,'<div class=N>836</div><div class=S>टापू, छोटी-बड़ी चट्टानें मिलाकर</div>');a('c31',300,'<div class=N>31</div><div class=S>पर ही लोग रहते हैं</div>');head('under','असली हैरानी <b>पानी के नीचे</b> है')
# 3
head('drain','चलिए, पानी हटा देते हैं');head('mount','टापू नहीं, <b>पहाड़!</b>','समंदर में डूबी हुई एक पूरी पर्वत-माला');lab('mya','म्यांमार की तरफ़','',42);lab('suma','सुमात्रा की तरफ़','',42);head('peaks','जिन्हें हम टापू कहते हैं,','वो इन्हीं पहाड़ों की <b>चोटियाँ</b> हैं')
head('ten','टेन डिग्री चैनल');lab('and','अंडमान','g',44);lab('nic','निकोबार','g',44);a('k150c',130,'<div class=H style="font-size:80px;color:#ffe15a">150 किमी</div>');lab('m700','700 मीटर से ज़्यादा गहरा','b',42)
head('how','पर ये पहाड़ बने कैसे?');lab('pl1','भारत की प्लेट','b',46);lab('pl2','दूसरी प्लेट','y',46);lab('heap','खुरची मिट्टी और चट्टान का ढेर = अंडमान','g',42);lab('fire','जहाँ प्लेट धँसती है, वहाँ आग भी','r',42)
lab('bar','बैरन द्वीप','r',50);a('m2',130,'<div class=H style="font-size:84px;color:#ffe15a">क़रीब 2 किमी</div>');lab('m300','सिर्फ़ 300 मीटर पानी के ऊपर','b',42);head('sep25','सितंबर 2025','में भी ये <b>दो बार</b> फटा');a('sold',340,'<div class=st style="background:rgba(20,4,4,.62)">बिक गया!</div>');head('who','किसने बेचा, किसने ख़रीदा?');head('lose','ये न होते, तो <b>जाता क्या?</b>')
# 4
chap('ch1','नुक़सान 1','समंदर');num('a8','8,249','वर्ग किलोमीटर ज़मीन, बस इतनी-सी');lab('k370','200 नॉटिकल मील = 370 किमी','y',44);a('hak',140,'<div class=S style="font-size:50px">यहाँ की मछली और तल के नीचे के ख़ज़ाने पर <b>उसी देश का हक़</b></div>')
a('n6s',80,'<div class=S>वर्ग किलोमीटर समंदर</div>');lab('x70','ज़मीन से 70 गुना से भी ज़्यादा','y',46);a('raj',120,'<div class=H style="font-size:76px">= पौने दो <b>राजस्थान</b></div>');a('p30',150,'<div class=S>भारत के पूरे समुद्री हक़ का<br><b>क़रीब 30%</b></div>')
lab('ind_','भारत','g',44);lab('indo','इंडोनेशिया','',42);lab('thai','थाईलैंड','',42);lab('p78','1978: तीनों देशों की सीमाएँ यहाँ मिलती हैं','y',42);head('nei','समंदर में हमारे <b>पड़ोसी</b>');head('nop','न ये बिंदु, न ये पड़ोसी')
# 5
chap('ch2','नुक़सान 2','मलक्का की चौकी');lab('mal','मलक्का','y',52);a('shp',80,'<div class=S>जहाज़ गुज़रे, सिर्फ़ 2025 में</div>');a('m5',190,'<div class=H>हर <b>5 मिनट</b> में एक जहाज़!</div>');a('p29',150,'<div class=S>समंदर से जाने वाले<br>तेल का <b>क़रीब 29%</b></div>');lab('cjk','चीन · जापान · कोरिया &rarr;','b',46)
head('six','सिक्स डिग्री चैनल','ग्रेट निकोबार और सुमात्रा के बीच');lab('nm40','40 नॉटिकल मील = क़रीब 75 किमी','y',44);lab('route','मुख्य समुद्री रास्ता','',38)
head('cmd','2001: अंडमान-निकोबार कमान','देश की पहली कमान, जहाँ <b>तीनों सेनाएँ एक कमांडर</b> के नीचे')
svg=lambda p:f'<svg width=110 height=110 viewBox="0 0 100 100" fill="none" stroke="#fff" stroke-width=7 stroke-linejoin=round stroke-linecap=round>{p}</svg>'
a('i1',290,f'<div class=ic>{svg("<path d=\'M12 78 H88 M22 78 V58 H70 V78 M34 58 V44 H58 V58 M58 50 H92\'/><circle cx=32 cy=78 r=7 fill=#fff /><circle cx=50 cy=78 r=7 fill=#fff /><circle cx=68 cy=78 r=7 fill=#fff />")}</div><div class=icl>थल सेना</div>')
a('i2',290,f'<div class=ic>{svg("<path d=\'M8 62 H92 L80 82 H20 Z M30 62 V46 H62 V62 M46 46 V22 M46 28 L66 38\'/>")}</div><div class=icl>नौसेना</div>')
a('i3',290,f'<div class=ic>{svg("<path d=\'M50 10 L57 42 L92 62 V70 L57 60 L54 80 L66 88 V92 H34 V88 L46 80 L43 60 L8 70 V62 L43 42 Z\' fill=#fff stroke-width=3 />")}</div><div class=icl>वायु सेना</div>')
head('rev','अब उल्टा सोचिए','चौकी किसी और की, और उसकी <b>नज़र हम पर</b>');head('whose','तो ये टापू होते <b>किसके?</b>')
# 6
head('den','शायद <b>डेनमार्क</b> के!','जी हाँ, यूरोप का वही छोटा-सा डेनमार्क');num('y1025','1025','के आसपास · <b>राजेंद्र चोल</b> की नौसेना');head('thj','तंजावुर का मंदिर','धावों की सूची में <b>निकोबार</b> का नाम भी');num('y1756','1756','डेनमार्क ने निकोबार को अपना घोषित किया');head('fred','नाम रखा: <b>फ़्रेडरिक के टापू</b>');head('fev','मलेरिया ने टिकने नहीं दिया','लोग आते, बीमार पड़ते, और लौट जाते')
num('y1778','1778','ऑस्ट्रिया ने अपना झंडा गाड़ दिया');num('y1860','1860 का दशक','इटली ने ख़रीदने की कोशिश की');num('y1868','1868','डेनमार्क ने अपना हक़ <b>ब्रिटेन को बेच दिया</b>');head('deal','एक सौदा इधर से उधर होता, तो?')
chap('ch3','अंडमान','काला पानी');head('y58','1857 की क्रांति के बाद','<b>1858</b> से क़ैदी भेजे जाने लगे');a('kala',260,'<div class=T style="font-size:190px;letter-spacing:0">काला पानी</div>');head('cel','सेलुलर जेल','1896 से 1906 के बीच बनी');a('w7',150,'<div class=S style="font-size:56px"><b>सात</b> लंबी इमारतें, जैसे पहिये की तीलियाँ</div>');head('c700','क़रीब 700 कोठरियाँ','हर कोठरी में <b>एक अकेला क़ैदी</b>')
for i,t in enumerate(('बटुकेश्वर दत्त','विनायक दामोदर सावरकर','योगेंद्र शुक्ल','और न जाने कितने नाम')): a(f'nm{i}',100,f'<div class=H style="font-size:66px">{t}</div>')
head('mon','आज एक <b>राष्ट्रीय स्मारक</b>');head('other','अगर भारत के न होते…','ये तीर्थ <b>किसी दूसरे देश</b> में होता');a('pass',560,'<div class=pp><div style="font-size:44px">पासपोर्ट</div><div class=o></div><div style="font-size:30px">PASSPORT</div></div>')
# 7
num('y42','मार्च 1942','जापान ने ये टापू अंग्रेज़ों से छीन लिए');num('y43','30 दिसंबर 1943','<b>नेताजी सुभाष चंद्र बोस</b> ने यहाँ तिरंगा फहराया');lab('sha','शहीद','g',62);lab('swa','स्वराज','g',62);a('paper',240,'<div class=S style="font-size:54px">काग़ज़ पर: <b>आज़ाद हिंद सरकार</b></div>');a('real',240,'<div class=S style="font-size:54px">असली ताक़त: <b>जापानी सेना</b></div>')
a('y44',200,'<div class=H style="font-size:86px">30 जनवरी 1944</div>');a('p44',240,'<div class=S style="font-size:52px"><b>44 भारतीयों</b> को जासूसी के झूठे आरोप में गोली मार दी गई</div>');a('homf',100,'<div class=S>होमफ्रेगंज का स्मारक, उनकी याद में</div>')
num('y47b','जून 1947','जब सब कुछ दाँव पर था');a('mod',200,'<div class=S style="font-size:52px">ब्रिटेन का रक्षा मंत्रालय:<br><b>भारत आज़ाद हो, पर अंडमान हमारे पास रहे</b></div>');lab('aus','ऑस्ट्रेलिया और पूर्वी एशिया &rarr;','b',42);lab('brit','&larr; ब्रिटेन','b',42);head('air','वजह: <b>हवाई रास्ता</b>')
a('news',620,'<div class=P><div class=m><span>अख़बार</span><span>9 जून 1947</span></div><div class=hd>अंडमान ब्रिटेन को मिलेंगे?</div><div class=ln></div><div class=ln></div><div class=ln style="width:82%"></div><div class=ln></div><div class=ln style="width:64%"></div></div>')
a('tel1',420,'<div class=G><div class=m><span>वायसराय माउंटबेटन</span><span>लंदन को चेतावनी</span></div><div class=hd>ऐसा किया, तो पूरा भारत भड़क उठेगा</div></div>')
a('tel2',420,'<div class=G><div class=m><span>जिन्ना का तार</span><span>5 जुलाई 1947</span></div><div class=hd>अंडमान पर पाकिस्तान का दावा</div></div>')
lab('kar','कराची','',42);lab('ctg','चटगाँव','',42);lab('coal','मुस्लिम लीग की दलील: रास्ते में कोयला भरने का ठिकाना चाहिए','g',42);lab('neh','नेहरू का जवाब: ये टापू इस सीधे रास्ते पर हैं ही नहीं','y',42);lab('far','सैकड़ों किलोमीटर दूर!','r',44);head('dec','लंदन की कमेटी का फ़ैसला','इन्हें भारत से <b>अलग नहीं किया जा सकता</b>')
# 8
chap('ch4','जाँच','कोको द्वीप का दावा');lab('coco','कोको द्वीप','y',48);lab('nand','उत्तरी अंडमान','g',42);a('claim',130,'<div class=S style="font-size:52px">दावा: “नेहरू ने कोको द्वीप बर्मा को दे दिए”</div>');head('rec','रिकॉर्ड क्या कहता है?')
for n,y,t in (('t82','1882','ब्रिटिश बर्मा का हिस्सा बन चुके थे'),('t37','1937','बर्मा अलग हुआ, कोको उसी के साथ'),('t47','1947','भारत आज़ाद, 10 साल बाद')): a(n,210,f'<div class=L style="width:540px;white-space:normal;padding:14px 20px 12px;text-align:center"><div style="font-family:R;font-size:74px;line-height:1.05;color:#ffc93c">{y}</div><div style="font-size:36px">{t}</div></div>')
a('selth',180,'<div class=S style="font-size:54px">शोधकर्ता एंड्रयू सेल्थ: इस दावे में <b>कोई सच्चाई नहीं</b></div>')
head('first','इन सबसे पहले <b>यहाँ कौन था?</b>')
for i,t in enumerate(('ग्रेट अंडमानी','ओंगे','जारवा','सेंटिनली','शोम्पेन','निकोबारी')): a(f'tr{i}',110,f'<div class="L g" style="font-size:54px;padding:12px 34px 7px">{t}</div>')
head('nat','यहाँ के मूल निवासी');head('old','हज़ारों-हज़ार साल पुराने','वैज्ञानिकों के अनुमान अलग-अलग हैं');lab('sent','नॉर्थ सेंटिनल द्वीप','g',46);head('eyes','“नज़र रखो, हाथ मत लगाओ”','सरकार की नीति');lab('k5','5 किमी समंदर तक आरक्षित क्षेत्र','y',42)
num('y04','26 दिसंबर 2004','के भूकंप ने टापुओं को <b>टेढ़ा</b> कर दिया');lab('up','उत्तर ऊपर उठा','g',46);lab('dn','दक्षिण नीचे धँसा','r',46);head('lh','इंदिरा पॉइंट का लाइटहाउस','जो सूखी ज़मीन पर था, <b>पानी से घिर गया</b>');a('dead',120,'<div class=S style="font-size:52px">सुनामी में हज़ारों लोग मारे गए या लापता हो गए</div>')
# 9
chap('ch5','आज','एक बड़ी बहस');lab('gal','गलाथिया खाड़ी','y',46);a('rs',300,'<div class=N style="font-size:140px">&#8377;1.06 लाख करोड़</div><div class=S>से ज़्यादा लागत, दिसंबर 2026 में संसद को बताई गई</div>');head('j33','लक्ष्य: <b>जून 2033</b>')
K=lambda h,ps:'<div class=K><h3>'+h+'</h3>'+''.join(f'<p>{p}</p>' for p in ps)+'</div>'
for i in range(1,6): a(f'kg{i}',680,'<div style="height:640px;display:flex;align-items:flex-start">'+K('सरकार का पक्ष',['भारत का माल आज कोलंबो और सिंगापुर जैसे विदेशी बंदरगाहों से होकर जाता है','ये निर्भरता घटेगी','देश की सुरक्षा मज़बूत होगी','किसी आदिवासी समुदाय को हटाया नहीं जाएगा','राष्ट्रीय हरित अधिकरण: मंज़ूरी में दख़ल से इनकार (फ़रवरी 2026)'][:i])+'</div>')
for i in range(1,3): a(f'kc{i}',560,'<div style="height:520px;display:flex;align-items:flex-start">'+K('चिंता का पक्ष',['70 से ज़्यादा वैज्ञानिक, पर्यावरणविद और पूर्व अफ़सर','जंगल और आदिवासी समाज को ऐसा नुक़सान, जो कभी लौटाया न जा सके'][:i])+'</div>')
head('opin','कौन सही है? <b>राय आपकी</b>')
R=['6 लाख वर्ग किमी समंदर','मलक्का के मुहाने पर चौकी','इंडोनेशिया और थाईलैंड, पड़ोसी','इकलौता सक्रिय ज्वालामुखी','सेलुलर जेल: लगता पासपोर्ट','दक्षिणी सिरा: कन्याकुमारी']
for i,t in enumerate(R): a(f'rc{i}',96,f'<div class=X><i>{"&minus;" if i<4 else "&rarr;"}</i>{t}</div>')
head('sum_','तो भारत कैसा होता?');num('a8b','8,249','वर्ग किलोमीटर ज़मीन। और उसके बिना…');head('chg','बदल जाता <b>पूरे भारत का नक्शा</b>');head('cmt','आप अंडमान गए हैं?','कमेंट में लिखिए, <b>कौन-सा टापू</b> सबसे अच्छा लगा');a('next',330,'<div class=S style="font-size:54px">रविवार को, इससे भी बड़ा सवाल</div><div class=T style="font-size:122px">अगर <b>हिमालय</b> ही न होता, तो?</div>');a('sub',180,'<div class=sb>सब्सक्राइब कर लीजिए</div>')
for c in ('in','gb','pk','dk','at','it','jp','id','th'): a('f_'+c,190,f'<div class=f style="background-image:url(fl/{c}.svg)"></div>')
if __name__=='__main__':
    os.makedirs('s',exist_ok=True);only=sys.argv[1:];items=[(k,v) for k,v in S.items() if not only or k in only];b=0
    while items:
        h=0;take=[]
        while items and h+items[0][1][0]<8500: take.append(items.pop(0));h+=take[-1][1][0]
        open('p.html','w').write('<!DOCTYPE html><html>'+CSS+'<body>'+''.join(f'<div class=row style="height:{v[0]}px">{v[1]}</div>' for k,v in take)+'</body></html>')
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size=1920,{h}','--virtual-time-budget=4000','--screenshot=p.png',f'file://{os.getcwd()}/p.html'],capture_output=True)
        im=cv2.imread('p.png',-1);assert im.shape[0]>=h,(im.shape,h);y=0
        for k,v in take:
            c=im[y:y+v[0]];A=c[...,3];assert A.max()>0,k
            if A[0].max()>40 or A[-1].max()>40: print('touches edge',k)
            xs=np.nonzero(A.max(0))[0]
            if xs[0]<8 or xs[-1]>1911: print('too wide',k,xs[0],xs[-1])
            cv2.imwrite(f's/{k}.png',c);y+=v[0]
        b+=1
    print(len(S),'sprites',b,'pages')
