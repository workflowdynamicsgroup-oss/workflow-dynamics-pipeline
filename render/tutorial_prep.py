"""Prep a tutorial/review/best-of package whose source file is source.json (scenes with shots). Two stages.
  python3 render/tutorial_prep.py inputs SOURCE.json OUT_DIR
      writes OUT_DIR/shots-base.json (every shot, unique id <scene>-<n>, script window), flux/ltx prompt files, broll terms.
  python3 render/tutorial_prep.py package SOURCE.json WORK_DIR OUT_DIR   (after voice, timing, keys)
      WORK_DIR holds shots-base.json, timing.json (render/short_timing.py), keys.json {shot id: R2 key}, durs.json {R2 key: sec},
      voice/captions-fixed.json, voice/dry.wav, optional slices.json (avatar windows [{n,start,end}], one webm per slice); writes OUT_DIR/props-16x9.json, manifest.json.
Shot windows are the script's windows moved onto the real scene times: a scene's shots keep their share of the scene length.
"""
import json, os, subprocess, sys
mode, src, a, *rest = sys.argv[1:]
doc = json.load(open(src, encoding="utf-8")); P = doc["prompts"]
KIND = {"GEN-VIDEO": "wan", "GEN-STILL": "still", "B-ROLL": "broll", "STAT": "stat", "ASSET-SHOT": "screen", "ASSET-CLIP": "clip", "ASSET-BRAND": "picture"}
shots = []
scene_t0, scene_len = {}, {}   # the script's own clock: scenes run back to back, shots run back to back inside a scene
_t = 0.0
for sc in doc["scenes"]:
    scene_t0[sc["id"]] = _t
    for i, sh in enumerate(sc["shots"], 1):
        d = sh.get("dur", sh.get("dur_s"))
        s = {"id": f"{sc['id']}-{i}", "scene": sc["id"], "kind": KIND[sh["tag"]], "dur": d, "avatar": sh.get("avatar", False), "startSec": round(_t, 3), "endSec": round(_t + d, 3), "src": ""}
        for k in ("stat", "prompt_id", "search", "file", "ken_burns", "backdrop"):
            if k in sh: s[k] = sh[k]
        shots.append(s); _t += d
    scene_len[sc["id"]] = round(_t - scene_t0[sc["id"]], 3)
if mode == "inputs":
    out = a; os.makedirs(out, exist_ok=True)
    json.dump(shots, open(f"{out}/shots-base.json", "w"), indent=1, ensure_ascii=False)
    used = []
    for s in shots:
        pid = s.get("prompt_id") if s["kind"] == "still" else s.get("backdrop")
        if pid and pid not in used: used.append(pid)
    attach = P.get("flux_attach", "")
    txt = lambda v: v["text"] if isinstance(v, dict) else v
    open(f"{out}/prompts_systemeio_tutorial.txt", "w").write("\n".join((txt(P["flux"][p]) + (", " + attach if attach else "")) for p in used) + "\n")
    open(f"{out}/prompts_systemeio_tutorial.map.txt", "w").write("\n".join(f"photo_{n}.png {p}" for n, p in enumerate(used, 1)) + "\n")
    wv = [s for s in shots if s["kind"] == "wan"]
    open(f"{out}/prompts_systemeio_tutorial.tsv", "w").write("\n".join(f"w{n}\t{s['id']}\tt2v\t-\t1280\t704\t121\t{txt(P['wan'][s['prompt_id']])}" for n, s in enumerate(wv, 1)) + "\n")
    fl = used
    br = [s for s in shots if s["kind"] == "broll"]
    json.dump([{"shot": s["id"], "search": s["search"], "dur": s["dur"]} for s in br], open(f"{out}/broll-shots.json", "w"), indent=1)
    print(f"INPUTS_OK shots={len(shots)} flux={len(fl)} ltx={len(wv)} broll={len(br)} stat={sum(s['kind']=='stat' for s in shots)}")
else:
    work, out = a, rest[0]; os.makedirs(out, exist_ok=True)
    J = lambda p: json.load(open(os.path.join(work, p), encoding="utf-8"))
    base, timing, keys, durs = J("shots-base.json"), J("timing.json")["scenes"], J("keys.json"), J("durs.json")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(work, "voice/dry.wav")]))
    out_shots, manifest, problems = [], [], []
    # A scene with no shots of its own is covered by the previous scene's shots (a 15 s still can span two spoken lines),
    # so a scene's shots are stretched over the voiced time from its start to the start of the next scene that has shots.
    order = [sc["id"] for sc in doc["scenes"]]; has = {sc["id"]: bool(sc["shots"]) for sc in doc["scenes"]}
    def group_end(sid):
        i = order.index(sid) + 1
        while i < len(order) and not has[order[i]]: i += 1
        return timing[order[i]]["start"] if i < len(order) else timing[order[-1]]["end"]
    for s in base:
        t0v = timing[s["scene"]]["start"]; k = (group_end(s["scene"]) - t0v) / scene_len[s["scene"]]
        st = round(t0v + (s["startSec"] - scene_t0[s["scene"]]) * k, 3); en = round(t0v + (s["endSec"] - scene_t0[s["scene"]]) * k, 3)
        it = {"id": s["id"], "startSec": st, "endSec": en, "kind": s["kind"], "src": ""}
        if s["kind"] == "stat":
            it["stat"] = dict(s["stat"])
            if s.get("backdrop"):
                bk = keys.get("bg:" + s["backdrop"])
                if not bk: problems.append(f"{s['id']}: no key for backdrop bg:{s['backdrop']}"); continue
                it["stat"]["bg"] = f"stills/{s['backdrop']}.png"   # chart sits on this still (Compare.tsx Frame)
                if not any(m["dest"] == it["stat"]["bg"] for m in manifest): manifest.append({"dest": it["stat"]["bg"], "key": bk})
        else:
            folder, ext = {"wan": ("clips", "mp4"), "still": ("stills", "png"), "broll": ("broll", "mp4"), "screen": ("assets", "png"), "clip": ("assets", "mp4"), "picture": ("assets", "png")}[s["kind"]]
            key = keys.get(s["id"])
            if not key: problems.append(f"{s['id']}: no key"); continue
            it["src"] = f"{folder}/{s['id']}.{ext}"; manifest.append({"dest": it["src"], "key": key})
            if ext == "mp4" and s["kind"] != "wan" or s["kind"] == "wan":
                d = durs.get(key, 0); w = en - st
                if d and d + 0.05 < w:
                    r = d / w
                    if r < 0.85: problems.append(f"{s['id']}: clip {d:.1f}s for a {w:.1f}s window (needs {r:.2f}x)")
                    else: it["rate"] = round(r, 3)
        out_shots.append(it)
    if problems: print("PKG_FAIL"); [print(" -", p) for p in problems]; sys.exit(1)
    caps = J("voice/captions-fixed.json")
    props = {"format": "16x9", "fps": 25, "durationSec": dur, "shots": out_shots, "captions": caps, "disclosure": "Some links here are affiliate links. I may earn a commission.",
             "disclosureWindowsSec": [[0, 5], [max(0, dur - 5), dur]], "cornerTag": "Affiliate links", "grade": False, "avatarBlocks": ([{"src": f"avatar/avatar-block{b['n']}.webm", "startSec": b["start"], "endSec": b["end"]} for b in J("slices.json")] if os.path.exists(os.path.join(work, "slices.json")) else []), "narrationSrc": "narration/narration.wav"}
    json.dump(props, open(f"{out}/props-16x9.json", "w"), indent=1, ensure_ascii=False)
    json.dump(manifest, open(f"{out}/manifest.json", "w"), indent=1)
    print(f"PKG_OK shots={len(out_shots)} files={len(manifest)} dur={dur:.2f}")
