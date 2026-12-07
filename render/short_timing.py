"""Scene timing for one Short, from its single voice pass.
Usage: python3 render/short_timing.py NARRATION_TXT CAPTIONS_JSON SCENES_JSON AUDIO_SEC OUT_TIMING_JSON
NARRATION_TXT has one paragraph per scene (split_teasers.py writes it), in scene order. CAPTIONS_JSON is
CaptionWord[] (word, startMs, endMs) from captions/make_captions.py. A scene starts at its first aligned word
(scene 1 starts at 0), ends where the next scene starts (pauses stay inside the scene), and the last scene ends at
AUDIO_SEC. Words are aligned with difflib, so a number Whisper wrote as digits only costs that word.
Writes {"scenes": {id: {"start", "end"}}} and prints TIMING_OK with the match ratio; exits 1 under 0.80.
"""
import difflib, json, re, sys

narr, caps_p, scenes_p, dur, out = sys.argv[1:6]
dur = float(dur)
paras = [p.strip() for p in open(narr, encoding="utf-8").read().split("\n\n") if p.strip()]
scenes = json.load(open(scenes_p, encoding="utf-8"))["scenes"]
ids = sorted(scenes, key=int)
if len(paras) != len(ids):
    sys.exit(f"TIMING_FAIL {len(paras)} narration paragraphs vs {len(ids)} scenes")
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
caps = json.load(open(caps_p, encoding="utf-8"))
ctok = [(norm(c["word"]), c["startMs"] / 1000) for c in caps]
ctok = [t for t in ctok if t[0]]
stoks, owner = [], []
for i, p in enumerate(paras):
    for w in p.split():
        n = norm(w)
        if n: stoks.append(n); owner.append(i)
# the narration spells the product name "System dot I O" (or the older "Sistem dot I O"); Whisper writes "system" and ".io"
i, st2, ow2 = 0, [], []
while i < len(stoks):
    if stoks[i:i + 4] in (["sistem", "dot", "i", "o"], ["system", "dot", "i", "o"]):
        st2 += ["system", "io"]; ow2 += [owner[i], owner[i]]; i += 4
    else:
        st2.append(stoks[i]); ow2.append(owner[i]); i += 1
stoks, owner = st2, ow2
sm = difflib.SequenceMatcher(None, stoks, [t[0] for t in ctok], autojunk=False)
first = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        first.setdefault(owner[a + k], ctok[b + k][1])
ratio = sm.ratio()
missing = [ids[i] for i in range(len(ids)) if i not in first]
if missing or ratio < 0.80:
    sys.exit(f"TIMING_FAIL ratio={ratio:.2f} scenes without an aligned word: {missing}")
starts = [0.0] + [first[i] for i in range(1, len(ids))]
res = {}
for i, sid in enumerate(ids):
    res[sid] = {"start": round(starts[i], 3), "end": round(starts[i + 1] if i + 1 < len(ids) else dur, 3)}
json.dump({"scenes": res}, open(out, "w"), indent=1)
print(f"TIMING_OK ratio={ratio:.2f} scenes={len(ids)} " + " ".join(f"{k}:{v['start']}-{v['end']}" for k, v in res.items()))
