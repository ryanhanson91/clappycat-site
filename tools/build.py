#!/usr/bin/env python3
"""Generates the clappycat.com pages: index.html, worlds/index.html, cats/index.html, press/index.html.

Run from the repo root:  python3 tools/build.py
(Optional, when new full-size screenshots arrive: python3 tools/crops.py /path/to/originals
 and python3 tools/og.py, then this script.)

Everything that changes at launch lives in CONFIG below. Images are shown only when their
file exists in assets/, so nothing empty ever appears on the public site.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://clappycat.com"
STUDIO = "Minimal Style Publishing"
YEAR = 2026
CSS_VERSION = "5"

# ---------------------------------------------------------------------------
# CONFIG: launch switch. While APP_STORE_URL is empty the site shows
# "Get launch notification" buttons that jump to the signup form (#notify).
# AFTER LAUNCH: paste the real App Store URL and APP_STORE_ID, rerun this script.
# Every primary button then reads "Play Clappy Cat" / "Play now" and links to the
# App Store, the signup form is removed, and the Smart App Banner tag is added.
# Never put a made-up URL here.
# ---------------------------------------------------------------------------
APP_STORE_URL = ""
APP_STORE_ID = ""
# Launch-signup destination (used only while not live). It is a mailto: handled by the
# visitor's own email app: no third-party form service, no backend. The address is
# never shown as text on the page. Replace with a form endpoint later if wanted.
SIGNUP_EMAIL = "livingstyleminimum@gmail.com"
SIGNUP_SUBJECT = "Notify me when Clappy Cat launches"

LIVE = bool(APP_STORE_URL)
CTA_LABEL = "Play Clappy Cat" if LIVE else "Get launch notification"
CTA_HREF = APP_STORE_URL if LIVE else "/#notify"
NAV_LABEL = "Play now" if LIVE else "Get notified"

# CONFIG: game data from the updated website brief (14 December 2026 build: 154 levels, 163 bugs). Counts are computed from these lists.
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
HOLIDAY_LEVELS = ["Valentine's","St. Pat's","Easter","Memorial Day","July 4th","Labor Day","Haunted","Thanksgiving","Christmas","Santa's Workshop","Tropical Christmas"]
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
N_LEVELS = sum(a[1] for a in AREAS); N_AREAS = len(AREAS); N_HOLIDAY = len(HOLIDAY_LEVELS)
N_CATS = len(CATS); N_CATS_HOL = sum(1 for c in CATS if c[2]); N_CATS_STD = N_CATS - N_CATS_HOL
N_BUGS = 163; N_TUNES = "130"; N_DIFF = 5
assert (N_LEVELS, N_AREAS, N_HOLIDAY, N_CATS, N_CATS_STD, N_CATS_HOL) == (154, 17, 11, 26, 19, 7)

# Screenshot files (from the website brief) and their alt text.
SHOTS = {
 "clappy-cat-01-garden.jpg": "The cat clapping a bug above the garden as a fly comes in",
 "clappy-cat-02-city-night.jpg": "A city street at night, with lit windows and a street lamp",
 "clappy-cat-03-pirate-ship.jpg": "On the deck of the pirate ship, under the sails",
 "clappy-cat-04-moon-astro-cat.jpg": "Astro Cat on the Moon, with Earth and a UFO overhead",
 "clappy-cat-05-glowcap-grove.jpg": "Giant glowing mushrooms in Glowcap Grove",
 "clappy-cat-06-enchanted-woods.jpg": "The cat among glowing trees in the Enchanted Woods",
 "clappy-cat-07-christmas-santa-claws.jpg": "Santa Claws in the snow, with a gift bag floating by",
 "clappy-cat-08-title-menu.jpg": "The title menu with Story and Classic modes",
 "clappy-cat-09-level-map.jpg": "The trail map of Home Turf, with stars earned",
 "clappy-cat-10-cats.jpg": "The cat selection screen with twelve cats and their powers",
 "clappy-cat-11-bug-card.jpg": "A new bug card introducing the Firefly",
 "clappy-cat-12-comic-two-hours-of-sleep.jpg": "Comic frame: Two hours of sleep. That is ALL I ask.",
 "clappy-cat-13-comic-no-nap-no-mercy.jpg": "Chapter one title card: Home Turf, No nap. No mercy.",
 "clappy-cat-14-walking-garden.jpg": "The cat walking past the garden fence as a fly comes in",
 "clappy-cat-15-walking-beach.jpg": "The cat walking the beach with two bugs on the way in",
 "clappy-cat-16-walking-balloon-festival.jpg": "The cat walking under hot-air balloons at the Balloon Festival",
 "clappy-cat-17-walking-city-night.jpg": "The cat walking a city street at night, with a traffic cone to hop",
 "clappy-cat-18-walking-gingerbread-house.jpg": "The cat walking up to the gingerbread house at night",
 "clappy-cat-19-walking-christmas.jpg": "Santa Claws walking through the snow as a dragonfly comes in",
 "clappy-cat-storybook.jpg": "The cat in the Storybook area",
}
# Optional media slots: they appear automatically once the file is in assets/.
HERO_VIDEO = "hero.mp4"          # 10-20 s portrait gameplay loop, muted, under 3 MB
GAMEPLAY_VIDEO = "gameplay.mp4"  # short clip for the How it works section
HERO_REEL = ["clappy-cat-01-garden.jpg", "clappy-cat-14-walking-garden.jpg", "clappy-cat-16-walking-balloon-festival.jpg", "clappy-cat-06-enchanted-woods.jpg"]
FEATURED_AREAS = [  # (area, candidate screenshots in order of preference)
 ("Home Turf", ["clappy-cat-02-city-night.jpg", "clappy-cat-15-walking-beach.jpg", "clappy-cat-09-level-map.jpg"]),
 ("Great Outdoors", ["clappy-cat-16-walking-balloon-festival.jpg"]),
 ("Storybook", ["clappy-cat-storybook.jpg"]),
 ("Enchanted Woods", ["clappy-cat-06-enchanted-woods.jpg"]),
 ("Out of This World", ["clappy-cat-04-moon-astro-cat.jpg"]),
]
AREA_OF = {"clappy-cat-02-city-night.jpg":"Home Turf","clappy-cat-15-walking-beach.jpg":"Home Turf","clappy-cat-09-level-map.jpg":"Home Turf",
 "clappy-cat-14-walking-garden.jpg":"Home Turf","clappy-cat-17-walking-city-night.jpg":"Home Turf","clappy-cat-16-walking-balloon-festival.jpg":"Great Outdoors",
 "clappy-cat-storybook.jpg":"Storybook","clappy-cat-18-walking-gingerbread-house.jpg":"Grim Tales","clappy-cat-03-pirate-ship.jpg":"High Seas",
 "clappy-cat-06-enchanted-woods.jpg":"Enchanted Woods","clappy-cat-05-glowcap-grove.jpg":"Fungus Among Us","clappy-cat-04-moon-astro-cat.jpg":"Out of This World"}
HIGHLIGHT_CATS = [  # (name, line from the brief, big stat used when no portrait exists)
 ("Tabby","The balanced original.","Balanced"),("Tuxedo","Wider claps.","Wide clap"),("Siamese","Quicker hops.","Quick hop"),
 ("Calico","Four lives.","4 lives"),("Lucky Cat","Nine lives.","9 lives"),("Astro Cat","Quick jumps, even in space.","Space-ready"),
]

E = lambda s: html.escape(s, quote=True)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
A = lambda f: os.path.join(ROOT, "assets", f)
has = lambda f: os.path.exists(A(f))

def size(path):
    try:
        from PIL import Image
        with Image.open(path) as im: return im.size
    except Exception:
        return (720, 1560)

def img(f, alt, cls="", eager=False, sizes=None):
    """<img> for assets/f, or '' when the file is missing."""
    if not has(f): return ""
    w, h = size(A(f))
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    c = ' class="%s"' % cls if cls else ""
    return '<img src="/assets/%s" alt="%s" width="%d" height="%d"%s%s>' % (f, E(alt), w, h, c, load)

def shot(f, cls="", eager=False):
    return img(f, SHOTS.get(f, ""), cls, eager)

def cat_img(name, cls="portrait"):
    return img("crops/cat-%s.webp" % slug(name), "%s, from the game's cat selection screen" % name, cls)

def btn(label=None, href=None, cls="btn"):
    return '<a class="%s" href="%s">%s</a>' % (cls, E(href or CTA_HREF), E(label or CTA_LABEL))

TITLE = "Clappy Cat: the one-tap bug-clapping game for iPhone"
DESC = "Tap to jump. Clap the bug. Clappy Cat is a free one-tap timing game with %d levels, %d cats and an endless Classic mode." % (N_LEVELS, N_CATS)

def head(title, desc, path, extra=""):
    url = SITE + path
    og = '''  <meta property="og:image" content="%s/assets/og-image.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Clappy Cat: No nap. No mercy. Gameplay screenshots of the cat clapping bugs in the garden.">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%s/assets/og-image.jpg">''' % (SITE, SITE) if has("og-image.jpg") else '  <meta name="twitter:card" content="summary">'
    banner = '  <meta name="apple-itunes-app" content="app-id=%s">\n' % E(APP_STORE_ID) if (LIVE and APP_STORE_ID) else ""
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#0c0e1a">
  <meta name="color-scheme" content="dark light">
  <title>%(t)s</title>
  <meta name="description" content="%(d)s">
  <link rel="canonical" href="%(u)s">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Clappy Cat">
  <meta property="og:title" content="%(t)s">
  <meta property="og:description" content="%(d)s">
  <meta property="og:url" content="%(u)s">
%(og)s
  <meta name="twitter:title" content="%(t)s">
  <meta name="twitter:description" content="%(d)s">
%(b)s  <link rel="stylesheet" href="/style.css?v=%(v)s">
%(x)s</head>
''' % dict(t=E(title), d=E(desc), u=url, og=og, b=banner, v=CSS_VERSION, x=extra)

NAV = [("The Game","/#game"),("Worlds","/#worlds"),("Cats","/#cats"),("FAQ","/#faq")]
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

def footer():
    return '''<footer class="foot"><div class="wrap">
    <p class="foot-links"><a href="/worlds/">Worlds</a><a href="/cats/">Cats</a><a href="/press/">Press kit</a><a href="/support/">Support</a><a href="/privacy/">Privacy</a></p>
    <p>Clappy Cat for iPhone. &copy; %d %s</p>
  </div></footer>
''' % (YEAR, E(STUDIO))

def hero_media():
    if has(HERO_VIDEO):
        return '<div class="hero-media"><video class="hero-video" src="/assets/%s" poster="/assets/%s" autoplay muted loop playsinline preload="metadata" aria-label="Clappy Cat gameplay"></video></div>' % (HERO_VIDEO, HERO_REEL[0])
    frames = [f for f in HERO_REEL if has(f)]
    if not frames: return ""
    imgs = "".join(img(f, SHOTS[f], "f%d" % (i + 1), eager=(i == 0)) for i, f in enumerate(frames))
    return '<div class="hero-media"><div class="reel n%d">%s</div></div>' % (len(frames), imgs)

def signup():
    if LIVE: return ""
    return '''<form class="notify" id="notify-form" action="mailto:%(e)s" method="get">
      <input type="hidden" name="subject" value="%(s)s">
      <label class="sr" for="notify-email">Your email address</label>
      <div class="field">
        <input id="notify-email" name="body" type="email" required autocomplete="email" inputmode="email" placeholder="you@example.com" pattern="[^@\\s]+@[^@\\s]+\\.[^@\\s]+">
        <button type="submit">Get launch notification</button>
      </div>
      <p class="consent">We'll only use your email to tell you when Clappy Cat launches. Sending opens your email app with a ready-made note to us. <a href="/privacy/">Privacy Policy</a></p>
      <p class="ok" role="status" hidden><strong>Nearly done.</strong> Your email app should now show a note to us. Tap Send and you're on the list. We'll tell you the day the cat goes live.</p>
    </form>
    <script>
    (function(){var f=document.getElementById('notify-form');if(!f)return;f.addEventListener('submit',function(e){var i=document.getElementById('notify-email');if(!f.checkValidity()){return;}e.preventDefault();var v=i.value.trim();location.href=f.getAttribute('action')+'?subject='+encodeURIComponent('%(s)s')+'&body='+encodeURIComponent('Please let me know when Clappy Cat launches.\\n\\nMy email: '+v);f.classList.add('sent');f.querySelector('.ok').hidden=false;});})();
    </script>''' % dict(e=E(SIGNUP_EMAIL), s=E(SIGNUP_SUBJECT))

def home():
    ld = json.dumps({"@context":"https://schema.org","@type":"SoftwareApplication","name":"Clappy Cat",
        "applicationCategory":"GameApplication","operatingSystem":"iPhone","description":DESC,
        "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"publisher":{"@type":"Organization","name":STUDIO},"url":SITE+"/"})
    keywords = '  <meta name="keywords" content="Clappy Cat, cat arcade game, funny cat game, one tap mobile game, casual arcade game, free cat game, iPhone game">\n'
    out = [head(TITLE, DESC, "/", keywords + '  <script type="application/ld+json">%s</script>\n' % ld), '<body class="home">\n', header(), '<main>\n']
    # 1 HERO
    out.append('''<section class="hero" id="top"><div class="wrap hero-grid">
  <div class="hero-copy">
    <p class="kicker">Clappy Cat for iPhone</p>
    <h1>No nap.<br>No mercy.</h1>
    <p class="hero-lead">Two hours of sleep. That's all this cat asks.</p>
    <p>Unfortunately, the bugs have other plans.</p>
    <p>One tap to jump. One perfectly timed clap. And absolutely no time for a nap.</p>
    <div class="ctas">%s%s</div>
    <p class="tagline">Easy to learn. Rude to master.</p>
    %s
  </div>
  %s
</div></section>
''' % (btn(), btn("See how it works", "#game", "btn btn-ghost"),
       "" if LIVE else '<p class="avail">Free to play. Coming soon to the App Store.</p>', hero_media()))
    # 2 HOOK
    steps = [("01","Jump","Bugs are coming. Tap to make your cat jump.","crops/step-jump.webp","The cat walking along the garden fence as a fly heads his way"),
             ("02","Clap","Timing is everything. Hit the bug at just the right moment.","crops/step-clap.webp","The cat mid-jump, clapping in a burst of light as a fly comes in"),
             ("03","Survive","Miss three bugs and your run is over. No pressure.","crops/step-survive.webp","The score and three hearts at the top of the screen")]
    st = "".join('<li class="step s%d"><div class="step-art">%s</div><div class="step-txt"><span class="num">%s</span><h3>%s</h3><p>%s</p></div></li>' % (i+1, img(f, a), n, t, E(d)) for i,(n,t,d,f,a) in enumerate(steps))
    clip = '<div class="clip"><video src="/assets/%s" autoplay muted loop playsinline preload="metadata" aria-label="Short gameplay clip"></video></div>' % GAMEPLAY_VIDEO if has(GAMEPLAY_VIDEO) else ""
    out.append('''<section class="sec light" id="game"><div class="wrap">
  <h2>One tap. A whole lot of trouble.</h2>
  <ol class="steps">%s</ol>%s
</div></section>
''' % (st, clip))
    # 3 CHALLENGE
    bug_cards = "".join('<li class="bug">%s<h3>%s</h3><p>%s</p></li>' % (img("bugs/%s.webp" % slug(n), n, "bug-art"), E(n), E(d)) for n, d in BUGS[:4])
    out.append('''<section class="sec dark" id="challenge"><div class="wrap split">
  <div>
    <h2>It starts cute. It doesn't stay easy.</h2>
    <p class="big">Mashing the screen won't save you.</p>
    <p>Some bugs hover. Some dive. Some disappear. Others have absolutely no business being anywhere near your cat.</p>
    <p>Learn their patterns, master your timing, and see how far you can get.</p>
    <ul class="ticks">
      <li><b>%d</b> different bugs.</li>
      <li><b>Five</b> difficulty settings.</li>
      <li>Obstacles that demand more than just good timing.</li>
      <li>Stars to earn and levels to unlock.</li>
      <li>An <b>IMPOSSIBLE</b> mode for people who apparently hate themselves.</li>
    </ul>
  </div>
  <div class="bug-side">
    %s
  </div>
</div>
<div class="wrap">
  <h3 class="mini">From the bug files</h3>
  <ul class="bugs">%s</ul>
  <p class="more"><a class="btn btn-ghost" href="/worlds/#bugs">Read all the bug files</a></p>
</div></section>
''' % (N_BUGS, shot("clappy-cat-11-bug-card.jpg", "phone"), bug_cards))
    # 4 WORLDS
    cards = []
    for area, cands in FEATURED_AREAS:
        f = next((c for c in cands if has(c)), None)
        if not f: continue
        lv = dict((a[0], a[1]) for a in AREAS)[area]
        cards.append('<li class="world">%s<div class="world-cap"><h3>%s</h3><p>%d levels</p></div></li>' % (shot(f), E(area), lv))
    out.append('''<section class="sec night" id="worlds"><div class="wrap">
  <h2>%d levels. %d worlds. Zero peace and quiet.</h2>
  <div class="lede">
    <p class="big">The adventure starts in the garden.</p>
    <p>Then things get a little out of hand.</p>
    <p>From storybooks and enchanted forests to pirate ships, deep oceans, haunted places, and outer space, there's always somewhere new to get into trouble.</p>
  </div>
</div>
<ul class="gallery" aria-label="Featured worlds. Swipe sideways for more.">%s</ul>
<div class="wrap center"><a class="btn btn-ghost" href="/worlds/">Explore all %d areas</a></div>
</section>
''' % (N_LEVELS, N_AREAS, "".join(cards), N_AREAS))
    # 5 CATS
    cc = []
    for n, line, stat in HIGHLIGHT_CATS:
        season = dict((c[0], c[2]) for c in CATS)[n]
        pic = cat_img(n)
        art = pic if pic else '<div class="stat"><span>%s</span></div>' % E(stat)
        tag = '<span class="tag">%s</span>' % E(season) if season else ""
        cc.append('<li class="catcard">%s<h3>%s</h3><p>%s</p>%s</li>' % (art, E(n), E(line), tag))
    out.append('''<section class="sec light" id="cats"><div class="wrap">
  <h2>One cat wasn't enough.</h2>
  <div class="lede">
    <p class="big">Meet %d playable cats. Each one brings a different advantage to the fight.</p>
    <p>Some clap wider. Some jump faster. Some have extra lives.</p>
    <p>And one is apparently a dog.</p>
  </div>
</div>
<ul class="catrow" aria-label="Featured cats. Swipe sideways for more.">%s</ul>
<div class="wrap center"><a class="btn btn-dark" href="/cats/">Meet all %d cats</a></div>
</section>
''' % (N_CATS, "".join(cc), N_CATS))
    # 6 STORY
    story_imgs = "".join(x for x in (shot("clappy-cat-12-comic-two-hours-of-sleep.jpg", "phone"), shot("clappy-cat-13-comic-no-nap-no-mercy.jpg", "phone")) if x)
    out.append('''<section class="sec dark" id="story"><div class="wrap split">
  <div class="story-copy">
    <h2>He just wanted a nap.</h2>
    <p>It was supposed to be a quiet afternoon.</p>
    <p>Two hours of uninterrupted sleep.</p>
    <p class="big">Then came the flies.</p>
    <p>Now our reluctant hero is on a journey through gardens, storybooks, deep oceans, strange worlds, and places that probably shouldn't exist.</p>
    <p>All in pursuit of one simple dream:</p>
    <p class="dream">A little peace and quiet.</p>
  </div>
  <div class="story-art">%s</div>
</div></section>
''' % story_imgs)
    # 7 MODES
    out.append('''<section class="sec light" id="modes"><div class="wrap">
  <h2>Play your way.</h2>
  <div class="modes">
    <article class="mode">
      <p class="mode-k">Story mode</p>
      <p>A journey through %d levels, %d areas, and an increasingly ridiculous collection of bugs.</p>
      <p class="note">No video ads interrupt your Story run.</p>
    </article>
    <article class="mode alt">
      <p class="mode-k">Classic mode</p>
      <p>One endless run. No stars. No stopping.</p>
      <p class="note">Just your best score versus your next attempt.</p>
    </article>
  </div>
</div></section>
''' % (N_LEVELS, N_AREAS))
    # 8 REWARDS
    out.append('''<section class="sec night" id="help"><div class="wrap split">
  <div>
    <h2>Need a little help?</h2>
    <p class="big">Sometimes the bugs win.</p>
    <p>That's okay. We've got options.</p>
    <p>Watch a video if you want a little boost. It's your call: these are optional rewarded videos, and nothing plays unless you choose it.</p>
  </div>
  <ul class="boosts">
    <li>A protective shield.</li><li>A revive.</li><li>Slower bugs.</li><li>A bigger clap.</li><li>A mystery cat on loan.</li>
  </ul>
</div></section>
''')
    # 9 SEASONAL
    hol_cats = "".join('<li>%s<b>%s</b><span>%s</span></li>' % (cat_img(n, "mini") , E(n), E(s)) for n, p, s in CATS if s)
    hol_shots = "".join(x for x in (shot("clappy-cat-07-christmas-santa-claws.jpg", "phone"), shot("clappy-cat-19-walking-christmas.jpg", "phone")) if x)
    out.append('''<section class="sec holiday" id="holidays"><div class="wrap">
  <h2>The cat doesn't get holidays.</h2>
  <p class="big">Special events bring new cats, seasonal levels, and holiday trouble.</p>
  <p>From Valentine's Day to Halloween and Christmas, the bugs never seem to take a day off.</p>
  %s
  <ul class="holstrip" aria-label="Holiday cats">%s</ul>
  <p><a class="textlink" href="/worlds/#holidays">See every holiday level</a></p>
</div></section>
''' % ('<div class="holshots">%s</div>' % hol_shots if hol_shots else "", hol_cats))
    # FAQ
    faq = [("Is Clappy Cat free?","Yes. Clappy Cat is free to play, with optional one-time purchases."),
           ("Are there advertisements?","Video advertisements are optional. They only play when you choose to watch one for an in-game reward. Story Mode is never interrupted."),
           ("How do I unlock new levels?","Earn 50 claps in one run to earn a star and unlock the next level."),
           ("What is Classic Mode?","An endless run where your only objective is to beat your best score."),
           ("Are there different cats?","Yes. There are %d playable cats, each with different abilities." % N_CATS),
           ("Are there seasonal events?","Yes. Special holiday levels and characters appear throughout the year.")]
    out.append('''<section class="sec dark" id="faq"><div class="wrap narrow">
  <h2>FAQ</h2>
  <div class="faq">%s</div>
  <p class="small">More help on the <a href="/support/">support page</a>.</p>
</div></section>
''' % "".join('<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in faq))
    # 10 FINAL CTA
    out.append('''<section class="final" id="notify"><div class="wrap final-grid">
  <div class="final-cat">%s</div>
  <div class="final-copy">
    <h2>The bugs won't clap themselves.</h2>
    <p>Your cat has places to go, bugs to clap, and a nap to get back to.</p>
    <p class="big">What are you waiting for?</p>
    %s
    <p class="support-line">Free to play. Optional one-time purchases. No subscriptions.</p>
  </div>
</div></section>
''' % (img("crops/cat-clap.webp", "The cat mid-clap in a burst of light", "final-img"),
       btn("Play Clappy Cat", APP_STORE_URL, "btn btn-dark") if LIVE else signup()))
    out.append('</main>\n' + footer() + '</body>\n</html>\n')
    return "".join(out)

def cta_band():
    return '''<section class="band"><div class="wrap center">
  <h2>The bugs won't clap themselves.</h2>
  <p>%s</p>
  %s
</div></section>
''' % ("Free to play. Optional one-time purchases. No subscriptions.", btn())

def worlds():
    gal = "".join('<li class="world">%s<div class="world-cap"><h3>%s</h3></div></li>' % (shot(f), E(AREA_OF.get(f, ""))) for f in SHOTS if f in AREA_OF and has(f))
    areas = "".join('<li class="area"><span class="area-n">%02d</span><h3>%s</h3><p class="lv">%d levels</p><p>%s</p></li>' % (i+1, E(n), l, E(s)) for i,(n,l,s) in enumerate(AREAS))
    hol = "".join('<li>%s</li>' % E(h) for h in HOLIDAY_LEVELS)
    hol_cats = "".join('<li>%s<b>%s</b><span>%s · %s</span></li>' % (cat_img(n, "mini"), E(n), E(s), E(p)) for n, p, s in CATS if s)
    bugs = "".join('<li class="bug">%s<h3>%s</h3><p>%s</p></li>' % (img("bugs/%s.webp" % slug(n), n, "bug-art"), E(n), E(d)) for n, d in BUGS)
    return head("Worlds, levels and bugs: Clappy Cat", "All %d areas and %d levels of Clappy Cat, the holiday levels, and the bugs you'll be clapping." % (N_AREAS, N_LEVELS), "/worlds/") + '<body>\n' + header() + '''<main>
<section class="sec night page-hero"><div class="wrap">
  <p class="kicker"><a href="/">Clappy Cat</a> / Worlds</p>
  <h1>%d levels. %d worlds.</h1>
  <p class="big">It starts in the garden. Then things get a little out of hand.</p>
</div>
<ul class="gallery" aria-label="Screenshots. Swipe sideways for more.">%s</ul>
</section>
<section class="sec dark" id="areas"><div class="wrap">
  <h2>All %d areas</h2>
  <p>Each area has its own look, creatures and music. Storybook, Tall Tales, Grim Tales and Wonderland draw on classic books and folklore. More areas are on the way.</p>
  <ol class="areas">%s</ol>
</div></section>
<section class="sec holiday" id="holidays"><div class="wrap">
  <h2>Holiday levels</h2>
  <p class="big">%d holiday levels turn up in season and leave when it ends.</p>
  <p>Haunted runs all October, and Christmas runs from December 1 to January 1.</p>
  <ul class="chips">%s</ul>
  <h3 class="mini">Holiday cats</h3>
  <ul class="holstrip">%s</ul>
</div></section>
<section class="sec dark" id="bugs"><div class="wrap">
  <h2>The bug files</h2>
  <p class="big">%d kinds of bug, and every level brings a new one with a habit to learn.</p>
  <ul class="bugs all">%s</ul>
</div></section>
''' % (N_LEVELS, N_AREAS, gal, N_AREAS, areas, N_HOLIDAY, hol, hol_cats, N_BUGS, bugs) + cta_band() + '</main>\n' + footer() + '</body>\n</html>\n'

def cats():
    def grid(items):
        out = []
        for n, p, s in items:
            pic = cat_img(n)
            art = pic or '<div class="stat"><span>%s</span></div>' % E(p)
            desc = '<p>%s</p>' % E(p) if pic else ""  # the gold card already states the power
            out.append('<li class="catcard">%s<h3>%s</h3>%s%s</li>' % (art, E(n), desc, '<span class="tag">%s</span>' % E(s) if s else ""))
        return "".join(out)
    std = [c for c in CATS if not c[2]]; hol = [c for c in CATS if c[2]]
    return head("All %d cats: Clappy Cat" % N_CATS, "Meet all %d playable cats in Clappy Cat, each with its own power: %d standard cats and %d holiday cats." % (N_CATS, N_CATS_STD, N_CATS_HOL), "/cats/") + '<body>\n' + header() + '''<main>
<section class="sec light page-hero"><div class="wrap">
  <p class="kicker"><a href="/">Clappy Cat</a> / Cats</p>
  <h1>%d cats. One nap.</h1>
  <p class="big">Each one bends the rules a little. Some clap wider. Some jump faster. Some have extra lives. And one is apparently a dog.</p>
  <h2 class="mini">The regulars</h2>
  <ul class="catgrid">%s</ul>
  <h2 class="mini">Holiday cats</h2>
  <p>They turn up in season and carry some of the strongest powers.</p>
  <ul class="catgrid">%s</ul>
</div></section>
''' % (N_CATS, grid(std), grid(hol)) + cta_band() + '</main>\n' + footer() + '</body>\n</html>\n'

def press():
    present = [f for f in SHOTS if has(f)]
    shots_list = "".join('<li><a href="/assets/%s">%s</a>: %s</li>' % (f, f, E(SHOTS[f])) for f in present)
    if has("og-image.jpg"): shots_list += '<li><a href="/assets/og-image.jpg">og-image.jpg</a>: 1200 x 630 share image</li>'
    pal = [("Night","#0c0e1a"),("Gold","#ffd84a"),("Orange","#ff9f1c"),("Cream","#fff3b0"),("Heart pink","#ff5a79"),("Garden sky","#6fc3f4"),("Tabby orange","#e59a4b")]
    sw = "".join('<li><span class="sw" style="background-color:%s"></span>%s <code>%s</code></li>' % (c,n,c) for n,c in pal)
    facts = [("Name","Clappy Cat"),("Genre","Casual arcade, one-tap timing"),("Platform","iPhone"),
      ("Price","Free to play, with optional one-time purchases"),
      ("Modes","Story: %d levels on a scrolling map. Classic: one endless run." % N_LEVELS),
      ("World","%d areas, plus %d holiday levels that appear in season" % (N_AREAS, N_HOLIDAY)),
      ("Cats","%d, each with its own power: %d standard and %d holiday" % (N_CATS, N_CATS_STD, N_CATS_HOL)),
      ("Creatures","%d kinds of bug, with a new one on every level" % N_BUGS),
      ("Music","More than %s original tunes, with a jukebox" % N_TUNES),
      ("Difficulty","Five settings, from Easy to IMPOSSIBLE"),
      ("Publisher",STUDIO),("Status","Coming soon to the App Store")]
    ft = "".join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (k, E(v)) for k,v in facts)
    return head("Press and creator kit: Clappy Cat", "Facts, descriptions and screenshots for writers and creators covering Clappy Cat, a free one-tap cat arcade game for iPhone.", "/press/") + '<body>\n' + header() + '''<main class="doc"><div class="wrap narrow">
  <article class="content">
    <h1>Press and creator kit</h1>
    <p>Everything here is from the current build, dated December 14, 2026. Counts will grow. For anything else, <a href="mailto:%(e)s?subject=Clappy%%20Cat%%20press">email the developer</a>.</p>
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
      <li>%(c)d cats with powers, and a new creature on every level (%(b)d kinds of bug).</li>
      <li>Story mode on a scrolling map, and Classic, one endless run for your best score.</li>
      <li>More than %(t)s original tunes, with a jukebox.</li>
      <li>Five difficulties, up to IMPOSSIBLE: the fastest bugs, a tiny clap and one life.</li>
      <li>Video ads are optional rewards. No ad ever interrupts a Story run.</li>
    </ul>
    <h2>Colors</h2>
    <ul class="swatches">%(sw)s</ul>
    <h2>Screenshots</h2>
    <p>Portrait gameplay screenshots from the current build.</p>
    <ul>%(sl)s</ul>
    <p class="meta">App icon, logo and gameplay video will be added here when ready.</p>
  </article>
</div></main>
''' % dict(e=E(SIGNUP_EMAIL), ft=ft, l=N_LEVELS, c=N_CATS, a=N_AREAS, h=N_HOLIDAY, b=N_BUGS, t=N_TUNES, sw=sw, sl=shots_list) + footer() + '</body>\n</html>\n'

for path, fn in (("index.html", home), ("worlds/index.html", worlds), ("cats/index.html", cats), ("press/index.html", press)):
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    c = fn(); open(full, "w", encoding="utf-8").write(c); print("wrote", path, len(c))

# Shared header/footer and CSS version for the hand-written privacy and support pages.
for path in ("privacy/index.html", "privacy.html", "support/index.html", "support.html"):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full): continue
    t = open(full, encoding="utf-8").read()
    t = re.sub(r'<header class="(site-header|top)">.*?</header>', header().strip(), t, flags=re.S)
    t = re.sub(r'<footer class="(site-footer|foot)">.*?</footer>', footer().strip(), t, flags=re.S)
    t = re.sub(r'href="/style\.css(\?v=[^"]*)?"', 'href="/style.css?v=%s"' % CSS_VERSION, t)
    t = t.replace('<body>', '<body class="docpage">', 1)
    open(full, "w", encoding="utf-8").write(t); print("updated", path)
