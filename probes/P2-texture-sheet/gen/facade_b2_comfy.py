#!/usr/bin/env python3
"""P2 arm B2 — local FLUX.2 [klein] 4B (fp8) *reference edit* of A's layout, run headless through a ComfyUI server.

Same idea as arm C (edit A's sheet), but with an open-weight model on this machine; optionally circular-pads the VAE
decoder along x (Universal Seamless Tiles node, reviewed commit c10836d) and/or enables its latent-roll tiling.
Builds the API-format graph from the stock template 'image_flux2_klein_image_edit_4b_distilled' (comfy/ has the JSON that was run).

Usage: python3 gen/facade_b2_comfy.py <out.png> [--seed N] [--vae-tile] [--roll-tile] [--prompt prompts/B2-edit-r1.txt]
Needs a running server: cd ~/comfy-lab/ComfyUI && ../venv/bin/python main.py --listen 127.0.0.1 --port 8188
"""
import argparse, json, shutil, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMFY = Path.home() / "comfy-lab" / "ComfyUI"
URL = "http://127.0.0.1:8188"

MODELS = {"4b": ("flux-2-klein-4b-fp8.safetensors", "qwen_3_4b.safetensors"),
          "9b": ("flux-2-klein-9b.safetensors", "qwen_3_8b_fp8mixed.safetensors")}   # bf16 file, cast to fp8 on load (the fp8 repo is a separate gate)

def build(prompt, seed, image_name, vae_tile, roll_tile, size="4b"):
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": MODELS[size][0], "weight_dtype": "fp8_e4m3fn" if size == "9b" else "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODELS[size][1], "type": "flux2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "4": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "5": {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": ["4", 0], "upscale_method": "nearest-exact", "megapixels": 1.5, "resolution_steps": 16}},
        "6": {"class_type": "GetImageSize", "inputs": {"image": ["5", 0]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "8": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["7", 0]}},
        "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["5", 0], "vae": ["3", 0]}},
        "10": {"class_type": "ReferenceLatent", "inputs": {"conditioning": ["7", 0], "latent": ["9", 0]}},
        "11": {"class_type": "ReferenceLatent", "inputs": {"conditioning": ["8", 0], "latent": ["9", 0]}},
        "13": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "14": {"class_type": "Flux2Scheduler", "inputs": {"steps": 4, "width": ["6", 0], "height": ["6", 1]}},
        "15": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": ["6", 0], "height": ["6", 1], "batch_size": 1}},
        "16": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
    }
    model = ["1", 0]
    if roll_tile:
        g["20"] = {"class_type": "SeamlessTileModelDiT", "inputs": {"model": model, "tiling": "x_only", "seed": seed}}
        model = ["20", 0]
    g["12"] = {"class_type": "CFGGuider", "inputs": {"model": model, "positive": ["10", 0], "negative": ["11", 0], "cfg": 1.0}}
    g["17"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["16", 0], "guider": ["12", 0], "sampler": ["13", 0], "sigmas": ["14", 0], "latent_image": ["15", 0]}}
    dec_vae = ["3", 0]
    if vae_tile:
        g["21"] = {"class_type": "MakeCircularVAEDiT", "inputs": {"vae": ["3", 0], "tiling": "x_only", "copy_vae": "Make a copy"}}
        dec_vae = ["21", 0]
    g["18"] = {"class_type": "VAEDecode", "inputs": {"samples": ["17", 0], "vae": dec_vae}}
    g["19"] = {"class_type": "SaveImage", "inputs": {"images": ["18", 0], "filename_prefix": "p2-b2"}}
    return g

def post(path, body):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--vae-tile", action="store_true"); ap.add_argument("--roll-tile", action="store_true"); ap.add_argument("--size", default="4b", choices=["4b", "9b"])
    ap.add_argument("--prompt", default=str(ROOT / "prompts" / "B2-edit-r1.txt")); a = ap.parse_args()
    shutil.copy(ROOT / "outputs" / "C" / "raw" / "ref-input.png", COMFY / "input" / "p2-ref-input.png")
    graph = build(Path(a.prompt).read_text().strip(), a.seed, "p2-ref-input.png", a.vae_tile, a.roll_tile, a.size)
    (ROOT / "comfy").mkdir(exist_ok=True)
    (ROOT / "comfy" / f"b2-api-workflow-{a.size}.json").write_text(json.dumps(graph, indent=1))
    t = time.time(); pid = post("/prompt", {"prompt": graph})["prompt_id"]
    while True:
        h = json.load(urllib.request.urlopen(f"{URL}/history/{pid}"))
        if pid in h and h[pid].get("status", {}).get("completed") is not None:
            break
        time.sleep(1)
    st = h[pid]["status"]
    if st.get("status_str") != "success":
        raise SystemExit("ComfyUI run failed: " + json.dumps(st)[:2000])
    img = h[pid]["outputs"]["19"]["images"][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_bytes(urllib.request.urlopen(f"{URL}/view?{q}").read())
    print("ok", a.out, round(time.time() - t, 1), "s")

if __name__ == "__main__":
    main()
