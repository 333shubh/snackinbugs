"""Puts the frames and the sound together: 1080 x 1920, 24 fps, H.264 and AAC, loud enough for Instagram."""
import subprocess, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; W = ROOT / "export/work"; OUT = ROOT / "export/a-few-extra.mp4"
goal = "I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "sound.wav", "-af", f"loudnorm={goal}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
v = dict(re.findall(r'"(\w+)"\s*:\s*"([^"]+)"', r)); m = f"measured_I={v['input_i']}:measured_TP={v['input_tp']}:measured_LRA={v['input_lra']}:measured_thresh={v['input_thresh']}:offset={v['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", W / "frames/%04d.png", "-i", W / "sound.wav", "-af", f"loudnorm={goal}:{m},aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=disabled,aresample=48000",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT], check=True); print(OUT.name, round(OUT.stat().st_size / 1e6, 1), "MB")
