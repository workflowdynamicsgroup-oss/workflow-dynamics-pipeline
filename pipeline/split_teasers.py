"""Split a vs-teasers file into one folder per Short.
Usage: python3 pipeline/split_teasers.py TEASERS_MD OUTDIR
Writes OUTDIR/teaser-N/ with:
  narration.txt   spoken words only (Chatterbox input)
  script.md       the SHOTS block (input for parse_script.py)
  scenes.json     per scene: id, start, end, line, avatar on/off, shot ids, on-screen text
  blocks.json     avatar blocks: runs of consecutive avatar-on scenes, with each block's text
  overlays.json   per shot: on-screen text lines and the older-layout tag
  meta.json       title, header lines
Stops if an entry does not match the teasers file format. The ASSETS NEEDED section and the
TEASER_LOG block are not teasers.
"""
import json, os, re, sys

TEASER = re.compile(r"^## TEASER (\d+): (.+)$", re.M)
SCENE = re.compile(r"^SCENE (\d+) — (\d+):(\d\d)-(\d+):(\d\d)$")
SHOT = re.compile(r"^\[\d+:\d\d-\d+:\d\d\]\s+Shot\s+(\w+)\s+\[([A-Z\- ]+)\]")


def secs(m, s):
    return int(m) * 60 + int(s)


def section(body, name):
    m = re.search(rf"^### {name}\n(.*?)(?=^### |\Z)", body, re.M | re.S)
    if not m:
        raise SystemExit(f"TEASERS_FORMAT_ERROR: missing ### {name}")
    return m.group(1).strip("\n")


def parse(body):
    shots = section(body, "SHOTS").splitlines()
    scenes, cur, shot = [], None, None
    overlays = {}
    for line in shots:
        s = line.strip()
        m = SCENE.match(s)
        if m:
            cur = {"id": int(m.group(1)), "start": secs(m.group(2), m.group(3)), "end": secs(m.group(4), m.group(5)),
                   "line": "", "avatar": False, "shots": [], "onScreen": []}
            scenes.append(cur)
            continue
        if cur is None:
            continue
        if s.startswith("LINE:"):
            cur["line"] = s[5:].strip().strip('"')
            continue
        m = SHOT.match(s)
        if m:
            shot = m.group(1)
            cur["shots"].append(shot)
            overlays[shot] = {"overlay": [], "tag": ""}
            if m.group(2) == "ASSET-SHOT" and "GoHighLevel" in s:
                overlays[shot]["tag"] = "2022 layout"  # GoHighLevel captures are the 2022 layout
            continue
        if s.startswith("AVATAR:"):
            cur["avatar"] = s.split(":", 1)[1].strip().lower().startswith("on")
        elif s.startswith("ON-SCREEN TEXT:"):
            cur["onScreen"].append(s.split(":", 1)[1].strip())
            for item in s.split(":", 1)[1].split(" | "):
                item = item.strip()
                if "DISCLOSURE TEXT" in item:
                    continue  # the disclosure is its own layer
                item = re.sub(r"^\[[\d:\-]+\]\s*", "", item)
                item = re.sub(r"\s*\((?:slam at )?\d+:\d\d\)$", "", item).strip()
                item = re.sub(r"^CTA:\s*", "", item)
                if item and shot:
                    overlays[shot]["overlay"].append(item.strip("“”"))
    return scenes, "\n".join(shots), overlays


def main():
    src, out = sys.argv[1:3]
    text = open(src, encoding="utf-8").read()
    text = text.split("## ASSETS NEEDED")[0]
    parts = TEASER.split(text)  # [pre, n, name, body, n, name, body, ...]
    if len(parts) < 4:
        raise SystemExit("TEASERS_FORMAT_ERROR: no ## TEASER entries")
    count = 0
    for i in range(1, len(parts), 3):
        n, name, body = int(parts[i]), parts[i + 1], parts[i + 2]
        d = os.path.join(out, f"teaser-{n}")
        os.makedirs(d, exist_ok=True)
        narration = section(body, "NARRATION")
        scenes, shots_text, overlays = parse(body)
        if not scenes:
            raise SystemExit(f"TEASERS_FORMAT_ERROR: teaser {n} has no scenes")
        blocks, run = {}, None
        for sc in scenes:
            if sc["avatar"]:
                if run is None:
                    run = f"block{len(blocks) + 1}"
                    blocks[run] = {"scenes": [], "text": []}
                blocks[run]["scenes"].append(sc["id"])
                blocks[run]["text"].append(sc["line"])
            else:
                run = None
        blocks_out = {k: [x for x in v["scenes"]] for k, v in blocks.items()}
        blocks_text = {k: " ".join(v["text"]) for k, v in blocks.items()}
        title = re.search(r"^Shorts title: (.+)$", body, re.M)
        meta = {"teaser": n, "name": name, "title": title.group(1) if title else "",
                "runtimeSec": scenes[-1]["end"]}
        open(os.path.join(d, "narration.txt"), "w", encoding="utf-8").write(narration + "\n")
        open(os.path.join(d, "script.md"), "w", encoding="utf-8").write(shots_text + "\n")
        json.dump({"scenes": {str(s["id"]): s for s in scenes}}, open(os.path.join(d, "scenes.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        json.dump(overlays, open(os.path.join(d, "overlays.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        json.dump(blocks_out, open(os.path.join(d, "blocks.json"), "w", encoding="utf-8"), indent=1)
        json.dump(blocks_text, open(os.path.join(d, "blocks_text.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"teaser-{n}: scenes={len(scenes)} avatar_blocks={len(blocks)} runtime={meta['runtimeSec']}s")
        count += 1
    print(f"SPLIT_OK teasers={count}")


main()
