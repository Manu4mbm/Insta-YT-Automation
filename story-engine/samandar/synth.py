# two made-up maps in true vertical scale: a row of rock pillars (city heights) and a beach town (66 m)
import numpy as np,cv2,os
def save(k,h,A,B):
    H,W=h.shape;os.makedirs(f'data/{k}',exist_ok=True);A.tofile(f'data/{k}/alb.u8');np.stack([h,np.maximum(h,0)],-1).astype(np.float32).tofile(f'data/{k}/g.f32');B.tofile(f'data/{k}/b.u8');open(f'data/{k}/dim.txt','w').write(f'{W} {H}')
g=np.random.default_rng(7)
def blocks(B,A,x,y,R,bw,hm,bs,seed):
    g=np.random.default_rng(seed);yy,xx=np.mgrid[-R:R+1,-R:R+1];iu,iv=(xx+R)//(bw+1),(yy+R)//(bw+1);road=((xx+R)%(bw+1)==0)|((yy+R)%(bw+1)==0);r=np.hypot(xx,yy)/R;q=g.random((80,80));k=q[iu,iv];h=hm*(np.exp(-(r*1.7)**2)*(.3+.9*k**1.5)+.14+.12*k)*(r<.96)*(k>.2);h=np.where(road,0,h);s=(slice(y-R,y+R+1),slice(x-R,x+R+1));ok=h>.6;B[s]=np.where(ok,np.clip(h/bs,0,255),B[s]).astype(np.uint8);c=g.random((80,80,1))*.25+.62;col=(c[iu,iv]*np.array((250,246,240))).clip(0,255);A[s][...,:3][ok]=col[ok]
# ---- pillars: metres above the sea (rounded, common reference values)
CITY=[('mum',14),('kol',9),('pat',53),('ahm',53),('del',216),('jai',431),('ben',920)]
W,H=2816,2816;h=np.full((H,W),-40.,np.float32);A=np.zeros((H,W,4),np.uint8);A[...,:3]=(60,90,70);B=np.zeros((H,W),np.uint8);n=cv2.resize(g.random((60,100)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(g.random((240,400)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:H,0:W];POS={}
P=dict(kol=(840,960),mum=(1030,1010),pat=(960,850),ahm=(1150,880),**{'del':(1290,760)},jai=(1480,800),ben=(1650,690))
for i,(c,m) in enumerate(CITY):
    x,y=P[c];R=74;r=np.hypot(xx-x,yy-y)+10*(n-.5)+7*(n2-.5);a=np.arctan2(yy-y,xx-x);r=r+4*np.sin(a*5+i)+3*np.sin(a*9+i*2);k=r<R;h[k]=m+(-2.2*np.clip((r[k]-R+16)/16,0,1)**2)/.36*.6;gr=(n2[k,None]*.5+.6)*np.array((60,150,96));A[k,:3]=gr.clip(0,255).astype(np.uint8);blocks(B,A,x,y,46,7,17 if m<100 else 24,.25,i+3);POS[c]=(x,y,m)
save('pil',h,A,B)
# ---- beach town: 1 m = 3 px
W,H=1536,2560;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);n=cv2.resize(g.random((14,14)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);co=980+34*(n-.5)*2+18*np.sin(xx/130);d=co-yy   # inland distance
h=np.where(d<0,np.maximum(-30,d*.035-.02),np.where(d<150,d*.0155,2.35+np.clip(d-150,0,900)*.0022)).astype(np.float32);A=np.zeros((H,W,4),np.uint8);nn=cv2.resize(g.random((400,400)).astype(np.float32),(W,H));sand=np.array((150,205,236))*(.88+.18*nn[...,None]);gnd=np.array((112,128,124))*(.85+.2*nn[...,None]);A[...,:3]=np.where((d<128)[...,None],sand,gnd).clip(0,255)
rd=(d>=128)&(d<158);A[rd,:3]=(74,72,70);ln=(np.abs(d-143)<1.6)&((xx%34)<18);A[ln,:3]=(230,236,240);B=np.zeros((H,W),np.uint8);bw=54;gap=20;r=np.random.default_rng(21)
for iy in range(12):
    for ix in range(-1,21):
        x0=ix*(bw+gap)+(iy%2)*18+20;y1=int(980-176-iy*(bw+gap+6));y0=y1-bw;w=int(bw*r.uniform(.72,1.05));dd=int(bw*r.uniform(.75,1.0))
        if y0<4 or x0<0 or x0+w>=W: continue
        u=r.random();m=r.uniform(12,30) if u<.42 else r.uniform(30,58) if u<.80 else r.uniform(72,98)
        if iy==0 and ix==10: m=66.;w=bw;dd=bw
        if u<.06 and not(iy==0 and ix==10): A[y0:y1,x0:x0+w,:3]=(70,150,90);continue
        B[y1-dd:y1,x0:x0+w]=int(m*3/1.2);tone=np.array((235,232,226))*r.uniform(.72,1.);A[y1-dd:y1,x0:x0+w,:3]=tone;A[y1-dd+6:y1-dd+18,x0+6:x0+20,:3]=(120,120,124)
        if iy==0 and ix==10: print('66 m tower at',x0+w/2,y1-dd/2,'front',y1)
save('tow',h,A,B)
import json;json.dump(POS,open('data/pil/pos.json','w'))
