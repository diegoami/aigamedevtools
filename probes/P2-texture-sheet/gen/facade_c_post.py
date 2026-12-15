#!/usr/bin/env python3
"""P2 arm C post-process: GPT Image edit (raw PNG) -> pack-loadable palette-locked facade.png.

Steps (all deterministic, no model calls):
  1. resize the edit to the sheet size (area average), measure layout drift of the edit vs. arm A's openings
  2. composite arm A's openings (frames + glass/door fills, from outputs/layout.json) back over the edit
  3. repair the repeat edge: overwrite the outermost columns with arm A's seam pilaster so x=0 and x=W-1 continue each other
  4. (step 1 already quantized to palette.json in CIELAB at 2x resolution; nothing blends colours afterwards)

Usage: python3 gen/facade_c_post.py outputs/C/raw/r1.png [outputs/C/facade.png]
"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from palette import quantize, to_sheet, despeckle, adherence, seam_error, SIZE, ROOT, RGB, IDS

SEAM = 12   # columns restored from A on each side of the repeat edge


def drift(edit_q, a_img, layout):
    """Per opening: share of A's glass rectangle that the edit also renders as dark glass/door. 1.0 = in place."""
    dark = {IDS.index(n) for n in ("glass", "glass_light", "door", "sign", "iron")}
    res = []
    for o in layout["openings"]:
        x0, y0, x1, y1 = o["glass"]
        region = edit_q[y0:y1, x0:x1]
        res.append(float(np.isin(region, list(dark)).mean()))
    return res


def main(raw, out):
    layout = json.loads((ROOT / "outputs" / "layout.json").read_text())
    a = Image.open(ROOT / "outputs" / "A" / "facade.png").convert("RGB")
    e = Image.open(raw).convert("RGB")
    ratio = (e.width / e.height) / (SIZE[0] / SIZE[1])
    sheet, eidx = to_sheet(e)                                       # 1. palette + resize in one hi-res pass
    eidx = despeckle(eidx); sheet = Image.fromarray(RGB[eidx])
    d = drift(eidx, a, layout)
    arr = np.asarray(sheet).copy()
    aarr = np.asarray(a)
    for o in layout["openings"]:                                    # 2. openings back
        arr[o["y0"]:o["y1"], o["x0"]:o["x1"]] = aarr[o["y0"]:o["y1"], o["x0"]:o["x1"]]
    arr[:, :SEAM] = aarr[:, :SEAM]                                  # 3. repeat edge
    arr[:, -SEAM:] = aarr[:, -SEAM:]
    final = Image.fromarray(arr)                                    # already on palette: no blending anywhere
    out.parent.mkdir(parents=True, exist_ok=True)
    final.save(out)
    rep = {"input_aspect_vs_sheet": round(ratio, 4), "raw_size": Image.open(raw).size,
           "opening_in_place_mean": round(float(np.mean(d)), 3), "openings_below_0.8": int(sum(v < 0.8 for v in d)),
           "openings_total": len(d), "palette": adherence(out), "seam": seam_error(out)}
    rep["palette"].pop("usage_pct")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    raw = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "outputs" / "C" / "facade.png"
    main(raw, out)
