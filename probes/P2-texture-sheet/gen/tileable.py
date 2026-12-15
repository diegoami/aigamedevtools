"""Standard 'make seamless' step for arm B (independent generations are not periodic):
blend the image with its half-width roll so the repeat edge sits in a smooth interior; ghosting stays in a ramp band."""
import numpy as np
from PIL import Image

def make_tileable(img, ramp=96):
    a = np.asarray(img.convert("RGB")).astype(np.float64)
    h, w, _ = a.shape
    shifted = np.roll(a, w // 2, axis=1)
    x = np.arange(w)
    d = np.minimum(x, w - 1 - x)                       # distance to nearest repeat edge
    wgt = np.clip(d / ramp, 0, 1)[None, :, None]       # 0 at the edge (take the rolled copy), 1 beyond the ramp (original)
    return Image.fromarray(np.clip(a * wgt + shifted * (1 - wgt), 0, 255).astype(np.uint8))
