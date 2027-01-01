# vertical Short cut from chapter 9 (1947): short.py prep | render | still t1,t2 | out.mp4
import sys,json,math,os,subprocess
sys.path.insert(0,'src')
q=open('src/comp.py').read().split('exec(compile(')[0].replace('W,H=1920,1080','W,H=1080,1920').replace("a=cv2.imread(f'titles/s/{n}.png',-1)","a=cv2.imread(f'titles/sv/{n}.png',-1) if os.path.exists(f'titles/sv/{n}.png') else cv2.imread(f'titles/s/{n}.png',-1)")
exec(compile(q,'comp','exec'),globals())
d_=open('src/draw.py').read();exec(compile(d_[:d_.index('# ---------------- 1')],'draw','exec'),globals())
from tl import shot,ky,g,rows
from base import write
T0=g(5,51.33)-.12;S=lambda x:g(5,x)-T0;END=S(115.9)+1.9;N_=int(round(END*30))
L=lambda x:x
SH=[('s1','P',0,S(64.2),None),
('s2','I',S(64.2),S(68.45),shot('I',[(0,(88.0,11.5,0,55,0,62,46)),(1,(89.5,10.5,0,50,4,60,46))],hl=.6)),
('s3','P',S(68.45),S(73.45),None),('s4','P',S(73.45),S(79.5),None),
('s5','I',S(79.5),S(102.9),shot('I',[(0,(70.5,19.0,0,30,6,58,46)),(.34,(80.5,15.0,0,55,2,66,46)),(1,(82.0,14.6,0,59,0,66,46))],hl=.6)),
('s6','P',S(102.9),S(106.55),None),
('s7','I',S(106.55),END,shot('I',[(0,(83.0,19.5,0,58,0,64,46)),(.62,(86.5,16.0,0,48,2,62,46)),(1,(89.5,13.0,0,36,4,58,46))],hl=[(S(111.5),0),(S(113.2),1)]))]
FV=[(n,k,int(round(a*30)),int(round(b*30)),s,a,b) for n,k,a,b,s in SH]
CP="""51.33 55.53 जून | 1947।~2 || भारत आज़ाद | होने वाला है,
55.53 64.2 और लंदन में || एक फ़ाइल घूम || रही है। || ब्रिटेन का || रक्षा मंत्रालय || चाहता है कि || भारत आज़ाद हो, || पर अंडमान || ब्रिटेन के पास रहे।
64.2 68.48 वजह? || ऑस्ट्रेलिया और || पूर्वी एशिया का || हवाई रास्ता।
68.48 73.49 9 जून को || अख़बार में || ख़बर भी छपी, कि || ये टापू ब्रिटेन || को मिलेंगे।
73.49 79.53 वायसराय || माउंटबेटन ने || लंदन को चेताया: || ऐसा किया, तो || पूरा भारत || भड़क उठेगा।
79.53 89.82 तभी एक और || दावेदार आ गया। || मुस्लिम लीग की || दलील थी, कि || कराची से || चटगाँव के || समुद्री रास्ते पर, || पाकिस्तान को || कोयला भरने का || ठिकाना चाहिए।
89.82 94.47 नेहरू का || जवाब था, कि || ये टापू उस || सीधे रास्ते पर || हैं ही नहीं।
94.47 100.09 नक्शे पर ख़ुद || देख लीजिए। || कराची से चलिए, || श्रीलंका घूमिए, || और चटगाँव || पहुँचिए।
100.09 106.55 अंडमान सैकड़ों || किलोमीटर दूर || रह गया! || 5 जुलाई को || जिन्ना ने लंदन || तार भी भेजा।
106.55 112.55 पर आख़िर में, || लंदन की कमेटी ने || मान लिया, कि || इन्हें भारत से || अलग नहीं किया || जा सकता।
112.55 116.0 और इस तरह, || ये टापू || भारत के हिस्से || में आए।"""
def caps():
    J5=json.load(open('audio/w5.json'));R=[w for c in J5['chunks'] for w in c[2]];O=[]
    for l in CP.split('\n'):
        a,b,tx=l.split(' ',2);a,b=float(a),float(b);r=[w for w in R if a-.02<=w[0]<b-.02];u=[0];t=[r[0][0]]
        for w in r: u+=[u[-1]+1e-6,u[-1]+len(w[2])];t+=[w[0],min(b,w[1])]
        ph=[[x for x in p.replace('|',' ').split()] for p in tx.split('||')];W_=[];k=0;tot=sum(len(x.split('~')[0])*(float(x.split('~')[1]) if '~' in x else 1) for p in ph for x in p)
        for p in ph:
            o=[]
            for x in p: n,m=(x.split('~')+['1'])[:2];s=np.interp(k/tot*u[-1],u,t);k+=len(n)*float(m);e_=np.interp(k/tot*u[-1],u,t);o.append([n,round(float(S(s)),2),round(float(S(e_)),2)])
            O.append(o)
    return O
CA=caps()
CSSX=""".row{width:1080px!important}body{width:1080px!important}.c{font-family:M;font-weight:700;font-size:74px;line-height:1.3;color:#fff;white-space:nowrap;-webkit-text-stroke:12px rgba(4,12,28,.92);paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,8,24,.6)}.c b{color:#ffcf4a;font-weight:700}"""
def sprites():
    sys.path.insert(0,os.path.abspath('titles'));os.chdir('titles');import mk
    h2=lambda a,b,f=92:f'<div class=H style="font-size:{f}px">{a}</div><div class=H style="font-size:{f}px"><b>{b}</b></div>';SS={'v_t':(330,'<div class=N style="font-size:190px;line-height:1.05">1947</div><div class=H style="font-size:80px">अंडमान जाते-जाते बचा!</div>'),'v_mod':(270,'<div class=S style="font-size:46px">ब्रिटेन का रक्षा मंत्रालय:</div>'+h2('भारत आज़ाद हो, पर','अंडमान हमारे पास रहे',66)),'v_air':(250,h2('वजह?','हवाई रास्ता')),'v_dec':(250,h2('भारत से अलग','नहीं किया जा सकता',82)),'v_fin':(330,h2('और अंडमान','भारत का हिस्सा बना',86)+'<div class=S style="font-size:40px;margin-top:10px">पूरी कहानी चैनल पर, लंबे वीडियो में</div>'),
     'v_src':(52,'<div class=s>स्रोत: Live History India; Historic Alleys</div>'),'v_coal':(190,'<div class="L g" style="white-space:normal;width:880px;font-size:42px;text-align:center">मुस्लिम लीग की दलील: रास्ते में कोयला भरने का ठिकाना चाहिए</div>'),'v_neh':(190,'<div class="L y" style="white-space:normal;width:880px;font-size:42px;text-align:center">नेहरू का जवाब: ये टापू इस सीधे रास्ते पर हैं ही नहीं</div>')}
    for i,c in enumerate(CA):
        for k in range(len(c)): SS[f'cap{i}_{k}']=(150,'<div class=c>'+' '.join((f'<b>{w[0]}</b>' if j==k else w[0]) for j,w in enumerate(c))+'</div>')
    os.makedirs('sv',exist_ok=True);it=list(SS.items())
    while it:
        h=0;take=[]
        while it and h+it[0][1][0]<8500: take.append(it.pop(0));h+=take[-1][1][0]
        open('pv.html','w').write('<!DOCTYPE html><html>'+mk.CSS.replace('</style>',CSSX+'</style>')+'<body>'+''.join(f'<div class=row style="height:{v[0]}px">{v[1]}</div>' for k,v in take)+'</body></html>')
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--default-background-color=00000000',f'--window-size=1080,{h}','--virtual-time-budget=4000','--screenshot=pv.png',f'file://{os.getcwd()}/pv.html'],capture_output=True);im=cv2.imread('pv.png',-1);y=0
        for k,v in take:
            c=im[y:y+v[0]];xs=np.nonzero(c[...,3].max(0))[0]
            if xs[0]<20 or xs[-1]>1059: print('wide',k,xs[0],xs[-1])
            cv2.imwrite(f'sv/{k}.png',c);y+=v[0]
    os.chdir('..');print(len(SS),'sprites')
VIM=None
def pic(t,a,b,c0,c1,dark=0):
    global VIM
    if VIM is None: VIM=cv2.imread('img/londonv.png')
    h,w=VIM.shape[:2];u=(t-a)/(b-a);u=.7*u+.3*e(u);c=[p+(q_-p)*u for p,q_ in zip(c0,c1)];z=max(1.,c[2]);k=max(W/w,H/h)*z;hw,hh=W/2/k/w,H/2/k/h;cx=min(1-hw,max(hw,c[0]));cy=min(1-hh,max(hh,c[1]));M=np.float32([[k,0,W/2-cx*w*k],[0,k,H/2-cy*h*k]]);o=cv2.warpAffine(VIM,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    rg=random.Random(8)
    def dr(L_):
        for i in range(120):
            x=rg.uniform(.20,.82);s_=rg.uniform(.9,1.5);y=((rg.random()+t*s_)%1)*.46;X=x*w*k+M[0,2];Y=y*h*k+M[1,2];Y2=(y+rg.uniform(.008,.02))*h*k+M[1,2]
            if 0<X<W and 0<Y<H: cv2.line(L_,(int(X/2),int(Y/2)),(int(X/2)-1,int(Y2/2)),(50,42,34),1,cv2.LINE_AA)
    glow(o,dr,.8)
    if dark: o=cv2.convertScaleAbs(o,alpha=1-dark)
    return cv2.multiply(o,np.repeat(VG8,3,2),scale=1/255.)
HV=lambda im,n,t,a,b,cy,s=1.: cen(im,n,540,cy,fade(t,a,b),s*pop(t,a))
def drawv(im,n,t,c):
    top(im,1);top(im,.5)
    if n=='s1':
        o=fade(t,-1,S(58.3));cen(im,'v_t',540,330,o);a=S(58.6);o=fade(t,a,S(64.3));cen(im,'f_gb',540,250,o,pop(t,a));cen(im,'v_mod',540,480,o)
    if n=='s2':
        HV(im,'v_air',t,S(64.3),S(68.5),300);a=S(64.9);o=fade(t,a,S(68.5));Q=np.vstack([arc3(c,(67,20),PB,2.6,120),arc3(c,PB,(103.5,1.3),1.4)]);k=e((t-a)/2.2);dashes(im,Q,k,o,GOLD,9);j=max(2,int(179*k));arrow(im,Q[j],Q[j]-Q[j-2],o,GOLD,1.1);pin(im,c(*PB),o,(120,255,125))
    if n=='s3': o=fade(t,S(68.6),S(73.6),.2);cen(im,'news',540,800+50*(1-e((t-S(68.6))/.35)),o,1.18*pop(t,S(68.6)))
    if n=='s4': o=fade(t,S(73.7),S(79.6),.2);cen(im,'tel1',540,800+50*(1-e((t-S(73.7))/.35)),o,1.02*pop(t,S(73.7)))
    if n=='s6': o=fade(t,S(103),S(106.7),.2);cen(im,'tel2',540,800+50*(1-e((t-S(103))/.35)),o,1.02*pop(t,S(103)))
    if n=='s5':
        E=S(103);label(im,'kar',c(*KAR),t,S(83.9),E,20,-62,True,GRN);label(im,'ctg',c(*CTG),t,S(84.6),E,0,-62,True,GRN);a=S(80.6);cen(im,'f_pk',540,300,fade(t,a,S(86)),1.1*pop(t,a));HV(im,'v_coal',t,S(86.2),S(89.9),300);HV(im,'v_neh',t,S(90.4),S(100),300)
        Q=path(c,[KAR,(66.4,22.5),(69.5,18.5),(72.5,14),(74.8,9.5),(77.3,6.6),(80.2,5.4),(82.3,6.3),(84.5,10),(87.5,15),(90.3,19.5),CTG],240);a=S(95.9);o=fade(t,a,E);k=.30*e((t-a)/1.4)+.25*e((t-S(97.5))/1.1)+.45*e((t-S(98.8))/1.4);dashes(im,Q,k,o,GOLD,9);j=max(2,int(239*k))
        if k>.02: arrow(im,Q[j],Q[j]-Q[j-2],o,GOLD,1.1)
        a=S(100.3);o=fade(t,a,E);A=c(86.8,13.5);B=c(92.3,12.2);u=e((t-a)/.6);poly(im,A3([A,A+(B-A)*u]),RED,8,o);arrow(im,A+(B-A)*u,B-A,o,RED,.8);arrow(im,A,A-B,o*u,RED,.8);cen(im,'far',540,300,fade(t,a+.3,E),1.4*pop(t,a+.3));oval(im,c,o,t,CY,5)
    if n=='s7': HV(im,'v_dec',t,S(109.5),S(112.9),300);a=S(113.0);oval(im,c,fade(t,a,999),t,GOLD,7);HV(im,'v_fin',t,a,999,330)
    cen(im,'v_src',540,1600,.9)
    if n in('s1','s3','s4','s6'): cen(im,'n_para' if n!='s1' else 'n_ai',540,1650,.9)
    for i,p in enumerate(CA):
        a=p[0][1]-.05;b=(CA[i+1][0][1]-.05) if i+1<len(CA) else S(115.9)+.25
        b=min(b,p[-1][2]+.5)
        if a<=t<b: k=max([j for j,w in enumerate(p) if w[1]-.05<=t] or [0]);cen(im,f'cap{i}_{k}',540,1440,min(1,(t-a)/.08+.35),.9+.1*back((t-a)/.18))
PC={'s1':((.5,.46,1.0),(.52,.62,1.35),0),'s3':((.40,.70,1.35),(.42,.68,1.45),.35),'s4':((.5,.30,1.25),(.5,.34,1.36),.35),'s6':((.45,.72,1.4),(.46,.70,1.5),.35)}
def fr(f,raw):
    x=[q for q in FV if q[2]<=f<q[3]][0];t=f/30
    if x[1]=='P': im=pic(t,x[5],x[6],*PC[x[0]][:2],dark=PC[x[0]][2]);c=None
    else: im=raw;c=Cam('I',dict(D,**x[4](t,x[5],x[6])))
    return im,x[0],t,c
if __name__=='__main__':
    m=sys.argv[1]
    if m=='prep':
        sprites()
        for x in FV:
            if x[1]!='P': write(rows(x),f'out/tl_{x[0]}.txt');print(x[0],x[3]-x[2])
        print('length',round(END,1),len(CA),'captions')
    elif m=='still':
        for v in map(float,sys.argv[2].split(',')):
            f=int(v*30);x=[q for q in FV if q[2]<=f<q[3]][0];raw=None
            if x[1]!='P': subprocess.run(['./long3',f'out/tl_{x[0]}.txt','540','960','0','99999','1','none','out/zv_',str(f-x[2])],env=dict(os.environ,DIR='I'),capture_output=True);raw=cv2.resize(cv2.imread(f'out/zv_{f-x[2]:05d}.ppm'),(W,H),interpolation=cv2.INTER_CUBIC)
            im,n,t,c=fr(f,raw);drawv(im,n,t,c);cv2.imwrite(f'out/sv_{v:05.1f}.png',cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
    else:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{T0:.3f}','-t',f'{END:.3f}','-i','audio/final.wav','-af',f'afade=t=in:d=0.05,afade=t=out:st={END-1.2:.2f}:d=1.2','out/short.wav'])
        wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','out/short.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','28M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',m],stdin=subprocess.PIPE);prev=None
        for x in FV:
            rd=subprocess.Popen(['ffmpeg','-v','error','-i',f'scenes/{x[0]}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE) if x[1]!='P' else None
            for f in range(x[2],x[3]):
                raw=np.frombuffer(rd.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy() if rd else None
                im,n,t,c=fr(f,raw);u=(f-x[2]+1)/8
                if prev is not None and u<1: im=cv2.addWeighted(im,e(u),prev,1-e(u),0)
                if f==x[3]-1: last=im.copy()
                drawv(im,n,t,c);wr.stdin.write(im.tobytes())
            prev=last
        wr.stdin.close();wr.wait();print('done',N_)
