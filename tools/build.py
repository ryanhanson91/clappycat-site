#!/usr/bin/env python3
"""Generates index.html and press/index.html for clappycat.com.

Run from the repo root:  python3 tools/build.py
- Every count and the call-to-action live in the CONFIG block below (single place to edit).
- A screenshot is shown if assets/<filename> exists; otherwise a labelled placeholder is
  rendered. A placeholder also loads /assets/<filename>, so uploading the file alone
  replaces it even without rerunning this script.
"""
import html, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://clappycat.com"
STUDIO = "Minimal Style Publishing"
YEAR = 2026
EMAIL = "livingstyleminimum@gmail.com"

# ---------------------------------------------------------------------------
# CONFIG: call to action. While the game is unreleased this is a mailto link.
# AFTER LAUNCH: set CTA_LABEL = "Download on the App Store" and CTA_HREF to the
# App Store URL, then rerun this script. It updates the hero, sticky bar and
# closing buttons, and the press page. Also add, to <head>:
#   <meta name="apple-itunes-app" content="app-id=APP_STORE_ID">
# and use Apple's official black badge once in the hero (see brief).
# ---------------------------------------------------------------------------
CTA_LABEL = "Get notified at launch"
CTA_HREF = "mailto:" + EMAIL + "?subject=Notify%20me%20when%20Clappy%20Cat%20launches"
CTA_NOTE = "Coming soon to the App Store. Tap the button to email us and we will tell you the day it launches."

# CONFIG: counts, from the 14 December 2026 build (they will grow). One place to update.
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
 ("Off World",6,"The Mothership, The Asteroid Rig, The Crystal Moon, The Ice World"),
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
BUGS = [
 ("Bee","Stops to hover, then goes again."),
 ("Firefly","Slow, but it goes dark between blinks."),
 ("Grasshopper","Sits at the far edge, then leaps low and fast with a chirp."),
 ("Spider","Lowers itself to just above the cat's head, rears back, then bites. Clap it first."),
 ("Jellyfish","Do not clap this one. It stings and costs a life."),
 ("Cheshire moth","Vanishes slowly as it comes, till nothing is left but the grin. Clap the grin."),
]
N_LEVELS = sum(a[1] for a in AREAS)
N_AREAS = len(AREAS)
N_HOLIDAY = len(HOLIDAY_LEVELS)
N_CATS = len(CATS)
N_CATS_HOL = sum(1 for c in CATS if c[2])
N_CATS_STD = N_CATS - N_CATS_HOL
N_BUGS = 157
N_TUNES = "130"
N_DIFF = 5
assert (N_LEVELS, N_AREAS, N_HOLIDAY, N_CATS, N_CATS_STD, N_CATS_HOL) == (148, 17, 11, 26, 19, 7)

# Screenshots from the brief: filename -> (alt text, short label)
SHOTS = {
 "clappy-cat-01-garden.jpg": "The cat clapping above the garden as a fly comes in",
 "clappy-cat-02-city-night.jpg": "A city street at night, with lit windows and a street lamp",
 "clappy-cat-03-pirate-ship.jpg": "On the deck of the pirate ship, under the sails",
 "clappy-cat-04-moon-astro-cat.jpg": "Astro Cat on the Moon, with Earth and a UFO overhead",
 "clappy-cat-05-glowcap-grove.jpg": "Giant glowing mushrooms",
 "clappy-cat-06-enchanted-woods.jpg": "Glowing trees in Glimmer Glade",
 "clappy-cat-07-christmas-santa-claws.jpg": "Santa Claws in the snow, with a gift bag floating by",
 "clappy-cat-08-title-menu.jpg": "The title menu: Story, Classic, the cat and the level",
 "clappy-cat-09-level-map.jpg": "The trail map of Home Turf, with stars earned",
 "clappy-cat-10-cats.jpg": "Twelve cats with their powers",
 "clappy-cat-11-bug-card.jpg": "A bug card: New bug, Firefly",
 "clappy-cat-12-comic-two-hours-of-sleep.jpg": "Comic frame: Two hours of sleep. That is ALL I ask.",
 "clappy-cat-13-comic-no-nap-no-mercy.jpg": "Chapter card: Home Turf, No nap. No mercy.",
 "clappy-cat-14-walking-garden.jpg": "The cat walking past the garden fence as a fly comes in",
 "clappy-cat-15-walking-beach.jpg": "Walking the beach with two bugs on the way in",
 "clappy-cat-16-walking-balloon-festival.jpg": "Walking under the hot-air balloons",
 "clappy-cat-17-walking-city-night.jpg": "Walking a city street at night, with a traffic cone to hop",
 "clappy-cat-18-walking-gingerbread-house.jpg": "Walking up to the gingerbread house at night",
 "clappy-cat-19-walking-christmas.jpg": "Santa Claws walking through the snow as a dragonfly comes in",
}
IMG_W, IMG_H = 720, 1560  # stored size of optimized screenshots (portrait)

E = lambda s: html.escape(s, quote=True)

def jpeg_size(path):
    """Width, height of a JPEG without extra libraries."""
    with open(path, "rb") as f:
        f.read(2)
        while True:
            b = f.read(1)
            while b and b != b"\xff": b = f.read(1)
            while b == b"\xff": b = f.read(1)
            m = b[0]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                f.read(3); h = int.from_bytes(f.read(2), "big"); w = int.from_bytes(f.read(2), "big")
                return w, h
            f.read(int.from_bytes(f.read(2), "big") - 2)

def shot(fn, caption=None, eager=False, cls=""):
    alt = SHOTS[fn]
    path = os.path.join(ROOT, "assets", fn)
    cap = '<figcaption>%s</figcaption>' % E(caption) if caption else ''
    if os.path.exists(path):
        w, h = jpeg_size(path)
        attrs = 'src="/assets/%s" alt="%s" width="%d" height="%d"' % (fn, E(alt), w, h)
        attrs += ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
        inner = '<div class="frame"><img %s></div>' % attrs
    else:
        # Missing file: render nothing (no empty placeholder box). Adding assets/<filename>
        # and rerunning this script makes it appear automatically.
        return ''
    return '<figure class="shot %s">%s%s</figure>' % (cls, inner, cap)

def cta(where, cls=""):
    return '<a class="btn %s" href="%s" data-cta="%s">%s</a>' % (cls, E(CTA_HREF), where, E(CTA_LABEL))

TITLE = "Clappy Cat: the one-tap bug-clapping game for iPhone"
DESC = "Tap to jump. Clap the bug. Clappy Cat is a free one-tap timing game with %d levels, %d cats and an endless Classic mode." % (N_LEVELS, N_CATS)

def head(title, desc, path, extra=""):
    url = SITE + path
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101220">
  <title>%(t)s</title>
  <meta name="description" content="%(d)s">
  <link rel="canonical" href="%(u)s">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Clappy Cat">
  <meta property="og:title" content="%(t)s">
  <meta property="og:description" content="%(d)s">
  <meta property="og:url" content="%(u)s">
  <!-- SHARE IMAGE (needs a real 1200x630 file): add
       <meta property="og:image" content="https://clappycat.com/assets/share.png"> and
       <meta name="twitter:image" content="https://clappycat.com/assets/share.png">,
       then change twitter:card below to summary_large_image. -->
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="%(t)s">
  <meta name="twitter:description" content="%(d)s">
  <!-- AFTER LAUNCH, add: <meta name="apple-itunes-app" content="app-id=APP_STORE_ID"> -->
  <link rel="stylesheet" href="/style.css">
%(x)s</head>
''' % dict(t=E(title), d=E(desc), u=url, x=extra)

def header():
    return '''<header class="site-header"><div class="inner">
    <a class="brand" href="/"><span class="mark" aria-hidden="true">&#128049;</span> Clappy Cat</a>
    <nav class="site-nav" aria-label="Site"><a href="/privacy/">Privacy Policy</a><a href="/support/">Support</a></nav>
  </div></header>
'''

def footer():
    return '''<footer class="site-footer">
    <p><a href="/privacy/">Privacy</a> <a href="/support/">Support</a> <a href="/press/">Press kit</a></p>
    <p>&copy; %d %s</p>
  </footer>
''' % (YEAR, E(STUDIO))

def home():
    h = head(TITLE, DESC, "/", extra='''  <link rel="preload" as="image" href="/assets/clappy-cat-01-garden.jpg" fetchpriority="high">
  <script type="application/ld+json">%s</script>
''' % json.dumps({
        "@context":"https://schema.org","@type":"SoftwareApplication","name":"Clappy Cat",
        "applicationCategory":"GameApplication","operatingSystem":"iPhone","description":DESC,
        "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},
        "publisher":{"@type":"Organization","name":STUDIO}, "url":SITE+"/"}))
    # drop the preload if the hero image is not there yet
    if not os.path.exists(os.path.join(ROOT,"assets","clappy-cat-01-garden.jpg")):
        h = "\n".join(l for l in h.split("\n") if 'rel="preload"' not in l)
    b = ['<body class="home">\n  ' + header()]
    b.append('''  <!-- CALL TO ACTION: the three gold buttons (hero, sticky bar, closing) all come from CTA_LABEL / CTA_HREF
       at the top of tools/build.py. Right now they are a mailto: link. See the comment there for the App Store switch. -->
''')
    # hero
    b.append('''  <main>
  <section class="hero" id="top"><div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">Clappy Cat for iPhone</p>
      <h1>No nap. No mercy.</h1>
      <p class="sub">Tap to jump. Clap the bug. A one-tap timing game with %d levels, %d cats and one cat who just wants two hours of sleep.</p>
      <p>%s</p>
      <p class="note">%s</p>
    </div>
    %s
  </div></section>
''' % (N_LEVELS, N_CATS, cta("hero"), E(CTA_NOTE), shot("clappy-cat-01-garden.jpg", eager=True, cls="hero-shot")))
    # how to play
    b.append('''  <section class="sec" id="how"><div class="wrap">
    <h2>One tap. That's the whole game.</h2>
    <ol class="beats">
      <li><b>Tap to jump.</b> Bugs fly in from the right. Clap each one before it gets past.</li>
      <li><b>Time the clap.</b> Tap as a low bug arrives. Tap earlier for a high one.</li>
      <li><b>Don't let one get past.</b> Every bug that gets by costs one of three lives. The run ends when they are gone.</li>
    </ol>
    <div class="shots">%s%s%s</div>
  </div></section>
''' % (shot("clappy-cat-08-title-menu.jpg","Pick Story or Classic."), shot("clappy-cat-14-walking-garden.jpg","The cat walks by himself. You jump."), shot("clappy-cat-17-walking-city-night.jpg","Hop the cone. Clap the bug.")))
    # skill
    b.append('''  <section class="sec" id="skill"><div class="wrap">
    <h2>Easy to learn. Rude to master.</h2>
    <div class="card prose">
      <p>Mashing gets you nowhere. A jump that claps nothing ends in a stumble. Miss on the way up and you get one more chance on the way down.</p>
      <ul>
        <li><b>Mind your feet.</b> From level 4, hop over rakes, logs and curbs. A trip is a stumble, then a roll, then flat on his back.</li>
        <li><b>Fair, then harder.</b> Bugs speed up quickly at first and then level off. A run keeps getting harder without turning unfair.</li>
        <li><b>Feels right.</b> Every clap lands with a clap sound and a haptic tap on the phone.</li>
        <li><b>Earn stars.</b> 50 claps in one run earns a star and opens the next level. 100 earns two stars and 150 earns three.</li>
        <li><b>%d difficulties.</b> Easy slows the bugs and widens the clap. IMPOSSIBLE has the fastest bugs, a tiny clap and one life.</li>
      </ul>
    </div>
  </div></section>
''' % N_DIFF)
    # worlds
    world_cards = [
     ("clappy-cat-09-level-map.jpg","Home Turf","The trail map, star by star."),
     ("clappy-cat-02-city-night.jpg","Home Turf","City, at night."),
     ("clappy-cat-15-walking-beach.jpg","Home Turf","Beach."),
     ("clappy-cat-16-walking-balloon-festival.jpg","Great Outdoors","Balloon Festival."),
     ("clappy-cat-18-walking-gingerbread-house.jpg","Grim Tales","The Gingerbread House."),
     ("clappy-cat-03-pirate-ship.jpg","High Seas","Pirate Ship."),
     ("clappy-cat-06-enchanted-woods.jpg","Enchanted Woods","Glimmer Glade."),
     ("clappy-cat-05-glowcap-grove.jpg","Fungus Among Us","Glowcap Grove."),
     ("clappy-cat-04-moon-astro-cat.jpg","Out of This World","The Moon."),
    ]
    rows = "".join('<li>%s</li>' % shot(f, "%s: %s" % (a, c)) for f,a,c in world_cards if os.path.exists(os.path.join(ROOT,"assets",f)))
    table = "".join('<tr><td>%d</td><th scope="row">%s</th><td>%d</td><td>%s</td></tr>' % (i+1, E(n), l, E(s)) for i,(n,l,s) in enumerate(AREAS))
    b.append('''  <section class="sec" id="worlds"><div class="wrap">
    <h2>%d levels. %d areas. One very tired cat.</h2>
    <p class="lead">Start in the garden. End up in space.</p>
  </div>
  <ul class="row" aria-label="Areas, swipe sideways">%s</ul>
  <div class="wrap">
    <p class="small">Each area has its own look, creatures and music. Storybook, Tall Tales, Grim Tales and Wonderland draw on classic books and folklore. More areas are on the way.</p>
    <details class="card"><summary>All %d areas and their stops</summary>
      <div class="tablewrap"><table><thead><tr><th>#</th><th>Area</th><th>Levels</th><th>Stops along the way</th></tr></thead><tbody>%s</tbody></table></div>
    </details>
  </div></section>
''' % (N_LEVELS, N_AREAS, rows, N_AREAS, table))
    # bugs
    bug_cards = "".join('<li class="card"><h3>%s</h3><p>%s</p></li>' % (E(n), E(d)) for n,d in BUGS)
    b.append('''  <section class="sec" id="bugs"><div class="wrap">
    <h2>Every level, a new troublemaker.</h2>
    <p class="lead">%d kinds of bug, and each new one has a habit to learn.</p>
    <ul class="grid bugs">%s</ul>
    <div class="shots one">%s</div>
  </div></section>
''' % (N_BUGS, bug_cards, shot("clappy-cat-11-bug-card.jpg","Every new bug gets its own card.")))
    # cats
    cat_cards = "".join('<li class="card cat%s"><h3>%s</h3><p>%s</p>%s</li>' % (" hol" if s else "", E(n), E(p), '<span class="tag">%s</span>' % E(s) if s else "") for n,p,s in CATS)
    b.append('''  <section class="sec" id="cats"><div class="wrap">
    <h2>%d cats. Each one bends the rules a little.</h2>
    <p class="lead">The hero is a tabby who walks on his hind legs, and %d more cats each change how the game plays. Tuxedo has a wider clap. Calico has 4 lives. Lucky Cat has 9.</p>
    <ul class="grid cats">%s</ul>
    <div class="shots one">%s</div>
  </div></section>
''' % (N_CATS, N_CATS-1, cat_cards, shot("clappy-cat-10-cats.jpg","Every cat shows its power.")))
    # story
    b.append('''  <section class="sec" id="story"><div class="wrap">
    <h2>Noon. Nap o'clock.</h2>
    <p class="lead">He asked for two hours of sleep. The flies said no.</p>
    <div class="card prose">
      <p>So the cat stands up on his hind legs and vows to clap every bug, and he does not sleep again until it is done. The trail leads out of the garden and through storybooks, tall tales, the deep sea and outer space. Each area's comic shows a little more of what is really behind the bugs.</p>
      <p class="quote">"Two hours of sleep. That is ALL I ask."</p>
    </div>
    <div class="shots story-shots">%s%s</div>
  </div></section>
''' % (shot("clappy-cat-12-comic-two-hours-of-sleep.jpg"), shot("clappy-cat-13-comic-no-nap-no-mercy.jpg")))
    # holidays
    hol = "".join('<li>%s</li>' % E(x) for x in HOLIDAY_LEVELS)
    b.append('''  <section class="sec" id="holidays"><div class="wrap">
    <h2>Here for the holidays. Gone after.</h2>
    <p class="lead">Holiday levels and cats turn up in season and leave when it ends.</p>
    <ul class="chips">%s</ul>
    <div class="shots">%s%s</div>
  </div></section>
''' % (hol, shot("clappy-cat-07-christmas-santa-claws.jpg"), shot("clappy-cat-19-walking-christmas.jpg")))
    # fair play
    b.append('''  <section class="sec" id="fair"><div class="wrap">
    <h2>Free to play. Video ads are your call.</h2>
    <div class="card prose">
      <p>No ad ever interrupts a Story run. Watch one only if you want a boost: a shield, a revive, slower bugs, a bigger clap, or a mystery cat on loan for three runs.</p>
      <p>Every purchase is optional and one-time. There are no subscriptions.</p>
    </div>
  </div></section>
''')
    # creators
    b.append('''  <section class="sec" id="creators"><div class="wrap">
    <h2>Made for one more try.</h2>
    <p class="lead">A score to beat and a difficulty called IMPOSSIBLE.</p>
    <p><a class="textlink" href="/press/">Press and creator kit</a> &middot; <a class="textlink" href="mailto:%s">%s</a></p>
  </div></section>
''' % (EMAIL, EMAIL))
    # faq
    b.append('''  <section class="sec" id="faq"><div class="wrap">
    <h2>Quick answers</h2>
    <div class="faq">
      <details class="card"><summary>Is Clappy Cat free?</summary><p>Yes. It is free to play, with optional one-time purchases.</p></details>
      <details class="card"><summary>Are there ads?</summary><p>Video ads play only when you tap for a boost. No ad ever interrupts a Story run.</p></details>
      <details class="card"><summary>How do new levels open?</summary><p>Clap 50 bugs in one run to earn a star, and the next level opens.</p></details>
      <details class="card"><summary>When do holiday levels appear?</summary><p>In season. Haunted runs all October, and Christmas runs from December 1 to January 1.</p></details>
      <details class="card"><summary>What is Classic?</summary><p>One endless run with no stars, only your best score.</p></details>
    </div>
  </div></section>
''')
    # closing
    b.append('''  <section class="sec closing"><div class="wrap">
    <h2>The bugs won't clap themselves.</h2>
    <p>%s</p>
  </div></section>
  </main>
  <div class="wrap">%s</div>
  <div class="sticky" role="region" aria-label="Get notified">%s</div>
</body>
</html>
''' % (cta("closing"), footer(), cta("sticky")))
    return h + "".join(b)

def press():
    h = head("Press and creator kit: Clappy Cat", "Facts, descriptions and contact details for writers and creators covering Clappy Cat, a free one-tap timing game for iPhone.", "/press/")
    present = [f for f in SHOTS if os.path.exists(os.path.join(ROOT,"assets",f))]
    shots_list = "".join('<li><a href="/assets/%s">%s</a>: %s</li>' % (f, f, E(SHOTS[f])) for f in present) or "<li>Screenshots will be added here.</li>"
    pal = [("Night navy","#101220"),("Gold","#ffc23a"),("Cream","#fff3b0"),("Heart pink","#ff5a79"),("Garden sky","#6fc3f4"),("Tabby orange","#e59a4b")]
    sw = "".join('<li><span class="sw" style="background:%s"></span>%s <code>%s</code></li>' % (c,n,c) for n,c in pal)
    facts = [("Name","Clappy Cat"),("Genre","Casual arcade, one-tap timing"),("Platform","iPhone"),
      ("Price","Free to play, with optional one-time purchases"),
      ("Modes","Story: %d levels on a scrolling map. Classic: one endless run." % N_LEVELS),
      ("World","%d areas, plus %d holiday levels that appear in season" % (N_AREAS, N_HOLIDAY)),
      ("Cats","%d, each with its own power: %d standard and %d holiday" % (N_CATS, N_CATS_STD, N_CATS_HOL)),
      ("Creatures","%d kinds of bug, with a new one on every level" % N_BUGS),
      ("Music","More than %s original tunes, with a jukebox" % N_TUNES),
      ("Difficulty","Five settings, from Easy to IMPOSSIBLE"),
      ("Publisher",STUDIO),("Status","In development. Launch date to be announced."),
      ("Contact",'<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL))]
    ft = "".join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (k, v if k=="Contact" else E(v)) for k,v in facts)
    return h + '''<body>
  ''' + header() + '''  <main class="wrap content-page">
    <div class="content">
      <h1>Press and creator kit</h1>
      <p>Everything below is from the current build, dated December 14, 2026. Counts will grow. Contact <a href="mailto:%(e)s">%(e)s</a> for anything else.</p>
      <h2>Fact sheet</h2>
      <div class="tablewrap"><table><tbody>%(ft)s</tbody></table></div>
      <h2>Tagline</h2>
      <p><b>No nap. No mercy.</b> Also: Tap. Jump. Clap. / One tap. One cat. Every last bug.</p>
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
        <li>No ad ever interrupts a Story run. Video ads play only when you tap for a boost.</li>
      </ul>
      <h2>Colors</h2>
      <ul class="swatches">%(sw)s</ul>
      <h2>Screenshots</h2>
      <p>Portrait gameplay screenshots from the current build.</p>
      <ul>%(sl)s</ul>
      <p class="meta">App icon, logo and gameplay video will be added here when ready.</p>
    </div>
  </main>
  <div class="wrap">''' % dict(e=EMAIL, ft=ft, l=N_LEVELS, c=N_CATS, a=N_AREAS, h=N_HOLIDAY, b=N_BUGS, t=N_TUNES, sw=sw, sl=shots_list) + footer() + '''</div>
</body>
</html>
'''

import re
def tidy(t):
    t = re.sub(r'\s*<div class="shots[^"]*">\s*</div>', '', t)
    t = re.sub(r'\s*<ul class="row"[^>]*>\s*</ul>', '', t)
    t = t.replace('href="/style.css"', 'href="/style.css?v=%s"' % CSS_VERSION)
    return t
CSS_VERSION = "3"

for path, content in (("index.html", tidy(home())), ("press/index.html", tidy(press()))):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)
    print("wrote", path, len(content))
