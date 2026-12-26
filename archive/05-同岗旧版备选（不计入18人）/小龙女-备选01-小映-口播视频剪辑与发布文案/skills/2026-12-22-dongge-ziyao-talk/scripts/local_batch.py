"""Run one local Zijin project, reusing content-addressed stage outputs."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


@contextmanager
def stage_cache(folder, name, inputs, settings, filenames, summary):
    key = hashlib.sha256(json.dumps([settings, [digest(p) for p in inputs]],
                                    sort_keys=True).encode()).hexdigest()
    dest = folder / name / key
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        hashes = json.loads((dest / "sha256.json").read_text())
        if any(digest(dest / f) != hashes[f] for f in filenames):
            raise ValueError(f"{name} cache damaged: {dest}")
        summary.append(name + " reused")
        yield dest, None
        return
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        staging = Path(temp) / "result"
        staging.mkdir()
        yield dest, staging
        hashes = {f: digest(staging / f) for f in filenames}
        (staging / "sha256.json").write_text(json.dumps(hashes))
        try:
            staging.rename(dest)
        except OSError:
            if not dest.is_dir() or json.loads((dest / "sha256.json").read_text()) != hashes:
                raise
        summary.append(name + " built")


def command(args, log):
    with log.open("a") as out:
        subprocess.run(list(map(str, args)), stdout=out, stderr=out, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--prepare", action="store_true", help="transcribe locally and stop for editorial decisions")
    options = parser.parse_args()
    plan_path = options.plan.resolve()
    p = json.loads(plan_path.read_text())
    base = plan_path.parent
    cache = base / ".zijin-cache"
    cache.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cache, prefix="run-", suffix=".log", delete=False) as f:
        log = Path(f.name)
    summary = []
    version = subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0]
    try:
        if options.prepare:
            source = base / p["source"]
            script = ROOT / "scripts/transcribe.py"
            model = p.get("asr_model","small")
            interpreter = p.get("asr_python",sys.executable)
            with stage_cache(cache,"asr",[script,source],[model,interpreter,version],
                             ["draft.json","draft.srt"],summary) as (path,tmp):
                if tmp:
                    command([interpreter,script,source,tmp/"draft","--model",model],log)
            print(json.dumps({"steps":summary,"transcript":str(path/"draft.json")},ensure_ascii=False))
            return

        if p.get("cover_style") not in {"diagonal","galaxy","orbit"}:
            raise ValueError("必须先让用户选择封面，再填写 cover_style")
        # Picture input can be a checked track or a project-specific FFmpeg recipe.
        if "visual_recipe" in p:
            recipe = p["visual_recipe"]
            inputs = [base / item for item in recipe["dependencies"]]
            with stage_cache(cache,"picture",inputs,[version,recipe],["picture.mp4"],summary) as (path,tmp):
                if tmp:
                    with log.open("a") as out:
                        subprocess.run(["ffmpeg","-nostdin","-v","error","-n",*recipe["args"],str(tmp/"picture.mp4")],
                                       cwd=base,stdout=out,stderr=out,check=True)
            picture = path/"picture.mp4"
        else:
            picture = base / p["picture"]
        assets = ROOT/"assets/reference-13441784018116673"
        script = ROOT/"scripts/mix_reference_pair.py"
        voice, cues = base/p["voice"], base/p["cues"]
        with stage_cache(cache,"mix",[script,voice,cues,assets/"profile.json",assets/"entrance.wav",assets/"row.wav"],
                         version,["master.wav"],summary) as (path,tmp):
            if tmp:
                command([sys.executable,script,voice,cues,tmp/"master.wav"],log)
        audio = path/"master.wav"
        cover = base/p["cover"]
        with stage_cache(cache,"delivery",[picture,audio,cover,Path(__file__)],version,["final.mp4"],summary) as (path,tmp):
            if tmp:
                command(["ffmpeg","-nostdin","-v","error","-n","-i",picture,"-i",audio,"-i",cover,
                         "-filter_complex","[0:v][2:v]overlay=0:0:enable='eq(n,0)':eof_action=repeat,format=yuv420p[v]",
                         "-map","[v]","-map","1:a:0","-c:v","libx264","-preset","veryfast","-crf","16",
                         "-af","volume=2,alimiter=limit=0.89:level=false:latency=true","-c:a","aac","-b:a","256k","-movflags","+faststart",tmp/"final.mp4"],log)
        final = path/"final.mp4"
        meta = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",final]))
        v = next(s for s in meta["streams"] if s["codec_type"]=="video")
        a = next(s for s in meta["streams"] if s["codec_type"]=="audio")
        expected = int(p["expected_frames"])
        if (v["width"],v["height"],int(v["nb_frames"])) != (2160,3840,expected):
            raise ValueError("Unexpected dimensions or frame count")
        fps_num,fps_den=map(int,v["avg_frame_rate"].split("/"))
        tolerance=max(fps_den/fps_num,0.025)
        if abs(float(v["duration"])-float(a["duration"])) > tolerance or abs(float(v["duration"])-float(p["expected_seconds"])) > tolerance:
            raise ValueError("Audio/video timeline mismatch")
        from check_frame_clock import check_frame_clock
        check_frame_clock(final, p.get("fps", v["avg_frame_rate"]), expected)
        command(["ffmpeg","-nostdin","-v","error","-xerror","-i",final,"-map","0:v:0","-map","0:a:0","-f","null","-"],log)
        stats = subprocess.run(["ffmpeg","-nostats","-i",final,"-vn","-af","ebur128=peak=true","-f","null","-"],
                               capture_output=True,text=True,check=True).stderr
        lufs=float(re.findall(r"I:\s*([-\d.]+) LUFS",stats)[-1])
        peak=float(re.findall(r"Peak:\s*([-\d.]+) dBFS",stats)[-1])
        if peak >= 0: raise ValueError("编码后真峰值达到 0 dB，降低限幅阈值再导出")
        output=base/p["output"]
        output.parent.mkdir(parents=True,exist_ok=True)
        if output.exists():
            if digest(output)!=digest(final):raise ValueError("Choose a new output filename")
        else:
            with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as f:
                temp=Path(f.name)
            try:
                shutil.copyfile(final,temp)
                os.link(temp,output)
            finally:
                temp.unlink(missing_ok=True)
        output.with_suffix(".audio.json").write_text(json.dumps(dict(master_gain_applied=True,master_gain=2,peak_dbfs=peak,lufs=lufs)))
        print(json.dumps({"steps":summary,"output":str(output),"frames":expected,"full_decode":"pass","frame_clock":"pass","visual_and_sync_review":"pending",
                          "lufs":lufs,"peak_dbfs":peak,"reference_lufs":-13.5,"log":str(log)},ensure_ascii=False))
    except Exception as exc:
        tail=log.read_text(errors="replace")[-1200:]
        raise SystemExit(f"{exc}\n{tail}\nLocal log: {log}")


if __name__ == "__main__":
    main()
