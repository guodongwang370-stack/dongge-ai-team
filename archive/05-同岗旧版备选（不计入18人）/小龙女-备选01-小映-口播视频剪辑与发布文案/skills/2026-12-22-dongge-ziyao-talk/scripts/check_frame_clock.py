"""Check decoded presentation times against the intended constant frame rate."""
import json
import subprocess
from fractions import Fraction


def check_frame_clock(path, fps, expected_frames):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_streams", "-show_entries", "frame=best_effort_timestamp:stream=time_base",
        "-of", "json", str(path),
    ]))
    frames = data["frames"]
    if len(frames) != expected_frames or not frames:
        raise ValueError(f"解码帧数 {len(frames)}，预期 {expected_frames}")
    tick = Fraction(data["streams"][0]["time_base"])
    period = 1 / Fraction(str(fps))
    first = int(frames[0]["best_effort_timestamp"])
    previous = None
    for index, frame in enumerate(frames):
        pts = int(frame["best_effort_timestamp"])
        drift = abs((pts - first) * tick - index * period)
        if (previous is not None and pts <= previous) or drift > tick:
            raise ValueError(f"第 {index} 帧显示时间异常，偏差 {float(drift):.6f} 秒")
        previous = pts
