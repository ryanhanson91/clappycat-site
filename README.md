# clappycat.com

Static site on GitHub Pages (branch main, root, custom domain via CNAME, .nojekyll). Plain HTML and CSS, about 20 lines of inline JS for the signup form. No frameworks. Nunito is self-hosted (assets/fonts). assets/site.js adds the button burst, light parallax, the phone sticky bar and the sponsor-card rotation, and respects reduced motion. Google Analytics 4 is off unless a measurement ID is set at build time.

## Pages
- / : home (generated)
- /worlds/ : named areas, holiday levels, bug files (generated). Public totals follow the App Store 1.3.0 listing.
- /cats/ : Cat-Dex hub for all 26 cats, with filters (generated)
- /cats/<slug>/ : one page per cat (generated)
- /press/ : press and creator kit (generated)
- /advertise/ : sponsorship options (generated)
- /cozy-cat-picks/ : six cozy cat finds, affiliate links labeled (generated from content/cat_picks.py). Linked from the footer and from a blog post with `picks: true`, never from the top navigation.
- Footer studio links: Minimal Style Publishing (`https://minimalstylepublishing.com`), MSP Web Arcade (`https://webgames.minimalstylepublishing.com`), and Tally for Cal'ies (`https://tallyforcalies.com`). The same URLs are listed in llms.txt and in the JSON-LD relatedLink fields. Do not link Tally's App Store listing while that app is still waiting for review.
- /blog/ : article index (generated from content/blog)
- /blog/<slug>/ : one page per Markdown post
- /blog/rss.xml, /sitemap.xml, /robots.txt, /llms.txt : generated with the blog
- /privacy/ and /support/: text lives in privacy() and support() in tools/build.py. Keep it in step with the app's real data practices. GitHub Pages redirects /privacy and /support to the trailing-slash URLs.
- /404.html: branded not-found page, generated with the rest of the site.
- /site.webmanifest: name, colours and icons, linked from every page head.
- style.css : shared styles. It is linked as style.css?v=N. Bump CSS_VERSION in tools/build.py when the CSS changes.

## Build
    python3 tools/shots.py                                # WebP copies of the 1290x2796 gameplay PNGs
    python3 tools/crops.py /workspace/clappycat-assets   # optional: step close-ups, only if the older 1290x2796 sources are on disk
    python3 tools/og.py                                   # 1200x630 share image from real screenshots
    python3 tools/build.py                                # writes the pages, blog, sitemap, robots.txt and llms.txt

tools/build.py holds everything in one place: the launch switch, the area, cat, bug and holiday lists, the counts (computed from the lists), and most copy. Unique Cat-Dex page copy lives in content/cat_guides.py. Cat-Dex and worlds pages read those lists only; do not add stats that are not already in the lists or the support copy. tools/blog.py reads content/blog/*.md.

## Publishing a blog post
Add a Markdown file in content/blog/ with the front matter shown in content/blog/README.md, then run `python3 tools/build.py`. The script regenerates the blog index, the article page, RSS, the sitemap and llms.txt. Commit the Markdown source and the generated files.

## Launch switch
Set APP_STORE_URL and APP_STORE_ID at the top of tools/build.py and rerun. Every primary button then reads "Play Clappy Cat" or "Play now" and links to the App Store, the signup form is removed, and the Smart App Banner tag is added. Until then, buttons read "Get launch notification" and jump to the signup form (#notify).

The signup form has no backend. It opens the visitor's own email app with a ready-made note to SIGNUP_EMAIL. The address is in the form's mailto: action but is never shown as text. To use a real list service later, replace signup() in tools/build.py.

## Cozy cat picks
content/cat_picks.py is the card list for /cozy-cat-picks/. Swap `href` when an affiliate tracking link is approved, then rerun the build. The disclosure above the grid lives in that same file. `ADSLY_BADGE_HTML` at the top of tools/build.py stays empty until Adsly sends the "Featured on Adsly" snippet. Paste that HTML, rebuild, and it shows in the footer.

## Sponsors
content/sponsors.py is the card list for the strip under the page (blog pages included, never in the hero). Order is the rotation order. Set `"active": False` to park a card, or add a `paid`, `adswap`, or `cat-brand` entry and rerun the build. House cards currently point at Nappy Cat and Phi Bloom on the App Store, plus an open spot that links to /advertise. Bookings go to support@minimalstylepublishing.com.

## Analytics
Leave `GA_MEASUREMENT_ID` empty in tools/build.py and the pages include no gtag snippet. To turn Google Analytics 4 on, either set that constant to a `G-` measurement ID or export `GA_MEASUREMENT_ID` when you run the build (the environment variable wins). Anything that is not a `G-` id is ignored. The privacy page states whether this build loads analytics.

## Images (assets/)
Gameplay screenshots are 1290 × 2796 PNGs from the current App Store set: clappy-cat-01-winter-santa.png, clappy-cat-02-lake-shallows.png, clappy-cat-03-night-forest-jump.png, clappy-cat-04-garden.png, clappy-cat-05-night-forest-owl.png, clappy-cat-06-duel.png, clappy-cat-07-disco.png, clappy-cat-08-ship-deck.png and clappy-cat-09-reef.png. Each PNG is the press download. tools/shots.py writes a full-size WebP the pages use, plus a 660px-wide WebP for srcset. Run it again when a PNG changes. The site shows a screenshot only if its file exists. Nothing empty is ever shown.

Menus, the level map, the cat screen, the bug card and the comics stay as portrait JPGs with a WebP copy (clappy-cat-08-title-menu.jpg through clappy-cat-13-comic-no-nap-no-mercy.jpg). The JPG is the press download.

Optional slots that switch on automatically when the file is added:
- assets/hero.mp4 : hero gameplay loop (portrait, muted, 10 to 20 s, under 3 MB). It replaces the screenshot reel.
- assets/gameplay.mp4 : short clip under "One tap. A whole lot of trouble."
- assets/bugs/<bug-name>.webp : bug sprites for the bug cards (bee, firefly, grasshopper, horsefly, spider, jellyfish, cheshire-moth, jigsaw-bug)
- assets/crops/cat-<name>.webp : cat portraits cut from the cat selection screen.

## app-ads.txt
Live at the root and not generated: google.com, pub-6975433244908534, DIRECT, f08c47fec0942fa0. Do not change it.

## Content rules
Public totals follow the App Store listing for 1.3.0 (262 levels, 30 areas, 26 cats, 177 bugs). The named area list in tools/build.py is the 17 areas this site documents. Game, press, and blog copy stays on Clappy Cat. content/sponsors.py is the one place other Minimal Style games and partner cards are named. The footer studio row is the site-wide cross-link to Minimal Style Publishing, MSP Web Arcade, and Tally for Cal'ies. No in-app purchase prices. No invented reviews, ratings or stats. The privacy policy matches the App Store privacy answers.
