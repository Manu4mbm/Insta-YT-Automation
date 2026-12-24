# words.py status-file : save the transcript's per-word times to audio/words_raw.json
import json,sys
t=open(sys.argv[1]).read();j=json.loads(t) if t.lstrip().startswith('{') else json.loads(json.loads(t)[0]['text'])
for x in j.get('transcripts',[]):
    json.dump(x['words'],open('audio/words_raw.json','w'),ensure_ascii=False);print(x['word_count'],' '.join(f"{a['text']}@{round(a['start'],2)}" for a in x['words'] if a.get('type','word')=='word'))
