"""Narration prep: word times from the ElevenLabs take, refined on the waveform with whisper,
then pauses trimmed or lengthened at silent points (the voice itself is never stretched).
  python tools/vo_prep.py   -> build/vo_48k.wav, build/words.json"""
import json, re, subprocess, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
SR=48000
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','build/vo_raw.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32)
raw16=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','build/vo_raw.mp3','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout,np.float32)
LINES=json.load(open('tools/script.json'))
m=WhisperModel('small.en',device='cpu',compute_type='int8')
segs,_=m.transcribe(raw16,word_timestamps=True,initial_prompt=' '.join(l['text'] for l in LINES))
norm=lambda s:re.sub(r"[^a-z']",'',s.lower())
ws=[]
for s in segs:
    for w in s.words: ws.append([norm(w.word),w.start,w.end])
exp=[(li,w) for li,l in enumerate(LINES) for w in re.findall(r"[A-Za-z'\-]+",l['text'])]
print('whisper',len(ws),'script',len(exp))
print(' '.join(w[0] for w in ws))
ref=json.load(open('tools/eleven_words.json'))   # [[word,start],...] returned with the take
assert len(ref)==len(exp),(len(ref),len(exp))
hop=int(.005*SR); e=np.sqrt(np.convolve(raw**2,np.ones(hop*4)/(hop*4),'same')[::hop]); thr=e.max()*.012
def onset(t):   # snap a line start to the end of the silence that precedes it
    i=int(t/.005); lo=max(0,i-60); sil=[k for k in range(lo,min(len(e),i+40)) if e[k]<thr]
    return (sil[-1]+1)*.005 if sil else t
words=[];pieces=[];t=LINES[0]['gap'];first=[next(k for k,(li,_) in enumerate(exp) if li==L) for L in range(len(LINES))]
cuts=[]   # (word index, wanted silence before it); gap null keeps the pause as spoken
for L,k in enumerate(first):
    if LINES[L]['gap'] is not None: cuts.append((k,LINES[L]['gap']))
for L,l in enumerate(LINES):
    for word,gap in l.get('inner',{}).items():
        cuts.append((next(k for k,(li,w) in enumerate(exp) if li==L and w==word),gap))
cuts.sort(); bounds=[]
for k,g in cuts:
    s=onset(ref[k][1]); j=int(s/.005)-1; q=j
    while q>0 and e[q]<thr: q-=1
    bounds.append((k,g,s,(q+1)*.005))        # word, wanted gap, speech start, previous speech end
out=[];T=0.
for n,(k,g,s,pe) in enumerate(bounds):
    end=bounds[n+1][3] if n+1<len(bounds) else len(raw)/SR
    a,b=max(0,s-.02),min(end+.04,len(raw)/SR)
    natural=s-pe if n else 0
    seg=raw[int(a*SR):int(b*SR)].copy(); f=int(.008*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    T+=g; at=T-(s-a); out.append((at,seg))
    k2=bounds[n+1][0] if n+1<len(bounds) else len(exp)
    for i in range(k,k2): words.append({'w':exp[i][1],'line':exp[i][0],'s':round(T+max(ref[i][1],s)-s if i>k else T,3)})
    print(f"{exp[k][0]:2d} {exp[k][1]:12s} raw {ref[k][1]:.2f} onset {s:.3f} pause {natural:.2f}->{g:.2f} out {T:.2f}")
    T+=end-s
N=int((T+.05)*SR); vo=np.zeros(N,np.float32)
for at,seg in out: i=int(max(at,0)*SR); q=min(len(seg),N-i); vo[i:i+q]+=seg[:q]
sf.write('build/vo_48k.wav',vo,SR); json.dump({'duration':round(T,3),'words':words},open('build/words.json','w'),indent=0)
print('duration',T)
if len(ws)==len(exp): print('max whisper-vs-eleven gap',max((abs(a[1]-b[1]),b[0]) for a,b in zip(ws,ref)))
