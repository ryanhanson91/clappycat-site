#!/usr/bin/env python3
"""Builds assets/og-image.jpg (1200 x 630) from real game screenshots in assets/."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda f: os.path.join(ROOT, "assets", f)
FONT_CANDIDATES = [
    os.environ.get("OG_FONT", ""),
    "/usr/share/fonts/truetype/sand-box/google/Bricolage Grotesque/BricolageGrotesque-VariableFont_opsz,wdth,wght.ttf",
    "/tmp/fonts/BricolageGrotesque.ttf",
]
FONT = next((p for p in FONT_CANDIDATES if p and os.path.exists(p)), "")
if not FONT:
    raise SystemExit("Bricolage Grotesque was not found. Set OG_FONT to the variable font.")
def font(size, wght=800):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(b"ExtraBold" if wght >= 800 else b"SemiBold")
    return f
W, H = 1200, 630
im = Image.new("RGB", (W, H), (12, 14, 26))
px = im.load()
for y in range(H):
    for x in range(W):
        t = max(0.0, 1 - (((x - 900) / 700) ** 2 + ((y - 320) / 520) ** 2))
        px[x, y] = (int(12 + 18 * t), int(14 + 30 * t), int(26 + 58 * t))
shots = ["clappy-cat-08-ship-deck.png", "clappy-cat-04-garden.png", "clappy-cat-01-winter-santa.png"]
x = 610; sh = 560
for i, f in enumerate(shots):
    if not os.path.exists(A(f)): continue
    s = Image.open(A(f)).convert("RGB"); s = s.resize((round(s.width * sh / s.height), sh), Image.LANCZOS)
    m = Image.new("L", s.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s.width - 1, s.height - 1), 26, fill=255)
    y = 35 if i == 1 else 55
    im.paste(s, (x, y), m); x += s.width + 14
d = ImageDraw.Draw(im)
d.text((60, 150), "CLAPPY CAT", font=font(40, 800), fill=(255, 216, 74))
d.text((56, 205), "No nap.", font=font(92, 800), fill=(255, 255, 255))
d.text((56, 305), "No mercy.", font=font(92, 800), fill=(255, 255, 255))
d.text((60, 430), "A one-tap cat arcade game", font=font(32, 600), fill=(255, 243, 176))
d.text((60, 472), "for iPhone. Free to play.", font=font(32, 600), fill=(255, 243, 176))
im.save(A("og-image.jpg"), "JPEG", quality=88, optimize=True, progressive=True)
print("og-image.jpg", im.size, os.path.getsize(A("og-image.jpg")))
