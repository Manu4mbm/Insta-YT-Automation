import subprocess,os
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2)}@font-face{font-family:C;src:url(cinzel-latin-600-normal.woff2)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden}
.w{position:absolute;left:0;right:0;top:212px;text-align:center}
.g{background:linear-gradient(180deg,#fff6da 8%,#ffdf98 48%,#e9a944 74%,#ffe3a6 96%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 5px rgba(10,4,20,.75)) drop-shadow(0 0 26px rgba(10,4,20,.55))}
.h{font-family:R;font-size:138px;line-height:1.28;padding:0 30px}.e{font-family:C;font-size:42px;letter-spacing:.34em;padding-left:.34em;line-height:1.3;margin-top:2px}
svg{display:block;margin:14px auto 0;filter:drop-shadow(0 2px 4px rgba(10,4,20,.7))}</style>'''
ORN='<svg width="360" height="26" viewBox="0 0 360 26"><g fill="#ffd98c"><path d="M20 13 L150 11.6 L150 14.4 Z"/><path d="M340 13 L210 11.6 L210 14.4 Z"/><path d="M180 1 L188 13 L180 25 L172 13 Z"/><path d="M162 7 L166 13 L162 19 L158 13 Z"/><path d="M198 7 L202 13 L198 19 L194 13 Z"/></g></svg>'
N=dict(hawa=('हवा महल','HAWA MAHAL'),jantar=('जंतर मंतर','JANTAR MANTAR'),palace=('सिटी पैलेस','CITY PALACE'),albert=('अल्बर्ट हॉल','ALBERT HALL'),nahar=('नाहरगढ़ क़िला','NAHARGARH FORT'),jal=('जल महल','JAL MAHAL'),amer=('आमेर क़िला','AMER FORT'))
for k,(h,e) in N.items():
    open(f'{k}.html','w').write(f'<html>{CSS}<body><div class=w><div class="h g">{h}</div><div class="e g">{e}</div>{ORN}</div></body></html>')
    subprocess.run(['nice','google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000','--window-size=1080,1920','--virtual-time-budget=1500',f'--screenshot={k}.png',f'file://{os.getcwd()}/{k}.html'],capture_output=True)
