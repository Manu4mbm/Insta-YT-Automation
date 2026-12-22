import json,numpy as np
from mesh import *
from scipy.ndimage import map_coordinates
W=json.load(open('../data/osm_xy.json'))['W'];G=np.load('../bin/G.npy')
pts=[];idx=[]
for i,w in W.items():
    t=w['tags']
    if t.get('highway') in('footway','steps','path','pedestrian','service'):
        P=np.array(w['pts']);s=np.stack([P[:,0]*U[0]+P[:,1]*U[1],P[:,0]*VV[0]+P[:,1]*VV[1]],1)
        if (s[:,0]>-215).all() and (s[:,0]<262).all() and (s[:,1]>-24).all() and (s[:,1]<215).all():
            L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
            if L<14: continue
            idx+=[len(pts),len(P)];pts+= [(x,y,0) for x,y in P]
np.array(pts,np.float32).tofile('../bin/ppath.bin');np.array(idx,np.int32).tofile('../bin/ppidx.bin');print(len(idx)//2,'paths')
