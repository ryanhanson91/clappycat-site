# Blog posts

Add a Markdown file in this folder, then run from the repo root:

```
python3 tools/build.py
```

That regenerates `/blog/`, each article page, `/blog/rss.xml`, `sitemap.xml`, `robots.txt` and `/llms.txt`.

Each post starts with front matter:

```
---
title: Post title
seo_title: Short title for the browser tab, about 55 to 62 characters
slug: url-slug
date: 2026-12-20
description: One-sentence summary for search and cards.
author: Minimal Style Publishing
image: clappy-cat-01-garden.webp
image_alt: Short description of the screenshot
image_focus: 50% 42%
tags: offline, guide
faq:
  - q: A question?
    a: The answer.
---
```

`slug` becomes `/blog/<slug>/`. `faq` is optional; when it is present the page also gets FAQ schema. Use real Clappy Cat facts only: 154 levels, 17 areas, 26 cats, 177 bugs. Do not name other games or apps, and do not invent ratings, reviews or prices.

`picks: true` is optional. Set it on a post about life with a cat at home. The built page then shows one "For cat lovers" card after the App Store button and the FAQ, next to Related articles. It links to `/cozy-cat-picks/`. Leave it off every other post.
