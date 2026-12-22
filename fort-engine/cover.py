import sys;sys.path.insert(0,'/home/claude/amer/src')
import os;os.chdir('/home/claude/amer/src')
from env import *
e=dict(ENV['dusk']);
R=[row(P3(205,165,82),P3(18,-48,52),44,e,t=26,cut=1,bp=.5,right=0),row(P3(205,165,82),P3(18,-48,52),44,e,t=26,cut=1),
   row(P3(150,150,66),P3(44,-40,54),44,e,t=26,cut=1,bp=.46)]
np.array(R,np.float32).tofile('/home/claude/amer/bin2/cover.f32')
