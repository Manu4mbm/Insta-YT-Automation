import xml.etree.ElementTree as ET, math, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
r=ET.parse('map.osm').getroot()
N={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}
O=(75.8512,26.9860)
def xy(p): return ((p[0]-O[0])*111320*math.cos(math.radians(O[1])),(p[1]-O[1])*110850)
W={}
for w in r.iter('way'):
    pts=[xy(N[d.get('ref')]) for d in w.iter('nd') if d.get('ref') in N]
    W[w.get('id')]=dict(pts=pts,tags={t.get('k'):t.get('v') for t in w.iter('tag')})
R=[]
for w in r.iter('relation'):
    R.append(dict(id=w.get('id'),tags={t.get('k'):t.get('v') for t in w.iter('tag')},m=[(m.get('ref'),m.get('role')) for m in w.iter('member') if m.get('type')=='way']))
P=[(xy(N[n.get('id')]),{t.get('k'):t.get('v') for t in n.iter('tag')}) for n in r.iter('node') if n.find('tag') is not None]
json.dump(dict(W=W,R=R,P=P),open('osm_xy.json','w'))
if __name__=='__main__':
    fig,ax=plt.subplots(figsize=(20,22))
    for i,w in W.items():
        t=w['tags']; x,y=zip(*w['pts'])
        c='k';lw=.6
        if 'building' in t: ax.fill(x,y,color='#d9a066',ec='k',lw=.4)
        elif t.get('natural')=='water' or 'waterway' in t: c='b';lw=1.5
        elif t.get('barrier'): c='r';lw=1.6
        elif 'highway' in t: c='#999'
        elif 'leisure' in t or 'landuse' in t: c='g';lw=1.2
        ax.plot(x,y,color=c,lw=lw)
        if t.get('name'): ax.text(sum(x)/len(x),sum(y)/len(y),t.get('name:en',t['name']),fontsize=8,color='purple')
    for p,t in P:
        if t.get('name') and abs(p[0])<450 and abs(p[1])<450: ax.text(*p,t.get('name:en',t['name']),fontsize=7,color='teal')
    ax.set_xlim(-420,420);ax.set_ylim(-420,470);ax.set_aspect('equal');ax.grid(alpha=.3);fig.tight_layout();fig.savefig('plan.png',dpi=62)
    for i,w in W.items():
        t=w['tags']
        if t.get('name') or t.get('barrier') or t.get('historic') or t.get('natural'): 
            x,y=zip(*w['pts']); print(i,len(x),int(min(x)),int(max(x)),int(min(y)),int(max(y)),{k:v for k,v in t.items() if k in('name','barrier','historic','natural','building','leisure','height','highway','water')})
