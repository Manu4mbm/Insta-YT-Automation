import subprocess,numpy as np,json,sys
from faster_whisper import WhisperModel
f=sys.argv[1]
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,dtype=np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8")
s,_=m.transcribe(a,language="hi",word_timestamps=True)
w=[[round(x.start,2),round(x.end,2),x.word.strip()] for q in s for x in q.words]
json.dump(w,open(sys.argv[2],'w'),ensure_ascii=False);print(" ".join(f"{x[0]}:{x[2]}" for x in w))
