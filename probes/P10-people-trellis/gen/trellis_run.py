#!/usr/bin/env python3
"""P1 arm B step 1: reference image -> TRELLIS.2 textured GLB through a running ComfyUI (official workflow, converted to API by comfy_ui2api.py).
Usage: python3 gen/trellis_run.py <ref.png> <out.glb> [--seed N]"""
import json, shutil, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; COMFY = Path.home() / "comfy-lab" / "ComfyUI"; URL = "http://127.0.0.1:8188"
ref, out = Path(sys.argv[1]), Path(sys.argv[2]); seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else None
name = "p1-" + ref.name; shutil.copy(ref, COMFY / "input" / name)
g = json.loads((ROOT / "comfy" / "trellis2-api.json").read_text())
for n in g.values():
    if n["class_type"] == "LoadImage": n["inputs"]["image"] = name
    if n["class_type"] == "CLIPVisionLoader": n["inputs"]["clip_name"] = "dino_v3_vit_l.safetensors"   # the TRELLIS.2 repo's equivalent of the NAF encoder
    if n["class_type"] == "KSampler" and seed is not None: n["inputs"]["seed"] = seed
    if n["class_type"] == "Trellis2UpsampleStage" and "--res" in sys.argv: n["inputs"]["target_resolution"] = int(sys.argv[sys.argv.index("--res") + 1])
    if n["class_type"] == "Save3DAdvanced": n["inputs"]["filename_prefix"] = "3d/p1-" + ref.stem
req = urllib.request.Request(URL + "/prompt", json.dumps({"prompt": g}).encode(), {"content-type": "application/json"})
try: resp = json.load(urllib.request.urlopen(req))
except urllib.error.HTTPError as e: raise SystemExit("queue failed: " + e.read().decode()[:3000])
if resp.get("node_errors"): raise SystemExit("validation errors: " + json.dumps(resp["node_errors"])[:3000])
pid = resp["prompt_id"]
t = time.time()
while True:
    h = json.load(urllib.request.urlopen(f"{URL}/history/{pid}"))
    if pid in h and h[pid].get("status", {}).get("completed") is not None: break
    time.sleep(3)
st = h[pid]["status"]
if st.get("status_str") != "success": raise SystemExit("run failed: " + json.dumps(st)[:3000])
glbs = sorted((COMFY / "output" / "3d").glob(f"p1-{ref.stem}*.glb"), key=lambda p: p.stat().st_mtime)
if not glbs: raise SystemExit("no GLB found; history outputs: " + json.dumps(h[pid].get("outputs"))[:800])
out.parent.mkdir(parents=True, exist_ok=True); shutil.copy(glbs[-1], out); print("ok", out, round(time.time() - t), "s", out.stat().st_size // 1024, "KB")
