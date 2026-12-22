import urllib.request,xml.etree.ElementTree as ET,json,time
UA={'User-Agent':'IndiaByBharat-reel/1.0'};g=lambda u:ET.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read())
r=g('https://api.openstreetmap.org/api/0.6/map?bbox=75.8440,26.9500,75.8480,26.9560');out=[]
ids=[]
for q in r.iter('relation'):
    t={k.get('k'):k.get('v') for k in q.iter('tag')}
    if t.get('natural')=='water' or t.get('water'): print(q.get('id'),t.get('name'));ids.append(q.get('id'))
for q in r.iter('way'):
    t={k.get('k'):k.get('v') for k in q.iter('tag')}
    if t.get('natural')=='water': print('way',q.get('id'),t.get('name'),len(list(q.iter('nd'))))
for i in ids:
    time.sleep(1);f=g(f'https://api.openstreetmap.org/api/0.6/relation/{i}/full');N={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in f.iter('node')};W={w.get('id'):[N[d.get('ref')] for d in w.iter('nd')] for w in f.iter('way')}
    for m in f.iter('member'):
        if m.get('type')=='way' and m.get('role')=='outer' and m.get('ref') in W: out.append(W[m.get('ref')]);print(' outer',len(W[m.get('ref')]))
json.dump(out,open('lake.json','w'))
