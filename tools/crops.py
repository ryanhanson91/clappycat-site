#!/usr/bin/env python3
"""Cuts close-ups out of the real full-size game screenshots (1290 x 2796) for the site.
Usage: python3 tools/crops.py /path/to/original/screenshots
Writes WebP files to assets/crops/. Only crops whose source screenshot exists are made."""
import os, sys
from PIL import Image
SRC = sys.argv[1] if len(sys.argv) > 1 else "/workspace/clappycat-assets"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "crops"); os.makedirs(OUT, exist_ok=True)
T = lambda c, r: (152 + c*352, [305, 885, 1459, 2041][r], 152 + c*352 + 277, [305, 885, 1459, 2041][r] + 266)
CROPS = {  # name: (source file, box, max width)
 "step-jump":  ("clappy-cat-14-walking-garden.jpg", (0, 1330, 1290, 2290), 900),
 "step-clap":  ("clappy-cat-01-garden.jpg", (40, 880, 1040, 1560), 900),
 "step-survive": ("clappy-cat-01-garden.jpg", (260, 100, 1030, 560), 700),
 "cat-clap":   ("clappy-cat-01-garden.jpg", (20, 900, 640, 1600), 620),
 "cat-tabby":  ("clappy-cat-10-cats.jpg", T(0,0), 300), "cat-tuxedo": ("clappy-cat-10-cats.jpg", T(1,0), 300),
 "cat-siamese":("clappy-cat-10-cats.jpg", T(2,0), 300), "cat-bombay": ("clappy-cat-10-cats.jpg", T(0,1), 300),
 "cat-calico": ("clappy-cat-10-cats.jpg", T(1,1), 300), "cat-persian":("clappy-cat-10-cats.jpg", T(2,1), 300),
 "cat-maine-coon":("clappy-cat-10-cats.jpg", T(0,2), 300), "cat-bengal":("clappy-cat-10-cats.jpg", T(1,2), 300),
 "cat-sphynx": ("clappy-cat-10-cats.jpg", T(2,2), 300), "cat-ragdoll":("clappy-cat-10-cats.jpg", T(0,3), 300),
 "cat-russian-blue":("clappy-cat-10-cats.jpg", T(1,3), 300), "cat-scottish-fold":("clappy-cat-10-cats.jpg", T(2,3), 300),
}
for name, (src, box, mw) in CROPS.items():
    p = os.path.join(SRC, src)
    if not os.path.exists(p): continue
    im = Image.open(p).convert("RGB")
    if im.size != (1290, 2796): print("skip (unexpected size)", src, im.size); continue
    c = im.crop(box)
    if c.width > mw: c = c.resize((mw, round(c.height * mw / c.width)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".webp"), "WEBP", quality=86, method=6)
    print(name, c.size)
