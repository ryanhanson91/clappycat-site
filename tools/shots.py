#!/usr/bin/env python3
"""Build page WebPs from the full-size gameplay PNGs in assets/.

Each assets/clappy-cat-*.png (1290 x 2796) is the press download.
This writes:
  <stem>.webp       full-size WebP the pages display
  <stem>-660.webp   narrower WebP for srcset on small screens

Run from the repo root after replacing a PNG:
  python3 tools/shots.py
"""
import glob, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FULL = (1290, 2796)
NARROW = 660  # 660 * 2796 / 1290 = 1430.5, rounded to 1431

def main():
    paths = sorted(glob.glob(os.path.join(ASSETS, "clappy-cat-*.png")))
    if not paths:
        raise SystemExit("no gameplay PNGs in assets/")
    for path in paths:
        im = Image.open(path).convert("RGB")
        if im.size != FULL:
            print("skip (unexpected size)", os.path.basename(path), im.size)
            continue
        stem = path[:-4]
        im.save(stem + ".webp", "WEBP", quality=86, method=6)
        narrow = im.resize((NARROW, round(NARROW * FULL[1] / FULL[0])), Image.Resampling.LANCZOS)
        narrow.save(stem + "-660.webp", "WEBP", quality=84, method=6)
        print(os.path.basename(stem), im.size, os.path.getsize(stem + ".webp"), os.path.getsize(stem + "-660.webp"))

if __name__ == "__main__":
    main()
