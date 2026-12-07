"""Clean the Whisper captions of a Short so the words on screen match the script.
Usage: python3 render/fix_short_captions.py CAPTIONS_IN.json NARRATION_TXT CAPTIONS_OUT.json
Run render/caption_names.py first (GoHighLevel). This script then
  1. joins a token that starts with ".", "," or "-" onto the word before it ("67" ".5" -> "67.5", "40" ",000" -> "40,000", "side" "-by" -> "side-by"),
  2. writes the product name as Systeme.io ("system.io" -> "Systeme.io"),
  3. where Whisper put a different word in the place of one script word (cents for sends), shows the script word,
     when the two words look alike (ratio 0.6 or more) or when it is the only word in its replaced block ("Tight" for "Type"); digits for spelled-out numbers stay as Whisper wrote them.
Timing is never changed. Prints each correction so it can be read.
"""
import difflib, json, re, sys

inp, narr, out = sys.argv[1:4]
words = json.load(open(inp, encoding="utf-8"))
merged = []
for w in words:
    if merged and w["word"][:1] in ".,-" and len(w["word"]) > 1 and w["word"][1].isalnum():
        p = merged[-1]; p["word"] += w["word"]; p["endMs"] = w["endMs"]
    else:
        merged.append(dict(w))
for w in merged:
    w["word"] = re.sub(r"^system\.io", "Systeme.io", w["word"], flags=re.I)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
script = [t for t in open(narr, encoding="utf-8").read().split() if norm(t)]
# the voice spells names for sound; the captions already show them
txt = " ".join(script)
txt = re.sub(r"Go High Level", "GoHighLevel", txt); txt = re.sub(r"Sist(?:em|eme) dot I O", "Systeme.io", txt, flags=re.I)
script = txt.split()
sn, wn = [norm(t) for t in script], [norm(w["word"]) for w in merged]
sm = difflib.SequenceMatcher(None, sn, wn, autojunk=False)
fixes = []
for tag, a0, a1, b0, b1 in sm.get_opcodes():
    if tag == "replace" and (a1 - a0) != (b1 - b0) and (a1 - a0) <= 3 and (b1 - b0) <= 3:
        ws = merged[b0:b1]
        if not any(c.isdigit() for w in ws for c in w["word"]) and not any(c.isdigit() for c in "".join(script[a0:a1])) \
           and difflib.SequenceMatcher(None, "".join(sn[a0:a1]), "".join(wn[b0:b1])).ratio() >= 0.8:
            s0, e0 = ws[0]["startMs"], ws[-1]["endMs"]; n = a1 - a0; tail = re.search(r"[^\w]*$", ws[-1]["word"]).group(0)
            fixes.append((" ".join(w["word"] for w in ws), " ".join(script[a0:a1])))
            for k in range(b0, b1): merged[k]["word"] = None
            merged[b0]["_new"] = [{"word": re.sub(r"[^\w]+$", "", script[a0 + k]) + (tail if k == n - 1 else ""),
                                   "startMs": round(s0 + (e0 - s0) * k / n), "endMs": round(s0 + (e0 - s0) * (k + 1) / n)} for k in range(n)]
    elif tag == "equal":
        for k in range(a1 - a0):  # keep the script's apostrophe ("comparison's")
            s, w = script[a0 + k], merged[b0 + k]
            if "'" in s and "'" not in w["word"] and norm(s) == norm(w["word"]) and s.lower().rstrip(".,") != "link's":  # "Link's in my bio" is a typo in the script
                tail = re.search(r"[^\w]*$", w["word"]).group(0); fixes.append((w["word"], re.sub(r"[^\w]+$", "", s) + tail)); w["word"] = fixes[-1][1]
    elif tag == "replace" and (a1 - a0) == (b1 - b0):
        for k in range(a1 - a0):
            s, w = script[a0 + k], merged[b0 + k]
            if (difflib.SequenceMatcher(None, norm(s), norm(w["word"])).ratio() >= 0.6 or (a1 - a0 == 1 and norm(s).isalpha() and norm(w["word"]).isalpha())) and not any(c.isdigit() for c in w["word"]):
                tail = re.search(r"[^\w]*$", w["word"]).group(0)
                fixes.append((w["word"], re.sub(r"[^\w]+$", "", s) + tail)); w["word"] = fixes[-1][1]
final = []
for w in merged:
    if w.get("_new"): final += w["_new"]
    elif w["word"] is not None: final.append(w)
merged = final
json.dump(merged, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"CAPS_FIXED words {len(words)} -> {len(merged)} script_fixes={fixes}")
