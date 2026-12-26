#!/usr/bin/env python3
"""Offline ASR. Requires faster-whisper and a locally cached model."""
import argparse,json,pathlib
from faster_whisper import WhisperModel
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output_prefix');p.add_argument('--model',default='small');a=p.parse_args()
base=pathlib.Path(a.output_prefix)
paths=[base.with_suffix('.json'),base.with_suffix('.srt')]
if any(x.exists() for x in paths):raise SystemExit('Refusing to overwrite transcript')
model=WhisperModel(a.model,device='cpu',compute_type='int8',cpu_threads=6,local_files_only=True)
segments,_=model.transcribe(a.source,language='zh',word_timestamps=True,vad_filter=True)
rows=[{'start':s.start,'end':s.end,'text':s.text,'words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in s.words]} for s in segments]
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
base.parent.mkdir(parents=True,exist_ok=True)
paths[0].write_text(json.dumps(rows,ensure_ascii=False,indent=2))
paths[1].write_text('\n\n'.join(f'{i+1}\n{stamp(r["start"])} --> {stamp(r["end"])}\n{r["text"].strip()}' for i,r in enumerate(rows)))
print('ASR draft only; names, numbers, timing require review.')
