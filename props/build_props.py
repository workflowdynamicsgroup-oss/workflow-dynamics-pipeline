"""Build props-16x9.json and props-9x16.json for the Remotion renders.
Inputs: shots.json (from parse_script.py), captions.json (from make_captions.py),
the package folder with clips/ and stills/, and the narration duration.
Usage: python3 props/build_props.py PACKAGE_DIR SHOTS_JSON CAPTIONS_JSON NARRATION_SEC
           [--source SOURCE_JSON] [--timing TIMING_JSON] [--blocks BLOCKS_JSON]
           [--narration REL_PATH] [--overlays OVERLAYS_JSON]
Writes PACKAGE_DIR/props-16x9.json and PACKAGE_DIR/props-9x16.json.

--source   adds comparison rows (R-COMPARE) to STAT shots, matched on the card's value and label.
--timing   timing.json (scene start/end) and --blocks (avatar/blocks_*/blocks.json) give the avatar
           segments. A scene missing from a block (a spoken number) leaves a gap, so each run of
           consecutive block scenes is one segment, with the offset into the block's avatar file.
--narration  path of the narration track inside the package folder, for the Remotion Audio layer.
--shorts-clean  (flag, no value written as --shorts-clean 1) keeps on-screen text only on real product captures; the captions already say the rest.
--grade      (flag, --grade 1) adds the light blue grade over video clips.
--overlays   overlays.json from split_teasers.py: per shot on-screen text lines and the older-layout tag (Shorts).
"""
import json, os, sys

FPS = 25  # R-SPEC: 25 fps, matching the Ditto avatar clip

args = sys.argv[1:]
opts = {}
pos = []
i = 0
while i < len(args):
    if args[i].startswith("--"):
        opts[args[i][2:]] = args[i + 1]; i += 2
    else:
        pos.append(args[i]); i += 1
pkg, shots_p, caps_p, dur = pos[0], pos[1], pos[2], float(pos[3])
shots = json.load(open(shots_p, encoding="utf-8"))
caps = json.load(open(caps_p, encoding="utf-8"))
DISCLOSURE = "Sponsored"  # the fixed on-screen word, from config.json disclosure.on_screen_word

overlays = json.load(open(opts["overlays"], encoding="utf-8")) if "overlays" in opts else {}
compare = {}
if "source" in opts:
    src_doc = json.load(open(opts["source"], encoding="utf-8"))
    for sc in src_doc["scenes"]:
        for sh in sc.get("shots", []):
            st = sh.get("stat")
            if st and st.get("compare"):
                compare[(st["value"].strip(), st["label"].strip())] = st["compare"]

def src_for(shot):
    k, sid = shot["kind"], shot["id"]
    if k == "still":  return f"stills/{sid}.png"
    if k == "picture": return f"assets/{sid}.png"
    if k == "stat":   return ""
    if k == "wan":    return f"clips/{sid}.mp4"
    if k == "broll":  return f"broll/{sid}.mp4"
    if k == "screen": return f"assets/{sid}.png"  # real page captures are screenshots
    return f"assets/{sid}.mp4"  # clip

def disclosure_windows():
    """Seconds where the on-screen disclosure shows: the opening, then each CTA button for as long as it is on screen."""
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "longform-vs-video-script", "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    wins = [[0, cfg["disclosure"]["first_seconds"]]]
    if "source" not in opts or "timing" not in opts:
        print("PROPS_WARN no --source/--timing: CTA disclosure windows not written", file=sys.stderr)
        return wins
    src_doc = json.load(open(opts["source"], encoding="utf-8"))
    scenes = json.load(open(opts["timing"], encoding="utf-8"))["scenes"]
    for sc in src_doc["scenes"]:
        cta = sc.get("cta_button")
        t = scenes.get(str(sc["id"]))
        if not cta or not t:
            continue
        at = float(cta.get("at_s", 0))
        start = t["end"] + at if at < 0 else t["start"] + at
        dur = float(cta.get("dur_s", cfg["cta"]["duration_s"]))
        wins.append([round(start, 3), round(start + dur, 3)])
    # any scene that lists the disclosure word on screen (for example the end screen) also gets its window
    word = cfg["disclosure"]["on_screen_word"]
    for sc in src_doc["scenes"]:
        t = scenes.get(str(sc["id"]))
        for ot in sc.get("on_screen_text", []):
            if t and ot.get("text") == word:
                at = float(ot.get("at_s", 0))
                start = t["end"] + at if at < 0 else t["start"] + at
                w = [round(start, 3), round(start + float(ot.get("dur_s", 5)), 3)]
                if w not in wins:
                    wins.append(w)
    return sorted(wins)

def avatar_segments(fmt):
    if "timing" not in opts or "blocks" not in opts:
        return []
    scenes = json.load(open(opts["timing"], encoding="utf-8"))["scenes"]
    blocks = json.load(open(opts["blocks"], encoding="utf-8"))
    segs = []
    for name in sorted(k for k in blocks if k.startswith("block")):
        ids = [str(x) for x in blocks[name]]
        offset, run = 0.0, None
        for sid in sorted(scenes, key=lambda x: scenes[x]["start"]):
            s = scenes[sid]
            if sid in ids:
                if run is None:
                    run = {"src": f"avatar/avatar-{name}.webm", "startSec": s["start"], "endSec": s["end"], "offsetSec": round(offset, 3)}
                else:
                    run["endSec"] = s["end"]
                offset += s["end"] - s["start"]
            elif run is not None:
                segs.append(run); run = None
        if run is not None:
            segs.append(run)
    return segs

DISCLOSURE_WINDOWS = disclosure_windows()

def notice_windows():
    """Where the synthetic-voice notice shows: scene on-screen text whose text is the configured notice."""
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "longform-vs-video-script", "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    out = {"text": cfg["synthetic_voice_notice"], "windows": [], "opacity": cfg["disclosure"]["corner_tag_opacity"]}
    if "source" not in opts or "timing" not in opts:
        return out
    src_doc = json.load(open(opts["source"], encoding="utf-8"))
    scenes = json.load(open(opts["timing"], encoding="utf-8"))["scenes"]
    for sc in src_doc["scenes"]:
        t = scenes.get(str(sc["id"]))
        for ot in sc.get("on_screen_text", []):
            if t and ot.get("text") == out["text"]:
                start = t["start"] + float(ot.get("at_s", 0))
                out["windows"].append([round(start, 3), round(start + float(ot.get("dur_s", 5)), 3)])
    return out

NOTICE = notice_windows()

def cta_buttons():
    """One button per scene with cta_button, for as long as the disclosure window for it runs."""
    if "source" not in opts or "timing" not in opts:
        return []
    src_doc = json.load(open(opts["source"], encoding="utf-8"))
    scenes = json.load(open(opts["timing"], encoding="utf-8"))["scenes"]
    out = []
    for sc in src_doc["scenes"]:
        cta, t = sc.get("cta_button"), scenes.get(str(sc["id"]))
        if not cta or not t:
            continue
        at = float(cta.get("at_s", 0))
        start = t["end"] + at if at < 0 else t["start"] + at
        out.append({"startSec": round(start, 3), "endSec": round(start + float(cta.get("dur_s", 5)), 3), "text": cta["wording"]})
    return out

def props(fmt):
    sh = []
    for s in shots:
        item = {"id": s["id"], "startSec": s["startSec"], "endSec": s["endSec"], "kind": s["kind"], "src": src_for(s)}
        if "stat" in s:
            item["stat"] = dict(s["stat"])
            cmp_ = compare.get((s["stat"]["value"].strip(), s["stat"]["label"].strip()))
            if cmp_:
                item["stat"]["compare"] = cmp_
        if s.get("rate"): item["rate"] = s["rate"]  # clip slightly shorter than its window: play slower (build_short_pkg.py)
        ov = overlays.get(s["id"])
        if ov:
            if ov.get("overlay") and not (fmt == "9x16" and "shorts-clean" in opts and s["kind"] != "screen"): item["overlay"] = ov["overlay"]
            if ov.get("tag"): item["tag"] = ov["tag"]
        sh.append(item)
    out = {
        "format": fmt, "fps": FPS, "durationSec": dur, "shots": sh,
        "captions": caps, "disclosure": DISCLOSURE,
        "disclosureWindowsSec": DISCLOSURE_WINDOWS,
        "cornerTag": "Sponsored",
        "cornerTagOpacity": NOTICE["opacity"],
        "ctaButtons": cta_buttons(),
        "noticeText": NOTICE["text"],
        "noticeWindowsSec": NOTICE["windows"],
        "grade": "grade" in opts,
        "avatarBlocks": avatar_segments(fmt),
    }
    if "narration" in opts:
        out["narrationSrc"] = opts["narration"]
    return out

for fmt in ("16x9", "9x16"):
    p = props(fmt)
    path = os.path.join(pkg, f"props-{fmt}.json")
    json.dump(p, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    n_cmp = sum(1 for s in p["shots"] if s.get("stat", {}).get("compare"))
    print(f"PROPS_OK {path} shots={len(p['shots'])} compare_cards={n_cmp} avatar_segments={len(p['avatarBlocks'])} fps={FPS}")
