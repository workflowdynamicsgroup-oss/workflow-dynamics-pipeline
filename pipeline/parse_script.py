"""Parse a package script into shots.json and stat/B-roll lists.
Shot line format (from the script): [0:00-0:05] Shot 1a [GEN-VIDEO] (...)
Stat blocks: Value:, Label:, Source: on the lines after the shot line.
Usage: python3 pipeline/parse_script.py SCRIPT.md OUT_shots.json [--short]
Fails on any missing stat source, unknown tag, or non-still shot over 5.0 s (B-roll over 8.0 s), or a still/stat outside 9-16 s.
With --short (a 9:16 Short): a stat card runs 2-6 s and a GEN-STILL runs 2-5 s.
A stat block may carry: Backdrop: <GEN-STILL shot id> (that still fills the frame, dimmed, behind the chart).
A stat block may carry: Bars: Label|value|display|win, Label|value|display  (2 to 5 items, at most one win).
"""
import json, re, sys

KIND = {"GEN-VIDEO": "wan", "GEN-STILL": "still", "B-ROLL": "broll", "STAT": "stat",
        "ASSET-SHOT": "screen", "ASSET-CLIP": "clip", "ASSET-BRAND": "picture"}
LINE = re.compile(r"^\[(\d+):(\d\d)-(\d+):(\d\d)\]\s+Shot\s+(\w+)\s+\[([A-Z\- ]+)\]")

def secs(m, s): return int(m) * 60 + int(s)

args = [a for a in sys.argv[1:] if a != "--short"]
SHORT = "--short" in sys.argv[1:]
script, out = args[:2]
lines = open(script, encoding="utf-8").read().splitlines()
shots, errors = [], []
for i, line in enumerate(lines):
    m = LINE.match(line.strip())
    if not m:
        continue
    start, end = secs(m.group(1), m.group(2)), secs(m.group(3), m.group(4))
    sid, tag = m.group(5), m.group(6).strip()
    if tag not in KIND:
        errors.append(f"{sid}: unknown tag [{tag}]"); continue
    kind = KIND[tag]
    dur = end - start
    cap = 10 if kind in ("broll", "screen", "clip") else 5  # B-roll and real captures run 2-10 s; Wan clips and logos stay 5 s or less
    if kind not in ("still", "stat") and dur > cap:
        errors.append(f"{sid}: {dur}s {kind} shot is over {cap}.0 s")
    if SHORT and kind == "still":
        if not (2 <= dur <= 5):
            errors.append(f"{sid}: {dur}s GEN-STILL in a Short must be 2-5 s")
    elif SHORT and kind == "stat":
        if not (2 <= dur <= 6):
            errors.append(f"{sid}: {dur}s stat card in a Short must be 2-6 s")
    elif kind in ("still", "stat") and not (9 <= dur <= 16):
        errors.append(f"{sid}: {dur}s still/stat must be 9-16 s")
    shot = {"id": sid, "startSec": start, "endSec": end, "kind": kind, "src": ""}
    if kind == "stat":
        blk, j = [], i + 1
        while j < len(lines) and re.match(r"\s*(Value|Label|Source|Bars|Backdrop):", lines[j]):
            blk.append(lines[j].strip()); j += 1
        block = " ".join(blk)
        vals = dict(re.findall(r"(Value|Label|Source|Bars|Backdrop):\s*([^\n]+?)(?=\s+(?:Value|Label|Source|Bars|Backdrop):|$)", block))
        if not vals.get("Source"):
            errors.append(f"{sid}: stat has no source (block)")
        shot["stat"] = {"value": vals.get("Value", ""), "label": vals.get("Label", ""), "source": vals.get("Source", "")}
        if vals.get("Backdrop"):
            bd = vals["Backdrop"].strip()
            if not any(x["id"] == bd and x["kind"] == "still" for x in shots) and not re.search(r"Shot\s+" + re.escape(bd) + r"\s*\[GEN-STILL\]", "\n".join(lines)):
                errors.append(f"{sid}: Backdrop '{bd}' is not a GEN-STILL shot in this script")
            shot["stat"]["backdrop"] = bd
        if vals.get("Bars"):
            bars = []
            for item in vals["Bars"].split(","):
                parts = [x.strip() for x in item.split("|")]
                if len(parts) < 3:
                    errors.append(f"{sid}: bad Bars item '{item.strip()}'"); continue
                try:
                    num = float(parts[1])
                except ValueError:
                    errors.append(f"{sid}: Bars value '{parts[1]}' is not a number"); continue
                bars.append({"label": parts[0], "value": num, "display": parts[2], "win": len(parts) > 3 and parts[3] == "win"})
            if not 2 <= len(bars) <= 5 or sum(b["win"] for b in bars) > 1:
                errors.append(f"{sid}: Bars needs 2 to 5 items and at most one win")
            shot["stat"]["bars"] = bars
    shots.append(shot)

if errors:
    print("SCRIPT_CHECK_FAILED"); [print(" -", e) for e in errors]; sys.exit(1)
json.dump(shots, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"SCRIPT_OK shots={len(shots)}")
