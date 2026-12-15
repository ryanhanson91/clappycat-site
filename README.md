# clappycat.com

Static site on GitHub Pages (branch main, root, custom domain via CNAME, .nojekyll). Plain HTML and CSS, about 20 lines of inline JS for the signup form. No frameworks, webfonts, trackers or analytics.

## Pages
- / : home (generated)
- /worlds/ : all 17 areas, holiday levels, bug files (generated)
- /cats/ : all 26 cats (generated)
- /press/ : press and creator kit (generated)
- /privacy/ and /support/ (plus privacy.html, support.html): hand-written text. The build only swaps in the shared header and footer.
- style.css : shared styles. It is linked as style.css?v=N. Bump CSS_VERSION in tools/build.py when the CSS changes.

## Build
    python3 tools/crops.py /workspace/clappycat-assets   # close-ups (cats, steps) cut from the full-size 1290x2796 screenshots
    python3 tools/og.py                                   # 1200x630 share image from real screenshots
    python3 tools/build.py                                # writes the pages

tools/build.py holds everything in one place: the launch switch, the area, cat, bug and holiday lists, the counts (computed from the lists), and all copy.

## Launch switch
Set APP_STORE_URL and APP_STORE_ID at the top of tools/build.py and rerun. Every primary button then reads "Play Clappy Cat" or "Play now" and links to the App Store, the signup form is removed, and the Smart App Banner tag is added. Until then, buttons read "Get launch notification" and jump to the signup form (#notify).

The signup form has no backend. It opens the visitor's own email app with a ready-made note to SIGNUP_EMAIL. The address is in the form's mailto: action but is never shown as text. To use a real list service later, replace signup() in tools/build.py.

## Images (assets/)
Screenshots are portrait JPGs about 720 px wide, named as in the website brief (clappy-cat-01-garden.jpg ... clappy-cat-19-walking-christmas.jpg). The site shows a screenshot only if its file exists. Nothing empty is ever shown. To add one, drop the file in assets/ (and the full-size original in /workspace/clappycat-assets/), rerun the build and commit.

Optional slots that switch on automatically when the file is added:
- assets/hero.mp4 : hero gameplay loop (portrait, muted, 10 to 20 s, under 3 MB). It replaces the screenshot reel.
- assets/gameplay.mp4 : short clip under "One tap. A whole lot of trouble."
- assets/bugs/<bug-name>.webp : bug sprites for the bug cards (bee, firefly, grasshopper, horsefly, spider, jellyfish, cheshire-moth, jigsaw-bug)
- assets/crops/cat-<name>.webp : cat portraits (12 exist, cut from the cat selection screenshot). Lucky Cat, Astro Cat, the other standard cats and all holiday cats need a portrait or a second cat-screen screenshot.
- assets/clappy-cat-storybook.jpg : a Storybook screenshot for the featured worlds gallery.

## app-ads.txt
Not published yet. Add app-ads.txt at the root with the real AdMob line: google.com, pub-<16 digits>, DIRECT, f08c47fec0942fa0

## Content rules
Never mention or allude to any other game or app. No in-app purchase prices. No invented reviews, ratings or stats. The privacy policy matches the App Store privacy answers.
