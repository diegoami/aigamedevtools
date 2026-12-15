#!/usr/bin/env python3
"""P2 arm B — local FLUX.2 [klein] 4B (Apache-2.0, open weights), text-to-image only (no layout reference).
Usage: python3 gen/facade_b_flux.py <prompt.txt> <out_dir> [seeds=0,1,2,3]
Run inside a venv with torch + diffusers>=0.43 (see README recipe)."""
import sys, time
from pathlib import Path
import torch
from diffusers import Flux2KleinPipeline

prompt = Path(sys.argv[1]).read_text().strip()
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
seeds = [int(s) for s in (sys.argv[3] if len(sys.argv) > 3 else "0,1,2,3").split(",")]
pipe = Flux2KleinPipeline.from_pretrained("black-forest-labs/FLUX.2-klein-4B", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
for s in seeds:
    t = time.time()
    img = pipe(prompt=prompt, height=1152, width=768, guidance_scale=1.0, num_inference_steps=4,
               generator=torch.Generator(device="cuda").manual_seed(s)).images[0]
    img.save(out / f"seed{s}.png"); print("seed", s, img.size, round(time.time() - t, 1), "s", flush=True)
