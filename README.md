# Kurdemalan Canada — news bot

Daily Sorani Kurdish news posts for Kurds in Canada, published to Instagram [@kurdemalan.ca](https://www.instagram.com/kurdemalan.ca/).

- `bot/PROMPT.md` — instructions the daily cloud task follows (sources, accuracy rules, post format)
- `bot/render.py` — renders 1080×1350 JPEG cards from `posts.json` (Playwright + bundled fonts)
- `bot/publish.py` — publishes via the Instagram API with Instagram Login ([Meta docs](https://developers.facebook.com/docs/instagram-platform/content-publishing/)); needs `IG_ACCESS_TOKEN`
- `images/YYYY-MM-DD/` — each day's published cards and `posts.json` (captions + source links)

Every post names its source and links to it.
