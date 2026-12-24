# fetch.py status.json name=genid ... : downloads finished generations (images to img/, sound to audio/) and saves word timings
import json,sys,subprocess
t=open(sys.argv[1]).read();raw=json.loads(t);j=json.loads(raw[0]['text']) if isinstance(raw,list) else raw
print(j['status_counts']);M={a.split('=')[1]:a.split('=')[0] for a in sys.argv[2:]}
for g in j['generation_links']:
    n=M.get(g['generation_id'],g['generation_id']);k=g['kind'];p=f'img/{n}.png' if k=='image' else f'audio/{n}.mp3';subprocess.run(['curl','-s','-L','-o',p,g['download_url']]);print(p)
for m in j.get('media',[]):
    if m.get('words'): json.dump([w for w in m['words'] if '[' not in w['text'] and ']' not in w['text']],open(f"audio/{M.get(m['generation_id'],'voice')}_words.json",'w'),ensure_ascii=False);print('words',len(m['words']),m['duration_secs'])
