"""Find and download FREE-LICENSED photos (with the credit we must show) from Wikimedia Commons AND Openverse
(openverse.org: millions of Creative Commons photos from Flickr and other sites).

Usage:
  python bot/photos.py search "Air Canada A220"            # list candidates from both, with licence + author
  python bot/photos.py get "File:Some photo.jpg" OUT.jpg   # Commons: download (1600px) and print credit JSON
  python bot/photos.py get "openverse:<id>" OUT.jpg        # Openverse: download and print credit JSON

Only licences that allow reuse with credit are accepted: CC0 / Public domain / CC BY / CC BY-SA.
NC (non-commercial) and ND (no-derivatives) licences, "fair use" and unknown licences are rejected.
Never use photos copied from Instagram pages or news websites: they belong to their photographers.
"""
import html, json, os, re, sys, urllib.parse, urllib.request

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
            wait = min(int(wait) if wait.isdigit() else 15 * 2 ** i, 60)  # never wait hours: give up instead
            if e.headers.get("Retry-After", "").isdigit() and int(e.headers["Retry-After"]) > 300:
                raise SystemExit(f"Wikimedia rate limit (asks to wait {e.headers['Retry-After']}s): search Openverse only, "
                                 "or use the photo you already have")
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


OV = "https://api.openverse.org/v1/images/"
OV_LIC = {"by": "CC BY", "by-sa": "CC BY-SA", "cc0": "CC0", "pdm": "Public domain"}


def _ov(d):
    lic = OV_LIC.get(d.get("license", ""), "")
    lic = (lic + " " + d.get("license_version", "")).strip() if lic.startswith("CC BY") else lic
    prov = d.get("source") or d.get("provider") or "Openverse"
    return {"title": "openverse:" + d["id"], "width": d.get("width"), "height": d.get("height"), "licence": lic,
            "ok": bool(lic), "artist": (d.get("creator") or "Unknown author")[:80], "restrictions": "",
            "page": d.get("foreign_landing_url") or "", "url": d.get("url"), "site": prov}


def ov_search(q, n=12):
    url = OV + "?" + urllib.parse.urlencode({"q": q, "license": ",".join(OV_LIC), "page_size": str(n), "mature": "false"})
    if os.environ.get("KM_NO_OPENVERSE"):
        return []
    try:  # fail FAST: one try, short timeout (some sandboxes cannot reach Openverse at all)
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=8) as r:
            return [_ov(d) for d in json.loads(r.read()).get("results", [])]
    except Exception as e:  # Openverse down or blocked: Commons still works
        print(f"(Openverse not reachable: {e}; set KM_NO_OPENVERSE=1 to skip it)", file=sys.stderr)
        return []


def ov_get(title, out):
    d = _ov(json.loads(_read(OV + title.split(":", 1)[1] + "/", tries=3)))
    if not d["ok"]:
        raise SystemExit(f"Licence not allowed for {title}: {d['licence']!r}")
    try:  # Openverse's own image service (some photo sites refuse direct downloads)
        data = _read(OV + title.split(":", 1)[1] + "/thumb/?full_size=true&compressed=false", timeout=120, tries=3)
    except Exception:
        data = _read(d["url"], timeout=120, tries=3)
    with open(out, "wb") as f:
        f.write(data)
    site = {"flickr": "Flickr", "wikimedia": "Wikimedia Commons"}.get(d["site"], d["site"])
    res = {"file": out, "credit": f"Photo: {d['artist']} / {site} / {d['licence']}", "source": d["page"],
           "licence": d["licence"], "restrictions": ""}
    print(json.dumps(res, ensure_ascii=False))
    return res


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "search":
        q = " ".join(sys.argv[2:])
        try:
            found = search(q)
        except (SystemExit, Exception) as e:  # Wikimedia refused or slow: still show Openverse
            print(f"(Wikimedia search failed: {e})", file=sys.stderr)
            found = []
        for i, d in enumerate(found + ov_search(q)):
            flag = "OK " if d["ok"] and (d["width"] or 0) >= 1000 else "-- "  # Openverse photos are often 1024 wide: fine
            print(f"{flag}{d['title']} | {d['width']}x{d['height']} | {d['licence']} | {d['artist']}"
                  + (f" | restrictions: {d['restrictions']}" if d["restrictions"] else ""))
    elif len(sys.argv) == 4 and sys.argv[1] == "get":
        (ov_get if sys.argv[2].startswith("openverse:") else get)(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
