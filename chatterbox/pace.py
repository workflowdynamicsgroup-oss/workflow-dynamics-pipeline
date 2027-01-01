"""Talking pace: trim the longer pauses, then speed the track up (pitch unchanged).
Brody picked this by ear on 2026-12-31 (sample D, the mix of faster speech and shorter pauses).

VOICE_SPEED (default 1.1386): ffmpeg atempo on the whole track. 1.0 leaves the speed alone.
PAUSE_KEEP (default 0.43): share kept of the part of each pause above 0.188 s. 1 leaves the pauses alone.
Pause lengths are measured at the final pace: a pause under 0.235 s is never touched and none is cut below 0.188 s.
The pace before 2026-12-31 was VOICE_SPEED=1.07 PAUSE_KEEP=1. Use both to match new lines to a track voiced then.

Usage: python3 chatterbox/pace.py IN.wav OUT.wav   (needs ffmpeg and numpy only)
"""
import os
import re
import subprocess
import sys

import numpy as np

SPEED, KEEP = 1.1386, 0.43
MIN_PAUSE, FLOOR, NOISE, FADE = 0.235, 0.188, "-40dB", 0.008


def settings():
    speed = float(os.environ.get("VOICE_SPEED") or SPEED)
    keep = float(os.environ.get("PAUSE_KEEP") or KEEP)
    if not 0.8 <= speed <= 1.3:
        sys.exit(f"VOICE_SPEED out of range 0.8-1.3: {speed}")
    if not 0 <= keep <= 1:
        sys.exit(f"PAUSE_KEEP out of range 0-1: {keep}")
    return speed, keep


def _run(cmd, **kw):
    if "input" not in kw:
        kw["stdin"] = subprocess.DEVNULL
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def apply(src, dst, speed, keep):
    """Write dst and return (seconds in, seconds out, pauses trimmed)."""
    rate, codec = None, None
    for line in _run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,codec_name",
                      "-of", "default=nw=1", src]).stdout.decode().split():
        k, v = line.split("=")
        rate, codec = (int(v), codec) if k == "sample_rate" else (rate, v)
    x = np.frombuffer(_run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-"]).stdout, np.float32)
    total = len(x) / rate
    pauses = []
    if keep < 1:
        log = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af",
                    f"silencedetect=n={NOISE}:d={MIN_PAUSE * speed:.4f}", "-f", "null", "-"]).stderr.decode()
        for end, dur in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", log):
            a, b = float(end) - float(dur), float(end)
            if a > 0.05 and b < total - 0.05:  # the start and end of the track stay as they are
                pauses.append((a, b))
    fade = int(FADE * rate)
    ramp = np.linspace(0, 1, fade, dtype=np.float32)
    parts, pos = [], 0
    for a, b in pauses:
        cut = (b - a - FLOOR * speed) * (1 - keep)
        mid = (a + b) / 2
        parts.append(x[pos:int((mid - cut / 2) * rate)].copy())
        pos = int((mid + cut / 2) * rate)
    parts.append(x[pos:].copy())
    for left, right in zip(parts, parts[1:]):
        right[:fade] = left[-fade:] * (1 - ramp) + right[:fade] * ramp
    out = np.concatenate([p[:-fade] for p in parts[:-1]] + [parts[-1]])
    af = [] if speed == 1.0 else ["-af", f"atempo={speed}"]
    _run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-", *af,
          "-ar", str(rate), "-c:a", codec, dst], input=out.tobytes())
    return total, len(out) / rate / speed, len(pauses)


if __name__ == "__main__":
    s, k = settings()
    before, after, n = apply(sys.argv[1], sys.argv[2], s, k)
    print(f"PACE_DONE speed={s} keep={k} pauses={n} {before:.2f}s -> {after:.2f}s", flush=True)
