#!/usr/bin/env python3
"""Generic Nano Banana 3 call (Gemini API v1beta generateContent). Key from GOOGLE_API_KEY (header). Logs usageMetadata per call.
Usage: python3 gen/nb3.py <prompt.txt> <out.png> <aspect e.g. 1:1> [size 1K|2K] [ref.png ...]"""
import base64, json, os, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
prompt, out, aspect = Path(sys.argv[1]).read_text().strip(), Path(sys.argv[2]), sys.argv[3]
size = sys.argv[4] if len(sys.argv) > 4 else "2K"; refs = sys.argv[5:]
parts = [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(Path(r).read_bytes()).decode()}} for r in refs] + [{"text": prompt}]
body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect, "imageSize": size}}}
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-nano-banana-3:generateContent"
t = time.time()
req = urllib.request.Request(URL, json.dumps(body).encode(), {"content-type": "application/json", "x-goog-api-key": os.environ["GOOGLE_API_KEY"]})
try: r = json.load(urllib.request.urlopen(req, timeout=300))
except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:500]}")
imgs = [p["inlineData"] for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", []) if "inlineData" in p]
row = {"prompt": Path(sys.argv[1]).name, "out": str(out.name), "seconds": round(time.time() - t, 1), "modelVersion": r.get("modelVersion"), "usage": r.get("usageMetadata"), "images": len(imgs),
       "finish": [c.get("finishReason") for c in r.get("candidates", [])]}
(ROOT / "outputs").mkdir(exist_ok=True)
with open(ROOT / "outputs" / "nb3-usage-log.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
print(json.dumps({k: row[k] for k in ("out", "seconds", "modelVersion", "images", "finish")}), "tokens", row["usage"]["totalTokenCount"])
if imgs: out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(base64.b64decode(imgs[0]["data"]))
