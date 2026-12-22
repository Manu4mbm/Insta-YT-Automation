# fallback: the main OSM API in small tiles, keep only main roads and water
import urllib.request,time,xml.etree.ElementTree as ET,json,sys
UA={'User-Agent':'IndiaByBharat-reel/1.0'};nodes={};ways={}
def get(a,b,c,d,depth=0):
    u=f'https://api.openstreetmap.org/api/0.6/map?bbox={a:.5f},{b:.5f},{c:.5f},{d:.5f}'
    try: x=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
    except urllib.error.HTTPError as e:
        if e.code==400 and depth<4:
            m,n=(a+c)/2,(b+d)/2
            for q in ((a,b,m,n),(m,b,c,n),(a,n,m,d),(m,n,c,d)): get(*q,depth+1)
            return
        print('err',e.code,u);return
    r=ET.fromstring(x)
    for n in r.iter('node'): nodes[n.get('id')]=(float(n.get('lon')),float(n.get('lat')))
    k=0
    for w in r.iter('way'):
        t={g.get('k'):g.get('v') for g in w.iter('tag')}
        if t.get('highway') in('trunk','primary','secondary','tertiary') or t.get('natural')=='water' or t.get('barrier')=='city_wall' or t.get('historic') or t.get('waterway') in('riverbank',):
            ways[w.get('id')]=(t,[q.get('ref') for q in w.iter('nd')]);k+=1
    print(f'{a:.3f},{b:.3f}',len(x)//1024,'KB',k,flush=True);time.sleep(1)
if __name__=='__main__':
    X=[75.79+i*.02 for i in range(5)];Y=[26.90+i*.02 for i in range(6)]
    for x in X[:-1]:
        for y in Y[:-1]: get(x,y,x+.02,y+.02)
    json.dump([dict(tags=t,geometry=[nodes[r] for r in rs if r in nodes]) for t,rs in ways.values()],open('ways.json','w'));print(len(ways))
