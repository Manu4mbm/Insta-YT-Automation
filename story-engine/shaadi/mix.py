import sys;sys.path.insert(0,'src')
from mixlib import *
from scenes import TL
A='/home/claude/';BK=A+'bikaner/audio/';JH=A+'jhansi/audio/';JP=A+'jaipur/audio/';W=A+'himalaya/audio/wind1.mp3';import json
_o,_n=json.load(open('src/map.json'));RT=lambda x:float(np.interp(x,_o,_n))
class M2(Mix):
    def put(s,p,at,dur,*a,**k): super().put(p,RT(at),RT(at+dur)-RT(at) if dur>2 else dur,*a,**k)
m=M2(TL[-1][2],'audio/music.mp3',mg=-2.0,duck=.50)
th=lambda t,g=-12:m.put(JP+'thud.mp3',t-.02,1.0,g,.002,.6,.20)
m.put(JH+'dhol.mp3',0,3.2,-15,.02,.4,.1);m.put(JH+'horse.mp3',0,3.1,-20,.1,.4,.5);m.put(BK+'laugh.mp3',0,3.1,-25,.1,.5,1)
m.put(JP+'birds.mp3',3.1,2.9,-17,.2,.5,.5);m.put(JP+'water.mp3',3.1,2.9,-20,.2,.5,2)
m.put(BK+'laugh.mp3',5.9,4.7,-23,.2,.6,1);m.put(BK+'hiss.mp3',5.9,4.7,-24,.2,.6,1);m.put(BK+'quill.mp3',8.2,2.3,-16,.1,.2,1)
for t,d in((10.70,.75),(11.86,.9),(13.28,.6),(14.18,.7)): m.put(BK+'quill.mp3',t,d,-11,.03,.1,2+t-10)
th(15.72,-10);m.put('coins',15.60,2.3,-11,.02,.7,.45)
m.put(W,18.4,8.0,-24,.3,.8,3)
for i,t in enumerate((18.9,19.95,20.9,21.95,23.1,24.2,25.35)): m.put(BK+'chisel.mp3',t,.45,-20 if i%2 else -17,.002,.2,.15+.6*(i%3),lp=3800)
th(21.76,-13);th(24.47,-11)
m.put(BK+'hiss.mp3',26.4,3.9,-25,.2,.6,4);m.put(BK+'drop.mp3',27.84,.9,-15,.002,.5,.15);m.put(BK+'drop.mp3',29.30,.9,-15,.002,.5,.15)
m.put('coins',30.4,1.6,-19,.1,.8,1.6);m.put(BK+'drop.mp3',31.98,.9,-13,.002,.5,.15)
for i in range(12): m.put(BK+'drop.mp3',35.06+i*.095,.09,-21+i*.5,.002,.05,.17)
th(36.20,-9);m.put('coins',36.16,1.9,-13,.02,.8,.5)
m.put(W,37.2,8.7,-21,.3,1.0,8);m.put(BK+'hiss.mp3',37.2,8.7,-27,.3,1.0,2);th(39.42,-15);th(40.60,-14);th(44.46,-10)
m.done(TL)
