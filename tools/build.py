#!/usr/bin/env python3
"""Generates the clappycat.com pages: index.html, worlds/index.html, cats/index.html, cats/<slug>/index.html, press/index.html,
advertise/index.html, cozy-cat-picks/index.html, plus the blog, sitemap, robots.txt and llms.txt via tools/blog.py.

Run from the repo root:  python3 tools/build.py
(Optional, when new full-size screenshots arrive: python3 tools/crops.py /path/to/originals
 and python3 tools/og.py, then this script.)

Everything that changes at launch lives in CONFIG below. Images are shown only when their
file exists in assets/, so nothing empty ever appears on the public site.
Blog posts live in content/blog/*.md. Adding a post and rerunning this script rebuilds
/blog/, /blog/rss.xml, sitemap.xml and llms.txt.
"""
import html, importlib.util, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://clappycat.com"
STUDIO = "Minimal Style Publishing"
STUDIO_URL = "https://minimalstylepublishing.com"
WEB_ARCADE_NAME = "MSP Web Arcade"
WEB_ARCADE_URL = "https://webgames.minimalstylepublishing.com"
TALLY_NAME = "Tally for Cal'ies"
TALLY_URL = "https://tallyforcalies.com"
YEAR = 2026
APP_VERSION = "1.3.0"  # App Store version released 25 December 2026
BRIEF_DATE = "December 25, 2026"   # App Store listing for 1.3.0
PRIVACY_DATE = "December 21, 2026"  # website sponsor strip + optional GA4 note; game section is still the 1.2.0 policy
CSS_VERSION = "15"  # studio footer links, v1.3.0 screenshots
LISTING_LEVELS = 262  # App Store 1.3.0: 262 levels across 30 areas
LISTING_AREAS = 30
STARTING_COINS = "5,000"  # every new player starts with this many bonus coins
# Sponsor bookings. Shown on /advertise and used as the mailto for that page.
SPONSOR_EMAIL = "support@minimalstylepublishing.com"
# Optional GA4 measurement ID. Leave empty to ship with no analytics tag.
# Export GA_MEASUREMENT_ID=G-XXXXXXXX when you build to override this.
GA_MEASUREMENT_ID = ""
# Optional "Featured on Adsly" badge. Leave empty until Adsly issues the snippet,
# then paste that HTML here and rebuild. It is printed in the footer only.
ADSLY_BADGE_HTML = ""

# ---------------------------------------------------------------------------
# CONFIG: launch switch. While APP_STORE_URL is empty the site shows
# "Get launch notification" buttons that jump to the signup form (#notify).
# AFTER LAUNCH: paste the real App Store URL and APP_STORE_ID, rerun this script.
# Every primary button then reads "Play Clappy Cat" / "Play now" and links to the
# App Store, the signup form is removed, and the Smart App Banner tag is added.
# Never put a made-up URL here.
# ---------------------------------------------------------------------------
APP_STORE_URL = "https://apps.apple.com/us/app/clappy-cat/id6788900569"
APP_STORE_ID = "6788900569"
YOUTUBE_URL = "https://www.youtube.com/@ClappyCat"
# Launch-signup destination (used only while not live). It is a mailto: handled by the
# visitor's own email app: no third-party form service, no backend. The address is
# never shown as text on the page. Replace with a form endpoint later if wanted.
SIGNUP_EMAIL = "support@clappycat.com"
SIGNUP_SUBJECT = "Notify me when Clappy Cat launches"

LIVE = bool(APP_STORE_URL)
CTA_LABEL = "Play Clappy Cat" if LIVE else "Get notified at launch"
CTA_HREF = APP_STORE_URL if LIVE else "/#notify"
NAV_LABEL = "Play now" if LIVE else "Get notified"

# CONFIG: named area list from website brief v1.01. Public totals follow the App Store 1.3.0 listing (262 levels, 30 areas). The 17 areas below are the ones this site documents by name.
AREAS = [  # (name, levels, stops)
 ("Home Turf",10,"Garden, Meadow, Barnyard, Bayou, City, Beach"),
 ("Great Outdoors",7,"Cloud Walk, Balloon Festival, Treetop Village, Desert, Jungle"),
 ("Storybook",9,"Yellow Brick Road, Sherwood Forest, Baker Street, Arabian Nights"),
 ("Tall Tales",8,"Old West, Paul Bunyan's North Woods, Dwarven Mines, Castle Dracula"),
 ("Grim Tales",13,"The Gingerbread House, The Giant's Castle, The Snow Queen's Palace, Sleepy Hollow"),
 ("City Life",8,"The Mall, Pizza Parlor, Music Festival, Disco Night"),
 ("All Aboard",8,"Grand Station, Full Steam Ahead, The Dining Car, The Long Tunnel"),
 ("High Seas",10,"Port Town, Treasure Island, Pirate Ship, The Ghost Ship"),
 ("Deep Water",9,"Coral Reef, Kelp Forest, Jelly Fields, 20,000 Leagues"),
 ("Enchanted Woods",9,"The Elven Gate, Moonpetal Pool, The Singing Trees, Hall of the Forest King"),
 ("Fungus Among Us",8,"Toadstool Town, Glowcap Grove, Puffball Meadow, The Mycelium Deep"),
 ("Down in the Dark",8,"Crystal Caves, Dungeon, Creepy Tunnels, Lava World"),
 ("Wonderland",9,"Down the Rabbit Hole, Mad Tea Party, The Croquet Ground, The Tulgey Wood"),
 ("Out of This World",8,"The Moon, Mars, Future City, Robot Factory"),
 ("Between Worlds",8,"Portal World, Upside-Down Town, The Loop, Fourth Dimension"),
 ("The Invasion",10,"Crop Circles, Las Vegas, Area 51, New York, Space Station"),
 ("Off World",12,"The Mothership, The Asteroid Rig, The Crystal Moon, The Ice World"),
]
HOLIDAYS = [  # (holiday, number of levels)
 ("Valentine's",5),("St. Pat's",5),("Easter",2),("Memorial Day",1),("July 4th",1),("Labor Day",1),("Halloween",1),("Thanksgiving",1),("Christmas",8),
]
CATS = [  # (name, power, season or None)
 ("Tabby","Balanced. The standard cat.",None),("Tuxedo","Wider clap",None),("Siamese","Quicker hop",None),
 ("Bombay","Shows when to tap",None),("Calico","4 lives",None),("Persian","No stumble",None),
 ("Maine Coon","Taller clap",None),("Bengal","2 down claps",None),("Sphynx","Short fumbles",None),
 ("Ragdoll","Slower bugs",None),("Russian Blue","6-second shield",None),("Scottish Fold","Bigger down clap",None),
 ("Manx","Longer hang",None),("Dog Cat","Starts every run with a shield",None),("Deep Diver","Swims up or down, 2 strokes",None),
 ("Scuba Cat","Never sinks, no jellyfish stings",None),("Captain Cat","Shrugs off propellers and axes",None),
 ("Astro Cat","Quick jumps, even in space",None),("Rocket Cat","One mid-air boost, anywhere",None),
 ("Cupid Cat","Giant clap","Valentine's"),("Lucky Cat","9 lives","St. Pat's"),("Bunny Cat","Springy hops","Easter"),
 ("Firecracker","Blows up a miss every 10 seconds","July 4th"),("Skeleton Cat","Much slower bugs","Halloween"),
 ("Pilgrim Cat","2 big down claps","Thanksgiving"),("Santa Claws","Gift bags","Christmas"),
]
BUGS = [  # the game's own descriptions
 ("Bee","Stops to hover, then goes again."),
 ("Firefly","Slow, but it goes dark between blinks."),
 ("Grasshopper","Sits at the far edge, then leaps low and fast with a chirp."),
 ("Horsefly","Passes high overhead, loops around and comes back from behind."),
 ("Spider","Lowers itself to just above the cat's head, rears back, then bites. Clap it first."),
 ("Jellyfish","Do not clap this one. It stings and costs a life."),
 ("Cheshire moth","Vanishes slowly as it comes, till nothing is left but the grin. Clap the grin."),
 ("Jigsaw bug","Comes in two halves, high and low, that snap together just before they reach you."),
]
N_LEVELS = sum(a[1] for a in AREAS); N_AREAS = len(AREAS); N_HOLIDAY = sum(h[1] for h in HOLIDAYS); N_HOLIDAYS = len(HOLIDAYS)
N_CATS = len(CATS); N_CATS_HOL = sum(1 for c in CATS if c[2]); N_CATS_STD = N_CATS - N_CATS_HOL
N_BUGS = 177; N_TUNES = "130"; N_DIFF = 5
assert (N_LEVELS, N_AREAS, N_HOLIDAY, N_HOLIDAYS, N_CATS, N_CATS_STD, N_CATS_HOL) == (154, 17, 25, 9, 26, 19, 7)

# Menus, the level map, the cat screen, the bug card and the comics. Not gameplay.
# Each JPG also has a WebP the pages use. The JPG is the press download.
SHOTS = {
 "clappy-cat-08-title-menu.jpg": "The title menu with Story and Classic modes",
 "clappy-cat-09-level-map.jpg": "The trail map of Home Turf, with stars earned",
 "clappy-cat-10-cats.jpg": "The cat selection screen with twelve cats and their powers",
 "clappy-cat-11-bug-card.jpg": "A new bug card introducing the Firefly",
 "clappy-cat-12-comic-two-hours-of-sleep.jpg": "Comic frame: Two hours of sleep. That is ALL I ask.",
 "clappy-cat-13-comic-no-nap-no-mercy.jpg": "Chapter one title card: Home Turf, No nap. No mercy.",
}
# App Store screenshots from v1.3.0, 1290 x 2796. stem.png is the full-size press download.
# stem.webp is the page image (same pixels, WebP). stem-660.webp is the small srcset file.
# Regenerate the WebPs with tools/shots.py after replacing a PNG.
GAMEPLAY = [
 {"stem": "clappy-cat-01-winter-santa", "world": "Winter", "cat": "Santa Claws",
  "alt": "Santa Claws jumping in a snowy Christmas night, with a gift bag floating by on a red balloon"},
 {"stem": "clappy-cat-02-lake-shallows", "world": "Lake Shallows", "cat": "Tabby",
  "alt": "Tabby underwater in Lake Shallows, wearing a diving helmet as a minnow swims by"},
 {"stem": "clappy-cat-03-night-forest-jump", "world": "Night Forest", "cat": "Tabby",
  "alt": "Tabby jumping in a night forest as a bug flies past a black cat in a tree hollow"},
 {"stem": "clappy-cat-04-garden", "world": "Garden", "cat": "Tabby",
  "alt": "Tabby standing in the sunny garden as a fly comes in"},
 {"stem": "clappy-cat-05-night-forest-owl", "world": "Night Forest", "cat": "Tabby",
  "alt": "Tabby sitting in a night forest, with an owl watching from a tree hollow"},
 {"stem": "clappy-cat-06-duel", "world": "The Duel", "cat": "Samurai Cat",
  "alt": "Samurai Cat standing on a moonlit deck as a bat flies in"},
 {"stem": "clappy-cat-07-disco", "world": "Disco Night", "cat": "Tabby",
  "alt": "Tabby jumping on the disco dance floor as a bee comes in"},
 {"stem": "clappy-cat-08-ship-deck", "world": "Pirate Ship", "cat": "Captain Cat",
  "alt": "Captain Cat jumping on the pirate ship deck as a bug comes in"},
 {"stem": "clappy-cat-09-reef", "world": "Coral Reef", "cat": "Deep Diver",
  "alt": "Deep Diver floating above the coral reef as a clownfish swims by"},
]
GAMEPLAY_BY = {g["stem"]: g for g in GAMEPLAY}
# Cat profile pages that have a matching gameplay shot. Deep Diver is the brass-helmet cat.
CAT_SHOT = {
 "Tabby": "clappy-cat-04-garden",
 "Captain Cat": "clappy-cat-08-ship-deck",
 "Deep Diver": "clappy-cat-09-reef",
 "Santa Claws": "clappy-cat-01-winter-santa",
}
# Optional media slots: they appear automatically once the file is in assets/.
HERO_VIDEO = "hero.mp4"          # 10-20 s portrait gameplay loop, muted, under 3 MB
GAMEPLAY_VIDEO = "gameplay.mp4"  # short clip for the How it works section
HERO_REEL = ["clappy-cat-04-garden", "clappy-cat-08-ship-deck", "clappy-cat-09-reef", "clappy-cat-07-disco"]
SKILL_SHOT = "clappy-cat-03-night-forest-jump"
HOLIDAY_SHOT = "clappy-cat-01-winter-santa"
OG_ALT = "Clappy Cat: No nap. No mercy. Tabby in the garden, Captain Cat on the pirate ship, and Santa Claws in the snow."
HIGHLIGHT_CATS = ["Tabby","Tuxedo","Calico","Persian","Dog Cat","Astro Cat","Lucky Cat","Santa Claws"]  # shown on the home page; powers come from CATS
# Cats that used to be linked only from /cats/. The homepage now gives each one a card.
SPECIALIST_CATS = ["Bengal","Manx","Sphynx","Ragdoll","Russian Blue","Scottish Fold","Deep Diver","Scuba Cat","Captain Cat","Rocket Cat"]

E = lambda s: html.escape(s, quote=True)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
A = lambda f: os.path.join(ROOT, "assets", f)
has = lambda f: os.path.exists(A(f))

def ga_measurement_id():
    """A GA4 id (G-XXXX), or '' when analytics should render nothing."""
    raw = os.environ.get("GA_MEASUREMENT_ID")
    if raw is None or not str(raw).strip():
        raw = GA_MEASUREMENT_ID
    raw = str(raw or "").strip()
    if not raw:
        return ""
    if re.fullmatch(r"G-[A-Z0-9]+", raw):
        return raw
    print("warning: GA measurement id %r is not a G- id; analytics left off" % raw)
    return ""

def analytics_snippet():
    gid = ga_measurement_id()
    if not gid:
        return ""
    safe = E(gid)
    return '''  <script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', '%s');
  </script>
''' % (safe, safe)

def load_promo_slots():
    path = os.path.join(ROOT, "content", "sponsors.py")
    spec = importlib.util.spec_from_file_location("sponsor_slots", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ready = []
    for slot in getattr(mod, "SLOTS", []):
        if slot.get("active", True) is False:
            continue
        href = str(slot.get("href") or "").strip()
        title = str(slot.get("title") or "").strip()
        if not title or not href:
            continue
        internal = href.startswith("/") and not href.startswith("//")
        external = href.startswith("https://") or href.startswith("http://")
        if not internal and not external:
            print("warning: skipping sponsor card %r; href must be https or a site path" % slot.get("id"))
            continue
        ready.append(slot)
    return ready

PROMO_SLOTS = load_promo_slots()

def load_cat_picks():
    """The six cozy finds, plus the disclosure shown above the first card."""
    path = os.path.join(ROOT, "content", "cat_picks.py")
    spec = importlib.util.spec_from_file_location("cat_picks", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    disclosure = str(getattr(mod, "DISCLOSURE", "") or "").strip()
    ready = []
    for pick in getattr(mod, "PICKS", []):
        if pick.get("active", True) is False:
            continue
        href = str(pick.get("href") or "").strip()
        title = str(pick.get("title") or "").strip()
        brand = str(pick.get("brand") or "").strip()
        text = str(pick.get("text") or "").strip()
        if not (href.startswith("https://") and title and brand and text):
            print("warning: skipping cat pick %r; need brand, title, text, and an https href" % pick.get("id"))
            continue
        ready.append({
            "id": str(pick.get("id") or ""),
            "brand": brand,
            "title": title,
            "text": text,
            "href": href,
        })
    if not disclosure:
        raise SystemExit("content/cat_picks.py is missing DISCLOSURE")
    if not ready:
        raise SystemExit("content/cat_picks.py has no active picks")
    return disclosure, ready

CAT_PICKS_DISCLOSURE, CAT_PICKS = load_cat_picks()

def load_cat_guides():
    path = os.path.join(ROOT, "content", "cat_guides.py")
    spec = importlib.util.spec_from_file_location("cat_guides", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    guides = getattr(mod, "GUIDES", None)
    if not isinstance(guides, dict):
        raise SystemExit("content/cat_guides.py is missing GUIDES")
    missing = [n for n, _p, _s in CATS if n not in guides]
    if missing:
        raise SystemExit("content/cat_guides.py is missing: %s" % ", ".join(missing))
    return guides

CAT_GUIDES = load_cat_guides()

def safe_promo_href(href):
    href = str(href or "").strip()
    if href.startswith("/") and not href.startswith("//"):
        return href
    if href.startswith("https://") or href.startswith("http://"):
        return href
    return ""

def promo_slot():
    """One quiet strip of house games, partners, and the open invitation."""
    cards = []
    for slot in PROMO_SLOTS:
        href = safe_promo_href(slot.get("href"))
        if not href:
            continue
        external = href.startswith("http://") or href.startswith("https://")
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        kind = slug(str(slot.get("kind") or "house")) or "house"
        text = str(slot.get("text") or "").strip()
        text_html = '<span class="promo-text">%s</span>' % E(text) if text else ""
        cards.append(
            '<a class="promo-card kind-%s" data-promo-card href="%s"%s>'
            '<span class="promo-label">%s</span>'
            '<strong>%s</strong>'
            '%s'
            '<span class="promo-cta">%s</span></a>'
            % (
                E(kind),
                E(href),
                extra,
                E(str(slot.get("label") or "")),
                E(str(slot.get("title") or "")),
                text_html,
                E(str(slot.get("cta") or "Open")),
            )
        )
    if not cards:
        return ""
    return '''<aside class="promo" data-promo aria-label="Studio games and sponsor spots">
  <div class="wrap">
    <div class="promo-rotator">%s</div>
  </div>
</aside>
''' % "".join(cards)

def size(path):
    try:
        from PIL import Image
        with Image.open(path) as im: return im.size
    except Exception:
        return (1290, 2796)

def stem_of(f):
    for ext in (".webp", ".png", ".jpg"):
        if f.endswith(ext):
            f = f[: -len(ext)]
            break
    return f[:-4] if f.endswith("-660") else f

def display_file(f):
    """WebP used on the page. PNG and JPG stay as downloads."""
    stem = stem_of(f)
    if has(stem + ".webp"): return stem + ".webp"
    if f.endswith((".png", ".jpg", ".webp")) and has(f): return f
    if has(stem + ".jpg"): return stem + ".jpg"
    return ""

def img(f, alt, cls="", eager=False, sizes=None):
    """<img> for assets/f, or '' when the file is missing. Gameplay shots get a srcset."""
    shown = display_file(f)
    if not shown: return ""
    w, h = size(A(shown))
    extra = ""
    narrow = stem_of(shown) + "-660.webp"
    if shown.endswith(".webp") and has(narrow):
        sw = size(A(narrow))[0]
        if not sizes:
            sizes = "(min-width: 900px) 300px, 72vw"
        extra = ' srcset="/assets/%s %dw, /assets/%s %dw" sizes="%s"' % (narrow, sw, shown, w, E(sizes))
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    c = ' class="%s"' % cls if cls else ""
    return '<img src="/assets/%s" alt="%s" width="%d" height="%d"%s%s%s>' % (shown, E(alt), w, h, c, extra, load)

def shot_alt(f):
    g = GAMEPLAY_BY.get(stem_of(f))
    if g: return g["alt"]
    return SHOTS.get(f) or SHOTS.get(stem_of(f) + ".jpg", "")

def shot(f, cls="", eager=False, sizes=None):
    return img(f, shot_alt(f), cls, eager, sizes)

def gameplay_cards():
    """Gallery cards for the eight gameplay screenshots. Full frame, no crop."""
    cards = []
    for g in GAMEPLAY:
        if not display_file(g["stem"]): continue
        pic = shot(g["stem"], sizes="(min-width: 420px) 290px, 70vw")
        cards.append('<li class="world">%s<div class="world-cap"><h3>%s</h3><p>%s</p></div></li>' % (pic, E(g["world"]), E(g["cat"])))
    return "".join(cards)

def cat_img(name, cls="portrait"):
    return img("crops/cat-%s.webp" % slug(name), "%s, from the game's cat selection screen" % name, cls)

def btn(label=None, href=None, cls="btn"):
    return '<a class="%s" href="%s">%s</a>' % (cls, E(href or CTA_HREF), E(label or CTA_LABEL))

def cat_path(name):
    return "/cats/%s/" % slug(name)

def ld_script(obj):
    return '  <script type="application/ld+json">%s</script>\n' % json.dumps(obj, ensure_ascii=False, separators=(",", ":"))

def crumbs_html(items):
    lis = []
    last = len(items) - 1
    for i, (label, href) in enumerate(items):
        if i == last:
            lis.append('<li aria-current="page">%s</li>' % E(label))
        else:
            lis.append('<li><a href="%s">%s</a></li>' % (E(href), E(label)))
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>%s</ol></nav>' % "".join(lis)

def crumbs_ld(items):
    els = []
    for i, (label, href) in enumerate(items, 1):
        els.append({"@type": "ListItem", "position": i, "name": label, "item": SITE + href})
    return {"@type": "BreadcrumbList", "itemListElement": els}

def cat_unlock_copy(name, season):
    if season:
        return ("%s is a %s holiday cat. Holiday cats turn up in season and are free to play during their holiday. "
                "A Holiday pass, sold only during that holiday, keeps its levels and cat all year."
                % (name, season))
    if name == "Tabby":
        return "Tabby is the standard cat. The other cats each change how the game plays."
    return ("%s is one of %d standard cats. Optional one-time purchases can get cats. "
            "Prices are shown in the game and in the App Store."
            % (name, N_CATS_STD))

TITLE = "Clappy Cat: the one-tap bug-clapping game for iPhone"
DESC = "Tap to jump. Clap the bug. Clappy Cat is a free one-tap iPhone game with %d levels, %d cats, Classic mode, and %s bonus coins for every new player." % (LISTING_LEVELS, N_CATS, STARTING_COINS)

def head(title, desc, path, extra="", og_type="website", image=None, image_alt=None, robots=None, canonical=True):
    url = SITE + path
    img_file = image or "og-image.jpg"
    if img_file.endswith(".jpg") and has(img_file[:-4] + ".webp") and image:
        img_file = img_file[:-4] + ".webp"
    img_url = SITE + "/assets/" + img_file
    alt = image_alt or OG_ALT
    if image and has(img_file):
        og = '''  <meta property="og:image" content="%s">
  <meta property="og:image:alt" content="%s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%s">''' % (img_url, E(alt), img_url)
    elif has("og-image.jpg"):
        og = '''  <meta property="og:image" content="%s/assets/og-image.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="%s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%s/assets/og-image.jpg">''' % (SITE, E(OG_ALT), SITE)
    else:
        og = '  <meta name="twitter:card" content="summary">'
    banner = '  <meta name="apple-itunes-app" content="app-id=%s">\n' % E(APP_STORE_ID) if (LIVE and APP_STORE_ID) else ""
    extra = (extra or "") + analytics_snippet()
    canon = '  <link rel="canonical" href="%s">\n' % url if canonical else ""
    robots_tag = '  <meta name="robots" content="%s">\n' % E(robots) if robots else ""
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <meta name="theme-color" content="#101220">
  <meta name="color-scheme" content="dark light">
  <title>%(t)s</title>
  <meta name="description" content="%(d)s">
%(canon)s%(robots)s  <link rel="manifest" href="/site.webmanifest">
  <link rel="alternate" type="application/rss+xml" title="Clappy Cat Blog" href="/blog/rss.xml">
  <meta property="og:type" content="%(ogt)s">
  <meta property="og:site_name" content="Clappy Cat">
  <meta property="og:title" content="%(t)s">
  <meta property="og:description" content="%(d)s">
  <meta property="og:url" content="%(u)s">
%(og)s
  <meta name="twitter:title" content="%(t)s">
  <meta name="twitter:description" content="%(d)s">
%(b)s  <link rel="preload" href="/assets/fonts/nunito-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/style.css?v=%(v)s">
%(x)s</head>
''' % dict(t=E(title), d=E(desc), u=url, og=og, b=banner, v=CSS_VERSION, x=extra, ogt=E(og_type), canon=canon, robots=robots_tag)

def publisher_node(logo=False):
    """Minimal Style Publishing, the studio that publishes Clappy Cat."""
    node = {
        "@type": "Organization",
        "@id": STUDIO_URL + "/#organization",
        "name": STUDIO,
        "url": STUDIO_URL,
    }
    if logo:
        node["logo"] = {"@type": "ImageObject", "url": SITE + "/apple-touch-icon.png"}
    return node


def website_node():
    return {
        "@type": "WebSite",
        "@id": SITE + "/#website",
        "name": "Clappy Cat",
        "url": SITE + "/",
        "publisher": {"@id": STUDIO_URL + "/#organization"},
        "relatedLink": [STUDIO_URL, WEB_ARCADE_URL, TALLY_URL],
    }


def game_schema_node():
    node = {
        "@type": ["VideoGame", "MobileApplication"],
        "@id": SITE + "/#game",
        "name": "Clappy Cat",
        "url": SITE + "/",
        "description": DESC,
        "image": SITE + "/assets/og-image.jpg",
        "applicationCategory": "GameApplication",
        "operatingSystem": "iOS 16.4 or later",
        "gamePlatform": "iPhone",
        "genre": ["Casual", "Arcade"],
        "playMode": "SinglePlayer",
        "applicationSuite": "Clappy Cat",
        "softwareVersion": APP_VERSION,
        "downloadUrl": APP_STORE_URL,
        "installUrl": APP_STORE_URL,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock"},
        "publisher": publisher_node(),
        "author": {"@id": STUDIO_URL + "/#organization"},
        "relatedLink": [STUDIO_URL, WEB_ARCADE_URL, TALLY_URL],
    }
    if APP_STORE_URL:
        node["sameAs"] = [APP_STORE_URL]
    return node


def add_same_as(obj, url):
    """Attach an official profile URL to Organization / VideoGame / WebSite nodes."""
    if not isinstance(obj, dict):
        return
    types = obj.get("@type")
    names = types if isinstance(types, list) else ([types] if types else [])
    if any(n in ("Organization", "VideoGame", "WebSite", "MobileApplication") for n in names):
        same = obj.get("sameAs")
        if same is None:
            obj["sameAs"] = [url]
        elif isinstance(same, list):
            if url not in same:
                same.append(url)
        elif same != url:
            obj["sameAs"] = [same, url]
    for value in obj.values():
        if isinstance(value, dict):
            add_same_as(value, url)
        elif isinstance(value, list):
            for item in value:
                add_same_as(item, url)

def hub_schema(path, page_type="WebPage", name=None, desc=None):
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Clappy Cat", "item": SITE + "/"}]
    if path != "/":
        crumbs.append({"@type": "ListItem", "position": 2, "name": name or path.strip("/").title(), "item": SITE + path})
    page = {"@type": page_type, "name": name or TITLE, "url": SITE + path, "description": desc or DESC, "isPartOf": {"@id": SITE + "/#website"}}
    if path == "/":
        page["relatedLink"] = [STUDIO_URL, WEB_ARCADE_URL, TALLY_URL]
    graph = [
        publisher_node(),
        game_schema_node(),
        website_node(),
        page,
        {"@type": "BreadcrumbList", "itemListElement": crumbs},
    ]
    data = {"@context": "https://schema.org", "@graph": graph}
    if path == "/":
        add_same_as(data, YOUTUBE_URL)
    return json.dumps(data, ensure_ascii=True)

NAV = [("The Game","/#game"),("Worlds","/worlds/"),("Cats","/cats/"),("Blog","/blog/"),("FAQ","/#faq")]
def header():
    links = "".join('<a href="%s">%s</a>' % (h, E(t)) for t, h in NAV)
    logo = img("crops/cat-tabby.webp", "", "logo-cat")
    return '''<header class="top"><div class="bar">
    <a class="logo" href="/" aria-label="Clappy Cat home">%s<span>Clappy Cat</span></a>
    <nav class="links" aria-label="Main">%s</nav>
    %s
    <details class="menu"><summary aria-label="Open menu"><span></span><span></span><span></span></summary><nav aria-label="Main (mobile)">%s</nav></details>
  </div></header>
''' % (logo, links, btn(NAV_LABEL, CTA_HREF, "btn btn-sm"), links)

def studio_links_html():
    """Quiet outbound links to the rest of the Minimal Style Publishing sites."""
    items = (
        (STUDIO, STUDIO_URL),
        (WEB_ARCADE_NAME, WEB_ARCADE_URL),
        (TALLY_NAME, TALLY_URL),
    )
    return "".join(
        '<a href="%s" target="_blank" rel="noopener noreferrer">%s<span class="sr"> (opens in a new tab)</span></a>'
        % (E(href), E(label))
        for label, href in items
    )


def footer():
    badge = (ADSLY_BADGE_HTML or "").strip()
    # Trusted config snippet (the Adsly embed). Empty stays out of the page.
    badge_html = ('    <div class="adsly-badge">%s</div>\n' % badge) if badge else ""
    return promo_slot() + '''<footer class="foot"><div class="wrap">
    <p class="foot-links"><a href="/cats/">Cats</a><a href="/worlds/">Worlds</a><a href="/blog/">Blog</a><a href="%s" target="_blank" rel="noopener noreferrer">YouTube</a><a href="/cozy-cat-picks/">Cozy cat picks</a><a href="/press/">Press kit</a><a href="/advertise/">Advertise</a><a href="/support/">Support</a><a href="/privacy/">Privacy</a></p>
    <nav class="foot-studio" aria-label="More from Minimal Style Publishing">
      <p class="foot-studio-label">More from the studio</p>
      <p class="foot-links">%s</p>
    </nav>
    <p class="foot-badges" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px;margin:18px 0 8px"><a href="https://peerpush.com/p/clappy-cat" target="_blank" rel="noopener"><img src="https://peerpush.com/p/clappy-cat/badge.png" alt="Clappy Cat on PeerPush" width="230" height="65" loading="lazy" style="width:180px;height:auto"></a><a href="https://launchesyou.com/tool/clappy-cat" target="_blank" rel="noopener" title="Featured on LaunchesYou"><img src="https://launchesyou.com/badge/featured-dark.svg" alt="Featured on LaunchesYou" width="224" height="56" loading="lazy" style="width:176px;height:auto"></a></p>
    <p>Clappy Cat for iPhone. &copy; %d <a href="%s">%s</a></p>
%s  </div></footer>
  <script src="/assets/site.js?v=%s" defer></script>
''' % (E(YOUTUBE_URL), studio_links_html(), YEAR, E(STUDIO_URL), E(STUDIO), badge_html, CSS_VERSION)

def hero_media():
    frames = [f for f in HERO_REEL if display_file(f)]
    if has(HERO_VIDEO) and frames:
        poster = display_file(frames[0])
        return '<div class="hero-media" data-par="0.06"><video class="hero-video" src="/assets/%s" poster="/assets/%s" autoplay muted loop playsinline preload="metadata" aria-label="Clappy Cat gameplay"></video></div>' % (HERO_VIDEO, poster)
    if not frames: return ""
    hero_sizes = "(min-width: 900px) 340px, 76vw"
    imgs = "".join(shot(f, "f%d" % (i + 1), eager=(i == 0), sizes=hero_sizes) for i, f in enumerate(frames))
    return '<div class="hero-media" data-par="0.06"><div class="reel n%d">%s</div></div>' % (len(frames), imgs)

def signup():
    if LIVE: return ""
    return '''<form class="notify" id="notify-form" action="mailto:%(e)s" method="get">
      <input type="hidden" name="subject" value="%(s)s">
      <label class="sr" for="notify-email">Your email address</label>
      <div class="field">
        <input id="notify-email" name="body" type="email" required autocomplete="email" inputmode="email" placeholder="you@example.com" pattern="[^@\\s]+@[^@\\s]+\\.[^@\\s]+">
        <button type="submit">Get notified at launch</button>
      </div>
      <p class="consent">We'll only use your email to tell you when Clappy Cat launches. Sending opens your email app with a ready-made note to us. <a href="/privacy/">Privacy Policy</a></p>
      <p class="ok" role="status" hidden><strong>Nearly done.</strong> Your email app should now show a note to us. Tap Send and you're on the list. We'll tell you the day the cat goes live.</p>
    </form>
    <script>
    (function(){var f=document.getElementById('notify-form');if(!f)return;f.addEventListener('submit',function(e){var i=document.getElementById('notify-email');if(!f.checkValidity()){return;}e.preventDefault();var v=i.value.trim();location.href=f.getAttribute('action')+'?subject='+encodeURIComponent('%(s)s')+'&body='+encodeURIComponent('Please let me know when Clappy Cat launches.\\n\\nMy email: '+v);f.classList.add('sent');f.querySelector('.ok').hidden=false;});})();
    </script>''' % dict(e=E(SIGNUP_EMAIL), s=E(SIGNUP_SUBJECT))

def home():
    faq = [("Is Clappy Cat free?","Yes. It is free to play, with optional one-time purchases. Every new player starts with %s bonus coins automatically on install." % STARTING_COINS),
           ("Do new players get bonus coins?","Yes. Every new player starts with %s bonus coins automatically when they install and play. No code is needed." % STARTING_COINS),
           ("Are there ads?","A small banner can show on menus and during runs, never during a comic. Video ads play only when you tap for a boost. One purchase removes them all."),
           ("Does Clappy Cat work offline?","Yes. You can play anywhere without a connection."),
           ("How do new levels open?","Clap 50 bugs in one run to earn a star, and the next level opens."),
           ("When do holiday levels appear?","In season. Haunted runs all October, and Christmas runs from December 1 to January 1."),
           ("What is Classic?","One endless run with no stars, only your best score.")]
    data = json.loads(hub_schema("/", "WebPage", TITLE, DESC))
    data["@graph"].append({
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    })
    ld = json.dumps(data, ensure_ascii=True)
    keywords = '  <meta name="keywords" content="Clappy Cat, one tap mobile game, casual arcade game, free cat game, bug clapping game, iPhone game, offline cat game">\n'
    out = [head(TITLE, DESC, "/", keywords + '  <script type="application/ld+json">%s</script>\n' % ld), '<body class="home">\n', header(), '<main>\n']
    # 1 HERO
    out.append(f'''<section class="hero" id="top"><div class="wrap hero-grid">
  <div class="hero-copy">
    <p class="kicker">Clappy Cat for iPhone</p>
    <h1>No nap.<br>No mercy.</h1>
    <p class="hero-lead">Tap to jump. Clap the bug. A one-tap timing game with {LISTING_LEVELS} levels, {N_CATS} cats and one cat who just wants two hours of sleep.</p>
    <aside class="bonus-callout" aria-label="Starting bonus coins">
      <p class="bonus-pill">Every new player starts with {STARTING_COINS} bonus coins</p>
      <p class="bonus-copy">Download Clappy Cat free on the App Store and jump in with {STARTING_COINS} coins already waiting—no code needed.</p>
    </aside>
    <div class="ctas">{btn()}{btn("See how it plays", "#game", "btn btn-ghost")}</div>
{"" if LIVE else '    <p class="avail">Free to play. Coming soon to the App Store.</p>\n'}  </div>
  {hero_media()}
</div></section>
''')
    # 2 HOW TO PLAY
    steps = [("01","Tap to jump.","Bugs fly in from the right. Clap each one before it gets past.","crops/step-jump.webp","The cat walking along the garden fence as a fly heads his way"),
             ("02","Time the clap.","Tap as a low bug arrives. Tap earlier for a high one.","crops/step-clap.webp","The cat mid-jump, clapping in a burst of light as a fly comes in"),
             ("03","Don't let one get past.","Every bug that gets past costs one of three lives.","crops/step-survive.webp","The score and three hearts at the top of the screen")]
    st = "".join('<li class="step s%d"><div class="step-art">%s</div><div class="step-txt"><span class="num">%s</span><h3>%s</h3><p>%s</p></div></li>' % (i+1, img(f, a), n, E(t), E(d)) for i,(n,t,d,f,a) in enumerate(steps))
    clip = '<div class="clip"><video src="/assets/%s" autoplay muted loop playsinline preload="metadata" aria-label="Short gameplay clip"></video></div>' % GAMEPLAY_VIDEO if has(GAMEPLAY_VIDEO) else ""
    out.append(f'''<section class="sec light" id="game"><div class="wrap">
  <h2>One tap. That's the whole game.</h2>
  <ol class="steps">{st}</ol>{clip}
</div></section>
''')
    # 3 THE SKILL
    out.append(f'''<section class="sec dark" id="skill"><div class="wrap split">
  <div>
    <h2>Easy to learn. Rude to master.</h2>
    <p class="big">Mashing gets you nowhere.</p>
    <p>A jump that claps nothing ends in a stumble. Miss on the way up and you get one more chance on the way down.</p>
    <ul class="ticks">
      <li>Clap <b>50</b> bugs in one run to earn a star and open the next level. <b>100</b> earns two stars and <b>150</b> earns three.</li>
      <li><b>Five</b> difficulty settings, from Easy to <b>IMPOSSIBLE</b>: the fastest bugs, a tiny clap and one life.</li>
      <li>From level 4, hop over rakes, logs and curbs.</li>
      <li>Every clap lands with a clap sound and a haptic tap on the phone.</li>
    </ul>
  </div>
  <div class="bug-side">{shot(SKILL_SHOT, "phone", sizes="(min-width: 900px) 300px, 72vw")}</div>
</div></section>
''')
    # 4 WORLDS
    cards = gameplay_cards()
    out.append(f'''<section class="sec night" id="worlds"><div class="wrap">
  <h2>{LISTING_LEVELS} levels. {LISTING_AREAS} areas. One very tired cat.</h2>
  <div class="lede">
    <p class="big">Start in the garden. End up in space.</p>
    <p>A garden, a pirate ship, the ocean floor, Wonderland, the Moon and an alien invasion of Earth. Version {APP_VERSION} adds a planet run by dogs, a sea of stars, a black hole, the centre of the Earth, a far future run by animals, a time machine and the last of the dinosaurs. Each area has its own look, creatures and music. <a href="/cats/captain-cat/">Captain Cat</a> belongs on the pirate ship. <a href="/cats/scuba-cat/">Scuba Cat</a> belongs on the reef. <a href="/cats/astro-cat/">Astro Cat</a> belongs on the Moon.</p>
  </div>
</div>
<ul class="gallery" aria-label="Gameplay screenshots. Swipe sideways for more.">{cards}</ul>
<div class="wrap center"><a class="btn btn-ghost" href="/worlds/">Explore the worlds</a></div>
</section>
''')
    # 5 BUGS
    show_bugs = ["Bee", "Firefly", "Grasshopper", "Spider", "Jellyfish", "Cheshire moth"]
    bug_cards = "".join('<li class="bug">%s<h3>%s</h3><p>%s</p></li>' % (img("bugs/%s.webp" % slug(n), n, "bug-art"), E(n), E(d)) for n, d in BUGS if n in show_bugs)
    out.append(f'''<section class="sec dark" id="bugs"><div class="wrap split">
  <div>
    <h2>Every level, a new troublemaker.</h2>
    <p class="big">{N_BUGS} kinds of bug, and almost every level brings a new one with a habit to learn.</p>
    <p>Bees hover. Fireflies go dark between blinks. The grasshopper waits, then leaps. Learn the habit and the clap gets easier.</p>
  </div>
  <div class="bug-side">{shot("clappy-cat-11-bug-card.jpg", "phone")}</div>
</div>
<div class="wrap">
  <h3 class="mini">From the bug files</h3>
  <ul class="bugs six">{bug_cards}</ul>
  <p class="more"><a class="btn btn-ghost" href="/worlds/#bugs">Read all the bug files</a></p>
</div></section>
''')
    # 6 CATS
    cc = []
    for n in HIGHLIGHT_CATS:
        _, power, season = next(c for c in CATS if c[0] == n)
        pic = cat_img(n)
        art = pic if pic else '<div class="stat"><span>%s</span></div>' % E(power)
        tag = '<span class="tag">%s</span>' % E(season) if season else ""
        cc.append('<li class="catcard"><a href="%s">%s<h3>%s</h3><p>%s</p>%s</a></li>' % (cat_path(n), art, E(n), E(power), tag))
    spec = []
    for n in SPECIALIST_CATS:
        _, power, season = next(c for c in CATS if c[0] == n)
        pic = cat_img(n)
        art = pic if pic else '<div class="stat"><span>%s</span></div>' % E(power)
        spec.append('<li class="catcard"><a href="%s">%s<h3>%s</h3><p>%s</p></a></li>' % (cat_path(n), art, E(n), E(power)))
    out.append(f'''<section class="sec light" id="cats"><div class="wrap">
  <h2>{N_CATS} cats. Each one bends the rules a little.</h2>
  <div class="lede">
    <p class="big">Tuxedo has a wider clap. Calico has 4 lives. Lucky Cat has 9.</p>
    <p>The hero is a tabby who walks on his hind legs. {N_CATS - 1} more cats each change how the game plays. Bengal saves with 2 down claps. Ragdoll slows the bugs. Deep Diver swims the reef.</p>
  </div>
  <ul class="catgrid eight">{"".join(cc)}</ul>
  <h3 class="mini">Specialist cats worth a look</h3>
  <p>These cats change a particular problem: a late clap, a fast sky, a reef, a pirate deck, or a space jump. Open a page for the power, the worlds that suit it, and the cats to compare. Start with <a href="/cats/bengal/">Bengal</a>, <a href="/cats/ragdoll/">Ragdoll</a>, <a href="/cats/deep-diver/">Deep Diver</a> or <a href="/cats/rocket-cat/">Rocket Cat</a>.</p>
  <ul class="catgrid specialist">{"".join(spec)}</ul>
  <p class="center more"><a class="btn btn-dark" href="/cats/">Meet all {N_CATS} cats</a></p>
</div></section>
''')
    # 7 STORY
    story_imgs = "".join(x for x in (shot("clappy-cat-12-comic-two-hours-of-sleep.jpg", "phone"), shot("clappy-cat-13-comic-no-nap-no-mercy.jpg", "phone")) if x)
    out.append(f'''<section class="sec dark" id="story"><div class="wrap split">
  <div class="story-copy">
    <h2>Noon. Nap o'clock.</h2>
    <p class="big">He asked for two hours of sleep. The flies said no.</p>
    <p>So he stands up on his hind legs and vows to clap every bug. The trail leads out of the garden and through storybooks, tall tales, the deep sea and outer space. The story is told in short comics, and something bigger is behind the bugs.</p>
    <p class="dream">Two hours of sleep. That is ALL I ask.</p>
  </div>
  <div class="story-art">{story_imgs}</div>
</div></section>
''')
    # 8 HOLIDAYS
    hol_cats = "".join('<li><a href="%s">%s<b>%s</b><span>%s</span></a></li>' % (cat_path(n), cat_img(n, "mini") , E(n), E(s)) for n, p, s in CATS if s)
    hol_shots = shot(HOLIDAY_SHOT, "phone", sizes="(min-width: 900px) 280px, 72vw")
    out.append(f'''<section class="sec holiday" id="holidays"><div class="wrap">
  <h2>Here for the holidays. Gone after.</h2>
  <p class="big">Holiday levels and cats turn up in season and leave when it ends.</p>
  <p>{N_HOLIDAY} holiday levels and {N_CATS_HOL} holiday cats arrive across {N_HOLIDAYS} holidays, from Valentine's Day to Christmas. Christmas and New Year's add ten in-season levels, open until January 1. Holiday cats are free to play during their holiday. The <a href="/blog/clappy-cat-christmas-levels-santa-claws/">Christmas spotlight</a> covers Santa Claws and the in-season runs.</p>
  {'<div class="holshots">%s</div>' % hol_shots if hol_shots else ""}
  <ul class="holstrip" aria-label="Holiday cats">{hol_cats}</ul>
  <p><a class="textlink" href="/worlds/#holidays">See every holiday level</a></p>
</div></section>
''')
    # 9 FAIR PLAY
    out.append('''<section class="sec night" id="help"><div class="wrap split">
  <div>
    <h2>Free to play. Video ads are your call.</h2>
    <p class="big">No forced pop-up ads. Video ads play only when you tap.</p>
    <p>Watch one only if you want a shield or an extra life. One purchase removes every ad.</p>
    <p>A small banner can show on menus and during Classic and Story runs, never during a comic. There are no subscriptions, and nothing random is sold.</p>
  </div>
  <ul class="boosts" aria-label="What a video ad can get you">
    <li>A shield.</li><li>A revive.</li><li>Slower bugs.</li><li>A bigger clap.</li><li>A mystery cat on loan for three runs.</li>
  </ul>
</div></section>
''')
    # 10 CREATORS
    out.append(f'''<section class="sec light" id="creators"><div class="wrap">
  <h2>Made for one more try.</h2>
  <p class="big">A score to beat and a difficulty called IMPOSSIBLE.</p>
  <p>Filming a run? The facts, screenshots and colours are in the press and creator kit. Questions go to <a href="mailto:{E(SIGNUP_EMAIL)}?subject=Clappy%20Cat%20press">{E(SIGNUP_EMAIL)}</a>.</p>
  <p class="more"><a class="btn btn-dark" href="/press/">Press and creator kit</a></p>
</div></section>
''')
    # 11 YOUTUBE
    out.append('''<section class="sec night" id="youtube"><div class="wrap">
  <h2>Watch Clappy Cat on YouTube.</h2>
  <p class="big">Short gameplay clips from the official channel.</p>
  <p>Watch the Clappy Cat clips on YouTube: the jump, the clap, and the bugs that got past. The channel is <a href="%s" target="_blank" rel="noopener noreferrer">@ClappyCat</a>.</p>
  <p class="more"><a class="btn" href="%s" target="_blank" rel="noopener noreferrer">Watch on YouTube</a></p>
</div></section>
''' % (E(YOUTUBE_URL), E(YOUTUBE_URL)))
    # 12 FAQ
    out.append('''<section class="sec dark" id="faq"><div class="wrap narrow">
  <h2>Questions</h2>
  <div class="faq">%s</div>
  <p class="small">More help on the <a href="/support/">support page</a>.</p>
</div></section>
''' % "".join('<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in faq))
    # 12 CLOSING CALL
    out.append('''<section class="final" id="notify"><div class="wrap final-grid">
  <div class="final-cat" data-par="0.05">%s</div>
  <div class="final-copy">
    <h2>The bugs won't clap themselves.</h2>
    %s
    <p class="support-line">Every new player starts with %s bonus coins. Free to play. Optional one-time purchases. No subscriptions.</p>
  </div>
</div></section>
''' % (img("crops/cat-clap.webp", "The cat mid-clap in a burst of light", "final-img"),
       btn("Play Clappy Cat", APP_STORE_URL, "btn btn-dark") if LIVE else signup(),
       STARTING_COINS))
    out.append('</main>\n' + sticky() + footer() + '</body>\n</html>\n')
    return "".join(out)

def sticky():
    return '<div class="sticky-cta" role="region" aria-label="%s">%s</div>\n' % ("Download Clappy Cat" if LIVE else "Get notified", btn())

def cta_band():
    return '''<section class="band"><div class="wrap center">
  <h2>The bugs won't clap themselves.</h2>
  <p>%s</p>
  %s
</div></section>
''' % ("Free to play. Optional one-time purchases. No subscriptions.", btn())

def worlds():
    gal = gameplay_cards()
    areas = "".join('<li class="area" id="%s"><span class="area-n">%02d</span><h3>%s</h3><p class="lv">%d levels</p><p>%s</p></li>' % (slug(n), i+1, E(n), l, E(s)) for i,(n,l,s) in enumerate(AREAS))
    hol = "".join('<li>%s: %d level%s</li>' % (E(h), n, "" if n == 1 else "s") for h, n in HOLIDAYS)
    hol_cats = "".join('<li><a href="%s">%s<b>%s</b><span>%s · %s</span></a></li>' % (cat_path(n), cat_img(n, "mini"), E(n), E(s), E(p)) for n, p, s in CATS if s)
    bugs = "".join('<li class="bug" id="%s">%s<h3>%s</h3><p>%s</p></li>' % (slug(n), img("bugs/%s.webp" % slug(n), n, "bug-art"), E(n), E(d)) for n, d in BUGS)
    trail = [("Clappy Cat", "/"), ("Worlds", "/worlds/")]
    title = "%d areas, %d levels and %d bugs: Clappy Cat" % (LISTING_AREAS, LISTING_LEVELS, N_BUGS)
    desc = "Guide to Clappy Cat's %d areas and %d levels, %d holiday levels, and %d kinds of bug, with the habits shown in the bug files." % (LISTING_AREAS, LISTING_LEVELS, N_HOLIDAY, N_BUGS)
    graph = {"@context": "https://schema.org", "@graph": [
        publisher_node(),
        game_schema_node(),
        website_node(),
        crumbs_ld(trail),
        {"@type": "CollectionPage", "name": "Clappy Cat worlds, levels and bugs", "url": SITE + "/worlds/",
         "description": desc, "isPartOf": {"@id": SITE + "/#website"}},
        {"@type": "ItemList", "name": "Clappy Cat areas", "numberOfItems": N_AREAS, "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + "/worlds/#" + slug(n),
             "description": "%d levels. %s" % (l, s)} for i, (n, l, s) in enumerate(AREAS)]},
        {"@type": "ItemList", "name": "Clappy Cat bug files", "numberOfItems": len(BUGS), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + "/worlds/#" + slug(n),
             "description": d} for i, (n, d) in enumerate(BUGS)]},
    ]}
    return head(title, desc, "/worlds/", ld_script(graph)) + '<body class="showcase">\n' + header() + '''<main>
<section class="sec night page-hero"><div class="wrap">
  %(crumbs)s
  <h1>%(lv)d levels. %(ar)d areas.</h1>
  <p class="big">It starts in the garden. Then things get a little out of hand.</p>
  <p>Version %(ver)s lists %(lv)d Story levels across %(ar)d areas. %(hol)d holiday levels turn up in season. There are %(bugs)d kinds of bug, and almost every level brings a new one with a habit to learn. This page names the %(named)d areas documented here, from Home Turf to Off World.</p>
  <div class="ctas">%(cta)s<a class="btn btn-ghost" href="/cats/">Meet the %(cats)d cats</a></div>
  <dl class="facts">
    <div><dt>Areas</dt><dd>%(ar)d</dd></div>
    <div><dt>Story levels</dt><dd>%(lv)d</dd></div>
    <div><dt>Holiday levels</dt><dd>%(hol)d</dd></div>
    <div><dt>Bugs</dt><dd>%(bugs)d</dd></div>
  </dl>
</div>
<ul class="gallery" aria-label="Screenshots. Swipe sideways for more.">%(gal)s</ul>
</section>
<section class="sec dark" id="areas"><div class="wrap">
  <h2>The %(named)d areas named on this site</h2>
    <p>Each area has its own look, creatures and music. Storybook, Tall Tales, Grim Tales and Wonderland draw on classic books and folklore. Version %(ver)s adds 13 more areas and 108 more levels. The listing names a planet run by dogs, a sea of stars, a black hole, a crater down to the centre of the Earth, a far future run by animals, a time machine, and the last of the dinosaurs.</p>
  <p>Some cats are built for a stretch of the trail. <a href="/cats/captain-cat/">Captain Cat</a> shrugs off propellers and axes on High Seas. <a href="/cats/deep-diver/">Deep Diver</a> swims up or down on Deep Water, and <a href="/cats/scuba-cat/">Scuba Cat</a> never sinks and takes no jellyfish stings. <a href="/cats/astro-cat/">Astro Cat</a> keeps quick jumps in space, and <a href="/cats/rocket-cat/">Rocket Cat</a> has one mid-air boost anywhere.</p>
  <p>Clap 50 bugs in one run to earn a star and open the next level. An Area pass opens the first level of one area straight away.</p>
  <ol class="areas">%(areas)s</ol>
</div></section>
<section class="sec holiday" id="holidays"><div class="wrap">
  <h2>Holiday levels</h2>
  <p class="big">%(hol)d holiday levels across %(hn)d holidays turn up in season and leave when it ends.</p>
    <p>Haunted runs all October, and Christmas runs from December 1 to January 1. Version %(ver)s adds ten Christmas and New Year's levels, open until January 1: the Christmas Express, the giant Yule Cat, the countdown to midnight, and the first sunrise of the year. Inside a holiday, a star on one level opens the next. Read the <a href="/blog/clappy-cat-christmas-levels-santa-claws/">Christmas levels and Santa Claws spotlight</a> while that trail is open.</p>
  <ul class="chips">%(hchips)s</ul>
  <h3 class="mini">Holiday cats: free to play during their holiday</h3>
  <ul class="holstrip">%(hcats)s</ul>
  <p><a class="textlink" href="/cats/">See every cat in the Cat-Dex</a></p>
</div></section>
<section class="sec dark" id="bugs"><div class="wrap">
  <h2>The bug files</h2>
  <p class="big">%(bugs)d kinds of bug, and almost every level brings a new one with a habit to learn.</p>
  <p>These are the bugs whose habits are written on the site. Jellyfish are the one creature you must never clap.</p>
  <ul class="bugs all">%(bugcards)s</ul>
</div></section>
<section class="sec night" id="more"><div class="wrap">
  <h2>Keep exploring</h2>
  <ul class="morelinks">
    <li><a href="/cats/">Cat-Dex: all %(cats)d cats</a></li>
    <li><a href="/press/">Press and creator kit</a></li>
    <li><a href="/blog/">Clappy Cat blog</a></li>
    <li><a href="/support/">Support</a></li>
  </ul>
</div></section>
''' % dict(crumbs=crumbs_html(trail), lv=LISTING_LEVELS, ar=LISTING_AREAS, named=N_AREAS, ver=APP_VERSION, hol=N_HOLIDAY, bugs=N_BUGS, cats=N_CATS,
           cta=btn(), gal=gal, areas=areas, hn=N_HOLIDAYS, hchips=hol, hcats=hol_cats, bugcards=bugs) + cta_band() + '</main>\n' + sticky() + footer() + '</body>\n</html>\n'

def cat_card(n, p, s):
    pic = cat_img(n)
    art = pic or '<div class="stat"><span>%s</span></div>' % E(p)
    desc = '<p>%s</p>' % E(p) if pic else ""
    kind = "holiday" if s else "standard"
    q = " ".join(x for x in (n, p, s or "standard", kind) if x).lower()
    return ('<li class="catcard" data-cat data-kind="%s" data-q="%s"><a href="%s">%s<h3>%s</h3>%s%s</a></li>'
            % (kind, E(q), cat_path(n), art, E(n), desc, '<span class="tag">%s</span>' % E(s) if s else ""))

def cats():
    std = [c for c in CATS if not c[2]]; hol = [c for c in CATS if c[2]]
    trail = [("Clappy Cat", "/"), ("Cats", "/cats/")]
    title = "Cat-Dex: all %d cats in Clappy Cat" % N_CATS
    desc = "Meet all %d collectible cats in Clappy Cat, each with its own power: %d standard cats and %d holiday cats." % (N_CATS, N_CATS_STD, N_CATS_HOL)
    graph = {"@context": "https://schema.org", "@graph": [
        publisher_node(),
        game_schema_node(),
        website_node(),
        crumbs_ld(trail),
        {"@type": "CollectionPage", "name": "Clappy Cat Cat-Dex", "url": SITE + "/cats/",
         "description": desc, "isPartOf": {"@id": SITE + "/#website"}},
        {"@type": "ItemList", "name": "Clappy Cat cats", "numberOfItems": N_CATS, "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + cat_path(n),
             "description": p} for i, (n, p, s) in enumerate(CATS)]},
    ]}
    filters = '''<div class="filters" data-cat-filters>
    <label class="filter-search">Search cats <input type="search" id="cat-q" name="q" placeholder="Name or power" autocomplete="off"></label>
    <div class="filter-btns" role="group" aria-label="Filter cats">
      <button type="button" data-filter="all" aria-pressed="true">All %(n)d</button>
      <button type="button" data-filter="standard" aria-pressed="false">Standard %(s)d</button>
      <button type="button" data-filter="holiday" aria-pressed="false">Holiday %(h)d</button>
    </div>
    <p class="filter-count" data-cat-count aria-live="polite">Showing %(n)d cats</p>
  </div>''' % dict(n=N_CATS, s=N_CATS_STD, h=N_CATS_HOL)
    unlock = '''<section class="sec dark" id="unlocks"><div class="wrap">
  <h2>How cats unlock</h2>
  <p class="big">%(n)d cats to collect. Each one has its own power.</p>
  <ul class="ticks">
    <li>Tabby is the standard cat. The hero is a tabby who walks on his hind legs.</li>
    <li>%(std)d standard cats and %(hol)d holiday cats. Holiday cats turn up in season and are free to play during their holiday.</li>
    <li>Optional one-time purchases can get cats. Prices are shown in the game and in the App Store.</li>
    <li>A Holiday pass, sold only during that holiday, keeps its levels and cat all year.</li>
    <li>A video ad can loan a mystery cat for three runs.</li>
    <li>Progress and unlocks are saved on your device.</li>
  </ul>
  <p class="more"><a class="textlink" href="/worlds/">See the worlds and bug guide</a></p>
</div></section>''' % dict(n=N_CATS, std=N_CATS_STD, hol=N_CATS_HOL, ar=N_AREAS)
    return head(title, desc, "/cats/", ld_script(graph)) + '<body class="showcase">\n' + header() + '''<main>
<section class="sec light page-hero"><div class="wrap">
  %(crumbs)s
  <h1>%(n)d cats. One nap.</h1>
  <p class="big">Each one bends the rules a little. Some clap wider. Some jump faster. Some have extra lives. And one is apparently a dog.</p>
  <p>This Cat-Dex lists every collectible cat in Clappy Cat, with the power shown in the game. Open a cat for its page.</p>
    <div class="ctas">%(cta)s<a class="btn btn-ghost" href="/worlds/">Explore the worlds</a></div>
  %(filters)s
  <h2 class="mini" data-cat-group="standard">The regulars</h2>
  <ul class="catgrid" data-cat-group="standard">%(std)s</ul>
  <h2 class="mini" data-cat-group="holiday">Holiday cats</h2>
  <p data-cat-group="holiday">They turn up in season and carry some of the strongest powers.</p>
  <ul class="catgrid" data-cat-group="holiday">%(hol)s</ul>
</div></section>
%(unlock)s
''' % dict(crumbs=crumbs_html(trail), n=N_CATS, cta=btn(), ar=N_AREAS, filters=filters,
           std="".join(cat_card(*c) for c in std), hol="".join(cat_card(*c) for c in hol), unlock=unlock) + cta_band() + '</main>\n' + sticky() + footer() + '</body>\n</html>\n'

def cat_by_name(name):
    return next(c for c in CATS if c[0] == name)

def cat_link(name):
    return '<a href="%s">%s</a>' % (cat_path(name), E(name))

def cat_page(name, power, season):
    path = cat_path(name)
    trail = [("Clappy Cat", "/"), ("Cats", "/cats/"), (name, path)]
    kind = "Holiday cat" if season else "Standard cat"
    guide = CAT_GUIDES[name]
    title = guide["title"]
    desc = guide["meta"]
    pic = cat_img(name)
    art = pic or '<div class="stat"><span>%s</span></div>' % E(power)
    related = [cat_by_name(n) for n in guide["related"] if n != name]
    rel = "".join(cat_card(*c) for c in related)
    compare = "".join(
        "<li><strong>%s.</strong> %s</li>" % (cat_link(n), E(cat_by_name(n)[1]))
        for n in guide["compare_with"] if n != name
    )
    extra = ""
    stem = CAT_SHOT.get(name)
    if stem and display_file(stem):
        cap = shot_alt(stem)
        extra = '<figure class="cat-shot">%s<figcaption>%s.</figcaption></figure>' % (shot(stem, "phone", sizes="(min-width: 900px) 280px, 72vw"), E(cap))
    graph = {"@context": "https://schema.org", "@graph": [
        publisher_node(),
        website_node(),
        crumbs_ld(trail),
        {"@type": "WebPage", "name": title, "url": SITE + path, "description": desc,
         "isPartOf": {"@type": "CollectionPage", "name": "Clappy Cat Cat-Dex", "url": SITE + "/cats/"},
         "about": {"@type": "Thing", "name": name, "description": power},
         "publisher": {"@id": STUDIO_URL + "/#organization"}},
    ]}
    facts = [("Name", name), ("Power", power), ("Group", kind)]
    if season: facts.append(("Holiday", season))
    facts.append(("Game", "Clappy Cat for iPhone"))
    ft = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (E(k), E(v)) for k, v in facts)
    tag = '<span class="tag">%s</span>' % E(season) if season else '<span class="tag">Standard</span>'
    return head(title, desc, path, ld_script(graph)) + '<body class="showcase">\n' + header() + '''<main>
<section class="sec light page-hero cat-profile"><div class="wrap split">
  <div>
    %(crumbs)s
    <h1>%(name)s</h1>
    %(tag)s
    <p class="big">%(power)s</p>
    <p>%(unlock)s</p>
    <dl class="facts lightfacts">%(facts)s</dl>
    <div class="ctas">%(cta)s<a class="btn btn-ghost" href="/cats/">Back to all %(n)d cats</a></div>
  </div>
  <div class="cat-portrait">%(art)s%(extra)s</div>
</div></section>
<section class="sec dark cat-guide"><div class="wrap narrow">
  <h2>How %(name)s plays</h2>
  <p>%(look)s</p>
  <p>%(play)s</p>
  <h2>Best worlds and levels</h2>
  <p>%(worlds)s</p>
  <p>The full area list is on <a href="/worlds/">Worlds</a>. Timing notes live in <a href="/blog/how-to-master-clappy-cat/">How to Master Clappy Cat</a> and <a href="/blog/one-tap-arcade-timing-tips-iphone-high-scores/">one-tap timing tips</a>.</p>
  <h2>Compare with similar cats</h2>
  <p>%(compare_copy)s</p>
  <ul class="ticks">%(compare)s</ul>
</div></section>
<section class="sec night"><div class="wrap">
  <h2>Related cats</h2>
  <ul class="catgrid">%(rel)s</ul>
  <p class="more"><a class="textlink" href="/cats/">All %(n)d cats</a> · <a class="textlink" href="/worlds/">Worlds and bug guide</a> · <a class="textlink" href="/press/">Press kit</a></p>
</div></section>
''' % dict(crumbs=crumbs_html(trail), kind=E(kind), name=E(name), tag=tag, power=E(power),
           unlock=E(cat_unlock_copy(name, season)), facts=ft, cta=btn(), n=N_CATS, art=art, extra=extra,
           look=E(guide["look"]), play=E(guide["play"]), worlds=E(guide["worlds"]),
           compare_copy=E(guide["compare"]), compare=compare, rel=rel) + cta_band() + '</main>\n' + sticky() + footer() + '</body>\n</html>\n'

def press_gameplay_grid():
    items = []
    for g in GAMEPLAY:
        png = g["stem"] + ".png"
        if not has(png): continue
        pic = shot(g["stem"], sizes="(min-width: 700px) 160px, 42vw")
        items.append('<li><a href="/assets/%s" download="%s"><span class="shot-pic">%s</span><span class="shot-cap"><b>%s</b><small>%s</small></span></a></li>'
                     % (png, os.path.basename(png), pic, E(g["world"]), E(g["cat"])))
    return '<ul class="shot-grid">%s</ul>' % "".join(items)

def press():
    play = []
    for g in GAMEPLAY:
        png = g["stem"] + ".png"
        if has(png):
            play.append('<li><a href="/assets/%s">%s</a>: %s. 1290 × 2796 PNG.</li>' % (png, os.path.basename(png), E(g["alt"])))
    ui = []
    for f in SHOTS:
        if has(f):
            ui.append('<li><a href="/assets/%s">%s</a>: %s</li>' % (f, f, E(SHOTS[f])))
    if has("og-image.jpg"):
        ui.append('<li><a href="/assets/og-image.jpg">og-image.jpg</a>: 1200 × 630 share image</li>')
    shots_list = press_gameplay_grid() + '<ul class="shot-files">' + "".join(play) + "</ul>"
    ui_list = "".join(ui)
    pal = [("Night","#101220"),("Gold","#ffd84a"),("Orange","#ff9f1c"),("Cream","#fff3b0"),("Heart pink","#ff5a79"),("Garden sky","#6fc3f4"),("Tabby orange","#e59a4b")]
    sw = "".join('<li><span class="sw" style="background-color:%s"></span>%s <code>%s</code></li>' % (c,n,c) for n,c in pal)
    facts = [("Name","Clappy Cat"),("Version", APP_VERSION),("Genre","Casual arcade, one-tap timing"),("Platform","iPhone"),
      ("Price","Free to play, with optional one-time purchases"),
      ("Modes","Story: %d levels on a scrolling map. Classic: one endless run." % LISTING_LEVELS),
      ("World","%d areas, plus %d holiday levels that appear in season" % (LISTING_AREAS, N_HOLIDAY)),
      ("Cats","%d, each with its own power: %d standard and %d holiday" % (N_CATS, N_CATS_STD, N_CATS_HOL)),
      ("Creatures","%d kinds of bug, and almost every level brings a new one" % N_BUGS),
      ("Music","More than %s original tunes, with a jukebox" % N_TUNES),
      ("Difficulty","Five settings, from Easy to IMPOSSIBLE"),
      ("Publisher",STUDIO),("Status","Available now on the App Store" if LIVE else "In development. Coming soon to the App Store"),("Contact",SIGNUP_EMAIL)]
    ft = "".join(
        '<tr><th scope="row">%s</th><td>%s</td></tr>' % (
            E(k),
            ('<a href="%s">%s</a>' % (E(STUDIO_URL), E(v))) if k == "Publisher" else E(v),
        )
        for k, v in facts
    )
    pdesc = "Facts, descriptions and screenshots for writers and creators covering Clappy Cat, a free one-tap cat arcade game for iPhone."
    return head("Press and creator kit: Clappy Cat", pdesc, "/press/", '  <script type="application/ld+json">%s</script>\n' % hub_schema("/press/", "WebPage", "Press and creator kit: Clappy Cat", pdesc)) + '<body>\n' + header() + '''<main class="doc"><div class="wrap narrow">
  <article class="content">
    <h1>Press and creator kit</h1>
    <p>Everything here is from Clappy Cat %(ver)s on the App Store, released %(bd)s. Counts will grow. For anything else, <a href="mailto:%(e)s?subject=Clappy%%20Cat%%20press">email the developer</a>.</p>
    <h2>Fact sheet</h2>
    <div class="tablewrap"><table><tbody>%(ft)s</tbody></table></div>
    <h2>Tagline</h2>
    <p><b>No nap. No mercy.</b> Also: Easy to learn. Rude to master.</p>
    <h2>One-line description</h2>
    <p>A cat on two legs, a sky full of bugs, and one tap to clap them. %(l)d levels, %(c)d cats and an endless Classic mode.</p>
    <h2>About the game</h2>
    <p>Clappy Cat is a free one-tap timing game for iPhone: a cat on his hind legs jumps and claps bugs out of the air. The cat walks by himself, a tap makes him jump, and he claps any bug that meets his paws. Mashing does not work: a jump that claps nothing ends in a stumble, so every tap is a decision.</p>
    <p>Noon is nap o'clock, and the cat asks for two hours of sleep. The flies will not let him have it. So he makes a vow to clap every bug, and the trail leads through storybooks, tall tales, the deep sea and outer space. The story is told in short animated comics with no narrator.</p>
    <h2>Highlights</h2>
    <ul>
      <li>%(l)d levels across %(a)d areas, plus %(h)d holiday levels in season.</li>
      <li>%(c)d cats with powers, and almost every level brings a new creature (%(b)d kinds of bug).</li>
      <li>Story mode on a scrolling map, and Classic, one endless run for your best score.</li>
      <li>More than %(t)s original tunes, with a jukebox.</li>
      <li>Five difficulties, up to IMPOSSIBLE: the fastest bugs, a tiny clap and one life.</li>
      <li>Video ads are optional rewards. No forced pop-up ads. A small banner can show on menus and during runs, never during a comic.</li>
    </ul>
    <h2>Cats and powers</h2>
    <div class="tablewrap"><table><tbody>%(ct)s</tbody></table></div>
    <h2>Colors</h2>
    <ul class="swatches">%(sw)s</ul>
    <h2>Screenshots</h2>
    <p>Nine screenshots from the current App Store build. Each picture links to the full-size 1290 × 2796 PNG. The pages use a WebP of the same frame.</p>
    %(sl)s
    <h2>Menus, comics and the bug card</h2>
    <p>JPG downloads. The site shows the WebP copy.</p>
    <ul>%(ui)s</ul>
    <p class="meta">App icon, logo and gameplay video will be added here when ready.</p>
  </article>
</div></main>
''' % dict(ct="".join('<tr><th scope="row"><a href="%s">%s</a></th><td>%s</td><td>%s</td></tr>' % (cat_path(n), E(n), E(p), E(se) if se else "Always") for n, p, se in CATS), bd=BRIEF_DATE, ver=APP_VERSION, e=E(SIGNUP_EMAIL), ft=ft, l=LISTING_LEVELS, c=N_CATS, a=LISTING_AREAS, h=N_HOLIDAY, b=N_BUGS, t=N_TUNES, sw=sw, sl=shots_list, ui=ui_list) + footer() + '</body>\n</html>\n'

def cozy_picks():
    """Shop list. The App Store button stays in the hero, above every affiliate card."""
    path = "/cozy-cat-picks/"
    title = "Cozy Cat Picks: Six Finds for Cat Lovers | Clappy Cat"
    desc = "Six cozy finds for the cat at home: furniture, a fountain, a feeder, handmade gifts, a monthly box, and a sunny window perch. Some links are affiliate links."
    data = json.loads(hub_schema(path, "WebPage", title, desc))
    data["@graph"].append({
        "@type": "ItemList",
        "name": "Cozy cat picks",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": "%s: %s" % (p["brand"], p["title"]), "url": p["href"]}
            for i, p in enumerate(CAT_PICKS, 1)
        ],
    })
    extra = '  <script type="application/ld+json">%s</script>\n' % json.dumps(data, ensure_ascii=True)
    cards = []
    for p in CAT_PICKS:
        cards.append(
            '<li><a class="pick" href="%s" target="_blank" rel="sponsored noopener noreferrer">'
            '<p class="pick-flag">Affiliate link</p>'
            '<p class="pick-brand">%s</p>'
            '<h3>%s</h3>'
            '<p>%s</p>'
            '<span class="pick-go">Have a look<span class="sr"> (opens in a new tab)</span></span>'
            '</a></li>'
            % (E(p["href"]), E(p["brand"]), E(p["title"]), E(p["text"]))
        )
    return head(title, desc, path, extra) + '''<body class="picks">
''' + header() + '''<main>
<section class="sec night page-hero"><div class="wrap narrow">
  <p class="kicker"><a href="/">Clappy Cat</a> / Cozy cat picks</p>
  <h1>For the cat who already lives here.</h1>
  <p class="big">Six things worth setting out at home.</p>
  <p>A perch in the sun, water that keeps moving, breakfast that shows up on time, and a gift for the friend whose camera roll is mostly whiskers.</p>
  <div class="ctas">%s</div>
  <p class="avail">Free on the App Store. The cozy list starts just below.</p>
</div></section>
<section class="sec light" id="picks"><div class="wrap">
  <p class="pick-note">%s</p>
  <ul class="pick-grid">%s</ul>
</div></section>
</main>
''' % (btn(), E(CAT_PICKS_DISCLOSURE), "".join(cards)) + footer() + '''</body>
</html>
'''

def advertise():
    title = "Advertise with Clappy Cat"
    desc = "Sponsor a small card on clappycat.com. A featured indie game from $15 a week, a free AdSwap with cozy and puzzle devs, or a cat and pet brand spot."
    extra = '  <script type="application/ld+json">%s</script>\n' % hub_schema("/advertise/", "WebPage", title, desc)
    email = SPONSOR_EMAIL
    mailto = "mailto:%s?subject=%s" % (email, "Clappy%20Cat%20sponsorship")
    offers = [
        ("Starter", "Featured Indie Game of the Week", "$15–$25/week or $49–$79/month.",
         "Your game takes the card at the bottom of the page: a name, one line, and a link. It is meant for a first sponsorship, and it stays the same quiet shape as the rest of the site."),
        ("Free", "Indie Game AdSwap (Free)", "A swap, not an invoice.",
         "A cross-promo swap with fellow indie iOS, cozy, and puzzle game devs. You feature a Minimal Style game. We feature yours. Tell us where your card lives and which weeks are open."),
        ("Cat people", "Cat & Pet Brand Sponsors", "Sponsored spot or a curated pick.",
         "A sponsored card, or a curated cat-lover recommendation: something a person who already likes this cat might actually want. The card says when a brand has paid for the spot."),
    ]
    cards = "".join(
        '<li class="sponsor-offer"><p class="kicker">%s</p><h3>%s</h3><p class="sponsor-price">%s</p><p>%s</p></li>'
        % (E(k), E(n), E(p), E(t)) for k, n, p, t in offers
    )
    return head(title, desc, "/advertise/", extra) + '''<body>
''' + header() + '''<main>
<section class="sec night page-hero"><div class="wrap narrow">
  <p class="kicker"><a href="/">Clappy Cat</a> / Advertise</p>
  <h1>A small spot for a small game.</h1>
  <p class="big">One card, near the bottom of the page.</p>
  <p>Clappy Cat is a one-tap game about a cat who wanted a nap. Under the pages there is room for one quiet card. It can be your indie game for a week, a swap with another dev, or a note for people who already like cats.</p>
</div></section>
<section class="sec dark" id="options"><div class="wrap">
  <h2>Three ways in.</h2>
  <ul class="sponsor-offers">%s</ul>
</div></section>
<section class="sec light" id="sponsor-contact"><div class="wrap narrow">
  <h2>Say hello.</h2>
  <p class="big">Tell us the game or the brand, the link, and which spot you want.</p>
  <p>A person reads the inbox. If the fit is right, we write back with open weeks.</p>
  <p class="more"><a class="btn btn-dark" href="%s">Email us</a></p>
  <p class="mail-line"><a href="%s">%s</a> <button type="button" class="copy-btn" data-copy="%s">Copy email</button></p>
</div></section>
</main>
''' % (cards, E(mailto), E(mailto), E(email), E(email)) + footer() + '''</body>
</html>
'''

def doc_page(title, desc, path, body):
    extra = '  <script type="application/ld+json">%s</script>\n' % hub_schema(path, "WebPage", title, desc)
    return head(title, desc, path, extra) + '<body class="docpage">\n' + header() + '<main class="doc"><div class="wrap narrow">\n<article class="content">\n' + body + '</article>\n</div></main>\n' + footer() + '</body>\n</html>\n'

def privacy():
    return doc_page("Privacy Policy - Clappy Cat", "Privacy Policy for Clappy Cat by %s: what the game collects, how ads and purchases work, and how to contact us." % STUDIO, "/privacy/", '''<h1>Clappy Cat Privacy Policy</h1>
<p class="meta">Last updated: %(d)s</p>
<p>Clappy Cat is published by %(s)s ("we"). This policy explains what happens to your information when you play Clappy Cat for iPhone or visit this website.</p>
<h2>What we collect</h2>
<p>Clappy Cat has no accounts or sign-up. Your progress, unlocks and personal bests are saved only on your device, and we never receive them. The game doesn't ask for your name, email or any other contact details, and we don't use any analytics service. If you email us yourself, for example to ask for help or to be notified when Clappy Cat launches, we use your email address only to reply to you or to tell you about the launch.</p>
<h2>Third-party services</h2>
<p>The game uses two services that may collect limited data from your device:</p>
<ul>
  <li><strong>Google AdMob, through the Google Mobile Ads SDK,</strong> shows the ads in the game: optional rewarded video ads, which play only when you tap for a boost, and banner ads, which appear across the top of the screen on menus and during Classic and Story runs, but never during a comic. Ads are non-personalized. The game does not show an App Tracking Transparency prompt and does not track you across other companies' apps and websites. To deliver and measure ads and to prevent fraud, Google may collect information such as your IP address and the approximate location it gives, device and app information, ad interaction data, and crash and performance data. You can read more in <a href="https://policies.google.com/privacy">Google's Privacy Policy</a> and in <a href="https://policies.google.com/technologies/partner-sites">how Google uses information from apps that use its services</a>.</li>
  <li><strong>RevenueCat</strong> confirms your in-app purchases so the game can unlock what you bought. It receives your purchase history along with an anonymous ID. Apple processes all payments, and neither we nor RevenueCat see your payment details. You can read more in <a href="https://www.revenuecat.com/privacy">RevenueCat's Privacy Policy</a>.</li>
  <li><strong>Apple Game Center</strong> puts your Game Center friends on the map, where they've got to, in their cat and outfit. If you are signed in to Game Center, the game sends Apple how far along the trail you are, with the cat and outfit you are using, and reads the same for your friends. The game asks your permission before it looks at your friends list. <a href="https://www.apple.com/legal/privacy/">Apple's Privacy Policy</a> covers Game Center.</li>
  <li><strong>Supabase</strong> hosts the server behind invite codes and the early-player bonus. For invite codes, it keeps a random ID for your installation, your invite code, your Game Center player ID if you use a friend's code, and how many friends have joined with your code. For the early-player bonus, it keeps a random ID for your device and when it first opened the game, to count early players. None of this includes your name, contacts or messages, and it is used only for invite codes and the early-player bonus.</li>
</ul>
<p>Sharing a screenshot or an invite always goes through your iPhone's own share sheet: you choose where it goes, and the game does not read your contacts or post anything for you.</p>
<h2>This website</h2>
<p>%(web)s%(form)s</p>
<h2>Children</h2>
<p>Clappy Cat isn't directed at children under 13, and we don't knowingly collect personal information from them.</p>
<h2>Deleting your data</h2>
<p>Deleting the app removes all saved progress from your device. You can restore one-time purchases at any time through the game's Restore Purchases option. To have an email you sent us deleted, write to %(e)s.</p>
<h2>Changes</h2>
<p>If this policy changes, we'll update it on this page and change the date at the top.</p>
<h2>Contact</h2>
<p>Questions? Email <a href="mailto:%(e)s">%(e)s</a>.</p>
''' % dict(d=E(PRIVACY_DATE), s=E(STUDIO), e=E(SIGNUP_EMAIL), web=website_privacy_paragraph(), form=("" if LIVE else ' If you use the "Get notified at launch" form, it opens your own email app with a note addressed to %s. Nothing is sent until you send it.' % E(SIGNUP_EMAIL))))

def website_privacy_paragraph():
    """What this build of the site actually loads. No claim about ads in the game."""
    gid = ga_measurement_id()
    if gid:
        measure = (' This build loads Google Analytics 4 to count visits. Google may set cookies for that. '
                    'Read <a href="https://policies.google.com/privacy">Google\'s Privacy Policy</a>.')
    else:
        measure = " This build does not load an analytics tag and does not set tracking cookies."
    return ("clappycat.com is a static website." + measure +
            " Some pages end with a small strip of links we place ourselves: other games from %s, or a sponsor who has booked the card."
            " The Cozy cat picks page names a few shops. Some of those links are affiliate links, labeled on the page, and buying through one may earn us a small commission. They do not add cookies on this site."
            % E(STUDIO))

def support():
    qa = [
     ("How do I play?","Tap to jump. If a bug is in reach on the way up or at the top of the jump, your cat claps it. Missed on the way up? Tap again on the way down and the cat claps at once. Every bug that gets past costs one of your three lives, and the run ends when they are gone."),
     ("How do I open new levels?","Clap 50 bugs in one run to earn a star, and the next level opens. 100 claps earns two stars and 150 earns three. An Area pass opens the first level of one area straight away."),
     ("Why did I lose a life when I clapped a jellyfish?","Jellyfish are the one creature you must never clap. Let them float by."),
     ("What can I buy?","Clappy Cat is free to play, and every purchase is optional and one-time. You can open areas, get cats, remove all ads, or keep a holiday's levels and cat all year with a Holiday pass. There are no subscriptions, and nothing random is sold. The prices are shown in the game and in the App Store."),
     ("How do I get my purchases back on a new phone or after reinstalling?","Open the game's Restore Purchases option while signed in to the same Apple Account you bought with. Everything you've bought will unlock again."),
     ("Where did the holiday levels go?","Holiday levels and cats appear only in season and leave when it ends. Haunted runs all October, and Christmas runs from December 1 to January 1. A Holiday pass, sold only during that holiday, keeps its levels and cat all year."),
     ("Do I have to watch ads?","No. Video ads play only when you tap for one, to get a shield, a revive, slower bugs, a bigger clap or a mystery cat on loan for three runs. A small banner can show on menus and during Classic and Story runs, never during a comic. The No ads purchase removes every ad and makes every boost and revive free."),
     ("Will deleting the game erase my progress?","Yes. Your progress, unlocks and personal bests are saved only on your phone, so deleting the app deletes them. Restore Purchases still brings back everything you paid for."),
     ("Does Clappy Cat work offline?","Yes, you can play anywhere without a connection."),
     ("Can I play on iPad?","Clappy Cat is designed for iPhone right now."),
     ("How do I get a refund?","Apple handles all App Store payments, so refund requests go through Apple at <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>."),
    ]
    items = "".join("<h2>%s</h2>\n<p>%s</p>\n" % (E(q), a if "<a " in a else E(a)) for q, a in qa)
    return doc_page("Support - Clappy Cat", "Support and answers to common questions for Clappy Cat by %s: how to play, purchases, Restore Purchases and ads." % STUDIO, "/support/", '''<h1>Clappy Cat Support</h1>
<p>Need a hand? Email <a href="mailto:%(e)s">%(e)s</a>. Include your iPhone model, your iPhone software version and a short description of what happened, and we'll get back to you.</p>
%(items)s<h2>Privacy</h2>
<p>Read our <a href="https://clappycat.com/privacy/">privacy policy</a>.</p>
<p>Clappy Cat is published by %(s)s.</p>
''' % dict(e=E(SIGNUP_EMAIL), items=items, s=E(STUDIO)))

def not_found():
    title = "Page not found · Clappy Cat"
    desc = "That page is not on clappycat.com. Jump back to the game, the Cat-Dex, or the blog and keep walking the trail."
    extra = '  <script type="application/ld+json">%s</script>\n' % hub_schema("/404.html", "WebPage", title, desc)
    return head(title, desc, "/404.html", extra, robots="noindex", canonical=False) + '<body class="docpage">\n' + header() + '''<main class="doc"><div class="wrap narrow">
<article class="content notfound">
  <p class="kicker">404</p>
  <h1>This page wandered off.</h1>
  <p class="big">The cat is still here. The bugs are still coming. This URL is not.</p>
  <p>Try one of these instead:</p>
  <ul class="morelinks">
    <li><a href="/">Home: tap to jump, clap the bug</a></li>
    <li><a href="/cats/">Cat-Dex: all 26 cats</a></li>
    <li><a href="/blog/">Blog: guides and studio notes</a></li>
    <li><a href="/worlds/">Worlds, levels and bug files</a></li>
    <li><a href="/support/">Support</a></li>
  </ul>
</article>
</div></main>
''' + footer() + '</body>\n</html>\n'

def webmanifest():
    data = {
        "name": "Clappy Cat",
        "short_name": "Clappy Cat",
        "description": "The one-tap bug-clapping game for iPhone.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#101220",
        "theme_color": "#101220",
        "icons": [
            {"src": "/favicon-32x32.png", "sizes": "32x32", "type": "image/png"},
            {"src": "/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        ],
    }
    return json.dumps(data, indent=2, ensure_ascii=True) + "\n"

def write_pages():
    for path, fn in (("index.html", home), ("worlds/index.html", worlds), ("cats/index.html", cats), ("press/index.html", press),
                     ("advertise/index.html", advertise),
                     ("cozy-cat-picks/index.html", cozy_picks),
                     ("privacy/index.html", privacy), ("support/index.html", support),
                     ("404.html", not_found)):
        full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
        c = fn(); open(full, "w", encoding="utf-8").write(c); print("wrote", path, len(c))
    for stale in ("privacy.html", "support.html"):
        stale_path = os.path.join(ROOT, stale)
        if os.path.exists(stale_path):
            os.remove(stale_path)
            print("removed", stale)
    manifest = webmanifest()
    open(os.path.join(ROOT, "site.webmanifest"), "w", encoding="utf-8").write(manifest)
    print("wrote site.webmanifest", len(manifest))
    for name, power, season in CATS:
        path = "cats/%s/index.html" % slug(name)
        full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
        c = cat_page(name, power, season); open(full, "w", encoding="utf-8").write(c); print("wrote", path, len(c))


def main():
    write_pages()
    import blog
    blog.main()


if __name__ == "__main__":
    main()
