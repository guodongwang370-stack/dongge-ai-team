"""Print candidate non-speech gaps. This read-only step never cuts media."""
import argparse
import json
from faster_whisper.audio import decode_audio
from faster_whisper.vad import VadOptions, get_speech_timestamps

parser=argparse.ArgumentParser()
parser.add_argument('voice',help='优先使用最终时间轴的纯人声或消音版 WAV')
parser.add_argument('--min-gap-ms',type=int,default=220)
args=parser.parse_args()
audio=decode_audio(args.voice,sampling_rate=16000)
speech=get_speech_timestamps(audio,VadOptions(threshold=0.65,min_speech_duration_ms=75,
    min_silence_duration_ms=args.min_gap_ms,speech_pad_ms=0))
intervals=list(zip([0]+[x['end'] for x in speech],[x['start'] for x in speech]+[len(audio)]))
print(json.dumps([{'start':round(a/16000,3),'end':round(b/16000,3)}
                  for a,b in intervals if b-a>=16*args.min_gap_ms],ensure_ascii=False))
