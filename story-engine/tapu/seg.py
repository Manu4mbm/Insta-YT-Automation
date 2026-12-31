import subprocess,numpy as np,json,os
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run("ffmpeg -v error -i audio/voice.mp3 -ar 16000 -ac 1 -f f32le -".split(),capture_output=True).stdout,np.float32);m=WhisperModel("small",device="cpu",compute_type="int8")
O=[]
for s,e in((0,4.2),(4.2,6.9),(6.9,8.7),(8.7,16.95),(17.05,20.0),(20.0,24.2),(24.2,28.9),(29.0,31.6),(31.7,36.2),(36.2,40.6),(40.7,44.2),(44.2,46.7),(46.8,51)):
    r,_=m.transcribe(a[int(s*16000):int(e*16000)],language='hi',word_timestamps=True,condition_on_previous_text=False);w=[[round(x.start+s,2),round(x.end+s,2),x.word.strip()] for q in r for x in q.words];O.append(w);print(s,' '.join(f'{x[0]}:{x[2]}' for x in w))
json.dump(O,open('audio/seg_w.json','w'),ensure_ascii=False)
