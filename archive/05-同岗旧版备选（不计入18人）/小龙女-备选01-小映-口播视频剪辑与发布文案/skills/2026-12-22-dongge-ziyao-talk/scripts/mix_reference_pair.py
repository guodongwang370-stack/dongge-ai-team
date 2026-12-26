"""Mix an edited voice track and frame-timed reference cues into a stereo master."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np

RATE = 44100
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "reference-13441784018116673"


def decode(path):
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-ar",
        str(RATE), "-ac", "2", "-f", "f32le", "-",
    ])
    return np.frombuffer(data, np.float32).reshape(-1, 2)


def loudness(path):
    result = subprocess.run([
        "ffmpeg", "-nostats", "-i", str(path), "-map", "0:a:0",
        "-af", "ebur128", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    return float(re.findall(r"I:\s*([-\d.]+) LUFS", result.stderr)[-1])


def rms(samples):
    return float(np.sqrt(np.mean(samples * samples)))


def mix(voice_path, cue_path, output):
    profile = json.loads((ASSETS / "profile.json").read_text())
    cues = json.loads(cue_path.read_text())
    measured = loudness(voice_path)
    if measured <= -69:
        raise ValueError("Voice is silent or too short for loudness calibration")
    voice = decode(voice_path) * 10 ** ((profile["voice_lufs"] - measured) / 20)
    result = voice.copy()
    samples = {}
    for name, spec in profile["effects"].items():
        path = ASSETS / spec["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != spec["sha256"]:
            raise ValueError(f"Reference sample changed: {path}")
        samples[name] = decode(path)
    # Both layers can start on the same output frame. Play the scene accent once.
    starts = {}
    for cue in cues:
        t, name = float(cue["time"]), cue["kind"]
        if name not in samples or not math.isfinite(t) or not 0 <= t < len(voice) / RATE:
            raise ValueError(f"Invalid final-timeline cue: {cue}")
        frame = round(t * RATE)
        if frame not in starts or name == "entrance":
            starts[frame] = name
    for frame, name in starts.items():
        spec = profile["effects"][name]
        sample = samples[name]
        offset = round((spec["median_peak_after_visual_s"] - spec["peak_offset_s"]) * RATE)
        start = frame + offset
        local = voice[max(0, frame - RATE // 2):min(len(voice), frame + RATE // 2)]
        # In speech gaps keep the measured reference level instead of muting the cue.
        gain = rms(local) * 10 ** (spec["median_relative_voice_rms_db"] / 20) / rms(sample)
        if rms(local) < 0.01:
            gain = 1.0
        lo, hi = max(0, start), min(len(result), start + len(sample))
        if hi > lo:
            result[lo:hi] += sample[lo-start:hi-start] * gain
    subprocess.run([
        "ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "f32le", "-ar",
        str(RATE), "-ac", "2", "-i", "-", "-af",
        "alimiter=limit=0.989:level=false:latency=true",
        "-c:a", "pcm_s24le", str(output),
    ], input=result.astype(np.float32).tobytes(), check=True)
    print(f"{len(starts)} cues, {loudness(output):.1f} LUFS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("voice", type=Path)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    mix(args.voice, args.cues, args.output)
