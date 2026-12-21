"""Chatterbox narration with the cloned voice.
Settings verified 2026-11-16: exaggeration 0.5, cfg_weight 0.45.
Speed: the joined audio is sped up with ffmpeg atempo (pitch unchanged) before it is
saved, so captions and the avatar follow the faster track. VOICE_SPEED, default 1.07
(chosen by ear 2026-12-21); 1.0 leaves it as generated.
Usage: python3 chatterbox/run_chatterbox.py SCRIPT.txt OUT.wav REFERENCE.wav
"""
import os
import subprocess
import sys
import torch
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

script_path, out_path, ref_path = sys.argv[1:4]
speed = float(os.environ.get("VOICE_SPEED") or "1.07")
if not 0.8 <= speed <= 1.3:
    sys.exit(f"VOICE_SPEED out of range 0.8-1.3: {speed}")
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
if speed == 1.0:
    os.replace(raw_path, out_path)
else:
    codec = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", raw_path],
        text=True, stdin=subprocess.DEVNULL).strip()
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", raw_path, "-af", f"atempo={speed}", "-c:a", codec, out_path],
        check=True, stdin=subprocess.DEVNULL)
    os.remove(raw_path)
print(f"CB_DONE pieces={len(pieces)} speed={speed} out={out_path}", flush=True)
