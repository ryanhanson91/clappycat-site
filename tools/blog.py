#!/usr/bin/env python3
"""Build the Clappy Cat blog and the SEO / AI-search files.

Reads Markdown posts from content/blog/*.md and writes:
  blog/index.html, blog/<slug>/index.html, blog/rss.xml,
  sitemap.xml, robots.txt, llms.txt

Run from the repo root:
  python3 tools/blog.py
  python3 tools/build.py    # rebuilds the rest of the site, then this script
"""
from __future__ import print_function

import datetime
import html
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build as site  # noqa: E402  (build.main is guarded)

POSTS_DIR = os.path.join(ROOT, "content", "blog")
BLOG_DIR = os.path.join(ROOT, "blog")
SITE = site.SITE
STUDIO = site.STUDIO
AUTHOR_DEFAULT = "Minimal Style Publishing"
WORDS_PER_MINUTE = 200

E = site.E


def parse_front_matter(text):
    if not text.startswith("---"):
        raise ValueError("Post must start with YAML front matter")
    end = text.find("\n---", 3)
    if end < 0:
        raise ValueError("Front matter is not closed")
    raw = text[3:end].strip("\n")
    body = text[end + 4:].lstrip("\n")
    meta = {}
    faq = []
    current_faq = None
    in_faq = False
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.startswith("faq:"):
            in_faq = True
            continue
        if in_faq:
            m = re.match(r"\s*-\s*q:\s*(.*)$", line)
            if m:
                if current_faq:
                    faq.append(current_faq)
                current_faq = {"q": unquote(m.group(1)), "a": ""}
                continue
            m = re.match(r"\s+a:\s*(.*)$", line)
            if m and current_faq is not None:
                current_faq["a"] = unquote(m.group(1))
                continue
            if not line.startswith(" ") and not line.startswith("\t"):
                in_faq = False
            else:
                continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = unquote(val.strip())
    if current_faq:
        faq.append(current_faq)
    if faq:
        meta["faq"] = faq
    return meta, body


def unquote(val):
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
        return val[1:-1]
    return val


def inline_md(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" loading="lazy" decoding="async">', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def md_to_html(src):
    lines = src.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    para = []

    def flush_para():
        if para:
            out.append("<p>%s</p>" % inline_md(" ".join(para)))
            para[:] = []

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush_para()
            i += 1
            continue
        if line.startswith("### "):
            flush_para()
            out.append("<h3>%s</h3>" % inline_md(line[4:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            flush_para()
            out.append("<h2>%s</h2>" % inline_md(line[3:].strip()))
            i += 1
            continue
        if line.startswith("# "):
            flush_para()
            out.append("<h1>%s</h1>" % inline_md(line[2:].strip()))
            i += 1
            continue
        if re.match(r"^---+$", line.strip()):
            flush_para()
            out.append("<hr>")
            i += 1
            continue
        if line.startswith("> "):
            flush_para()
            quote = []
            while i < len(lines) and lines[i].startswith("> "):
                quote.append(lines[i][2:])
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % inline_md(" ".join(quote)))
            continue
        if re.match(r"^[-*] ", line):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i]):
                items.append("<li>%s</li>" % inline_md(lines[i][2:].strip()))
                i += 1
            out.append("<ul>%s</ul>" % "".join(items))
            continue
        if re.match(r"^\d+\. ", line):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append("<li>%s</li>" % inline_md(re.sub(r"^\d+\. ", "", lines[i]).strip()))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue
        para.append(line.strip())
        i += 1
    flush_para()
    return "\n".join(out)


def word_count(text):
    plain = re.sub(r"[#>*`\[\]\(\)!_-]", " ", text)
    return len(re.findall(r"[A-Za-z0-9']+", plain))


def reading_minutes(text):
    return max(1, int(round(word_count(text) / float(WORDS_PER_MINUTE))) or 1)


def parse_date(s):
    return datetime.datetime.strptime(s, "%Y-%m-%d").date()


def fmt_date(d):
    return d.strftime("%B %-d, %Y") if os.name != "nt" else d.strftime("%B %d, %Y").replace(" 0", " ")


def rfc822(d):
    dt = datetime.datetime(d.year, d.month, d.day, 9, 0, 0)
    return dt.strftime("%a, %d %b %Y %H:%M:%S +0000")


def iso_date(d):
    return d.isoformat()


def load_posts():
    posts = []
    if not os.path.isdir(POSTS_DIR):
        return posts
    for name in sorted(os.listdir(POSTS_DIR)):
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        path = os.path.join(POSTS_DIR, name)
        with open(path, encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read())
        slug = meta.get("slug") or os.path.splitext(name)[0]
        if not re.match(r"^[a-z0-9-]+$", slug):
            raise ValueError("Bad slug in %s: %s" % (name, slug))
        date = parse_date(meta["date"])
        html_body = md_to_html(body)
        posts.append({
            "file": name,
            "title": meta["title"],
            "seo_title": meta.get("seo_title") or meta["title"],
            "slug": slug,
            "date": date,
            "description": meta.get("description") or meta["title"],
            "author": meta.get("author") or AUTHOR_DEFAULT,
            "image": meta.get("image") or "og-image.jpg",
            "image_alt": meta.get("image_alt") or meta["title"],
            "image_focus": meta.get("image_focus") or "50% 42%",
            "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
            "faq": meta.get("faq") or [],
            "picks": str(meta.get("picks") or "").strip().lower() in ("true", "yes", "1"),
            "body_md": body,
            "html": html_body,
            "minutes": reading_minutes(body),
            "path": "/blog/%s/" % slug,
            "url": SITE + "/blog/%s/" % slug,
        })
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


MUST_LINK_POSTS = (
    "clappy-cat-christmas-levels-santa-claws",
    "why-we-built-a-one-tap-offline-arcade-game",
)

def related_for(post, posts, n=3):
    others = [p for p in posts if p["slug"] != post["slug"]]
    scored = []
    tags = set(post["tags"])
    for p in others:
        scored.append((len(tags.intersection(p["tags"])), p["date"], p))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    related = [p for _, _, p in scored[:n]]
    have = set(p["slug"] for p in related)
    by_slug = {p["slug"]: p for p in posts}
    for slug in MUST_LINK_POSTS:
        if slug == post["slug"] or slug in have or slug not in by_slug:
            continue
        related.append(by_slug[slug])
        have.add(slug)
    return related


def card_img(post, featured=False):
    sizes = "(min-width: 800px) 280px, 72vw" if featured else "(min-width: 800px) 46vw, 92vw"
    src = post["image"] if site.display_file(post["image"]) else "og-image.jpg"
    tag = site.img(src, post["image_alt"], "post-card-img", eager=featured, sizes=sizes)
    if not tag or featured:
        return tag
    return tag.replace("<img ", '<img style="object-position:%s" ' % E(post["image_focus"]), 1)


def image_src(filename):
    shown = site.display_file(filename)
    if shown:
        return "/assets/" + shown
    if site.has(filename):
        return "/assets/" + filename
    if site.has("og-image.jpg"):
        return "/assets/og-image.jpg"
    return "/assets/" + filename


def image_abs(filename):
    src = image_src(filename)
    return SITE + src


def cta_cards():
    return '''<aside class="cta-cards" aria-label="Play Clappy Cat">
  <a class="cta-card" href="%s">
    <p class="kicker">App Store</p>
    <h2>Play Clappy Cat</h2>
    <p>Free one-tap arcade for iPhone. %s levels, 26 cats, and play that works offline.</p>
    <span class="btn">Play Clappy Cat</span>
  </a>
  <a class="cta-card cta-card-press" href="/press/">
    <p class="kicker">Press kit</p>
    <h2>Facts and screenshots</h2>
    <p>The fact sheet, descriptions, colours and screenshots for writers and creators.</p>
    <span class="btn btn-ghost">Open the press kit</span>
  </a>
</aside>
''' % (E(site.APP_STORE_URL), site.LISTING_LEVELS)


def lover_callout():
    """One horizontal card. Internal link only; the shops live on /cozy-cat-picks/."""
    return '''<aside class="lover-callout" aria-label="For cat lovers">
  <a href="/cozy-cat-picks/">
    <p class="kicker">For cat lovers</p>
    <p class="lover-title">Cozy things for the cat at home</p>
    <p class="lover-blurb">A sunny perch, fresh water, and a few gifts. Some links on that page are affiliate links.</p>
    <span class="textlink">See the picks</span>
  </a>
</aside>
'''


def faq_html(faq):
    if not faq:
        return ""
    items = "".join("<details><summary>%s</summary><p>%s</p></details>" % (E(item["q"]), E(item["a"])) for item in faq)
    return '<section class="article-faq" id="faq"><h2>Questions</h2><div class="faq">%s</div></section>\n' % items


def post_schema(post):
    graph = [
        {
            "@type": "BlogPosting",
            "@id": post["url"] + "#article",
            "headline": post["title"],
            "description": post["description"],
            "datePublished": iso_date(post["date"]),
            "dateModified": iso_date(post["date"]),
            "author": {"@type": "Organization", "name": post["author"], "url": site.STUDIO_URL, "@id": site.STUDIO_URL + "/#organization"},
            "publisher": site.publisher_node(logo=True),
            "image": image_abs(post["image"]),
            "mainEntityOfPage": post["url"],
            "url": post["url"],
            "inLanguage": "en",
            "keywords": ", ".join(post["tags"]),
            "wordCount": word_count(post["body_md"]),
            "timeRequired": "PT%dM" % post["minutes"],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Clappy Cat", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
                {"@type": "ListItem", "position": 3, "name": post["title"], "item": post["url"]},
            ],
        },
    ]
    if post["faq"]:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": item["q"], "acceptedAnswer": {"@type": "Answer", "text": item["a"]}}
                for item in post["faq"]
            ],
        })
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def blog_index_schema(posts):
    graph = [
        site.publisher_node(),
        site.game_schema_node(),
        site.website_node(),
        {
            "@type": "Blog",
            "@id": SITE + "/blog/#blog",
            "name": "Clappy Cat Blog",
            "url": SITE + "/blog/",
            "description": "Guides, offline play notes and studio posts about Clappy Cat, the one-tap iPhone arcade game.",
            "publisher": {"@id": site.STUDIO_URL + "/#organization"},
            "isPartOf": {"@id": SITE + "/#website"},
            "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": p["url"], "datePublished": iso_date(p["date"])} for p in posts],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Clappy Cat", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def extra_head(schema, og_type="website", published=None, image=None, image_alt=None):
    bits = [
        '  <script type="application/ld+json">%s</script>\n' % schema,
    ]
    if published:
        bits.append('  <meta property="article:published_time" content="%s">\n' % iso_date(published))
        bits.append('  <meta property="article:author" content="%s">\n' % E(STUDIO))
    return "".join(bits), og_type, image, image_alt


def render_index(posts):
    cards = []
    for i, p in enumerate(posts):
        featured = " featured" if i == 0 else ""
        cards.append(
            '<li class="post-card%s"><a href="%s">%s<div class="post-card-body">'
            '<p class="post-meta"><time datetime="%s">%s</time> · %d min read · %s</p>'
            "<h2>%s</h2><p>%s</p><span class=\"textlink\">Read the article</span>"
            "</div></a></li>"
            % (
                featured,
                E(p["path"]),
                card_img(p, featured=(i == 0)),
                iso_date(p["date"]),
                E(fmt_date(p["date"])),
                p["minutes"],
                E(p["author"]),
                E(p["title"]),
                E(p["description"]),
            )
        )
    extra, og_type, image, image_alt = extra_head(blog_index_schema(posts))
    title = "Blog: Clappy Cat guides, offline play and studio notes"
    desc = "Guides and notes from Minimal Style Publishing about Clappy Cat: offline one-tap play, %d levels, 26 cats and 177 bugs." % site.LISTING_LEVELS
    return (
        site.head(title, desc, "/blog/", extra, og_type=og_type, image=image, image_alt=image_alt)
        + '<body class="blog">\n'
        + site.header()
        + '''<main>
<section class="sec night page-hero blog-hero"><div class="wrap">
  <p class="kicker"><a href="/">Clappy Cat</a> / Blog</p>
  <h1>Notes from the trail.</h1>
  <p class="big">Guides, offline play, and why the cat only needs one tap.</p>
  <p>Written by Minimal Style Publishing. Facts match Clappy Cat %s on the App Store: %d levels, %d areas, 26 cats and 177 bugs.</p>
</div></section>
<section class="sec dark"><div class="wrap">
  <ul class="post-list">%s</ul>
</div></section>
''' % (site.APP_VERSION, site.LISTING_LEVELS, site.LISTING_AREAS, "".join(cards))
        + cta_cards()
        + "</main>\n"
        + site.sticky()
        + site.footer()
        + "</body>\n</html>\n"
    )


def render_post(post, posts):
    related = related_for(post, posts)
    rel = "".join(
        '<li class="post-card"><a href="%s"><div class="post-card-body">'
        '<p class="post-meta"><time datetime="%s">%s</time> · %d min read</p>'
        "<h3>%s</h3><p>%s</p></div></a></li>"
        % (E(p["path"]), iso_date(p["date"]), E(fmt_date(p["date"])), p["minutes"], E(p["title"]), E(p["description"]))
        for p in related
    )
    hero = site.img(post["image"], post["image_alt"], "article-hero-img", eager=True, sizes="(min-width: 900px) 280px, 72vw")
    extra, og_type, image, image_alt = extra_head(
        post_schema(post), og_type="article", published=post["date"], image=post["image"], image_alt=post["image_alt"]
    )
    related_html = '''<section class="sec dark related"><div class="wrap">
  <h2>Related articles</h2>
  <ul class="post-list related-list">%s</ul>
  <p class="more"><a class="textlink" href="/blog/">All blog posts</a></p>
</div></section>
''' % rel
    # App Store cards stay ahead of the one affiliate callout. Other posts keep
    # the older order: related articles, then the download cards.
    if post.get("picks"):
        tail = cta_cards() + lover_callout() + related_html
    else:
        tail = related_html + cta_cards()
    return (
        site.head(post["seo_title"], post["description"], post["path"], extra, og_type=og_type, image=image, image_alt=image_alt)
        + '<body class="blog article">\n'
        + site.header()
        + '''<main>
<article class="article-page">
  <header class="sec night page-hero article-hero"><div class="wrap narrow">
    <p class="kicker"><a href="/">Clappy Cat</a> / <a href="/blog/">Blog</a></p>
    <h1>%s</h1>
    <p class="post-meta"><time datetime="%s">%s</time> · %d min read · %s</p>
    <p class="big">%s</p>
  </div>
  %s
  </header>
  <div class="wrap narrow">
    <div class="article-body content">
      %s
    </div>
    %s
  </div>
</article>
%s'''
        % (
            E(post["title"]),
            iso_date(post["date"]),
            E(fmt_date(post["date"])),
            post["minutes"],
            E(post["author"]),
            E(post["description"]),
            ('<div class="wrap article-hero-media">%s</div>' % hero) if hero else "",
            post["html"],
            faq_html(post["faq"]),
            tail,
        )
        + "\n</main>\n"
        + site.sticky()
        + site.footer()
        + "</body>\n</html>\n"
    )


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", path, len(content))


def render_rss(posts):
    items = []
    for p in posts:
        items.append(
            """    <item>
      <title>%s</title>
      <link>%s</link>
      <guid isPermaLink="true">%s</guid>
      <pubDate>%s</pubDate>
      <description>%s</description>
      <author>support@clappycat.com (%s)</author>
    </item>"""
            % (E(p["title"]), p["url"], p["url"], rfc822(p["date"]), E(p["description"]), E(p["author"]))
        )
    latest = rfc822(posts[0]["date"]) if posts else rfc822(datetime.date.today())
    return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Clappy Cat Blog</title>
    <link>%s/blog/</link>
    <description>Guides and studio notes about Clappy Cat, the one-tap offline arcade game for iPhone.</description>
    <language>en-us</language>
    <lastBuildDate>%s</lastBuildDate>
    <atom:link href="%s/blog/rss.xml" rel="self" type="application/rss+xml"/>
%s
  </channel>
</rss>
""" % (SITE, latest, SITE, "\n".join(items))


SITE_PAGES = [
    ("/", "1.0", "weekly"),
    ("/worlds/", "0.8", "monthly"),
    ("/cats/", "0.8", "monthly"),
    ("/press/", "0.7", "monthly"),
    ("/advertise/", "0.6", "monthly"),
    ("/cozy-cat-picks/", "0.5", "monthly"),
    ("/support/", "0.5", "monthly"),
    ("/privacy/", "0.4", "yearly"),
    ("/blog/", "0.9", "weekly"),
]


def render_sitemap(posts):
    urls = []
    today = datetime.date.today().isoformat()
    for path, pri, freq in SITE_PAGES:
        urls.append(
            "  <url><loc>%s%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>"
            % (SITE, path, today, freq, pri)
        )
    for name, _power, _season in site.CATS:
        urls.append(
            "  <url><loc>%s/cats/%s/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>"
            % (SITE, site.slug(name), today)
        )
    for p in posts:
        urls.append(
            "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>"
            % (p["url"], iso_date(p["date"]))
        )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % "\n".join(urls)


def render_robots():
    agents = [
        "*",
        "Googlebot",
        "Bingbot",
        "DuckDuckBot",
        "Applebot",
        "GPTBot",
        "ChatGPT-User",
        "OAI-SearchBot",
        "Google-Extended",
        "anthropic-ai",
        "ClaudeBot",
        "Claude-User",
        "PerplexityBot",
        "Applebot-Extended",
        "Bytespider",
        "CCBot",
        "meta-externalagent",
        "Amazonbot",
    ]
    blocks = []
    for a in agents:
        blocks.append("User-agent: %s\nAllow: /\n" % a)
    return (
        "# clappycat.com — search engines and AI crawlers are welcome.\n"
        + "\n".join(blocks)
        + "\nSitemap: %s/sitemap.xml\n" % SITE
    )


def render_llms(posts):
    post_lines = "\n".join("- [%s](%s): %s" % (p["title"], p["url"], p["description"]) for p in posts)
    areas = ", ".join("%s (%d)" % (n, lv) for n, lv, _ in site.AREAS)
    cats = ", ".join(n for n, _, _ in site.CATS)
    holidays = ", ".join("%s (%d)" % (h, n) for h, n in site.HOLIDAYS)
    return """# Clappy Cat

> Clappy Cat is a free one-tap timing arcade game for iPhone, published by Minimal Style Publishing. Tap to jump. Clap the bug. The official site is https://clappycat.com/.

Clappy Cat %s is available on the App Store: %s
Press kit: https://clappycat.com/press/
Support: https://clappycat.com/support/
Privacy: https://clappycat.com/privacy/
Studio: %s
Contact: support@clappycat.com

## Facts (current build)

- Name: Clappy Cat
- Version: %s
- Tagline: No nap. No mercy. Also: Easy to learn. Rude to master.
- Publisher: Minimal Style Publishing (%s)
- Platform: iPhone (designed for iPhone; iOS 16.4 or later)
- Price: Free to play, with optional one-time purchases. No subscriptions. Nothing random is sold.
- Starting coins: every new player starts with 5,000 bonus coins automatically on install. No code is needed.
- Genre: Casual arcade, one-tap timing
- Story mode: %d levels across %d areas
- Holiday levels: %d across %d holidays, in season only
- Cats: %d (%d standard, %d holiday), each with a power
- Bugs: %d kinds, and almost every level brings a new one
- Music: more than %s original tunes, with a jukebox
- Difficulty: five settings, from Easy to IMPOSSIBLE
- Modes: Story on a scrolling map; Classic, one endless run
- Offline: yes, you can play anywhere without a connection
- Stars: 50 claps in one run opens the next level; 100 is two stars; 150 is three
- Lives: three, unless a cat power changes that
- Ads: video ads play only when you tap for a boost. A small banner can show on menus and during Classic and Story runs, never during a comic. One purchase removes every ad.
- Do not invent ratings, review counts, or prices. Counts can grow; prefer the press kit for the latest sheet.

## Areas

The App Store listing for %s says %d levels across %d areas. This site names these %d areas:

%s

## Holiday levels

%s

Haunted runs all October. Christmas runs from December 1 to January 1. Holiday cats are free to play during their holiday.

## Cats

%s

## How to play

The cat walks by himself. A tap makes him jump. He claps any bug that meets his paws. A jump that claps nothing ends in a stumble. Miss on the way up and a second tap on the way down claps at once. Jellyfish must never be clapped.

## Key pages

- [Home](https://clappycat.com/): game overview, how to play, worlds, cats, FAQ
- [Worlds](https://clappycat.com/worlds/): %d areas on the App Store listing, holiday levels, bug files, and the named area guide
- [Cats](https://clappycat.com/cats/): Cat-Dex for all %d cats and powers, with one page per cat
- [Press kit](https://clappycat.com/press/): fact sheet, descriptions, colours, screenshots
- [Advertise](https://clappycat.com/advertise/): a small sponsor card for an indie game, a free AdSwap, or a cat brand
- [Support](https://clappycat.com/support/): play help, purchases, Restore Purchases, ads, offline
- [Privacy](https://clappycat.com/privacy/): data practices
- [Blog](https://clappycat.com/blog/): guides and studio notes
- [RSS](https://clappycat.com/blog/rss.xml): blog feed

## Blog posts

%s

## Minimal Style Publishing

Clappy Cat is published by Minimal Style Publishing. Related sites from the same studio:

- [Minimal Style Publishing](%s): publisher site for the studio's iPhone games and apps
- [MSP Web Arcade](%s): browser games from Minimal Style Publishing
- [Tally for Cal'ies](%s): calorie counter from the same studio

## Optional

- [App Store](%s)
- [llms.txt](https://clappycat.com/llms.txt)
""" % (
        site.APP_VERSION,
        site.APP_STORE_URL,
        site.STUDIO_URL,
        site.APP_VERSION,
        site.STUDIO_URL,
        site.LISTING_LEVELS,
        site.LISTING_AREAS,
        site.N_HOLIDAY,
        site.N_HOLIDAYS,
        site.N_CATS,
        site.N_CATS_STD,
        site.N_CATS_HOL,
        site.N_BUGS,
        site.N_TUNES,
        site.APP_VERSION,
        site.LISTING_LEVELS,
        site.LISTING_AREAS,
        site.N_AREAS,
        areas,
        holidays,
        cats,
        site.LISTING_AREAS,
        site.N_CATS,
        post_lines,
        site.STUDIO_URL,
        site.WEB_ARCADE_URL,
        site.TALLY_URL,
        site.APP_STORE_URL,
    )


def clean_old_posts(posts):
    keep = set(p["slug"] for p in posts)
    if not os.path.isdir(BLOG_DIR):
        return
    for name in os.listdir(BLOG_DIR):
        path = os.path.join(BLOG_DIR, name)
        if os.path.isdir(path) and name not in keep:
            shutil.rmtree(path)
            print("removed stale", "blog/" + name)


def main():
    posts = load_posts()
    if not posts:
        raise SystemExit("No posts found in content/blog")
    os.makedirs(BLOG_DIR, exist_ok=True)
    clean_old_posts(posts)
    write("blog/index.html", render_index(posts))
    for p in posts:
        write("blog/%s/index.html" % p["slug"], render_post(p, posts))
    write("blog/rss.xml", render_rss(posts))
    write("sitemap.xml", render_sitemap(posts))
    write("robots.txt", render_robots())
    write("llms.txt", render_llms(posts))


if __name__ == "__main__":
    main()
