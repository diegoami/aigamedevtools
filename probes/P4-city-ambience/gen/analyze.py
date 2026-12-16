#!/usr/bin/env python3
"""P4: objective checks on every clip (not a substitute for listening): duration, RMS/peak dBFS, loop seam, and a spectrogram contact sheet.
Seam metrics: click_ratio = high-frequency (> 4 kHz) RMS in a 40 ms window centred on the loop point divided by the median of the same measure over
all other positions (about 1 for a clean loop, well above 2 for an audible click), and tail_minus_head_db = RMS level of the last 0.5 s minus the first 0.5 s
(a loop that fades out/in is audible even without a click). (A single-sample step metric was tried and dropped: it is too noisy for noise-like audio.)
Usage: python3 gen/analyze.py   -> outputs/metrics.json, spectrograms/<arm>-<scene>.png, shots/spectrograms.png"""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
SR = 44100; scenes = list(json.loads((ROOT / "scenes.json").read_text()))
def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T
def spectrogram(x, n=2048, hop=1024):
    w = np.hanning(n); fr = np.stack([x[i:i + n] * w for i in range(0, len(x) - n, hop)]); S = np.abs(np.fft.rfft(fr, axis=1)).T
    db = 20 * np.log10(S + 1e-7); db = np.clip(db, db.max() - 90, db.max()); return db[::-1]
def colour(db):                                                # simple black -> blue -> yellow ramp
    v = (db - db.min()) / (db.max() - db.min() + 1e-9); r = np.clip(3 * v - 1.2, 0, 1); g = np.clip(2.5 * v - .6, 0, 1); b = np.clip(1.6 * v + .2, 0, 1) * (v > .02)
    return (np.stack([r, g, b], -1) * 255).astype(np.uint8)
out = {}; (ROOT / "spectrograms").mkdir(exist_ok=True)
for arm in ("A", "B1", "B2"):
    for s in scenes:
        p = ROOT / "outputs" / arm / f"{s}.ogg"
        if not p.exists(): continue
        x = load(p); m = x.mean(0); rms = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); pk = 20 * np.log10(np.abs(x).max() + 1e-9)
        from scipy.signal import butter, sosfilt
        hf = sosfilt(butter(4, 4000, 'high', fs=SR, output='sos'), np.concatenate([m, m])); w = int(.02 * SR); L = len(m)
        seam = float(np.sqrt((hf[L - w:L + w] ** 2).mean())); base = np.median([np.sqrt((hf[i - w:i + w] ** 2).mean()) for i in range(2 * w, L - 2 * w, w)]); seam = seam / (base + 1e-9)
        a, b = int(.5 * SR), None; head = 20 * np.log10(np.sqrt((m[:a] ** 2).mean()) + 1e-9); tail = 20 * np.log10(np.sqrt((m[-a:] ** 2).mean()) + 1e-9)
        sp = spectrogram(m); Image.fromarray(colour(sp)).resize((900, 220)).save(ROOT / "spectrograms" / f"{arm}-{s}.png")
        out[f"{arm}/{s}"] = {"seconds": round(len(m) / SR, 1), "rms_dbfs": round(float(rms), 1), "peak_dbfs": round(float(pk), 1), "click_ratio": round(float(seam), 2), "tail_minus_head_db": round(float(tail - head), 1)}
(ROOT / "outputs" / "metrics.json").write_text(json.dumps(out, indent=1))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16); lab = {"A": "A  Claude synth", "B1": "B1  ElevenLabs SFX v2 (loop)", "B2": "B2  Stable Audio 3 Small SFX"}
W, H = 900, 220; sheet = Image.new("RGB", (W * 3 // 2, (H // 2 + 24) * len(scenes)), (24, 24, 24)); d = ImageDraw.Draw(sheet); pw, ph = W // 2, H // 2
for i, s in enumerate(scenes):
    for j, arm in enumerate(("A", "B1", "B2")):
        f = ROOT / "spectrograms" / f"{arm}-{s}.png"
        if f.exists():
            y = i * (ph + 24); d.text((j * pw + 4, y + 3), f"{s} | {lab[arm]}", fill=(240, 240, 240), font=font); sheet.paste(Image.open(f).resize((pw, ph)), (j * pw, y + 24))
(ROOT.parent.parent / "probes" / "P4-city-ambience" / "spectrograms.png").write_bytes(b"") if False else None
sheet.save(ROOT / "spectrograms.png")
for k, v in out.items(): print(f"{k:20s} {v}")
