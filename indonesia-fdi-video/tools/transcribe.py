import json,sys
from faster_whisper import WhisperModel
m=WhisperModel('medium.en',device='cpu',compute_type='int8',cpu_threads=4)
import numpy as np,wave
wf=wave.open('src/audio16k.wav');a=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(np.float32)/32768
segs,info=m.transcribe(a,word_timestamps=True,vad_filter=True,beam_size=5)
out=[]
for s in segs:
    out.append({'start':s.start,'end':s.end,'text':s.text.strip(),'words':[{'w':w.word,'s':w.start,'e':w.end} for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}",flush=True)
json.dump(out,open('transcript.json','w'),indent=1)
