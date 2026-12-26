#!/usr/bin/env python3
"""Local-only final-mix gain, video stream copied intact. Never overwrite files."""
import argparse,json,math,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');p.add_argument('--gain',type=float,default=2.0);a=p.parse_args()
s=Path(a.source).expanduser().resolve();o=Path(a.output).expanduser().resolve();report=o.with_suffix('.audio.json')
if s==o or o.exists() or report.exists():raise SystemExit('Choose a new output path; source is preserved')
if not math.isfinite(a.gain) or a.gain<=0:raise SystemExit('Gain must be finite and positive')
for sidecar in [s.with_suffix('.audio.json'),s.with_suffix('.render.json')]:
 if sidecar.exists():
  data=json.loads(sidecar.read_text());data=data.get('manifest',data)
  if data.get('master_gain_applied'):raise SystemExit('Gain already applied: use original pre-gain mix, not this delivery')
def probe(path):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
meta=probe(s)
if not any(x['codec_type']=='audio' for x in meta['streams']):raise SystemExit('Source has no audio')
o.parent.mkdir(parents=True,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-n','-i',str(s),'-map','0:v:0','-map','0:a:0','-map_metadata','0','-c:v','copy','-af',f'volume={a.gain},alimiter=limit=0.89:level=false:latency=true','-c:a','aac','-b:a','256k','-movflags','+faststart',str(o)],check=True)
def video_hash(path):return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
h1=video_hash(s);h2=video_hash(o)
if h1!=h2:raise RuntimeError('Video stream changed unexpectedly')
post=probe(o)
if abs(float(meta['format']['duration'])-float(post['format']['duration']))>0.03:raise RuntimeError('Duration changed')
subprocess.run(['ffmpeg','-v','error','-i',str(o),'-map','0:a:0','-f','null','-'],check=True)
report.write_text(json.dumps(dict(source=str(s),output=str(o),master_gain=a.gain,master_gain_db=20*math.log10(a.gain),master_gain_applied=True,peak_limit=.89,limiter_latency_compensated=True,video_stream_sha256=h2,video_stream_unchanged=True,audio_decode='pass',duration=post['format']['duration']),ensure_ascii=False,indent=2));print(o)
