#!/usr/bin/env python3
"""P4 arm B — hosted sound-effect generators on fal.ai for each scene prompt in scenes.json.
  B1 = fal-ai/elevenlabs/sound-effects/v2   ($0.002 per second; duration 22 s, loop=true)
  B2 = fal-ai/stable-audio-3/small/sfx/base/text-to-audio  ($0.0283 per clip; 24 s, 50 steps, guidance 1.5: at 7 and 3 the output was hard-clipped)
Key: FAL_AI_KEY (header only). Downloads to raw/, converts to OGG (libvorbis q4) in outputs/<arm>/, logs to outputs/fal-log.jsonl.
Usage: python3 gen/fal_audio.py [B1|B2 ...]"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
scenes = json.loads((ROOT / "scenes.json").read_text())

def call(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, {"Authorization": "Key " + os.environ["FAL_AI_KEY"], "Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:500]}")

ARMS = {
  "B1": ("fal-ai/elevenlabs/sound-effects/v2", lambda s: {"text": s["prompt"], "duration_seconds": 22, "loop": True, "prompt_influence": 0.5, "output_format": "mp3_44100_192"}, 22 * 0.002),
  "B2": ("fal-ai/stable-audio-3/small/sfx/base/text-to-audio", lambda s: {"prompt": s["prompt"], "duration": 24, "num_inference_steps": 50, "guidance_scale": 1.5, "output_format": "wav", "negative_prompt": "music, speech, voices singing"}, 0.0283),
}
for arm in (sys.argv[1:] or list(ARMS)):
    model, mk, price = ARMS[arm]; (ROOT / "outputs" / arm).mkdir(parents=True, exist_ok=True)
    for name, sc in scenes.items():
        t = time.time(); r = call(f"https://queue.fal.run/{model}", mk(sc))
        while True:
            s = call(r["status_url"])
            if s.get("status") == "COMPLETED": break
            if s.get("status") in ("FAILED", "ERROR"): raise SystemExit("fal failed: " + json.dumps(s)[:400])
            time.sleep(3)
        res = call(r["response_url"]); url = res["audio"]["url"]; ext = Path(url.split("?")[0]).suffix or ".bin"
        raw = ROOT / "raw" / f"{arm}-{name}{ext}"; raw.write_bytes(urllib.request.urlopen(url, timeout=120).read())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-ac", "2", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "4", str(ROOT / "outputs" / arm / f"{name}.ogg")], check=True)
        with open(ROOT / "outputs" / "fal-log.jsonl", "a") as f: f.write(json.dumps({"arm": arm, "model": model, "scene": name, "seconds": round(time.time() - t), "est_usd": round(price, 4), "raw": raw.name}) + "\n")
        print(arm, name, round(time.time() - t), "s", raw.stat().st_size // 1024, "KB")
