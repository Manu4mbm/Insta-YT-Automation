# word times for each voice part, by silence-bounded chunks
import subprocess,numpy as np,json,os,re,sys
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=1)
for k in map(int,sys.argv[1:]):
    f=f'audio/v{k}.mp3';a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32);D=len(a)/16000
    log=subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=n=-42dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    S=[(s,e) for s,e in zip(st,en)];cut=[0]+[(s+e)/2 for s,e in S if e-s>.38 and s>.3 and e<D-.1]+[D];O=[];i=0
    while i<len(cut)-1:
        j=i+1
        while j<len(cut)-1 and cut[j]-cut[i]<4: j+=1
        s,e=cut[i],cut[j];r,_=m.transcribe(a[int(s*16000):int(e*16000)],language='hi',word_timestamps=True,condition_on_previous_text=False,beam_size=1);O.append([round(s,2),round(e,2),[[round(x.start+s,2),round(x.end+s,2),x.word.strip()] for q in r for x in q.words]]);i=j
    json.dump(dict(dur=D,sil=S,chunks=O),open(f'audio/w{k}.json','w'),ensure_ascii=False);print(k,round(D,1),len(O),sum(len(c[2]) for c in O),flush=True)
