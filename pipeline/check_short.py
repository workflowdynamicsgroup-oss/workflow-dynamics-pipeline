"""Checks for a standalone Short script (the new visual and CTA rules).
Usage: python3 pipeline/check_short.py SHORT.md FACTS.md --destination video|page|none [--products "A,B"]
Runs parse_script.py --short first, then: noun per shot, abstract cap, Scene 1 tags, generated/stock shot length,
generated pictures only as a backdrop (large avatar, chart, last scene), stat numbers found in the fact sheet, older footage never carries prices, generated shots never describe a product
interface or name a product, no generated shot where the line says "inside" or "click", GEN-VIDEO and ASSET-SHOT caps,
total length 20 to 35 s (Brody, 2026-12-31), spoken words that fit it, the hook opening, a real screen, chart or still inside the first 5 s, one CTA that matches the destination. Prints SHORT_CHECK_OK or SHORT_CHECK_FAILED with one line per failure.
"""
import argparse, os, re, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("short"); ap.add_argument("facts")
ap.add_argument("--destination", required=True, choices=["video", "page", "none"])
ap.add_argument("--products", default="")
a = ap.parse_args()

text = open(a.short, encoding="utf-8").read()
facts = open(a.facts, encoding="utf-8").read()
products = [p.strip() for p in a.products.split(",") if p.strip()]
errors = []

here = os.path.dirname(os.path.abspath(__file__))
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([sys.executable, os.path.join(here, "parse_script.py"), a.short, os.path.join(d, "o.json"), "--short"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        errors += [l.strip(" -") for l in r.stdout.splitlines()[1:]] or ["parse_script failed"]

SCENE = re.compile(r"^SCENE\s+(\d+)\b")
SHOT = re.compile(r"^\[(\d+):(\d\d)-(\d+):(\d\d)\]\s+Shot\s+(\w+)\s+\[([A-Z\- ]+)\]\s*\((.*)\)\s*$")
scenes, cur, shot = [], None, None
for raw in text.splitlines():
    line = raw.strip()
    m = SCENE.match(line)
    if m:
        cur = {"n": int(m.group(1)), "line": "", "shots": []}; scenes.append(cur); shot = None; continue
    if cur is None:
        continue
    if line.startswith("LINE:"):
        cur["line"] = line[5:].strip().strip('"'); continue
    m = SHOT.match(line)
    if m:
        s0 = int(m.group(1)) * 60 + int(m.group(2)); s1 = int(m.group(3)) * 60 + int(m.group(4))
        shot = {"id": m.group(5), "tag": m.group(6).strip(), "desc": m.group(7), "dur": s1 - s0, "extra": {}, "block": []}
        cur["shots"].append(shot); continue
    if shot is not None and line:
        k, _, v = line.partition(":")
        if k in ("Value", "Label", "Source", "Bars", "Backdrop"):
            shot["block"].append(line)
        elif k in ("NOUN", "SCREEN-AGE", "ON-SCREEN TEXT", "AVATAR"):
            shot["extra"][k] = v.strip()

GEN = ("B-ROLL", "GEN-STILL", "GEN-VIDEO")
UI_WORDS = re.compile(r"\b(dashboard|interface|menu|button|buttons|screenshot|pricing page|login|logo|UI|screen of|settings|sidebar)\b", re.I)
all_shots = [(s, sh) for s in scenes for sh in s["shots"]]
abstract = 0
count_real = lambda shots: sum(1 for _, sh in shots if sh["tag"] in ("ASSET-SHOT", "ASSET-CLIP"))
for sc, sh in all_shots:
    sid, tag, noun = sh["id"], sh["tag"], sh["extra"].get("NOUN", "").lower()
    if not noun:
        errors.append(f"{sid}: missing NOUN"); continue
    if noun == "none":
        abstract += 1
        if sc["n"] == 1:
            errors.append(f"{sid}: abstract shot in Scene 1")
    elif tag in GEN and noun not in sc["line"].lower():
        errors.append(f"{sid}: noun '{noun}' is not in the scene's LINE")
    if tag == "B-ROLL" and sh["dur"] > 3:
        errors.append(f"{sid}: stock shot over 3 s")
    if tag == "GEN-STILL" and sh["dur"] > 5:
        errors.append(f"{sid}: still over 5 s")
    if tag == "B-ROLL" and sc["n"] in (1, 2):
        errors.append(f"{sid}: B-roll in Scene {sc['n']}, the opening must be a generated clip, a still or a chart")
    if tag in GEN:
        if UI_WORDS.search(sh["desc"]):
            errors.append(f"{sid}: generated or stock description names interface ({UI_WORDS.search(sh['desc']).group(0)})")
        for p in products:
            if p.lower() in sh["desc"].lower():
                errors.append(f"{sid}: generated or stock description names a product ({p})")
        if re.search(r"\b(inside|you click|click on)\b", sc["line"], re.I):
            errors.append(f"{sid}: generated shot in a scene whose LINE says inside or click")
    if tag == "STAT":
        for n in re.findall(r"\$?\d[\d,.]*", " ".join(b for b in sh["block"] if not b.startswith("Backdrop:"))):
            if n.strip(".,") not in facts:
                errors.append(f"{sid}: {n} is not in the fact sheet")
    if tag in ("ASSET-SHOT", "ASSET-CLIP") and sh["extra"].get("SCREEN-AGE", "").startswith("older"):
        shown = sh["extra"].get("ON-SCREEN TEXT", "")
        if re.search(r"[\d$]", shown) or re.search(r"\b(price|prices|dollar|dollars|per month|a month|plan)\b", sc["line"], re.I):
            errors.append(f"{sid}: older footage is used for a price or plan")

# Real screens carry the Short, and the large avatar covers a line that has none (Brody, 2026-12-31). A generated picture
# is only a backdrop: behind the large avatar, behind a chart, or behind the ask in the last scene.
for sc, sh in all_shots:
    full = sh["extra"].get("AVATAR", "").lower().startswith("full")
    is_last = sc is scenes[-1]
    if sh["tag"] == "GEN-STILL" and not full and not is_last:
        errors.append(f"{sh['id']}: a generated picture on its own, use a real screen or set AVATAR: full")
    if sh["tag"] == "GEN-VIDEO" and not is_last:
        errors.append(f"{sh['id']}: a generated clip belongs only in the last scene")
    if full and sh["tag"] != "GEN-STILL":
        errors.append(f"{sh['id']}: AVATAR: full goes on a GEN-STILL shot, its picture is the backdrop")
    if full and (sc is scenes[0] or is_last):
        errors.append(f"{sh['id']}: the large avatar is not used in the first or last scene")
    if full and sh["extra"].get("ON-SCREEN TEXT", "").lower() not in ("", "none"):
        errors.append(f"{sh['id']}: on-screen words would cover the large avatar")
if products and not count_real(all_shots):
    errors.append("no real screen or recording in the Short")
if abstract > 1:
    errors.append(f"found {abstract} abstract shots, at most 1 abstract shot is allowed")
count = lambda t: sum(1 for _, sh in all_shots if sh["tag"] == t)
if count("GEN-VIDEO") > 2:
    errors.append(f"{count('GEN-VIDEO')} GEN-VIDEO shots, at most 2")
if count("ASSET-SHOT") > 4:
    errors.append(f"{count('ASSET-SHOT')} ASSET-SHOT shots, at most 4")
if count("B-ROLL") > 2:
    errors.append(f"{count('B-ROLL')} B-ROLL shots, at most 2 (3 only with Brody's yes)")
end = max((int(m.group(3)) * 60 + int(m.group(4)) for m in (SHOT.match(l.strip()) for l in text.splitlines()) if m), default=0)
if not 20 <= end <= 35:
    errors.append(f"the Short is {end} s, it must be 20 to 35 s")
words = sum(len(re.findall(r"[A-Za-z0-9$%'\u2019.,-]*[A-Za-z0-9][A-Za-z0-9$%'\u2019.,-]*", s["line"])) for s in scenes)
if not 60 <= words <= 112:
    errors.append(f"{words} spoken words, 60 to 112 fit 20 to 35 s at about 190 words a minute")
if len(scenes) < 3 or len(scenes) > 6:
    errors.append(f"{len(scenes)} scenes, use 3 to 6")
first = scenes[0]["shots"][0] if scenes and scenes[0]["shots"] else None
if first and first["tag"] in ("GEN-VIDEO", "B-ROLL"):
    errors.append(f"{first['id']}: the first picture is {first['tag']}, use a real screen, a chart or a still")
if len(scenes) > 1:
    sc2 = scenes[1]["shots"]
    if sc2 and sum(sh["dur"] for sh in scenes[0]["shots"]) > 5:
        errors.append("the result (Scene 2) starts after 0:05")
if not 2 <= count("STAT") <= 4:
    errors.append(f"{count('STAT')} STAT cards, need 2 to 4")

last = scenes[-1]["line"] if scenes else ""
if re.search(r"click (below|the link)", last, re.I):
    errors.append("CTA says click below")
cue = {"video": r"linked under my name", "page": r"\bbio\b", "none": r"\bfollow\b"}[a.destination]
if not re.search(cue, last, re.I):
    errors.append(f"CTA does not match destination '{a.destination}'")

if errors:
    print("SHORT_CHECK_FAILED"); [print(" -", e) for e in dict.fromkeys(errors)]; sys.exit(1)
print("SHORT_CHECK_OK")
