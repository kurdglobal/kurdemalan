"""Many photo candidates in ONE command and on ONE sheet, instead of one call per photo (2026-12-31).

    python bot/pics.py a1=https://news.site/article a2=https://site/photo.jpg b1=https://...        # up to 24 at once

A page link gives the page's main photo (og:image); a picture link gives the picture. Saves /tmp/pics/<name>.jpg and one numbered sheet
/tmp/pics/sheet.jpg: look at the sheet once, then copy the chosen ones into <folder>/photos/. The credit is printed («Photo: site»).
Wikimedia Commons: bot/photos.py. Never links from Instagram, Facebook or TikTok.
"""
import concurrent.futures as cf, html, io, pathlib, re, sys, tempfile, urllib.parse, urllib.request
from PIL import Image, ImageDraw

OUT = pathlib.Path(tempfile.gettempdir()) / "pics" if sys.platform == "win32" else pathlib.Path("/tmp/pics")
NO = ("instagram.com", "facebook.com", "fbcdn.net", "tiktok.com", "cdninstagram.com")


def get(u):
    if u.split(":")[0] not in ("http", "https") or any((urllib.parse.urlsplit(u).hostname or "").endswith(n) for n in NO):
        raise ValueError("this address is not allowed")
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
        return r.read(20_000_000), r.headers.get_content_type()


def one(arg):
    name, u = arg.split("=", 1); name = re.sub(r"[^\w-]", "", name); site = urllib.parse.urlsplit(u).hostname.removeprefix("www.")
    try:
        data, kind = get(u)
        if kind == "text/html":
            t = data.decode("utf-8", "replace")
            tag = next((m for m in re.findall(r"<meta[^>]+>", t) if re.search(r"""["'](og:image|og:image:url|twitter:image)["']""", m) and "content=" in m), None)
            src = re.search(r"""content=["']([^"']+)""", tag).group(1) if tag else None
            if not src:
                return name, None, f"{site}: no main photo on the page"
            data, _ = get(urllib.parse.urljoin(u, html.unescape(src)))
        im = Image.open(io.BytesIO(data)).convert("RGB"); im.save(OUT / f"{name}.jpg", quality=93)
        return name, im, f"{im.width}x{im.height}  Photo: {site}" + ("   SMALL" if im.width < 900 else "")
    except Exception as e:
        return name, None, f"{site}: {type(e).__name__} {str(e)[:80]}"


def main():
    args = [a for a in sys.argv[1:] if "=" in a][:24]
    if not args:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, args))
    for n, _, note in res:
        print(f"{n}: {note}")
    ok = [(n, i) for n, i, _ in res if i]
    if not ok:
        raise SystemExit("no photo")
    W, H, C = 400, 300, min(4, len(ok)); sheet = Image.new("RGB", (W * C, H * -(-len(ok) // C)), "white"); d = ImageDraw.Draw(sheet)
    for k, (n, i) in enumerate(ok):
        x, y = W * (k % C), H * (k // C); i.thumbnail((W - 6, H - 6)); sheet.paste(i, (x, y)); d.rectangle((x, y, x + 60, y + 18), fill="black"); d.text((x + 4, y + 4), n, fill="white")
    sheet.save(OUT / "sheet.jpg", quality=85); print("LOOK AT:", OUT / "sheet.jpg")


if __name__ == "__main__":
    main()
