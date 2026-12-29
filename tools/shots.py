#!/usr/bin/env python3
"""Build page WebPs from the full-size gameplay PNGs in assets/.

Each assets/clappy-cat-*.png (1320 x 2868) is the press download.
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
FULL = (1320, 2868)
NARROW = 660  # 660 * 2868 / 1320 = 1434 exactly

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
        im.save(stem + ".webp", "WEBP", quality=80, method=6)
        narrow = im.resize((NARROW, NARROW * FULL[1] // FULL[0]), Image.Resampling.LANCZOS)
        narrow.save(stem + "-660.webp", "WEBP", quality=78, method=6)
        print(os.path.basename(stem), im.size, os.path.getsize(stem + ".webp"), os.path.getsize(stem + "-660.webp"))

if __name__ == "__main__":
    main()
