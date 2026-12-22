import librosa,numpy as np,sys
y,sr=librosa.load(sys.argv[1],sr=22050);print(round(len(y)/sr,2))
o=librosa.onset.onset_strength(y=y,sr=sr);t,b=librosa.beat.beat_track(onset_envelope=o,sr=sr,start_bpm=96);print('bpm',t);bt=librosa.frames_to_time(b,sr=sr);print(np.round(bt,2).tolist())
S=np.abs(librosa.stft(y))**2;f=librosa.fft_frequencies(sr=sr);L=S[f<150].sum(0);T=librosa.frames_to_time(np.arange(len(L)),sr=sr);bl=[]
for x in bt: i=np.argmin(abs(T-x));bl.append(int(10*np.log10(L[max(0,i-1):i+5].max()+1e-6)))
print('low@beat',bl)
r=librosa.feature.rms(y=y,hop_length=22050,frame_length=22050)[0];print('rms/1s',np.round(20*np.log10(r+1e-6),0).astype(int).tolist())
hi=S[(f>2000)].sum(0);print('hi/1s',[int(10*np.log10(hi[(T>=k)&(T<k+1)].mean()+1e-9)) for k in range(int(T[-1]))])
