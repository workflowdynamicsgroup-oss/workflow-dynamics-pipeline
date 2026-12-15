"""Splice two re-voiced lines into the Apify tutorial voice track and move the package times to match.
usage: splice.py OLD_DRY.wav NEW_DRY.wav NEW_CAPTIONS_RAW.json OLD_PROPS.json OUT_DIR
Keeps the total length. Region 1 (step1_d) may grow or shrink by a whole number of frames (0.04 s); everything
between the regions shifts by that amount; region 2 (faq) absorbs it, so the audio after it does not move.
"""
import json, sys, wave, copy
import numpy as np

SR = 24000
FR = 960  # samples per 25 fps frame
old_p, new_p, newcap_p, props_p, out = sys.argv[1:6]


def read(p):
    w = wave.open(p, "rb")
    assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == SR, (w.getnchannels(), w.getsampwidth(), w.getframerate())
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)


def rms(x, hop=240):  # 10 ms
    n = len(x) // hop
    return np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-9)


old, new = read(old_p), read(new_p)
peak_db = lambda r: 20 * np.log10(r + 1e-9)


def quiet_point(x, lo, hi):
    a, b = int(lo * SR), int(hi * SR)
    r = rms(x[a:b])
    i = int(np.argmin(r))
    return a + i * 240 + 120, 20 * np.log10(r[i] + 1e-9)


def speech_extent(x, a, b, thr_db=-42):
    r = rms(x[a:b]); db = 20 * np.log10(r + 1e-9)
    ref = np.percentile(db, 95)
    on = np.where(db > ref + thr_db + 20)[0]  # thr relative to the 95th percentile
    return a + on[0] * 240, a + (on[-1] + 1) * 240


# ---- regions in the old track (seconds)
S1, E1, S2, E2 = 110.34, 118.22, 472.0, 480.66
o1_on, o1_off = speech_extent(old, int((S1 - 0.4) * SR), int((E1 + 0.1) * SR))
o2_on, o2_off = speech_extent(old, int((S2 - 0.4) * SR), int(480.95 * SR))
c1s, c1e = o1_on - int(0.30 * SR), o1_off + int(0.30 * SR)
c2s, c2e = int(S2 * SR), max(o2_off + int(0.10 * SR), int(480.93 * SR))
def mean_db(a, b):
    r = rms(old[a:b]); return float(20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-9))
print("OLD speech", [round(v / SR, 3) for v in (o1_on, o1_off, o2_on, o2_off)])
print("CUTS", [round(v / SR, 3) for v in (c1s, c1e, c2s, c2e)], "cut-edge dB", [round(mean_db(v - 480, v + 480), 1) for v in (c1s, c1e, c2s, c2e)])
assert all(mean_db(v - 480, v + 480) < 50 for v in (c1s, c1e, c2s, c2e)), "a cut is not in a quiet place"
lead1, tail1 = o1_on - c1s, c1e - o1_off
lead2, tail2 = o2_on - c2s, c2e - o2_off
print("OLD lead/tail s", [round(v / SR, 3) for v in (lead1, tail1, lead2, tail2)], "old speech s", round((o1_off - o1_on) / SR, 2), round((o2_off - o2_on) / SR, 2))

# ---- new track: two lines separated by the longest silence
newcap_pre = json.load(open(newcap_p))
r = rms(new); db = 20 * np.log10(r + 1e-9); ref = np.percentile(db, 95)
voiced = db > ref - 22
# the line gap sits between the 23rd word (differ) and the 24th (Can): quietest 10 ms frame there
t_a, t_b = newcap_pre[22]["startMs"] / 1000 + 0.2, newcap_pre[23]["startMs"] / 1000
ia, ib = int(t_a * 100), int(t_b * 100)
T = ia + int(np.argmin(db[ia:ib]))
idx = np.where(voiced)[0]
n1_on, n1_off = idx[0] * 240, (idx[idx < T][-1] + 1) * 240
n2_on, n2_off = idx[idx > T][0] * 240, (idx[-1] + 1) * 240
print("NEW line1", round(n1_on / SR, 2), round(n1_off / SR, 2), "line2", round(n2_on / SR, 2), round(n2_off / SR, 2), "split", round(T / 100, 2))


def seg(on, off, lead, tail, length):
    a = new[on:off]
    s = np.concatenate([np.zeros(lead), a, np.zeros(tail)])
    assert len(s) <= length, (len(s), length)
    s = np.concatenate([s, np.zeros(length - len(s))])
    f = 120
    s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    return s


old1 = c1e - c1s
raw1 = lead1 + (n1_off - n1_on) + tail1
n = int(np.ceil((raw1 - old1) / FR))
len1 = old1 + n * FR
delta = n * FR
old2 = c2e - c2s
len2 = old2 - delta
raw2 = lead2 + (n2_off - n2_on) + tail2
print("R1 old/raw/new s", round(old1 / SR, 3), round(raw1 / SR, 3), round(len1 / SR, 3), "delta frames", n, "delta s", round(delta / SR, 3))
print("R2 old/raw/new s", round(old2 / SR, 3), round(raw2 / SR, 3), round(len2 / SR, 3))
if raw2 > len2:
    # tail shorter than the old tail: drop padding first
    raw2 = (n2_off - n2_on) + int(0.05 * SR) + lead2
    print("R2 tight: using short tail")
    tail2 = int(0.05 * SR)
assert raw2 <= len2, "line 2 does not fit; need a different plan"
s1 = seg(n1_on, n1_off, lead1, tail1, len1)
s2 = seg(n2_on, n2_off, lead2, tail2, len2)
fade = lambda x: x
res = np.concatenate([old[:c1s], s1, old[c1e:c2s], s2, old[c2e:]])
assert len(res) == len(old), (len(res), len(old))
w = wave.open(f"{out}/narration.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.clip(res, -32768, 32767).astype(np.int16).tobytes()); w.close()

# ---- captions: new words from the new run (already fixed against the script), placed in the new regions
newcap = json.load(open(newcap_p))
dm = delta / SR * 1000


def place(words, speech_on, region_on, lead, speech_start_new):
    out_w = []
    for wd in words:
        off = lambda ms: round((region_on + lead) / SR * 1000 + (ms - speech_start_new / SR * 1000))
        out_w.append({"word": wd["word"], "startMs": off(wd["startMs"]), "endMs": off(wd["endMs"])})
    return out_w


# split new words at the line gap using time
t_split = ((n1_off + n2_on) / 2) / SR * 1000
w1 = [x for x in newcap if x["startMs"] < t_split]
w2 = [x for x in newcap if x["startMs"] >= t_split]
print("NEWWORDS", len(w1), len(w2))
p1 = place(w1, n1_on, c1s, lead1, n1_on)
p2 = place(w2, n2_on, c2s + int(delta), lead2, n2_on)
# first word of each line at the old line start exactly
props = json.load(open(props_p))
caps = props["captions"]
a_ms, b_ms, c_ms, d_ms = round(S1 * 1000), round(E1 * 1000), round(S2 * 1000), round(E2 * 1000)
before = [x for x in caps if x["startMs"] < a_ms]
mid = [x for x in caps if b_ms <= x["startMs"] < c_ms]
after = [x for x in caps if x["startMs"] >= d_ms]
oldr1 = [x for x in caps if a_ms <= x["startMs"] < b_ms]
oldr2 = [x for x in caps if c_ms <= x["startMs"] < d_ms]
print("OLD words region1", len(oldr1), "region2", len(oldr2))
mid = [{**x, "startMs": x["startMs"] + round(dm), "endMs": x["endMs"] + round(dm)} for x in mid]
# keep words contiguous: last new word of a line ends where the next old word starts
def chain(ws, next_start):
    for i in range(len(ws) - 1):
        ws[i]["endMs"] = ws[i + 1]["startMs"]
    ws[-1]["endMs"] = max(ws[-1]["endMs"], ws[-1]["startMs"] + 150)
    ws[-1]["endMs"] = min(ws[-1]["endMs"], next_start)
    return ws
p1 = chain(p1, mid[0]["startMs"])
p2 = chain(p2, after[0]["startMs"])
props["captions"] = before + p1 + mid + p2 + after

# ---- shots and avatar windows
d = round(delta / SR, 3)
new_e1 = round(E1 + d, 3)
new_s2 = round(S2 + d, 3)
sh = props["shots"]
byid = {s["id"]: s for s in sh}
for s in sh:
    if E1 - 1e-6 <= s["startSec"] < S2 - 1e-6:
        s["startSec"] = round(s["startSec"] + d, 3); s["endSec"] = round(s["endSec"] + d, 3)


def rescale(ids, a, b, old_a, old_b):
    k = (b - a) / (old_b - old_a)
    for i in ids:
        s = byid[i]
        s["startSec"] = round(a + (s["startSec"] - old_a) * k, 3); s["endSec"] = round(a + (s["endSec"] - old_a) * k, 3)


# step1_d and faq were not shifted above (step1_d starts before E1; faq starts at S2)
rescale(["step1_d-1", "step1_d-2"], S1, new_e1, S1, E1)
rescale(["faq-1", "faq-2"], new_s2, E2, S2, E2)
for b in props["avatarBlocks"]:
    if E1 <= b["startSec"] < S2:
        b["startSec"] = round(b["startSec"] + d, 3); b["endSec"] = round(b["endSec"] + d, 3)
json.dump(props, open(f"{out}/props-16x9.json", "w"), indent=1, ensure_ascii=False)
json.dump({"delta_s": d, "delta_frames": n, "cuts": [c / SR for c in (c1s, c1e, c2s, c2e)], "e1_new": new_e1, "s2_new": new_s2}, open(f"{out}/splice-info.json", "w"))
print("SPLICE_OK delta_s", d, "frames", n)
