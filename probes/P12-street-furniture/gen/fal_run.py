#!/usr/bin/env python3
"""P9 arm: fal.ai Hyper3D Low Poly image-to-3D (native low-poly mesh at a target face count) from a three-view sheet.
Splits the NB3 sheet into side/top/front images, sends them as labelled views (L, U, F), downloads the GLB.
Key: FAL_AI_KEY from the environment (Authorization header only). Logs each request to outputs/fal-log.jsonl.
Usage: python3 gen/fal_run.py <sheet.png> <out.glb> [face_count=3000] [mesh_mode=Raw] [labels=L,U,F]   (labels follow the order of the images: first view, top view, second view)"""
import base64, io, json, os, sys, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
from loft import segment, ROOT

def png_b64(arr):
    h, w = arr.shape[:2]; pad = int(0.08 * max(h, w)); canvas = np.full((h + 2 * pad, w + 2 * pad, 3), 255, np.uint8); canvas[pad:pad + h, pad:pad + w] = arr
    b = io.BytesIO(); Image.fromarray(canvas).save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def call(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, {"Authorization": "Key " + os.environ["FAL_AI_KEY"], "Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e: raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:600]}")

sheet, out = sys.argv[1], Path(sys.argv[2]); faces = int(sys.argv[3]) if len(sys.argv) > 3 else 3000; mode = sys.argv[4] if len(sys.argv) > 4 else "Raw"
(mS, iS), (mT, iT), (mF, iF) = segment(sheet)
body = {"image_urls": [png_b64(iS), png_b64(iT), png_b64(iF)], "image_labels": (sys.argv[5].split(",") if len(sys.argv) > 5 else ["L", "U", "F"]), "face_count": faces, "mesh_mode": mode, "geometry_file_format": "glb", "material": "Shaded", "resolution": "Basic", "texture_mode": "medium",
        "prompt": "a low-poly stylised vehicle, clean flat panels, wheels and windows clearly modelled"}
t = time.time(); r = call("https://queue.fal.run/hyper3d/lowpoly/image-to-3d", body); rid = r["request_id"]; print("queued", rid)
while True:
    s = call(r["status_url"])
    if s.get("status") == "COMPLETED": break
    if s.get("status") in ("FAILED", "ERROR"): raise SystemExit("fal failed: " + json.dumps(s)[:600])
    time.sleep(5)
res = call(r["response_url"]); files = [v for v in json.dumps(res).split('"') if v.startswith("http") and ".glb" in v]
(ROOT / "outputs").mkdir(exist_ok=True)
with open(ROOT / "outputs" / "fal-log.jsonl", "a") as f: f.write(json.dumps({"sheet": Path(sheet).name, "faces": faces, "mode": mode, "seconds": round(time.time() - t), "keys": list(res.keys())}) + "\n")
if not files: raise SystemExit("no glb url in response: " + json.dumps(res)[:800])
out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(urllib.request.urlopen(files[0], timeout=120).read()); print("ok", out, round(time.time() - t), "s", out.stat().st_size // 1024, "KB")
