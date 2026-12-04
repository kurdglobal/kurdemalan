"""Render Kurdemalan news cards (1080x1350 JPEG) from a posts.json file.

Usage: python render.py posts.json OUT_DIR
Needs: pip install playwright && python -m playwright install chromium
Exit code 2 if any card's text overflows the image (shorten the text and re-run).
"""
import html, json, math, pathlib, sys, datetime

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE / "fonts"
PAGE = "کوردەماڵان"
MONTHS = ["کانوونی دووەم", "شوبات", "ئازار", "نیسان", "ئایار", "حوزەیران",
          "تەممووز", "ئاب", "ئەیلوول", "تشرینی یەکەم", "تشرینی دووەم", "کانوونی یەکەم"]
COLORS = {"kurdistan": "#138a43", "canada": "#c8102e", "world": "#1f5fa8", "community": "#b8860b",
          "money": "#6a3fb5", "travel": "#0e7c86", "events": "#e2662b", "jobs": "#2b7a0b",
          "food": "#c2410c", "health": "#d6336c", "housing": "#1d4ed8", "culture": "#9d174d",
          "sports": "#0369a1", "weather": "#475569"}


def kurdish_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day}ی {MONTHS[d.month - 1]}ی {d.year}"


def fu(n):
    return (FONTS / n).as_uri()


LAT = "U+0000-024F, U+2000-206F, U+20AC"
CSS = f"""
@font-face{{font-family:Head;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:Head;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
@font-face{{font-family:Body;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:Body;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
@font-face{{font-family:Logo;src:url('{fu("57_Sarchia_Kurdistan.ttf")}')}}
@font-face{{font-family:Slab;src:url('{fu("RobotoSlab-Medium.ttf")}')}}
@font-face{{font-family:SlabL;src:url('{fu("RobotoSlab-Light.ttf")}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:Body,sans-serif;direction:rtl;background:#f5f1e8;color:#15202e;display:flex;flex-direction:column}}
.hero{{flex-shrink:0;position:relative;background:#0f1f36;color:#fff;padding:52px 72px 60px;overflow:hidden}}
.hero:after{{content:'';position:absolute;left:0;right:0;bottom:0;height:12px;background:linear-gradient(90deg,#c8102e 0 33.3%,#fff 33.3% 66.6%,#138a43 66.6%)}}
.sunbg{{position:absolute;left:-150px;top:-170px;width:620px;height:620px;opacity:.06}}
.top{{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:50px;position:relative}}
.logo{{display:flex;align-items:center;gap:20px}}
.logo svg{{width:74px;height:74px}}
.logo .nm{{font-family:Logo;font-size:66px;line-height:1.1;-webkit-text-stroke:2.5px #fff;paint-order:stroke fill}}
.logo .en{{font-family:Slab;font-size:21px;letter-spacing:4px;color:#f2b705;direction:ltr;text-align:right;margin-top:4px}}
.date{{font-family:Body;font-size:34px;color:#9fb0c8;margin-top:14px}}
.tag{{display:inline-block;font-family:Head;font-size:40px;padding:8px 30px 12px;border-radius:6px;margin-bottom:26px;position:relative}}
h1{{font-family:Head;font-weight:normal;font-size:100px;line-height:1.32;position:relative}}
.main{{flex:1;min-height:0;overflow:hidden;padding:56px 72px 0;display:flex;flex-direction:column}}
ol{{list-style:none;counter-reset:n;display:flex;flex-direction:column;gap:40px}}
li,.row .lb,.note,.foot span:first-child,.date,.tag{{-webkit-text-stroke:1.6px currentColor}}
h1{{-webkit-text-stroke:2.4px currentColor}}
li{{counter-increment:n;font-weight:normal;font-size:60px;line-height:1.45;padding-right:92px;position:relative}}
li:before{{content:counter(n);position:absolute;right:0;top:14px;width:64px;height:64px;border-radius:50%;background:var(--c);color:#fff;font-family:Slab;font-size:28px;display:flex;align-items:center;justify-content:center}}
.rows{{display:flex;flex-direction:column;gap:12px}}
.row{{display:flex;align-items:center;gap:24px;background:#fff;border-radius:14px;padding:16px 30px;box-shadow:0 2px 0 rgba(15,31,54,.08);border-right:8px solid var(--c)}}
.row .lb{{flex:1;font-size:46px;line-height:1.5}}
.row .old{{font-family:SlabL;font-size:32px;color:#8a94a3;text-decoration:line-through;direction:ltr}}
.row .new{{font-family:Slab;font-size:54px;color:#0f1f36;direction:ltr;min-width:220px;text-align:left}}
.note{{font-size:40px;line-height:1.5;color:#5b6676;margin-top:16px}}
.spacer{{flex:1}}
.foot{{flex-shrink:0;display:flex;justify-content:space-between;align-items:center;margin:0 72px;padding:24px 0 40px;border-top:2px solid #ddd5c6;font-size:36px;color:#5b6676}}
.foot b{{font-family:Head;font-weight:normal;color:#15202e}}
.foot .h{{font-family:Slab;font-size:26px;letter-spacing:1px;direction:ltr;color:#8a94a3}}
/* photo layout */
.bar{{flex-shrink:0;background:#0f1f36;color:#fff;padding:26px 60px;display:flex;justify-content:space-between;align-items:center}}
.bar .logo svg{{width:58px;height:58px}}
.bar .logo .nm{{font-size:52px}}
.bar .logo .en{{font-size:17px;letter-spacing:3px}}
.bar .date{{margin-top:0;font-size:30px}}
.ph{{flex-shrink:0;position:relative;height:660px;background:#0f1f36 center/cover no-repeat;display:flex;flex-direction:column;justify-content:flex-end;padding:0 60px 40px}}
.ph:before{{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,31,54,0) 25%,rgba(15,31,54,.55) 55%,rgba(15,31,54,.95) 100%)}}
.ph .tag{{position:absolute;top:34px;right:60px;margin:0;box-shadow:0 4px 14px rgba(0,0,0,.3)}}
.ph h1{{color:#fff;font-size:84px;line-height:1.3;text-shadow:0 3px 14px rgba(0,0,0,.55)}}
.ph .cr{{position:absolute;left:18px;top:16px;font-family:Slab;font-size:17px;color:rgba(255,255,255,.9);direction:ltr;background:rgba(0,0,0,.45);padding:4px 10px;border-radius:4px;max-width:640px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.stripe{{flex-shrink:0;height:12px;background:linear-gradient(90deg,#c8102e 0 33.3%,#fff 33.3% 66.6%,#138a43 66.6%)}}
body.photo .main{{padding:44px 64px 0}}
body.photo ol{{gap:24px}}
body.photo li{{font-size:52px;padding-right:84px}}
body.photo li:before{{width:58px;height:58px;top:12px}}
body.photo .row .lb{{font-size:42px}}
body.photo .note{{font-size:36px}}
/* high-contrast lower half (user: text must stand out on phone screens): white on deep navy */
body{{background:#07101f;color:#fff}}
.row{{background:#14264a;box-shadow:none}}
.row .new{{color:#f2b705}}
.row .old{{color:#9fb0c8}}
.note{{color:#e3e9f2}}
.foot{{border-top-color:#22365a;color:#d5deea}}
.foot b{{color:#fff}}
.foot .h{{color:#f2b705}}
"""


def sun(color="#f2b705", rays=21):
    pts = []
    for i in range(rays):
        a = 2 * math.pi * i / rays - math.pi / 2
        a1, a2 = a - math.pi / rays * 0.55, a + math.pi / rays * 0.55
        pts.append(f'<polygon points="{50+48*math.cos(a):.2f},{50+48*math.sin(a):.2f} '
                   f'{50+27*math.cos(a1):.2f},{50+27*math.sin(a1):.2f} {50+27*math.cos(a2):.2f},{50+27*math.sin(a2):.2f}"/>')
    return f'<svg viewBox="0 0 100 100" fill="{color}"><circle cx="50" cy="50" r="27"/>{"".join(pts)}</svg>'


def card_html(p, date_label, photo_uri=None):
    e = html.escape
    color = COLORS.get(p.get("category", "canada"), "#c8102e")
    logo = (f'<div class="logo">{sun()}<div><div class="nm">{e(PAGE)}</div>'
            f'<div class="en">KURDEMAŁAN CANADA</div></div></div>')
    tag = f'<div class="tag" style="background:{color}">{e(p["tag"])}</div>'
    if photo_uri:
        credit = (p.get("photo") or {}).get("credit", "")
        b = (f'<div class="bar">{logo}<div class="date">{e(date_label)}</div></div>'
             f'<div class="ph" style="background-image:url(&quot;{photo_uri}&quot;)">{tag}'
             f'<div class="cr">{e(credit)}</div><h1>{e(p["title"])}</h1></div><div class="stripe"></div><div class="main">')
    else:
        big = sun("#ffffff").replace("<svg ", '<svg class="sunbg" ')
        b = (f'<div class="hero">{big}<div class="top">{logo}<div class="date">{e(date_label)}</div></div>'
             f'{tag}<h1>{e(p["title"])}</h1></div><div class="main">')
    if p.get("points"):
        b += "<ol>" + "".join(f"<li>{e(x)}</li>" for x in p["points"]) + "</ol>"
    if p.get("table"):
        b += '<div class="rows">' + "".join(
            f'<div class="row"><div class="lb">{e(r[0])}</div>'
            + (f'<div class="old">{e(r[1])}</div>' if r[1] else "")
            + f'<div class="new">{e(r[2])}</div></div>' for r in p["table"]) + "</div>"
    if p.get("note"):
        b += f'<div class="note">{e(p["note"])}</div>'
    b += (f'<div class="spacer"></div></div><div class="foot"><span>سەرچاوە: <b>{e(p["source_name"])}</b></span>'
          f'<span class="h">@kurdemalan.ca</span></div>')
    return (f'<!DOCTYPE html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body class="{"photo" if photo_uri else ""}" style="--c:{color}">{b}</body></html>')


def main():
    from playwright.sync_api import sync_playwright
    posts_file = pathlib.Path(sys.argv[1]).resolve()
    data = json.loads(posts_file.read_text(encoding="utf-8"))
    out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
    date_label = kurdish_date(data["date"])
    bad = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for i, p in enumerate(data["posts"], 1):
            slug = f'{i:02d}-{p["slug"]}'
            h = out / f"{slug}.html"
            photo_uri = None
            if (p.get("photo") or {}).get("file"):
                ph = pathlib.Path(p["photo"]["file"])
                ph = ph if ph.is_absolute() else posts_file.parent / ph
                if not ph.exists():
                    raise SystemExit(f"{slug}: photo file not found: {ph}")
                if not p["photo"].get("credit"):
                    raise SystemExit(f"{slug}: photo needs a credit (author / licence)")
                photo_uri = ph.resolve().as_uri()
            h.write_text(card_html(p, date_label, photo_uri), encoding="utf-8")
            pg.goto(h.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            # overflow check: footer must end inside the card, spacer must not be negative
            over = pg.evaluate("(() => { const f=document.querySelector('.foot').getBoundingClientRect();"
                               " const m=document.querySelector('.main');"
                               " return f.bottom > 1351 || m.scrollHeight > m.clientHeight + 1; })()")
            pg.screenshot(path=str(out / f"{slug}.jpg"), type="jpeg", quality=92)
            print(("OVERFLOW " if over else "ok ") + str(out / f"{slug}.jpg"))
            if over:
                bad.append(slug)
        br.close()
    if bad:
        print("Too much text on:", ", ".join(bad), "- shorten title/points and re-run.")
        sys.exit(2)


if __name__ == "__main__":
    main()
