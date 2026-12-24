import sys;sys.path.insert(0,'src')
from mixlib import *
H='/home/claude/himalaya/audio/';D='/home/claude/delhi/audio/';C='/home/claude/chola/audio/';TL=[('trace',0,9.4),('isl',9.4,13.1),('rise',13.1,18.4),('sea',18.4,22.8),('river',22.8,28),('end',28,33.6)]
m=Mix(33.6,'audio/music.mp3',mg=-6.0,duck=0.)
m.put('scrape',0,9.45,-7,.01,.25,.2);m.put('scrape',9.93,.65,-9,.01,.1,9.5)
for x in(10.85,11.07,11.29,11.86,12.06,12.28): m.put(D+'digs.mp3',x-.03,.16,-10,.004,.10,2.1)
m.put('rise',13.0,5.6,-9,.2,.9,1.6);m.put(H+'quake1.mp3',13.15,1.4,-12,.02,1.0,1.0)
m.put('wave',17.9,6.0,-8,.5,1.6,.0);m.put(C+'sea.mp3',20.5,13.1,-23,1.5,1.5,6.0)
for x in(.48,9.78,10.62,11.95,13.28,14.0,15.0,16.1,18.43,19.3,20.6,20.9,22.83,24.78,28.03,28.38,29.63): m.put(D+'mallet.mp3',x,.22,-15,.002,.14,3.0,lp=3000)
m.done(TL)
