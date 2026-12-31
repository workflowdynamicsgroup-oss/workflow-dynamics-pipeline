"""Build the render package inputs for one standalone Short (no teaser files behind it).
Usage: python3 render/prep_standalone_short.py WORK_DIR SCRIPT_MD NARRATION_TXT KEYS_JSON OVERLAYS_JSON
WORK_DIR already holds voice/t1-captions.json (Whisper words) and voice/t1-dry.wav (the voice pass).
KEYS_JSON: {"keys": {shot id: R2 key}, "durs": {R2 key: seconds}, "avatar": [{"scene": "5", "start": s, "end": s, "mode": "full"}, ...]} (start, end and mode optional; mode full is the large avatar).
It makes the files render/build_short_pkg.py reads, in the layout that script expects (teaser number 1), then runs it
and props/build_props.py for the 9:16 props. Steps, each stopping the run on a non-zero exit:
  1. pipeline/parse_script.py --short  -> shots-t1.json
  2. scenes.json from the script's SCENE lines (shot ids per scene)
  3. render/caption_names.py + render/fix_short_captions.py -> captions-fixed.json
  4. render/short_timing.py -> timing-t1.json
  5. render/build_short_pkg.py -> pkg/{shots.json, manifest.json, narration.wav}
  6. props/build_props.py -> pkg/props-9x16.json, then the avatar segments (one per avatar scene, one webm each)
     and the disclosure windows (0-5 s, and from the last scene's start to the end) are written into that file.
Prints PREP_OK and the package folder.
"""
import json, os, re, subprocess, sys

work, script, narr, keys_p, ov_p = sys.argv[1:6]
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = json.load(open(keys_p, encoding="utf-8"))
py = lambda *a: subprocess.run([sys.executable, "-I", *a], check=True)
W = lambda p: os.path.join(work, p)

py(os.path.join(repo, "pipeline/parse_script.py"), script, W("shots-t1.json"), "--short")
shots = json.load(open(W("shots-t1.json"), encoding="utf-8"))
scenes = {}
text = open(script, encoding="utf-8").read()
for m in re.finditer(r"^SCENE (\d+) — (\d+):(\d\d)-(\d+):(\d\d)", text, re.M):
    s0, s1 = int(m.group(2)) * 60 + int(m.group(3)), int(m.group(4)) * 60 + int(m.group(5))
    scenes[m.group(1)] = {"start": s0, "end": s1, "shots": [s["id"] for s in shots if s0 <= s["startSec"] < s1]}
os.makedirs(W("split/teaser-1"), exist_ok=True)
json.dump({"scenes": scenes}, open(W("split/teaser-1/scenes.json"), "w"), indent=1)
json.dump(K["keys"], open(W("clipkeys.json"), "w"), indent=1)
json.dump(K["durs"], open(W("clipdurs.json"), "w"), indent=1)

py(os.path.join(repo, "render/caption_names.py"), W("voice/t1-captions.json"), W("captions-named.json"))
py(os.path.join(repo, "render/fix_short_captions.py"), W("captions-named.json"), narr, W("captions-fixed.json"))
py(os.path.join(repo, "render/short_timing.py"), narr, W("voice/t1-captions.json"), W("split/teaser-1/scenes.json"),
   subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", W("voice/t1-dry.wav")],
                           stdin=subprocess.DEVNULL).decode().strip(), W("timing-t1.json"))
# short_timing reads the raw Whisper words (it knows the voice spellings); the fixed display captions go to build_props below
pkg = W("pkg")
py(os.path.join(repo, "render/build_short_pkg.py"), "1", work, pkg)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", W("voice/t1-dry.wav")],
                                    stdin=subprocess.DEVNULL).decode().strip())
py(os.path.join(repo, "props/build_props.py"), pkg, os.path.join(pkg, "shots.json"), W("captions-fixed.json"), str(dur),
   "--narration", "narration/narration.wav", "--overlays", ov_p)

timing = json.load(open(W("timing-t1.json")))["scenes"]
p = json.load(open(os.path.join(pkg, "props-9x16.json"), encoding="utf-8"))
segs = []
for i, a in enumerate(K["avatar"], 1):
    t = timing[a["scene"]]
    # an avatar clip was made from an audio slice: its window follows the slice (start, end) when KEYS_JSON gives them,
    # otherwise the scene (a Whisper mis-hearing can move a scene start by a word, and the lips must follow the slice)
    segs.append({"src": f"avatar/avatar-block{i}.webm", "startSec": a.get("start", t["start"]), "endSec": a.get("end", t["end"]), "offsetSec": 0, **({"mode": a["mode"]} if a.get("mode") else {})})
p["avatarBlocks"] = segs
last = timing[sorted(timing, key=int)[-1]]["start"]
p["disclosureWindowsSec"] = [[0, 5], [round(last, 3), round(dur, 3)]]
json.dump(p, open(os.path.join(pkg, "props-9x16.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for name in ("props-16x9.json",):
    try: os.remove(os.path.join(pkg, name))
    except FileNotFoundError: pass
print(f"PREP_OK pkg={pkg} avatar_segments={len(segs)} disclosure={p['disclosureWindowsSec']}")
