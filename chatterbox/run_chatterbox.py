"""Chatterbox narration with the cloned voice.
Settings verified 2026-11-16: exaggeration 0.5, cfg_weight 0.45.
Pace: the joined audio has its longer pauses trimmed and is sped up (pitch unchanged) before it is
saved, so captions and the avatar follow the faster track. Settings and defaults are in pace.py
(VOICE_SPEED 1.1386 and PAUSE_KEEP 0.43, chosen by ear 2026-12-31).
Usage: python3 chatterbox/run_chatterbox.py SCRIPT.txt OUT.wav REFERENCE.wav
"""
import os
import sys
import torch
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS
import pace  # chatterbox/pace.py, next to this file

script_path, out_path, ref_path = sys.argv[1:4]
speed, keep = pace.settings()
text = open(script_path, encoding="utf-8").read().strip()
model = ChatterboxTTS.from_local("/workspace-global/chatterbox", "cuda")
# Split into pieces; the 35.5 s test ran as 3 pieces. Keep each piece short.
pieces = [p.strip() for p in text.split("\n\n") if p.strip()]
wavs = []
for p in pieces:
    wav = model.generate(p, audio_prompt_path=ref_path, exaggeration=0.5, cfg_weight=0.45)
    wavs.append(wav)
raw_path = out_path + ".raw.wav"
ta.save(raw_path, torch.cat(wavs, dim=1), model.sr)
before, after, trimmed = pace.apply(raw_path, out_path, speed, keep)
os.remove(raw_path)
print(f"PACE_DONE speed={speed} keep={keep} pauses={trimmed} {before:.2f}s -> {after:.2f}s", flush=True)
print(f"CB_DONE pieces={len(pieces)} speed={speed} keep={keep} out={out_path}", flush=True)
