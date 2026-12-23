import json,sys,urllib.request,subprocess
raw=json.load(open(sys.argv[1]));t=json.loads(raw[0]['text']) if isinstance(raw,list) else raw
names=sys.argv[2].split(',')
print({k:(v if not isinstance(v,(list,dict)) else type(v).__name__) for k,v in t.items()})
m=dict(x.split('=') for x in names)
for g in t['generation_links']:
    n=m.get(g['generation_id'],g['generation_id'])
    subprocess.run(['curl','-s','-L','-o',f'audio/{n}.mp3',g['download_url']]);print(n)
