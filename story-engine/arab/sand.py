# glowing sediment paths: Indus river -> canyon -> fan
import json,numpy as np,struct
from geo import pa
G=json.load(open('/home/claude/himalaya/data/ne_10m_rivers_lake_centerlines.geojson'));L=[]
for f in G['features']:
    if (f['properties'].get('name') or '').startswith('Indus'):
        g=f['geometry'];L+=(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']])
P=[np.array(l)[:,:2] for l in L];print([(len(p),p[0].round(1).tolist(),p[-1].round(1).tolist()) for p in P])
# chain the pieces from the mountains to the sea
P=[p if p[0][1]>p[-1][1] else p[::-1] for p in P];P.sort(key=lambda p:-p[0][1])
riv=np.concatenate(P);riv=riv[riv[:,1]<34.5]
o=[riv[0]]
for q in riv[1:]:
    if q[1]<o[-1][1]+.05 and np.hypot(*(q-o[-1]))<2.5: o.append(q)
riv=np.array(o);print(len(riv),riv[0],riv[-1])
can=np.array([(67.55,23.75),(67.35,23.35),(67.15,22.95),(66.8,22.4)])
rng=np.random.default_rng(3);K=64;N=520;X=np.zeros((N,K*3+2),np.float32)
for i in range(N):
    u=rng.normal(0,.5)if i%3 else rng.uniform(-1,1);u=float(np.clip(u,-1.1,1.1));ln=rng.uniform(5,13.5)
    t=np.linspace(0,1,14)[1:];fx=66.8+u*(5.2*t**1.15)+.25*np.sin(t*rng.uniform(5,11)+rng.uniform(0,6))*t-1.0*t;fy=22.4-ln*t
    p=np.concatenate([riv,can,np.stack([fx,fy],1)]);s0=rng.uniform(0,.62)   # start somewhere along the river
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];q=np.linspace(s0*d[len(riv)-1],d[-1],K);lo=np.interp(q,d,p[:,0]);la=np.interp(q,d,p[:,1])
    j=.05*rng.normal(size=2);x,y=zip(*[pa(a+j[0],b+j[1]) for a,b in zip(lo,la)]);X[i,0:K*3:3]=x;X[i,1:K*3:3]=y;X[i,2:K*3:3]=.035;X[i,K*3]=rng.random();X[i,K*3+1]=rng.uniform(.8,1.5)
with open('paths.bin','wb') as f: f.write(struct.pack('i',1)+struct.pack('ii',N,K)+struct.pack('fff',1.7,.92,.26)+struct.pack('ff',.020,.16)+X.tobytes())
