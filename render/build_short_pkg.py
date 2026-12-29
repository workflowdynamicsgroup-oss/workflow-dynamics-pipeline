"""Build the render package for one Short from its single voice pass.
Usage: python3 render/build_short_pkg.py N WORK_DIR OUT_DIR
WORK_DIR holds (all made by the earlier steps): split/teaser-N/{scenes,blocks,overlays}.json, shots-tN.json (parse_script.py),
  timing-tN.json (short_timing.py), voice/tN-captions.json and voice/tN-dry.wav, shotinfo.json (MAKE/CLIP line per shot id,
  read from the teasers file), clipkeys.json ({shot id: R2 key}, one key for every non-stat shot; checked below).
Writes OUT_DIR/: props-9x16.json, manifest.json, narration.wav (the voice pass), avatar-block1.webm and avatar-block2.webm
  are copied by the caller. Shot windows are the script's whole-second windows stretched to the real scene times.
A clip shorter than its stretched window plays slower (shot.rate, down to 0.85x); exit 1 when a shot has no clip key or a clip would need to play slower than 0.85x (listed).
"""
import json, os, shutil, subprocess, sys

n, work, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
J = lambda p: json.load(open(os.path.join(work, p), encoding="utf-8"))
scenes = J(f"split/teaser-{n}/scenes.json")["scenes"]
shots = J(f"shots-t{n}.json")
timing = J(f"timing-t{n}.json")["scenes"]
keys = J("clipkeys.json")
durs = J("clipdurs.json")  # {R2 key: seconds}
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     os.path.join(work, f"voice/t{n}-dry.wav")]).decode().strip())
sid_of = {sh: sid for sid, sc in scenes.items() for sh in sc["shots"]}
moved, problems = [], []
for s in shots:
    sc = scenes[sid_of[s["id"]]]
    o0, o1 = sc["start"], sc["end"]
    n0, n1 = timing[sid_of[s["id"]]]["start"], timing[sid_of[s["id"]]]["end"]
    k = (n1 - n0) / (o1 - o0)
    a, b = n0 + (s["startSec"] - o0) * k, n0 + (s["endSec"] - o0) * k
    s["startSec"], s["endSec"] = round(a, 3), round(b, 3)
    if s["kind"] != "stat":
        key = keys.get(s["id"])
        if not key: problems.append(f"{s['id']}: no clip key"); continue
        d = durs.get(key)
        win = s["endSec"] - s["startSec"]
        if d is not None and d + 0.02 < win:
            rate = d / win  # slow the clip so it fills the window; under 0.85 is too slow to look natural
            if rate < 0.85: problems.append(f"{s['id']}: clip {d:.2f} s is too short for its {win:.2f} s window (would play at {rate:.2f}x)")
            else: s["rate"] = round(rate, 3)
json.dump(shots, open(os.path.join(out, "shots.json"), "w"), indent=1)
if problems:
    print("PKG_FAIL " + "; ".join(problems)); sys.exit(1)
man = []
for s in shots:
    if s["kind"] == "stat": continue
    folder, ext = {"wan": ("clips", "mp4"), "broll": ("broll", "mp4"), "clip": ("clips", "mp4"), "screen": ("assets", "png"), "still": ("stills", "png"), "picture": ("assets", "png")}[s["kind"]]
    man.append({"dest": f"{folder}/{s['id']}.{ext}", "key": keys[s["id"]]})
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
shutil.copyfile(os.path.join(work, f"voice/t{n}-dry.wav"), os.path.join(out, "narration.wav"))
print(f"PKG_OK teaser={n} shots={len(shots)} files={len(man)} duration={dur:.2f}")
