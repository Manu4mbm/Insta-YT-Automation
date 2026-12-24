import subprocess,os,json,cv2,numpy as np,sys
sys.path.insert(0,'../src')
from cap_cfg import P,EXTRA
CSS='''<meta charset=utf8><style>
@font-face{font-family:R;src:url(rozha-one-devanagari-400-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}@font-face{font-family:R;src:url(rozha-one-latin-400-normal.woff2);unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:600;src:url(mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:600;src:url(mukta-latin-600-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
@font-face{font-family:M;font-weight:700;src:url(mukta-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+0964}@font-face{font-family:M;font-weight:700;src:url(mukta-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2013-2026}
*{margin:0;box-sizing:border-box}body{width:1080px}.row{width:1080px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;overflow:hidden}
.t{font-family:R;line-height:1.22;white-space:nowrap;-webkit-text-stroke:14px rgba(24,8,4,.88);paint-order:stroke fill;text-shadow:0 10px 30px rgba(10,2,0,.75)}
.p{font-family:R;line-height:1.3;white-space:nowrap}
.c{font-family:M;font-weight:700;font-size:78px;line-height:1.3;color:#fff;white-space:nowrap;-webkit-text-stroke:13px rgba(10,6,10,.90);paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,8,.6)}.c b{color:#ffcf4a;font-weight:700}
.d{font-family:M;font-weight:600;font-size:34px;line-height:1.4;color:#fff;-webkit-text-stroke:7px rgba(8,6,10,.78);paint-order:stroke fill}
.l{font-family:M;font-weight:700;font-size:46px;line-height:1.2;color:#fff;-webkit-text-stroke:8px rgba(10,16,40,.9);paint-order:stroke fill;white-space:nowrap}
</style>'''
W=[w for w in json.load(open('../audio/w.json'))['words']];S=dict(EXTRA);C=[];i=0
for p in P:
    skip=p.startswith('!');q=p.lstrip('!').split();seg=W[i:i+len(q)];assert [a for a,_,_ in seg]==q,(q,[a for a,_,_ in seg]);i+=len(q);C.append(dict(t=[s for _,s,_ in seg],e=seg[-1][2],show=not skip))
    if not skip:
        for k in range(len(q)): S[f'cap{len(C)-1}_{k}']=(150,'<div class=c>'+' '.join(f'<b>{w}</b>' if j==k else w for j,w in enumerate(x.replace('।','') for x in q))+'</div>')
assert i==len(W),(i,len(W));json.dump(C,open('caps.json','w'))
os.makedirs('s',exist_ok=True);items=list(S.items());b=0
while items:
    h=0;take=[]
    while items and h+items[0][1][0]<9000: take.append(items.pop(0));h+=take[-1][1][0]
    open('p.html','w').write('<html>'+CSS+'<body>'+''.join(f'<div class=row style="height:{v[0]}px">{v[1]}</div>' for k,v in take)+'</body></html>')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size=1080,{h}','--virtual-time-budget=4000','--screenshot=p.png',f'file://{os.getcwd()}/p.html'],capture_output=True)
    im=cv2.imread('p.png',-1);assert im.shape[0]>=h,(im.shape,h);y=0
    for k,v in take:
        r=im[y:y+v[0]];x=np.where(r[:,:,3].max(0)>8)[0]
        if k.startswith('cap') and (x[0]<30 or x[-1]>1050): print('WIDE',k,x[0],x[-1])
        cv2.imwrite(f's/{k}.png',r);y+=v[0]
    b+=1
print(len(S),'sprites',b)
