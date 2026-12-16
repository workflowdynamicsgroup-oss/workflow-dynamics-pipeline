"""Cut every ASSET-CLIP shot of a source.json out of its recording as its own 1920x1080, 25 fps, silent MP4.
Usage: python3 render/cut_clips.py SOURCE.json RECORDINGS_DIR OUT_DIR
Shot id is <scene id>-<n> (n counts the scene's shots from 1). Recordings that are not 1920x1080 are padded on charcoal (#2A2D34), never cropped.
Prints CUT_OK with the count; exits 1 if a recording is missing or a cut runs past the end of its recording.
"""
import json, os, subprocess, sys
src, rec, out = sys.argv[1:4]
win = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}      # optional {shot id: window seconds}: the cut is held on its last frame up to the window
blur = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}    # optional {recording file name: [[x, y, w, h], ...]} boxes blurred on the recording's own pixels
os.makedirs(out, exist_ok=True)
doc = json.load(open(src, encoding="utf-8"))
dur = {}
n = bad = 0
for sc in doc["scenes"]:
    for i, sh in enumerate(sc["shots"], 1):
        if sh["tag"] != "ASSET-CLIP": continue
        fn = sh["file"] if sh["file"].endswith(".mp4") else sh["file"] + ".mp4"
        f = os.path.join(rec, fn)
        if not os.path.exists(f): print("MISSING", f); bad += 1; continue
        if f not in dur:
            dur[f] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
        a, b = sh.get("in_s", sh.get("src_in")), sh.get("out_s", sh.get("src_out"))
        if b > dur[f] + 0.05: print(f"PAST_END {sc['id']}-{i} {b} > {dur[f]:.2f}"); bad += 1; continue
        o = os.path.join(out, f"{sc['id']}-{i}.mp4")
        pre = ""
        for k, (x, y, w, h) in enumerate(blur.get(fn, [])):   # blur first, on the recording's own pixels
            pre += f"split[a{k}][b{k}];[b{k}]crop={w}:{h}:{x}:{y},boxblur=12:8:5:8[c{k}];[a{k}][c{k}]overlay={x}:{y},"
        vf = pre + "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x2A2D34,fps=25"
        hold = max(0.0, win.get(f"{sc['id']}-{i}", 0) - (b - a))
        if hold > 0.02: vf += f",tpad=stop_mode=clone:stop_duration={hold + 0.1:.2f}"
        vf += ",format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", f, "-t", str(b - a), "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", o], check=True)
        n += 1
print(f"CUT_OK {n}" if not bad else f"CUT_FAIL {bad}"); sys.exit(1 if bad else 0)
