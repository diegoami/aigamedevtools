#!/usr/bin/env python3
"""P2 arm B′/B3 — Nano Banana 3 (gemini-nano-banana-3) on the Gemini API v1beta, generateContent.
  text  : text-only prompt (prompts/B-prompt-r2.txt)         -> outputs/NB3/raw/text-<n>.png
  edit  : A's layout (outputs/C/raw/ref-input.png) + prompt   -> outputs/NB3/raw/edit-<n>.png   (same job as C / B2)
Key: GOOGLE_API_KEY from the environment (header, never URL/log). Every call appends its usageMetadata + modelVersion to
outputs/NB3/usage-log.jsonl so spend is measured, not guessed.
Usage: python3 gen/facade_nb3.py text|edit [n=1]"""
import base64, json, os, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MODEL = "gemini-nano-banana-3"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
mode, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
out = ROOT / "outputs" / "NB3"; (out / "raw").mkdir(parents=True, exist_ok=True)
parts = []
if mode == "edit":
    parts.append({"inlineData": {"mimeType": "image/png", "data": base64.b64encode((ROOT / "outputs/C/raw/ref-input.png").read_bytes()).decode()}})
    parts.append({"text": (ROOT / "prompts/NB3-edit.txt").read_text().strip()})
else:
    parts.append({"text": (ROOT / "prompts/B-prompt-r2.txt").read_text().strip()})
body = {"contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "2:3", "imageSize": "2K"}}}
for k in range(n):
    t = time.time()
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"content-type": "application/json", "x-goog-api-key": os.environ["GOOGLE_API_KEY"]})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:600]}")
    imgs = [p["inlineData"] for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", []) if "inlineData" in p]
    row = {"mode": mode, "try": k, "seconds": round(time.time() - t, 1), "modelVersion": r.get("modelVersion"), "usage": r.get("usageMetadata"),
           "images": len(imgs), "finish": [c.get("finishReason") for c in r.get("candidates", [])],
           "text": [p["text"][:200] for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", []) if "text" in p]}
    with open(out / "usage-log.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
    print(json.dumps(row))
    for i, im in enumerate(imgs):
        existing = len(list((out / "raw").glob(f"{mode}-*.png")))
        (out / "raw" / f"{mode}-{existing}.png").write_bytes(base64.b64decode(im["data"]))
