#!/usr/bin/env python3
"""NOTE: the cat portraits (assets/crops/cat-*.webp) and bug tiles (assets/bugs/) are now captured from the playable game build, so the cat-* entries below were removed.
The step close-ups already in assets/crops/ stay as they are. This script only rebuilds them when the older 1290 x 2796 sources are passed in. The current App Store PNGs are 1290 x 2796 and are not cropped here.
Cuts close-ups out of those older full-size game screenshots for the site.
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
