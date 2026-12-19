"""Chroma-key a flat #00FF00 background to transparency, despill, and crop."""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
greenness = g - np.maximum(r, b)          # how much greener than the other channels
# hard background -> 0, soft ramp at the edge
alpha = np.clip(1.0 - (greenness - 40.0) / 60.0, 0.0, 1.0)
alpha[(g < 90)] = 1.0                      # dark pixels are never background
# despill: cap green at the max of red/blue where it is spilling
spill = greenness > 0
g2 = np.where(spill, np.maximum(r, b) + np.clip(greenness, 0, 20) * 0.3, g)
out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
img = Image.fromarray(out, "RGBA")
bbox = img.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
img = img.crop(bbox)
img.save(dst)
print(dst, img.size)
