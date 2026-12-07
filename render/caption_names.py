"""Swap the voice spellings in aligned captions for the display names.
Usage: python3 render/caption_names.py CAPTIONS_IN.json CAPTIONS_OUT.json
The narration spells names for the voice ("Go High Level", "Sistem dot I O"); the captions show
"GoHighLevel" and "Systeme.io". Each match merges its words into one, keeping the first start and
the last end. Punctuation after the last word is kept. Prints how many of each were merged.
"""
import json, re, sys

MAP = [(["go", "high", "level"], "GoHighLevel"), (["sistem", "dot", "i", "o"], "Systeme.io"), (["system", "dot", "i", "o"], "Systeme.io")]

def norm(w):
    return re.sub(r"[^a-z]", "", w.lower())

words = json.load(open(sys.argv[1], encoding="utf-8"))
out, i, counts = [], 0, {}
while i < len(words):
    hit = None
    for seq, shown in MAP:
        n = len(seq)
        if i + n <= len(words) and [norm(w["word"]) for w in words[i:i + n]] == seq:
            hit = (n, shown); break
    if hit:
        n, shown = hit
        tail = re.search(r"[^\w]*$", words[i + n - 1]["word"]).group(0)
        out.append({"word": shown + tail, "startMs": words[i]["startMs"], "endMs": words[i + n - 1]["endMs"]})
        counts[shown] = counts.get(shown, 0) + 1
        i += n
    else:
        out.append(words[i]); i += 1
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("NAMES_OK", counts, f"words {len(words)} -> {len(out)}")
