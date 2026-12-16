#!/usr/bin/env python3
"""P4: match loudness so the arms can be compared by ear: every clip re-encoded from raw/ to OGG at -23 dBFS RMS with ffmpeg's lookahead limiter (alimiter, ceiling 0.7) so rare loud transients do not make the Vorbis encoder overshoot.
A is already at -23 dBFS RMS by construction. Clips whose loop seam fails (step ratio > 3 or tail/head level differing by > 3 dB) get a 2 s equal-power crossfade of the tail into the head (loop-ified; 2 s shorter). Raw files are untouched. Usage: python3 gen/normalize.py"""
import subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; SR = 44100
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def loopify(x, cf=2 * SR):
    m = x.mean(1); step = abs(float(m[0] - m[-1])) / (float(np.median(np.abs(np.diff(m)))) + 1e-9); a = int(.5 * SR)
    head = 20 * np.log10(np.sqrt((m[:a] ** 2).mean()) + 1e-9); tail = 20 * np.log10(np.sqrt((m[-a:] ** 2).mean()) + 1e-9)
    if step <= 3 and abs(tail - head) <= 3: return x, False
    n = len(x); k = np.linspace(0, np.pi / 2, cf)[:, None]; out = x[cf:].copy(); out[-cf:] = x[n - cf:] * np.cos(k) + x[:cf] * np.sin(k); return out, True
for arm in ("B1", "B2"):
    for raw in sorted((ROOT / "raw").glob(f"{arm}-*")):
        name = raw.stem[len(arm) + 1:]; x = load(raw); x, looped = loopify(x); g = 10 ** ((-23.0 - 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)) / 20); y = x * g
        # limiting is done by ffmpeg's alimiter on the way into the encoder
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "alimiter=limit=0.7:attack=3:release=60:level=disabled", "-c:a", "libvorbis", "-q:a", "5", str(ROOT / "outputs" / arm / f"{name}.ogg")], input=y.astype(np.float32).tobytes(), check=True)
        print(arm, name, "gain %+.1f dB" % (20 * np.log10(g)), "| crossfaded loop" if looped else "")
