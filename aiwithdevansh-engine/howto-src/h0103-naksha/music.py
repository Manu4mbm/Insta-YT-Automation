# Original music and sounds for h0103-naksha, made in code. 120 bpm; every cut lands on a beat.
import numpy as np, sys
from scipy.signal import lfilter, butter, sosfilt
from scipy.io import wavfile
SR=48000; D=26.5; n=int(SR*D); rng=np.random.default_rng(3); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3)
def put(x,t,g=1,pan=0,bus=None):
    i=int(t*SR); 
    if i<0 or i>=n: return
    b=bus or (L,R); b[0][i:i+len(x)]+=x*g*np.sqrt((1-pan)/2)*1.414; b[1][i:i+len(x)]+=x*g*np.sqrt((1+pan)/2)*1.414
tt=lambda d: np.arange(int(SR*d))/SR
f=lambda m: 440*2**((m-69)/12)
lp=lambda x,c,o=2: sosfilt(butter(o,c,'low',fs=SR,output='sos'),x); hp=lambda x,c,o=2: sosfilt(butter(o,c,'high',fs=SR,output='sos'),x); bp=lambda x,a,b: sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def kick(): t=tt(.32); return np.sin(2*np.pi*(48*t+ (150-48)*(1-np.exp(-t*34))/34))*np.exp(-t*11)+.25*np.exp(-t*400)*rng.standard_normal(len(t))
def clap(): t=tt(.22); x=bp(rng.standard_normal(len(t)),900,5200); e=sum(np.exp(-np.maximum(t-o,0)*(28 if o>.02 else 160))*(t>=o) for o in (0,.011,.022)); return x*e*.8
def hat(o=0): t=tt(.16 if o else .05); return hp(rng.standard_normal(len(t)),7500)*np.exp(-t*(26 if o else 90))
def dhol(m,d=.2,b=1): t=tt(d); p=f(m); return (np.sin(2*np.pi*(p*t+p*.35*(1-np.exp(-t*45))/45))*np.exp(-t*20)+.35*np.sin(2*np.pi*p*1.98*t)*np.exp(-t*32)+.18*bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*90)*b)
def pluck(m,d=.9,br=.5,dec=.995):
    p=int(SR/f(m)); b=lp(rng.uniform(-1,1,p),2500+6500*br); N=int(SR*d); x=np.zeros(N); x[:p]=b
    a=np.zeros(p+2); a[0]=1; a[p]=-dec*.5; a[p+1]=-dec*.5; y=lfilter([1],a,x); return y/np.max(np.abs(y)+1e-9)*np.exp(-tt(d)*1.6)
def bass(m,d): t=tt(d); x=sum(np.sin(2*np.pi*f(m)*k*t)/k for k in (1,2,3,4)); return lp(x,520)*np.minimum(1,t*200)*np.exp(-t*3.2)
def pad(ms,d,c=1400): t=tt(d); x=sum(((f(m)*(1+e)*t)%1)*2-1 for m in ms for e in (-.004,.003)); return lp(x,c)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6)/len(ms)
def bell(m,d=1.2): t=tt(d); return sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*k) for r,a,k in ((1,1,4),(2.0,.5,6),(3.01,.3,9),(5.2,.15,14)))
def whoosh(d=.35,up=True): t=tt(d); x=rng.standard_normal(len(t)); k=np.linspace(0,1,len(t)); a=lp(x,900); b=hp(x,2500)*.6; w=k if up else 1-k; return (a*(1-w)+b*w)*np.sin(np.pi*k)**1.5
def pop(m): t=tt(.12); p=f(m); return np.sin(2*np.pi*(p*t+p*.5*(1-np.exp(-t*60))/60))*np.exp(-t*38)
def tick(): t=tt(.03); return bp(rng.standard_normal(len(t)),1800,6500)*np.exp(-t*190)+.5*np.sin(2*np.pi*900*t)*np.exp(-t*220)
music=(np.zeros_like(L),np.zeros_like(L)); drums=(np.zeros_like(L),np.zeros_like(L)); duck=np.ones(len(L))
CH=[(59,[59,62,66]),(55,[55,59,62]),(62,[57,62,66]),(57,[57,61,64])] # Bm G D A
def k_on(t): return t<14 or 17.5<=t<21 or 21<=t<24.5
for b in range(53):
    t=b*.5
    if t>=24.5: break
    if k_on(t) and not (8.0<=t<8.5) and not(21<=t<24.5 and b%2):
        put(kick(),t,.72,0,drums); i=int(t*SR); m=np.arange(int(.28*SR))/SR; duck[i:i+len(m)]=np.minimum(duck[i:i+len(m)],.35+.65*np.minimum(1,m/.24))
    if b%2 and (t<14 or 17.5<=t<24.5): put(clap(),t,.34,.05,drums)
    for s in range(4):
        q=t+s*.125
        if 14<=t<17.5: 
            if s==2: put(hat(),q,.08,.3,drums)
        else: put(hat(s==2),q,(.13 if s==2 else .07),.25 if s%2 else -.2,drums)
    # dholak-style answer pattern
    pat={0:[(0,50),(.375,62)],1:[(.125,62),(.25,57)],2:[(0,50),(.25,62)],3:[(.125,57),(.25,62),(.375,64)]}[b%4]
    for o,m in pat: put(dhol(m),t+o,(.3 if not 14<=t<17.5 else .2),.15,drums)
for bar in range(13):
    t0=bar*2.0; root,ch=CH[bar%4]
    for s in range(16):
        t=t0+s*.125
        if t>=24.5: break
        night=14<=t<17.5
        if s%2==1 and not night and s%4!=1 or s in (0,): put(bass(root-24 if root>57 else root-12,.3),t,.34 if not night else .3,0,music)
        seq=[0,1,2,1,0,2,1,2]; o=12 if s%8<4 else 24
        if not night or s%2==0: put(pluck(ch[seq[s%8]]+o,.8,.35 if night else .6),t,(.26 if night else .34)*(1 if s%4==0 else .72),-.45 if s%2 else .45,music)
    if t0<24: put(pad([c for c in ch]+[ch[0]+12],2.3,2600 if not 14<=t0<17 else 1000),t0,.11 if not 14<=t0<17 else .2,0,music)
# tune over the build and the last part
mel=[(8.5,78),(9,76),(9.25,74),(9.5,71),(10,74),(10.5,76),(10.75,78),(11,81),(11.5,78),(12,76),(12.25,74),(12.5,76),(13,78),(13.5,83),(17.5,83),(18,81),(18.5,78),(19,76),(19.5,86),(20,83),(20.5,81),(21,78),(21.5,76),(22,74),(22.5,76),(23,71),(23.5,74),(24,76)]
for t,m in mel: put(pluck(m,1.1,.9,.997),t,.46,0,music)
# riser into the build
t=tt(.5); put(hp(rng.standard_normal(len(t)),3000)*(t/.5)**2,8.0,.16,0)
for c in (2.5,5,14,17.5,21,24.5): put(whoosh(.34),c-.24,.3,0)
# sounds to picture
put(whoosh(.3,False),2.52,.35); put(kick(),2.9,.6); t=tt(.05); put(hp(rng.standard_normal(len(t)),2500)*np.exp(-t*90),3.68,.6); put(hp(rng.standard_normal(len(t)),2500)*np.exp(-t*90),3.76,.45); put(whoosh(.5,False),3.9,.28); put(pop(74),4.45,.5)
P="Is naksha ko furnished 3D ghar bana do. Andar sab dikhe. Din-raat ka button bhi do."
for i,c in enumerate(P):
    if c!=' ': put(tick(),5+.4+2.35*(i+1)/len(P),.42*(.8+.4*rng.random()),rng.uniform(-.3,.3))
put(bell(86),7.93,.22); put(bell(90),8.0,.2)
sc=[59,62,64,66,69,71,74,76,78,81,83,86]; N=57
for i in range(N): a=.32+.6*i/N; put(pop(sc[i*len(sc)//N]+(0 if i%2 else 12)),8.5+(.55+4.7*(a+.05))/1.05,.34,np.sin(i*1.7)*.6)
for k in range(8): put(lp(rng.standard_normal(int(.3*SR)),300)*np.exp(-tt(.3)*16),8.5+(.55+4.7*(.05+k*.025))/1.05,.7)
put(tick(),14.5,1); put(pop(66),14.5,.5); put(bell(78,2.5),15.2,.13,.3); put(bell(83,2.5),15.7,.11,-.3)
S="sofa hara kar do"
for i,c in enumerate(S):
    if c!=' ': put(tick(),17.5+.35+1.15*(i+1)/len(S),.4,rng.uniform(-.3,.3))
put(pop(74),19.12,.5)
for i,m in enumerate((74,78,81,86,90)): put(bell(m,1),19.5+i*.05,.16,(-1)**i*.4)
for i in range(3): put(kick(),21.24+i*.28,.35); put(pop(62+i*4),21.26+i*.28,.3)
for m in (47,59,62,66,71,78): put(pluck(m,2,.8,.998),24.5,.4,0)
put(kick(),24.5,.9); put(clap(),24.5,.4); put(bell(83,2),24.55,.2); put(pluck(78,1.6,.9,.998),25.5,.3); put(pluck(83,1.6,.9,.998),25.75,.3)
for b,(x,y) in enumerate(((music[0],L),(music[1],R))): y+=x*duck
L+=drums[0]; R+=drums[1]
# small room
rv=rng.standard_normal(int(.9*SR))*np.exp(-tt(.9)*6.5); rv=lp(hp(rv,300),6000); from scipy.signal import fftconvolve
m=(music[0]+music[1])/2*duck; w=fftconvolve(m,rv)[:len(L)]*.02; L+=w; R+=np.roll(w,int(.013*SR))
x=np.stack([L[:n],R[:n]],1); e=np.ones(n); k=int(.25*SR); e[-k:]=np.linspace(1,0,k); x*=e[:,None]; x=np.tanh(x/np.percentile(np.abs(x),99.7)*.85); wavfile.write(sys.argv[1],SR,(x*.89*32767).astype(np.int16))
