"""Find and download FREE-LICENSED photos from Wikimedia Commons (with the credit we must show).

Usage:
  python bot/photos.py search "Air Canada A220"            # list candidates with licence + author
  python bot/photos.py get "File:Some photo.jpg" OUT.jpg   # download (1600px) and print credit JSON

Only licences that allow reuse with credit are accepted: CC0 / Public domain / CC BY / CC BY-SA.
NC (non-commercial) and ND (no-derivatives) licences, "fair use" and unknown licences are rejected.
Never use photos copied from Instagram pages or news websites: they belong to their photographers.
"""
import html, json, re, sys, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "KurdemalanBot/1.0 (https://github.com/kurdglobal/kurdemalan)"}


def _read(url, timeout=60, tries=7):
    """GET with polite retries: Wikimedia answers 429/503 when we ask too fast (honours Retry-After)."""
    import time, urllib.error
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == tries - 1:
                raise
            wait = e.headers.get("Retry-After", "")
            wait = int(wait) if wait.isdigit() else min(15 * 2 ** i, 120)
            print(f"(Wikimedia busy, HTTP {e.code}: waiting {wait}s)", file=sys.stderr)
            time.sleep(wait)


def _get(params):
    params = {"format": "json", **params}
    return json.loads(_read(API + "?" + urllib.parse.urlencode(params)))


def _text(v):
    return html.unescape(re.sub(r"<[^>]+>", "", v or "")).strip()


def licence_ok(name):
    n = (name or "").upper()
    if not n or "NC" in n.replace("-", " ").split() or "-NC" in n or "-ND" in n or " ND" in n:
        return False
    return n.startswith(("CC0", "PUBLIC DOMAIN", "PD", "CC BY", "CC-BY"))


def info(pages):
    out = []
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = _text(m.get("LicenseShortName", {}).get("value"))
        artist = _text(m.get("Artist", {}).get("value")) or "Unknown author"
        out.append({
            "title": pg["title"], "width": ii.get("width"), "height": ii.get("height"),
            "licence": lic, "ok": licence_ok(lic) and not m.get("NonFree"),
            "artist": artist[:80], "restrictions": _text(m.get("Restrictions", {}).get("value")),
            "page": ii.get("descriptionurl"), "url": ii.get("thumburl") or ii.get("url"),
        })
    return out


def search(q, n=12):
    r = _get({"action": "query", "generator": "search", "gsrnamespace": "6", "gsrsearch": q + " filetype:bitmap",
              "gsrlimit": str(n), "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "1600"})
    return info(r.get("query", {}).get("pages", {}).values())


def get(title, out):
    r = _get({"action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "1600"})
    d = info(r["query"]["pages"].values())[0]
    if not d["ok"]:
        raise SystemExit(f"Licence not allowed for {title}: {d['licence']!r}")
    data = _read(d["url"], timeout=120)
    with open(out, "wb") as f:
        f.write(data)
    credit = f"Photo: {d['artist']} / Wikimedia Commons / {d['licence']}"
    res = {"file": out, "credit": credit, "source": d["page"], "licence": d["licence"], "restrictions": d["restrictions"]}
    print(json.dumps(res, ensure_ascii=False))
    return res


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "search":
        for i, d in enumerate(search(" ".join(sys.argv[2:]))):
            flag = "OK " if d["ok"] and (d["width"] or 0) >= 1000 else "-- "
            print(f"{flag}{d['title']} | {d['width']}x{d['height']} | {d['licence']} | {d['artist']}"
                  + (f" | restrictions: {d['restrictions']}" if d["restrictions"] else ""))
    elif len(sys.argv) == 4 and sys.argv[1] == "get":
        get(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
