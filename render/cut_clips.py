"""Cut every ASSET-CLIP shot of a source.json out of its recording as its own 1920x1080, 25 fps, silent MP4.
Usage: python3 render/cut_clips.py SOURCE.json RECORDINGS_DIR OUT_DIR
Shot id is <scene id>-<n> (n counts the scene's shots from 1). Recordings that are not 1920x1080 are padded on charcoal (#2A2D34), never cropped.
Prints CUT_OK with the count; exits 1 if a recording is missing or a cut runs past the end of its recording.
"""
import json, os, subprocess, sys
src, rec, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
doc = json.load(open(src, encoding="utf-8"))
dur = {}
n = bad = 0
for sc in doc["scenes"]:
    for i, sh in enumerate(sc["shots"], 1):
        if sh["tag"] != "ASSET-CLIP": continue
        f = os.path.join(rec, sh["file"] + ".mp4")
        if not os.path.exists(f): print("MISSING", f); bad += 1; continue
        if f not in dur:
            dur[f] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
        a, b = sh["in_s"], sh["out_s"]
        if b > dur[f] + 0.05: print(f"PAST_END {sc['id']}-{i} {b} > {dur[f]:.2f}"); bad += 1; continue
        o = os.path.join(out, f"{sc['id']}-{i}.mp4")
        vf = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x2A2D34,fps=25,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", f, "-t", str(b - a), "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", o], check=True)
        n += 1
print(f"CUT_OK {n}" if not bad else f"CUT_FAIL {bad}"); sys.exit(1 if bad else 0)
