"""Cards for the quiet sponsor strip under the page.

Edit this list, then run `python3 tools/build.py` from the repo root.
Order is the rotation order. A card with "active": False stays in the file
and is left off the site, which is how a paid week, an AdSwap, or a cat-brand
card gets swapped in and out.

kind:
  house      another Minimal Style Publishing game
  paid       a paid indie featured game
  adswap     a free cross-promo partner
  cat-brand  a sponsored or curated cat / pet brand
  offer      the open invitation, usually linking to /advertise

href must be a real https link or a path on this site (starting with /).
Do not invent an App Store URL, and do not point a card at a Clappy Cat
gameplay screenshot.

Example of a paid week, left inactive until there is a real link:

# {
#     "id": "example-indie",
#     "kind": "paid",          # or "adswap", or "cat-brand"
#     "active": True,
#     "label": "Sponsored",    # AdSwap: "Indie swap". Cat brand: "For cat people"
#     "title": "Game or brand name",
#     "text": "One line, in the site's own voice.",
#     "href": "https://apps.apple.com/app/idXXXXXXXXX",
#     "cta": "App Store",
# },
"""

SLOTS = [
    {
        "id": "nappy-cat",
        "kind": "house",
        "active": True,
        "label": "Also from the studio",
        "title": "Nappy Cat",
        "text": "A cozy logic puzzle. One sleepy cat in every row, column and cushion.",
        "href": "https://apps.apple.com/app/id6847937350",
        "cta": "App Store",
    },
    {
        "id": "phi-bloom",
        "kind": "house",
        "active": True,
        "label": "Also from the studio",
        "title": "Phi Bloom",
        "text": "Tap on the golden angle and grow Fibonacci spirals.",
        "href": "https://apps.apple.com/app/id6847935787",
        "cta": "App Store",
    },
    {
        "id": "open-slot",
        "kind": "offer",
        "active": True,
        "label": "Open spot",
        "title": "Feature your indie game or cat brand here — from $15/week",
        "text": "A week on the card, for an indie game, an AdSwap, or a cat brand.",
        "href": "/advertise/",
        "cta": "See the options",
    },
]
