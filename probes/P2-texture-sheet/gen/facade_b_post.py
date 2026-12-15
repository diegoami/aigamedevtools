#!/usr/bin/env python3
"""P2 arm B post-process (shared by local FLUX and NB3 raws): raw PNG -> sheet size -> make seamless -> palette -> despeckle.
Usage: python3 gen/facade_b_post.py <raw.png> <out facade.png> [--no-tile]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from palette import to_sheet, despeckle, adherence, seam_error, SIZE, RGB
from tileable import make_tileable

def main(raw, out, tile=True):
    e = Image.open(raw).convert("RGB")
    ratio = (e.width / e.height) / (SIZE[0] / SIZE[1])
    e = e.resize((SIZE[0] * 2, SIZE[1] * 2), Image.LANCZOS)          # work at 2x so the cross-fade and the 2x2 vote see detail
    if tile:
        e = make_tileable(e, ramp=192)
    sheet, i = to_sheet(e)
    sheet = Image.fromarray(RGB[despeckle(i)])
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    rep = {"aspect_vs_sheet": round(ratio, 4), "raw_size": Image.open(raw).size, "make_seamless": tile, "palette": adherence(out), "seam": seam_error(out)}
    rep["palette"].pop("usage_pct"); print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--no-tile" not in sys.argv)
