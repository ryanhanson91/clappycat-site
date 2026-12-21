# clappycat.com

Static site on GitHub Pages (branch main, root, custom domain via CNAME, .nojekyll). Plain HTML and CSS, about 20 lines of inline JS for the signup form. No frameworks. Nunito is self-hosted (assets/fonts). assets/site.js adds the button burst, light parallax, the phone sticky bar and the sponsor-card rotation, and respects reduced motion. Google Analytics 4 is off unless a measurement ID is set at build time.

## Pages
- / : home (generated)
- /worlds/ : all 17 areas, holiday levels, bug files (generated)
- /cats/ : Cat-Dex hub for all 26 cats, with filters (generated)
- /cats/<slug>/ : one page per cat (generated)
- /press/ : press and creator kit (generated)
- /advertise/ : sponsorship options (generated)
- /blog/ : article index (generated from content/blog)
- /blog/<slug>/ : one page per Markdown post
- /blog/rss.xml, /sitemap.xml, /robots.txt, /llms.txt : generated with the blog
- /privacy/ and /support/ (plus privacy.html, support.html): text lives in privacy() and support() in tools/build.py. Keep it in step with the app's real data practices.
- style.css : shared styles. It is linked as style.css?v=N. Bump CSS_VERSION in tools/build.py when the CSS changes.

## Build
    python3 tools/crops.py /workspace/clappycat-assets   # close-ups (cats, steps) cut from the full-size 1290x2796 screenshots
    python3 tools/og.py                                   # 1200x630 share image from real screenshots
    python3 tools/build.py                                # writes the pages, blog, sitemap, robots.txt and llms.txt

tools/build.py holds everything in one place: the launch switch, the area, cat, bug and holiday lists, the counts (computed from the lists), and all copy. Cat-Dex and worlds pages read those lists only; do not add stats that are not already in the lists or the support copy. tools/blog.py reads content/blog/*.md.

## Publishing a blog post
Add a Markdown file in content/blog/ with the front matter shown in content/blog/README.md, then run `python3 tools/build.py`. The script regenerates the blog index, the article page, RSS, the sitemap and llms.txt. Commit the Markdown source and the generated files.

## Launch switch
Set APP_STORE_URL and APP_STORE_ID at the top of tools/build.py and rerun. Every primary button then reads "Play Clappy Cat" or "Play now" and links to the App Store, the signup form is removed, and the Smart App Banner tag is added. Until then, buttons read "Get launch notification" and jump to the signup form (#notify).

The signup form has no backend. It opens the visitor's own email app with a ready-made note to SIGNUP_EMAIL. The address is in the form's mailto: action but is never shown as text. To use a real list service later, replace signup() in tools/build.py.

## Sponsors
content/sponsors.py is the card list for the strip under the page (blog pages included, never in the hero). Order is the rotation order. Set `"active": False` to park a card, or add a `paid`, `adswap`, or `cat-brand` entry and rerun the build. House cards currently point at Nappy Cat and Phi Bloom on the App Store, plus an open spot that links to /advertise. Bookings go to support@minimalstylepublishing.com.

## Analytics
Leave `GA_MEASUREMENT_ID` empty in tools/build.py and the pages include no gtag snippet. To turn Google Analytics 4 on, either set that constant to a `G-` measurement ID or export `GA_MEASUREMENT_ID` when you run the build (the environment variable wins). Anything that is not a `G-` id is ignored. The privacy page states whether this build loads analytics.

## Images (assets/)
Screenshots are portrait JPGs about 720 px wide, named as in website brief v1.01 (clappy-cat-01-garden.jpg ... clappy-cat-21-nutcracker-ballroom.jpg). Each also has a .webp copy, which the pages use; the JPGs are kept for press downloads. Regenerate the WebP when a JPG changes. The site shows a screenshot only if its file exists. Nothing empty is ever shown. To add one, drop the file in assets/ (and the full-size original in /workspace/clappycat-assets/), rerun the build and commit.

Optional slots that switch on automatically when the file is added:
- assets/hero.mp4 : hero gameplay loop (portrait, muted, 10 to 20 s, under 3 MB). It replaces the screenshot reel.
- assets/gameplay.mp4 : short clip under "One tap. A whole lot of trouble."
- assets/bugs/<bug-name>.webp : bug sprites for the bug cards (bee, firefly, grasshopper, horsefly, spider, jellyfish, cheshire-moth, jigsaw-bug)
- assets/crops/cat-<name>.webp : cat portraits (12 exist, cut from the cat selection screenshot). Lucky Cat, Astro Cat, the other standard cats and all holiday cats need a portrait or a second cat-screen screenshot.
- assets/clappy-cat-storybook.jpg : a Storybook screenshot for the featured worlds gallery.

## app-ads.txt
Live at the root and not generated: google.com, pub-6975433244908534, DIRECT, f08c47fec0942fa0. Do not change it.

## Content rules
Facts come from website brief v1.01 (game build of 15 December 2026); counts live in the lists at the top of tools/build.py. Game, press, and blog copy stays on Clappy Cat. content/sponsors.py is the one place other Minimal Style games and partner cards are named. No in-app purchase prices. No invented reviews, ratings or stats. The privacy policy matches the App Store privacy answers.
