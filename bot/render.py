import re
"""Render Kurdemalan news cards (1080x1350 JPEG) from a posts.json file.

Usage: python render.py posts.json OUT_DIR
Needs: pip install playwright (uses a pre-installed Chromium if the matching one is missing; else python -m playwright install chromium)
Exit code 2 if any card's text overflows the image (shorten the text and re-run).
"""
import os, html, json, math, pathlib, sys, datetime

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE / "fonts"
PAGE = "کوردەماڵان"
MONTHS = ["جانیوەری", "فێبروەری", "مارچ", "ئەیپریڵ", "مەی", "جوون",
          "جوولای", "ئۆگەست", "سێپتەمبەر", "ئۆکتۆبەر", "نۆڤەمبەر", "دیسەمبەر"]  # owner's rule: English month names in Kurdish letters
COLORS = {"kurdistan": "#138a43", "canada": "#c8102e", "world": "#1f5fa8", "community": "#b8860b",
          "money": "#6a3fb5", "travel": "#0e7c86", "events": "#e2662b", "jobs": "#2b7a0b",
          "food": "#c2410c", "health": "#d6336c", "housing": "#1d4ed8", "culture": "#9d174d",
          "sports": "#0369a1", "weather": "#475569",
          "ai-news": "#2563eb", "learn": "#7c3aed", "safety": "#dc2626", "ai-kurdistan": "#138a43"}  # AI4Kurdistan
# Province label (owner, 2026-12-07): every Canada post shows WHERE it is, by name and colour.
# posts.json "region": ca (Canada-wide/federal), bc, on, qc; any other province: "region_name" with grey.
REGIONS = {"ca": ("هەموو کەنەدا", "#c8102e"), "bc": ("بریتش کۆلۆمبیا", "#00796b"),
           "on": ("ئانتاریۆ", "#e65100"), "qc": ("کێبێک", "#0033a0")}
# Round flag in the label: bot/flags/<region>.svg (public-domain flags from Wikimedia Commons).
# REG_STYLE "flag" = flag only, "flag+name" = flag and the province name.
REG_STYLE = os.environ.get("KM_REG_STYLE", "flag+name")
FLAG_POS = {"on": "80% 50%"}  # where to centre the round crop on each flag

# Kurmanji edition (@kurdemalan.ca_k, owner 2026-12-07): posts.json "lang": "kmr" -> Latin script, left-to-right card,
# "Kurdemalan" logo in Merienda, Kurmanji labels. Everything else (layouts, colours, flags) is the same as Sorani.
LANGS = {
    "ckb": {"page": PAGE, "en": "KURDEMAŁAN CANADA", "src": "سەرچاوە:", "handle": "@kurdemalan.ca", "months": MONTHS,
            "regions": {k: v[0] for k, v in REGIONS.items()}},
    "kmr": {"page": "Kurdemalan", "en": "KANADA", "src": "Çavkanî:", "handle": "@kurdemalan.ca_k",
            "months": ["Cenyûwerî", "Febrûwerî", "Març", "Eypril", "Mey", "Cûn",  # the owner's list, 2026-12-21
                       "Cûlay", "Ogist", "Sêptêmbir", "Oktobir", "Novêmbir", "Dîsêmbir"],
            "regions": {"ca": "Hemû Kanada", "bc": "British Columbia", "on": "Ontario", "qc": "Quebec"}},
    # Sorani in the Latin alphabet (AI4Kurdistan, owner 2026-12-09: every post as 2 slides, Kurdish letters then Latin letters).
    # Letters: ڕ=ř, ڵ=ł (as in «KURDEMAŁAN»), ە=e, ێ=ê, ۆ=o, وو=û, ی=î/y, ج=c, چ=ç, ش=ş, ژ=j, خ=x, ح=ḧ, غ=ẍ, ع=', ڤ=v.
    "ckb-latn": {"page": "AI4Kurdistan", "en": "", "src": "Serçawe:", "handle": "@AI4Kurdistan",
                 "months": ["Canîwerî", "Fêbrwerî", "Març", "Eyprił", "Mey", "Cûn",
                            "Cûlay", "Ogest", "Sêptember", "Oktober", "November", "Dîsember"],
                 "regions": {}},
}
LTR = ("kmr", "ckb-latn")


KU_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def kurdish_date(iso, lang="ckb"):
    d = datetime.date.fromisoformat(iso)
    m = LANGS[lang]["months"][d.month - 1]
    if lang == "kmr":
        return f"{d.day} {m} {d.year}"
    if lang == "ckb-latn":  # «٩ی دیسەمبەری ٢٠٢٦» in Latin letters
        return f"{d.day}î {m}î {d.year}"
    # Sorani date in Kurdish digits (owner, 2026-12-08: «بە ژمارەی کوردی بینووسە نەک ژمارەی لاتینی»): ٨ی دیسەمبەری ٢٠٢٦
    return f"{d.day}ی {m}{'' if m.endswith('ی') else 'ی'} {d.year}".translate(KU_DIGITS)


def fu(n):
    # Without this the browser quietly draws the card in any other font (2027-01-01/02: the font files were missing in the repo, 8 AI4K posts went out like that).
    if not (FONTS / n).is_file():
        raise SystemExit(f"STOP: the font file bot/fonts/{n} is missing. Never publish cards without it: git log -- bot/fonts/{n}, restore it, render again.")
    return (FONTS / n).as_uri()


LAT = "U+0000-024F, U+2000-206F, U+20AC"
# Sorani card font (owner, 2026-12-08). Sarchia Kurdish Bold drew the letters too small next to the Kurmanji card; the owner first
# chose Sarchia Taran (bot/fonts/91_Sarchia_Taran.ttf), then Rudaw Bold drawn plainly, with no outline («ئەمە باشە»).
CKB_FONT = os.environ.get("KM_CKB_FONT", "rudawbold.ttf")
# Only the Kurdish letters change (owner, 2026-12-08: «فۆنتە کرمانجیەکە و لاتینیەکانی نێو سۆرانیەکە مەگۆڕە»): Latin letters and
# digits on a Sorani card (CTV News, 2026, @kurdemalan.ca) stay in the old faces; the Kurmanji card keeps Roboto Slab.
# U+060C (the comma «،») is left out: Rudaw draws it like a full stop, so it comes from the old face.
# The owner, 2026-12-21: numbers on Sorani cards were smaller than the letters (they came from Sarchia).
# Digits and % now come from the Sorani card font (Rudaw Bold), declared last so they win.
DIGITS = "U+0025, U+0030-0039"
ARAB = "U+0020, U+0600-060B, U+060D-06FF, U+0750-077F, U+08A0-08FF, U+200C-200F, U+FB50-FDFF, U+FE70-FEFF"
# The CSS draws an outline (-webkit-text-stroke) round the text to thicken the old thin font. Rudaw Bold is already heavy and the
# outline fills it in (owner: «تێکترنجاو و بڕگە بڕگەیە»), so on Sorani cards the Kurdish letters get no outline (KM_CKB_STROKE=1
# brings it back). Latin letters and digits inside the Sorani text, the list numbers and the date keep their outline as before.
CKB_STROKE = os.environ.get("KM_CKB_STROKE", "0") == "1"
UNSTROKE_JS = r"""(() => {
  const LAT = /[A-Za-z0-9\u00C0-\u024F$%&@#+\/().,:;'"!?\-]+(?:[ \u00A0]+[A-Za-z0-9\u00C0-\u024F$%&@#+\/().,:;'"!?\-]+)*/g;
  document.querySelectorAll('h1, li, .tag, .reg, .sub, .foot b, .foot span:first-child, .row .lb, .note').forEach(el => {
    const w = getComputedStyle(el).webkitTextStrokeWidth;
    if (!w || parseFloat(w) === 0) return;
    el.style.setProperty('--sw', w);
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = [];
    while (tw.nextNode()) if (!tw.currentNode.parentElement.closest('.lat')) nodes.push(tw.currentNode);
    nodes.forEach(n => {
      const t = n.nodeValue; LAT.lastIndex = 0; if (!LAT.test(t)) return; LAT.lastIndex = 0;
      const f = document.createDocumentFragment(); let i = 0, m;
      while ((m = LAT.exec(t))) {
        if (m.index > i) f.appendChild(document.createTextNode(t.slice(i, m.index)));
        const sp = document.createElement('span'); sp.className = 'lat'; sp.style.webkitTextStrokeWidth = w;
        sp.textContent = m[0]; f.appendChild(sp); i = m.index + m[0].length;
      }
      if (i < t.length) f.appendChild(document.createTextNode(t.slice(i)));
      n.parentNode.replaceChild(f, n);
    });
    el.style.webkitTextStrokeWidth = '0px';
  });
  const st = document.createElement('style');
  st.textContent = 'li:before{-webkit-text-stroke-width:var(--sw,0px)}';   // the list numbers keep their outline
  document.head.appendChild(st);
})()"""
# Sorani text is drawn this much bigger than the base sizes in CSS (owner: +20% first, then «تۆزێک چکۆلەی بکەوە» -> +10%); FIT_JS shrinks it back if a card overflows.
CKB_SCALE = float(os.environ.get("KM_CKB_SCALE", "1.1"))
GROW_JS = """(s => { document.querySelectorAll('h1, li, .sub, .tag, .reg span').forEach(e =>
  e.style.fontSize = (parseFloat(getComputedStyle(e).fontSize) * s) + 'px');
  // the bigger province label must not cover the photo credit: move the credit down below it
  const r = document.querySelector('.reg'), c = document.querySelector('.cr');
  if (r && c) { const a = r.getBoundingClientRect(), b = c.getBoundingClientRect();
    const d = a.bottom + 6 - b.top;
    if (d > 0 && b.left < a.right && b.right > a.left) c.style.top = (parseFloat(getComputedStyle(c).top) + d) + 'px'; } })"""
CSS = f"""
@font-face{{font-family:Head;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:Head;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
@font-face{{font-family:Head;src:url('{fu(CKB_FONT)}');unicode-range:{ARAB}}}
@font-face{{font-family:Body;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:Body;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
@font-face{{font-family:Body;src:url('{fu(CKB_FONT)}');unicode-range:{ARAB}}}
@font-face{{font-family:Head;src:url('{fu(CKB_FONT)}');unicode-range:{DIGITS}}}
@font-face{{font-family:Body;src:url('{fu(CKB_FONT)}');unicode-range:{DIGITS}}}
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
/* Sorani date at the top: the logo's font, Sarchia Kurdistan (owner, 2026-12-08) */
.date{{font-family:Logo;-webkit-text-stroke:1.3px currentColor;font-size:42px}}
.badge .date{{font-size:32px}}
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
/* ---- high contrast for phone screens (user 2026-12-04): white on deep navy, gold footer band ---- */
body{{background:#07101f;color:#fff}}
.row{{background:#14264a;box-shadow:none}}
.row .new{{color:#f2b705}}
.row .old{{color:#9fb0c8}}
.note{{color:#e3e9f2}}
.stripe{{flex-shrink:0;height:12px;background:linear-gradient(90deg,#c8102e 0 33.3%,#fff 33.3% 66.6%,#138a43 66.6%)}}
.foot{{margin:0;padding:22px 60px 28px;border:0;background:#f2b705;color:#07101f;font-size:34px}}
.foot b{{color:#07101f}}
.foot .h{{color:#07101f;font-size:28px;font-weight:bold}}
/* shared photo bits */
.ph{{position:relative;background:#0f1f36 center/cover no-repeat;flex-shrink:0}}
.badge{{position:absolute;top:26px;right:30px;display:flex;align-items:center;gap:18px;background:rgba(7,16,31,.9);padding:12px 24px 12px 20px;border-radius:14px;z-index:2}}
.badge .logo svg{{width:50px;height:50px}}
.badge .logo .nm{{font-size:42px}}
.badge .logo .en{{font-size:14px;letter-spacing:2px}}
.badge .date{{margin:0;font-size:24px;color:#c9d3e0;border-right:2px solid #2c3f5c;padding-right:16px}}
.ph .tag,.poster .tag{{position:absolute;top:140px;right:30px;margin:0;box-shadow:0 4px 14px rgba(0,0,0,.35);z-index:2}}
.cr{{position:absolute;left:16px;top:14px;font-family:Slab;font-size:16px;color:rgba(255,255,255,.92);direction:ltr;background:rgba(0,0,0,.55);padding:4px 10px;border-radius:4px;max-width:600px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;z-index:2}}
/* layout "panel": photo on top, headline in a solid black box over the photo's edge */
.panel .ph{{height:700px}}
.panel .main{{background:#000;margin:-90px 26px 0;border-radius:22px 22px 0 0;padding:34px 44px 0;position:relative;z-index:3}}
.panel h1{{color:#fff;font-size:78px;line-height:1.3}}
.panel ol{{margin-top:24px;gap:16px}}
.panel li{{font-size:46px;line-height:1.4;padding-right:66px}}
.panel li:before{{width:46px;height:46px;top:10px;font-size:22px;background:#f2b705;color:#07101f}}
/* layout "poster": full-bleed photo, huge headline on a dark fade */
body.poster{{background:#000 center/cover no-repeat}}
.poster .main{{flex:1;justify-content:flex-end;padding:0 54px 34px;background:linear-gradient(180deg,rgba(0,0,0,0) 30%,rgba(0,0,0,.75) 58%,#000 92%)}}
.poster h1{{color:#fff;font-size:104px;line-height:1.22;text-shadow:0 4px 18px rgba(0,0,0,.6)}}
.poster h1 .hi{{color:#f2b705}}
.poster ol{{margin-top:26px;gap:12px}}
.poster li{{font-size:46px;line-height:1.4;padding-right:0;color:#f2b705}}
.poster li:before{{display:none}}
/* layout "clean" (Hawlati style, user's favourite): full photo, dark fade at top, logo centred, big white headline, no footer band */
body.clean{{background:#0f1f36}}
.clean .bgph{{position:absolute;left:0;right:0;bottom:0;height:var(--ph,820px);background:center/cover no-repeat}}
.clean .bgph:before{{content:'';position:absolute;inset:0;background:linear-gradient(180deg,#0f1f36 0,rgba(15,31,54,.6) 14%,rgba(15,31,54,0) 32%)}}
.clean .main{{flex:1;align-items:center;text-align:center;padding:46px 70px 0;position:relative;z-index:1}}
.clean .logo{{justify-content:center;margin-bottom:34px}}
.clean .logo svg{{width:56px;height:56px}}
.clean .logo .nm{{font-size:48px}}
.clean .logo .en{{font-size:15px;letter-spacing:3px;text-align:center}}
.clean h1{{color:#fff;font-size:104px;line-height:1.3;text-shadow:0 3px 16px rgba(0,0,0,.5)}}
.clean .sub{{display:inline-block;margin-top:26px;background:var(--c);color:#fff;font-size:36px;padding:6px 26px 10px;border-radius:8px;-webkit-text-stroke:1.2px currentColor}}
.clean .cr{{top:auto;bottom:70px}}
.clean .stripe{{display:none}}
.clean .foot{{position:absolute;left:0;right:0;bottom:0;background:rgba(7,16,31,.82);color:#e3e9f2;padding:12px 40px 16px;font-size:26px}}
.clean .foot b{{color:#fff}}
.clean .foot .h{{color:#f2b705;font-size:22px}}
/* layout "split": solid colour top with big centred headline, photo below */
.split .main{{flex:1;justify-content:center;align-items:center;text-align:center;padding:150px 60px 40px;background:var(--sb,#0f1f36);color:var(--sf,#fff);position:relative}}
.split .badge{{right:50%;transform:translateX(50%)}}
.split h1{{font-size:92px;line-height:1.3}}
.split .ph{{height:560px}}
.split .ph .tag{{top:24px}}
.split .sub{{position:absolute;bottom:24px;right:40px;background:#07101f;color:#fff;font-size:34px;padding:6px 22px 10px;border-radius:6px;-webkit-text-stroke:1.2px currentColor}}
/* province label: top-left on photo cards, beside the tag on classic cards */
.reg{{position:absolute;top:30px;left:44px;z-index:5;display:flex;align-items:center;gap:10px;font-family:Head;font-size:38px;color:#fff;background:var(--r);padding:6px 26px 12px 22px;border-radius:40px;border:4px solid #fff;box-shadow:0 4px 14px rgba(0,0,0,.4);-webkit-text-stroke:1.2px currentColor}}
.reg svg{{width:34px;height:34px;flex-shrink:0;margin-top:6px}}
.reg .flag{{width:58px;height:58px;border-radius:50%;object-fit:cover;flex-shrink:0;margin:4px -12px 0 0;box-shadow:0 0 0 2px rgba(255,255,255,.9)}}
.reg.only{{padding:0;border-radius:50%;background:none}}
.reg.only .flag{{width:96px;height:96px;margin:0;box-shadow:none}}
body.has-reg.flagonly .cr{{top:150px}}
.reg.in.only{{margin-bottom:14px}}
.reg.in.only .flag{{width:84px;height:84px}}
.reg.in{{position:static;display:inline-flex;vertical-align:top;margin:0 18px 26px 0;box-shadow:none}}
body.has-reg .cr{{top:112px}}
body.clean.has-reg .cr{{top:auto}}
/* footer band (source + page name) takes the province colour too (owner, 2026-12-07); white text, contrast >= 3.8:1 */
body.has-reg .foot{{background:var(--r);color:#fff}}
body.has-reg .foot b,body.has-reg .foot .h{{color:#fff}}
"""

# Kurmanji: left-to-right mirror of the rules above, Latin fonts, Merienda logo
CSS_KMR = f"""
@font-face{{font-family:LogoL;src:url('{fu("Merienda.ttf")}')}}
@font-face{{font-family:DateK;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:DateK;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
.date{{font-family:DateK;font-size:34px}}
.badge .date{{font-size:24px}}
body{{direction:ltr;font-family:Slab,sans-serif}}
.tag,h1,.foot b{{font-family:Slab}}
.sunbg{{left:auto;right:-150px}}
.logo .nm{{font-family:LogoL;font-weight:700;-webkit-text-stroke:0;font-size:60px}}
.badge .logo .nm{{font-size:40px;color:#fff}}
.clean .logo .nm{{font-size:46px}}
.logo .en{{text-align:left}}
.clean .logo .en{{text-align:center}}
li{{padding-right:0;padding-left:92px}}
li:before{{right:auto;left:0}}
.panel li{{padding-right:0;padding-left:66px}}
.poster li{{padding-left:0}}
.row{{border-right:0;border-left:8px solid var(--c)}}
.row .new{{text-align:right}}
.badge{{right:auto;left:30px;padding:12px 20px 12px 24px}}
.badge .date{{border-right:0;padding-right:0;border-left:2px solid #2c3f5c;padding-left:16px}}
.ph .tag,.poster .tag{{right:auto;left:30px}}
.cr{{left:auto;right:16px}}
.split .badge{{right:auto;left:50%;transform:translateX(-50%)}}
.split .sub{{right:auto;left:40px}}
.reg{{left:auto;right:44px;padding:6px 22px 12px 26px;font-family:Slab}}
.reg .flag{{margin:4px 0 0 -12px}}
.date{{-webkit-text-stroke:.4px currentColor;white-space:nowrap}}
.foot span:first-child{{-webkit-text-stroke:.8px currentColor}}
.reg.in{{margin:0 0 26px 18px}}
/* the Latin logo and province names are wider: with a province pill, the logo moves to the left so they never meet */
body.clean.has-reg .logo{{justify-content:flex-start;align-self:flex-start}}
body.split.has-reg .badge{{left:30px;transform:none}}
"""


def sun(color="#f2b705", rays=21):
    pts = []
    for i in range(rays):
        a = 2 * math.pi * i / rays - math.pi / 2
        a1, a2 = a - math.pi / rays * 0.55, a + math.pi / rays * 0.55
        pts.append(f'<polygon points="{50+48*math.cos(a):.2f},{50+48*math.sin(a):.2f} '
                   f'{50+27*math.cos(a1):.2f},{50+27*math.sin(a1):.2f} {50+27*math.cos(a2):.2f},{50+27*math.sin(a2):.2f}"/>')
    return f'<svg viewBox="0 0 100 100" fill="{color}"><circle cx="50" cy="50" r="27"/>{"".join(pts)}</svg>'


# ---- Brands: the same bot draws cards for more than one page (owner, 2026-12-09: AI4Kurdistan). posts.json "brand" picks one;
# no "brand" = Kurdemalan. A brand sets the logo (mark + name + line under it), the handle in the footer, and CSS added after CSS.
def mark_nodes(c1="#22d3ee", c2="#a78bfa"):
    """A small neural network: three layers of nodes and their links."""
    L = [[(18, 28), (18, 72)], [(50, 16), (50, 50), (50, 84)], [(82, 34), (82, 66)]]
    lines = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>'
                    for i in range(2) for a in L[i] for b in L[i + 1])
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{9 if k == 1 else 8}" fill="{c1 if k != 1 else c2}"/>'
                   for k, layer in enumerate(L) for x, y in layer)
    return f'<svg viewBox="0 0 100 100"><g stroke="{c1}" stroke-width="3" opacity=".75">{lines}</g>{dots}</svg>'


def mark_chipsun(color="#f2b705", chip="#06301c"):
    """The Kurdistan sun with a chip at its heart."""
    s = sun(color).replace("</svg>", "")
    pins = "".join(f'<rect x="{x}" y="29" width="3" height="6" fill="{color}"/><rect x="{x}" y="65" width="3" height="6" fill="{color}"/>'
                   f'<rect x="29" y="{x}" width="6" height="3" fill="{color}"/><rect x="65" y="{x}" width="6" height="3" fill="{color}"/>'
                   for x in (40, 48.5, 57))
    return (s + f'<rect x="33" y="33" width="34" height="34" rx="5" fill="{chip}"/>{pins}'
            f'<text x="50" y="57.5" text-anchor="middle" font-family="Slab" font-size="21" font-weight="700" fill="{color}">AI</text></svg>')


def mark_mono(bg="#10b981", fg="#ffffff"):
    """«AI» in a rounded square."""
    return (f'<svg viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" rx="24" fill="{bg}"/>'
            f'<text x="50" y="66" text-anchor="middle" font-family="Slab" font-size="46" font-weight="700" fill="{fg}">AI</text></svg>')


AI4K_BASE = """
.logo .nm{{font-family:Slab;-webkit-text-stroke:0;font-weight:700;letter-spacing:.5px;direction:ltr}}
.logo .en{{font-family:Head;letter-spacing:0;direction:rtl;font-size:32px;margin-top:8px;-webkit-text-stroke:0}}
.badge .logo .en{{font-size:21px;margin-top:2px}} .clean .logo .en{{font-size:24px}}
.badge .logo .nm{{font-size:38px}} .clean .logo .nm{{font-size:46px}}
"""
BRANDS = {
    # A: night blue, cyan and violet, a neural-network mark
    "ai4k-a": {"name": "AI4Kurdistan", "en": "ژیریی دەستکرد بۆ کوردستان", "en_latn": "Jîrîy destkird bo Kurdistan", "handle": "@AI4Kurdistan", "mark": mark_nodes(),
               "big": mark_nodes("#ffffff", "#ffffff"), "css": AI4K_BASE + """
body{{background:#070b1f}} .hero{{background:#0b1030}} .hero:after,.stripe{{background:linear-gradient(90deg,#22d3ee,#8b5cf6 55%,#ec4899)}}
.logo .en{{color:#22d3ee}} .foot{{background:#22d3ee;color:#070b1f}} .foot b,.foot .h{{color:#070b1f}}
li:before{{background:#8b5cf6}} .panel li:before{{background:#22d3ee;color:#070b1f}} .poster h1 .hi,.poster li{{color:#22d3ee}}
.row{{background:#141a45}} .row .new{{color:#22d3ee}} .badge{{background:rgba(11,16,48,.92)}}
body.clean{{background:#0b1030}} .clean .bgph:before{{background:linear-gradient(180deg,#0b1030 0,rgba(11,16,48,.6) 14%,rgba(11,16,48,0) 32%)}}
.clean .foot{{background:rgba(7,11,31,.85)}} .clean .foot .h{{color:#22d3ee}} .clean .foot b{{color:#fff}} .clean .foot{{color:#e3e9f2}}
"""},
    # B: Kurdistan green with the gold sun (a chip at its heart) and the flag's red-white-green stripe
    "ai4k-b": {"name": "AI4Kurdistan", "en": "ژیریی دەستکرد بۆ کوردستان", "en_latn": "Jîrîy destkird bo Kurdistan", "handle": "@AI4Kurdistan", "mark": mark_chipsun(),
               "big": sun("#ffffff"), "css": AI4K_BASE + """
body{{background:#04241a}} .hero{{background:#06301c}} .logo .en{{color:#f2b705}}
li:before{{background:#c8102e}} .row{{background:#0b3d28}} .badge{{background:rgba(4,36,26,.92)}}
body.clean{{background:#06301c}} .clean .bgph:before{{background:linear-gradient(180deg,#06301c 0,rgba(6,48,28,.6) 14%,rgba(6,48,28,0) 32%)}}
"""},
    # C: light and calm, emerald green, an «AI» square
    "ai4k-c": {"name": "AI4Kurdistan", "en": "ژیریی دەستکرد بۆ کوردستان", "en_latn": "Jîrîy destkird bo Kurdistan", "handle": "@AI4Kurdistan", "mark": mark_mono(), "badge_nm": "#0f172a",
               "big": mark_mono("#10b981", "#10b981"), "css": AI4K_BASE + """
body{{background:#f4f6f9;color:#0f172a}} .hero{{background:#ffffff;color:#0f172a}} .hero:after,.stripe{{background:linear-gradient(90deg,#10b981,#0ea5e9)}}
.logo .nm{{color:#0f172a}} .logo .en{{color:#059669}} .date{{color:#64748b}} .sunbg{{opacity:.07}}
.foot{{background:#0f172a;color:#e2e8f0}} .foot b{{color:#fff}} .foot .h{{color:#34d399}}
li:before{{background:#10b981}} .tag{{color:#fff}} .note{{color:#334155}} .row{{background:#fff}} .row .new{{color:#059669}}
.badge{{background:rgba(255,255,255,.94)}} .badge .logo .nm{{color:#0f172a}} .badge .date{{color:#475569;border-color:#cbd5e1}}
.panel .main{{background:#fff}} .panel h1{{color:#0f172a}} .panel li{{color:#0f172a}} .panel li:before{{background:#10b981;color:#fff}}
body.clean{{background:#ffffff}} .clean .bgph:before{{background:linear-gradient(180deg,#fff 0,rgba(255,255,255,.6) 14%,rgba(255,255,255,0) 32%)}}
.clean .foot{{background:rgba(15,23,42,.85)}} .clean .foot .h{{color:#34d399}}
.poster h1 .hi,.poster li{{color:#34d399}} .sunbg{{display:none}}
"""},
}

# Soft colours (owner, 2026-12-09: «combination of mild colors ... are better»): cream, forest green, mustard, sage.
# Safety: a deeper red with near-white text (owner, 2026-12-10: the old #b5563c with dark green text had too little contrast).
SOFT_COLORS = {"ai-news": "#c9a227", "learn": "#c9a227", "safety": "#9e432c", "ai-kurdistan": "#c9a227"}
SOFT_BASE = AI4K_BASE + """
.tag{{border-radius:40px;padding:6px 34px 12px;-webkit-text-stroke:0}}
.sunbg{{display:none}}
li:before{{-webkit-text-stroke:0}}
.cr{{background:rgba(46,74,43,.75)}}
"""
BRANDS["ai4k-d"] = {"name": "AI4Kurdistan", "en": "ژیریی دەستکرد بۆ کوردستان", "en_latn": "Jîrîy destkird bo Kurdistan", "en_kmr": "Jîriya Çêkirî ji bo Kurdistanê", "handle": "@AI4Kurdistan",
    "mark": mark_nodes("#2e4a2b", "#c9a227"), "badge_nm": "#2e4a2b", "colors": SOFT_COLORS, "css": SOFT_BASE + """
body{{background:#f6ead3;color:#2e4a2b}}
.hero{{background:#f6ead3;color:#2e4a2b}}
.hero:before{{content:'';position:absolute;left:-150px;top:-170px;width:460px;height:460px;border-radius:50%;background:#cfdcb4;opacity:.7}}
.hero:after,.stripe{{height:5px;left:41%;right:41%;bottom:18px;background:#c9a227;border-radius:3px}}
.stripe{{display:none}}
.logo .nm{{color:#2e4a2b}} .logo .en{{color:#8a6d12}} .date{{color:#6b7a5e}}
.tag{{color:#2e4a2b}} li:before{{background:#2e4a2b;color:#f6ead3}}
.foot{{background:#2e4a2b;color:#f6ead3}} .foot b{{color:#f6ead3}} .foot .h{{color:#e2c560}}
.row{{background:#efe0c2}} .row .new{{color:#2e4a2b}} .note{{color:#4a5a40}}
.badge{{background:rgba(246,234,211,.95)}} .badge .date{{color:#6b7a5e;border-color:#d9c9a6}}
.panel .main{{background:#f6ead3}} .panel h1,.panel li{{color:#2e4a2b}} .panel li:before{{background:#2e4a2b;color:#f6ead3}}
body.clean{{background:#f6ead3}} .clean .bgph:before{{background:linear-gradient(180deg,#f6ead3 0,rgba(246,234,211,.6) 14%,rgba(246,234,211,0) 32%)}}
.clean h1{{color:#2e4a2b;text-shadow:none}} .clean .foot{{background:rgba(46,74,43,.9)}}
.poster h1 .hi,.poster li{{color:#e2c560}}
"""}
BRANDS["ai4k-d"]["more_css"] = ".more{background:#2e4a2b;color:#f6ead3}"
BRANDS["ai4k-e"] = {"name": "AI4Kurdistan", "en": "ژیریی دەستکرد بۆ کوردستان", "en_latn": "Jîrîy destkird bo Kurdistan", "en_kmr": "Jîriya Çêkirî ji bo Kurdistanê", "handle": "@AI4Kurdistan",
    "mark": mark_nodes("#f6ead3", "#c9a227"), "badge_nm": "#f6ead3", "colors": SOFT_COLORS, "css": SOFT_BASE + """
body{{background:#f6ead3;color:#2e4a2b}}
.hero{{background:#3d5636;color:#f6ead3}}
.hero:before{{content:'';position:absolute;left:-150px;top:-170px;width:460px;height:460px;border-radius:50%;background:#4f6a46;opacity:.8}}
.hero:after{{height:8px;background:#c9a227}}
.stripe{{height:8px;background:#c9a227}}
.logo .nm{{color:#f6ead3}} .logo .en{{color:#e2c560}} .date{{color:#cfdcb4}}
.tag{{color:#2e4a2b}} li:before{{background:#c9a227;color:#2e4a2b}}
.foot{{background:#3d5636;color:#f6ead3}} .foot b{{color:#f6ead3}} .foot .h{{color:#e2c560}}
.row{{background:#efe0c2}} .row .new{{color:#2e4a2b}} .note{{color:#4a5a40}}
.badge{{background:rgba(61,86,54,.95)}} .badge .logo .nm{{color:#f6ead3}} .badge .date{{color:#cfdcb4;border-color:#5b7552}}
.panel .main{{background:#3d5636}} .panel h1,.panel li{{color:#f6ead3}} .panel li:before{{background:#c9a227;color:#2e4a2b}}
body.clean{{background:#3d5636}} .clean .bgph:before{{background:linear-gradient(180deg,#3d5636 0,rgba(61,86,54,.6) 14%,rgba(61,86,54,0) 32%)}}
.clean .foot{{background:rgba(61,86,54,.92)}}
.poster h1 .hi,.poster li{{color:#e2c560}}
"""}


BRANDS["ai4k-e"]["more_css"] = ".more{background:#c9a227;color:#2e4a2b}"


# Dengikurd (@kurdemalan.de, owner 2026-12-12): news for Kurds in Germany, «the same style as Kurdemalan, in Germany's colours».
# Kurdemalan's layouts and fonts, graphite instead of navy, the black-red-gold stripe, gold footer. posts.json "brand": "de".
# Regions: the German states where most Kurds live, with their flags (bot/flags/de-*.svg, public domain, Wikimedia Commons).
# State names are never translated (owner, 2026-12-12): Sorani = the German name written in Kurdish letters as it is said
# («نیدەرزاکسن», not «ساکسۆنیی خواروو»); Kurmanji = the official German name.
DE_REGIONS = {"de": ("هەموو ئاڵمان", "#dd0000"), "nw": ("نۆردڕاین-ڤێستفالن", "#1b7a3a"),
              "ni": ("نیدەرزاکسن", "#c8102e"), "be": ("بەرلین", "#b3001b"), "hh": ("هامبورگ", "#a3001b"),
              "hb": ("برێمن", "#c8102e"), "he": ("هێسن", "#d40f14"), "bw": ("بادن-ڤورتەمبێرگ", "#8a6d00"),
              "by": ("بایەرن", "#0a6cb0")}
DE_REGIONS_KMR = {"de": "Hemû Alman", "nw": "Nordrhein-Westfalen", "ni": "Niedersachsen", "be": "Berlin", "hh": "Hamburg",
                  "hb": "Bremen", "he": "Hessen", "bw": "Baden-Württemberg", "by": "Bayern"}
# renamed by the owner, 2026-12-14: Dengikurd -> Kurdemalan DE (Instagram @kurdemalan.de, no dot in the name)
BRANDS["de"] = {"name": "کوردەماڵان", "name_kmr": "Kurdemalan", "en": "KURDEMALAN DE", "en_kmr": "ALMAN",
    "handle": "@kurdemalan.de", "mark": None, "kurdemalan_logo": True, "flag_prefix": "de-",
    "regions": DE_REGIONS, "regions_kmr": DE_REGIONS_KMR, "colors": {"germany": "#dd0000"}, "css": """
body{{background:#111214}} .hero{{background:#1d1e22}}
.hero:after,.stripe{{background:linear-gradient(180deg,#000 0 33.3%,#dd0000 33.3% 66.6%,#ffce00 66.6%)}}
.hero:after{{height:15px}} .stripe{{height:15px}}
.logo .en{{color:#ffce00}} .date{{color:#b9bcc4}}
.row{{background:#26282d}} .row .new{{color:#ffce00}} .row .old{{color:#b9bcc4}}
.foot{{background:#ffce00;color:#111214}} .foot b,.foot .h{{color:#111214}}
.ph{{background-color:#1d1e22}} .badge{{background:rgba(17,18,20,.9)}}
.panel li:before{{background:#ffce00;color:#111214}}
.poster h1 .hi,.poster li{{color:#ffce00}}
body.clean{{background:#1d1e22}}
.clean .bgph:before{{background:linear-gradient(180deg,#1d1e22 0,rgba(29,30,34,.6) 14%,rgba(29,30,34,0) 32%)}}
.clean .foot{{background:rgba(17,18,20,.85)}} .clean .foot .h{{color:#ffce00}}
.split .sub{{background:#111214}}
body.clean .reg{{font-size:32px}} body.clean .reg .flag{{width:50px;height:50px}}
body.clean.has-reg .logo{{justify-content:flex-start;align-self:flex-start}}  /* logo to the side, so long state names never cover it */
"""}

# AI4Kurdistan uses all its looks, not one fixed format (owner, 2026-12-09: «keep the four and use them ... based on which one is
# more fitting, or just for the diversity of the page»). posts.json "brand": "ai4k" + per post "look": "a".."e" picks one;
# with no "look", pick_look() chooses one that fits the category and differs from the post before it.
AI4K_LOOKS = {"a": "night blue, cyan/violet, neural-network mark: tech news, new models, chips",
              "b": "Kurdistan green, gold sun with AI: AI news from Kurdistan, Kurdish language and AI",
              "c": "light white/emerald: learning, how-to, explainers",
              "d": "cream, forest green, mustard: learning, tips, gentle explainers, research",
              "e": "olive green and cream: news, safety, society, ethics"}
AI4K_FIT = {"ai-news": "de", "learn": "de", "safety": "de", "ai-kurdistan": "de"}
# Owner, 2026-12-09 (after the first posts): from now on ONLY four templates: look d or e, each with a photo (layout "panel")
# or without one (layout "classic"). Looks a, b, c stay in the code but are never used.
AI4K_ALLOWED = "de"


def pick_look(posts):
    """Fill in a "look" for every AI4Kurdistan post that has none: fitting the category, never the same as the post before."""
    import hashlib
    prev = None
    for i, p in enumerate(posts):
        if p.get("look") and p["look"] not in AI4K_ALLOWED:
            print(f'{p.get("slug")}: look {p["look"]!r} is no longer used (owner: only d and e); choosing d or e')
            p["look"] = None
        if (p.get("photo") or {}).get("file"):
            p["layout"] = "panel"  # the four templates: d/e with a photo = panel, without = classic
        else:
            p.pop("layout", None)
        if i and posts[i - 1].get("slug") == p.get("slug") and posts[i - 1].get("look"):
            p["look"] = posts[i - 1]["look"]  # owner, 2026-12-10: the Kurmanji twin sits next to the Sorani post, same template
        if not p.get("look"):
            fit = AI4K_FIT.get(p.get("category"), "abcde")
            h = int(hashlib.md5((p.get("slug", "") + str(i)).encode()).hexdigest(), 16)
            opts = [x for x in fit if x != prev] or list(fit)
            p["look"] = opts[h % len(opts)]
        prev = p["look"]
    return posts


# If the card overflows (Kurmanji runs long; Sorani is drawn bigger), shrink headline/points/rows/note step by step (down to 64%) until it fits.
FIT_JS = """(() => {
  const over = () => { const f = document.querySelector('.foot').getBoundingClientRect();
    const m = document.querySelector('.main'); return f.bottom > 1351 || m.scrollHeight > m.clientHeight + 1; };
  if (!over()) return 1;
  const els = [...document.querySelectorAll('h1, li, .row .lb, .row .new, .row .old, .note')]
    .map(e => [e, parseFloat(getComputedStyle(e).fontSize)]);
  for (let s = 0.96; s >= 0.64; s -= 0.04) {
    els.forEach(([e, f]) => e.style.fontSize = (f * s) + 'px');
    if (!over()) return s;
  }
  return 0; })()"""


# AI4Kurdistan (owner, 2026-12-10): every card says the rest is in the caption, with an arrow pointing down to it.
MORE = {"ckb": "درێژەکەی لە کەپشندایە", "kmr": "Hûrgulî di nivîsa jêrîn de"}
ARROW = ('<svg viewBox="0 0 24 24"><path d="M12 4v15m0 0l-6.5-6.5M12 19l6.5-6.5" fill="none" stroke="currentColor" '
         'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MORE_CSS = (".tag.cat-safety{color:#fffaf0}"
            ".more{align-self:flex-end;display:flex;align-items:center;gap:12px;margin:10px 0 26px;padding:8px 26px 12px;"
            "border-radius:40px;font-size:32px;line-height:1.3;flex-shrink:0}.more svg{width:32px;height:32px;margin-top:4px}"
            "html[dir=ltr] .more{font-family:Slab;font-weight:500;font-size:30px;padding:10px 26px}")


def ai4k_handle(brand, lang):
    """AI4Kurdistan's Kurmanji page (the owner, 2026-12-22): its own handle on the Kurmanji cards, once config.json switches it on."""
    if lang != "kmr" or not str(brand or "").startswith("ai4k"):
        return None
    ed = json.loads(pathlib.Path(__file__).with_name("config.json").read_text(encoding="utf-8"))["editions"]
    ke = ed["ai4k"].get("kmr_edition")
    return "@" + ed[ke]["instagram_username"] if ke else None


def card_html(p, date_label, photo_uri=None, lang="ckb", brand=None):
    """Layouts (p["layout"]): photo cards -> "clean" (default, Hawlati style), "panel", "poster", "split"; no photo -> "classic".
    Vary layouts across a day's posts; all keep white-on-dark (or dark-on-light) high contrast."""
    e = html.escape
    L = LANGS[lang]
    color = COLORS.get(p.get("category", "canada"), "#c8102e")
    lay = p.get("layout") or ("clean" if photo_uri else "classic")
    if not photo_uri:
        lay = "classic"
    B = BRANDS.get(brand or "") or {}
    if B:
        en = B.get("en_latn", B["en"]) if lang == "ckb-latn" else B.get("en_kmr", B["en"]) if lang == "kmr" else B["en"]
        L = dict(L, page=B.get("name_kmr", B["name"]) if lang in LTR else B["name"], en=e(en), handle=ai4k_handle(brand, lang) or B["handle"])
        if B.get("regions"):
            L = dict(L, regions=B.get("regions_kmr") if lang in LTR else {k: v[0] for k, v in B["regions"].items()})
        color = B.get("colors", {}).get(p.get("category"), color)
    logo = (f'<div class="logo">{B.get("mark") or sun()}<div><div class="nm">{e(L["page"])}</div>'
            f'<div class="en">{L["en"]}</div></div></div>')
    tag = f'<div class="tag cat-{e(p.get("category", ""))}" style="background:{color}">{e(p["tag"])}</div>'
    reg = ""
    r = (p.get("region") or "").lower()
    REG = B.get("regions") or REGIONS
    if r in REG or p.get("region_name"):
        rname, rcol = REG.get(r, (p.get("region_name"), "#455a64"))
        rname = L["regions"].get(r, rname)
        if p.get("region_name"):
            rname = p["region_name"]
        pin = ('<svg viewBox="0 0 24 24" fill="#fff"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7z'
               'm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>')
        fl = HERE / "flags" / f"{B.get('flag_prefix', '')}{r}.svg"
        if fl.exists():
            pin = f'<img class="flag" src="{fl.resolve().as_uri()}" style="object-position:{FLAG_POS.get(r, "50% 50%")}">'
        name = "" if (REG_STYLE == "flag" and fl.exists()) else f"<span>{e(rname)}</span>"
        reg = f'<div class="reg{{IN}}{" only" if not name else ""}">{pin}{name}</div>'
    pts = ("<ol>" + "".join(f"<li>{e(x)}</li>" for x in p["points"]) + "</ol>") if p.get("points") else ""
    extra = ""
    if p.get("table"):
        extra += '<div class="rows">' + "".join(
            f'<div class="row"><div class="lb">{e(r[0])}</div>'
            + (f'<div class="old">{e(r[1])}</div>' if r[1] else "")
            + f'<div class="new">{e(r[2])}</div></div>' for r in p["table"]) + "</div>"
    if p.get("note"):
        extra += f'<div class="note">{e(p["note"])}</div>'
    if B and (brand or "").startswith("ai4k") and lang in MORE and p.get("more", True) is not False:
        extra += f'<div class="spacer"></div><div class="more">{e(p.get("more") or MORE[lang])}{ARROW}</div>'
    credit = e((p.get("photo") or {}).get("credit", ""))
    badge = f'<div class="badge">{logo}<div class="date">{e(date_label)}</div></div>'
    title = e(p["title"])
    if lay == "poster" and p.get("highlight") and e(p["highlight"]) in title:
        title = title.replace(e(p["highlight"]), f'<span class="hi">{e(p["highlight"])}</span>', 1)
    style = f"--c:{color}" + (f";--r:{rcol}" if reg else "")
    if lay == "classic" and reg:
        tag += reg.replace("{IN}", " in", 1)
    elif reg:
        tag += reg.replace("{IN}", "", 1)
    if lay == "panel":
        b = (f'<div class="ph" style="background-image:url(&quot;{photo_uri}&quot;)">{badge}{tag}<div class="cr">{credit}</div></div>'
             f'<div class="main"><h1>{title}</h1>{pts}{extra}<div class="spacer"></div></div>')
    elif lay == "poster":
        style += f';background-image:url(&quot;{photo_uri}&quot;)'
        b = (f'{badge}{tag}<div class="cr">{credit}</div>'
             f'<div class="main"><h1>{title}</h1>{pts}</div>')
    elif lay == "clean":
        sub = f'<div class="sub">{e(p["sub"])}</div>' if p.get("sub") else ""
        b = (f'<div class="bgph" style="background-image:url(&quot;{photo_uri}&quot;)"></div>'
             f'{reg.replace("{IN}", "")}<div class="main">{logo}<h1>{title}</h1>{sub}</div><div class="cr">{credit}</div>')
    elif lay == "split":
        light = p.get("split_bg") == "light"
        sb, sf = ("#e9edf2", "#07101f") if light else ("#0f1f36", "#fff")
        sub = f'<div class="sub">{e(p["sub"])}</div>' if p.get("sub") else ""
        b = (f'<div class="main" style="--sb:{sb};--sf:{sf}">{badge}<h1>{title}</h1></div>'
             f'<div class="ph" style="background-image:url(&quot;{photo_uri}&quot;)">{tag}<div class="cr">{credit}</div>{sub}</div>')
    else:
        big = (B.get("big") or sun("#ffffff")).replace("<svg ", '<svg class="sunbg" ')
        b = (f'<div class="hero">{big}<div class="top">{logo}<div class="date">{e(date_label)}</div></div>'
             f'{tag}<h1>{title}</h1></div><div class="main">{pts}{extra}<div class="spacer"></div></div>')
    b += (f'<div class="stripe"></div><div class="foot"><span>{L["src"]} <b>{e(p["source_name"])}</b></span>'
          f'<span class="h">{L["handle"]}</span></div>')
    css, d = (CSS + CSS_KMR, "ltr") if lang in LTR else (CSS, "rtl")
    if B:
        css += B["css"].replace("{{", "{").replace("}}", "}") + MORE_CSS + B.get("more_css", "")
        if lang in LTR and not B.get("kurdemalan_logo"):  # the brand's Kurdish-letter line under the logo is Latin here
            css += ".logo .en{font-family:Slab;direction:ltr;text-align:left;font-size:26px}.badge .logo .en{font-size:17px}"
            css += ".logo .nm{font-family:Slab;font-weight:700;font-size:62px}.badge .logo .nm{font-size:38px}.clean .logo .nm{font-size:46px}"
            css += ".badge .logo .nm{color:%s}" % B.get("badge_nm", "#fff")  # CSS_KMR makes it white; light badges need dark
    # No lang="ckb" on Sorani cards: the browser then shapes with the font's 'KUR ' language rules, and in Rudaw Bold those hold 1 of
    # its 6 joining features, which breaks ێ، ڵا and ە (owner: «شێواوە ... ێ، ڵ، ە»). Without a language the font's full default rules apply.
    hl = {"kmr": "kmr", "ckb-latn": "ckb-Latn"}.get(lang, "und")
    return (f'<!DOCTYPE html><html lang="{hl}" dir="{d}"><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body class="{lay}{" has-reg" if reg else ""}{" flagonly" if " only" in reg else ""}" style="{style}">{b}</body></html>')


# ---------------------------------------------------------------------------------------------------------------------
# Dengikurd "duo" card (owner, 2026-12-14): ONE post per story with BOTH dialects on the card, like @rudaw.diaspora:
# full-bleed photo, dark fade, a big Sorani headline (one key word in a red box), the Kurmanji headline under it,
# details in the caption, more on Telegram. Both headlines the same size (owner, 2026-12-14). Sorani headline in Rudaw Bold (owner, 2026-12-14: «فۆنتی دیار ... ڕووداو»). posts.json: a post with "kmr": {"title", "highlight", "caption", "telegram",
# "source_name"} next to the Sorani fields. Own look, own colours (black-red-gold), our logo; nothing of Rudaw's branding.
DUO_CSS = f"""
@font-face{{font-family:Head;src:url('{fu("56_Sarchia_Kurdish_Bold.ttf")}')}}
@font-face{{font-family:Head;src:url('{fu("RobotoSlab-Medium.ttf")}');unicode-range:{LAT}}}
@font-face{{font-family:Head;src:url('{fu(CKB_FONT)}');unicode-range:{ARAB}}}
@font-face{{font-family:Logo;src:url('{fu("57_Sarchia_Kurdistan.ttf")}')}}
@font-face{{font-family:Slab;src:url('{fu("RobotoSlab-Medium.ttf")}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{position:relative;background:#1d1e22 center/cover no-repeat;color:#fff;font-family:Head,sans-serif}}
.fade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,12,.55) 0,rgba(10,10,12,0) 17%,rgba(10,10,12,0) 34%,
  rgba(10,10,12,.72) 52%,rgba(10,10,12,.94) 70%,#0a0a0c 100%)}}
body.nophoto .fade{{background:radial-gradient(circle at 75% 20%,#2c2e34 0,#16171a 60%)}}
.sunbg{{position:absolute;right:-160px;top:-160px;width:720px;height:720px;opacity:.07}}
.badge{{position:absolute;top:34px;right:36px;display:flex;align-items:center;gap:16px;direction:rtl;
  background:rgba(17,18,20,.88);padding:12px 22px 12px 26px;border-radius:16px}}
.badge svg{{width:54px;height:54px}}
.badge .nm{{font-family:Logo;font-size:44px;line-height:1.05;-webkit-text-stroke:1.6px #fff;paint-order:stroke fill}}
.badge .en{{font-family:Slab;font-size:15px;letter-spacing:3px;color:#ffce00;direction:ltr;text-align:right;margin-top:3px}}
.cr{{position:absolute;left:18px;top:16px;font-family:Slab;font-size:16px;color:rgba(255,255,255,.92);background:rgba(0,0,0,.55);
  padding:4px 10px;border-radius:4px;max-width:560px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.block{{position:absolute;left:56px;right:56px;bottom:118px;display:flex;flex-direction:column;align-items:center;text-align:center}}
body.nophoto .block{{top:0;bottom:118px;justify-content:center}}
/* state label top-left, German name only (owner, 2026-12-14: «هی پارێزگاکە هەر وەکوو جاران لە سەرەوە بنووسە تەنیا بە
   ئەڵمانی»); none for news about all of Germany: the page is only about Germany */
.st{{position:absolute;top:40px;left:36px;display:flex;align-items:center;gap:12px;background:var(--r);color:#fff;
  font-family:Slab;font-size:30px;padding:6px 24px 8px 8px;border-radius:40px;border:4px solid #fff;box-shadow:0 4px 14px rgba(0,0,0,.4)}}
.st img{{width:50px;height:50px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px rgba(255,255,255,.9)}}
body.has-st .cr{{top:128px;left:36px}}
h1{{direction:rtl;font-weight:normal;font-size:var(--hs,78px);line-height:1.36;text-shadow:0 3px 18px rgba(0,0,0,.55)}}
h1 .hi{{white-space:nowrap;background:#dd0000;color:#fff;padding:0 18px 6px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-shadow:none}}
.bar{{width:150px;height:9px;margin:26px 0 22px;border-radius:5px;background:linear-gradient(90deg,#000 0 33.3%,#dd0000 33.3% 66.6%,#ffce00 66.6%);
  box-shadow:0 0 0 2px rgba(255,255,255,.25)}}
h2{{direction:ltr;font-family:Slab;font-weight:500;font-size:calc(var(--hs,78px) * .9);line-height:1.3;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.55)}}
h2 .hi{{white-space:nowrap;background:#dd0000;color:#fff;padding:0 16px 4px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-shadow:none}}  /* the same red box as Sorani (owner, 2026-12-14) */
.stripe{{position:absolute;left:0;right:0;bottom:84px;height:12px;background:linear-gradient(180deg,#000 0 33.3%,#dd0000 33.3% 66.6%,#ffce00 66.6%)}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:84px;background:#ffce00;color:#111214;display:flex;align-items:center;
  justify-content:space-between;padding:0 44px;direction:ltr}}
.foot .src{{font-family:Slab;font-size:26px}} .foot .src bdi{{font-family:Head;font-size:30px}}
.foot .src b{{font-weight:normal;font-size:28px}}
.foot .h{{font-family:Slab;font-size:26px;font-weight:bold;direction:ltr}}
"""
# Kurdemalan two-dialect card (owner, 2026-12-14: «بە هەمان شێوەی ئاڵمان بە شێوەی دوو زمانە», only @kurdemalan.ca):
# the same card in Canada's colours: red highlight, red-white-red bar and stripe, the footer in the province colour.
DUO_KM_CSS = """
h1 .hi,h2 .hi{background:#d52b1e}
.bar{background:linear-gradient(90deg,#d52b1e 0 30%,#fff 30% 70%,#d52b1e 70%)}
.stripe{background:linear-gradient(90deg,#d52b1e 0 30%,#fff 30% 70%,#d52b1e 70%);height:10px;bottom:84px}
.foot{background:var(--foot,#c8102e);color:#fff}
.badge{background:rgba(13,27,52,.9)} .badge .en{color:#f2b705}
"""
# Kurdemalan SE (owner, 2026-12-14: a fourth page, @kurdemalan.se, for Kurds in Sweden): the same duo card as Kurdemalan DE
# in Sweden's colours: the blue-yellow bar and stripe, a blue footer. The key words are COLOURED, not boxed (owner,
# 2026-12-14: «use different colors for the font as instructed before»): auto_hi_color picks the colour per photo; the
# yellow box below is only the fallback for a card without a photo.
DUO_SE_CSS = """
h1 .hi,h2 .hi{background:#fecc00;color:#0b2545}
.bar{background:linear-gradient(90deg,#006aa7 0 35%,#fecc00 35% 65%,#006aa7 65%)}
.stripe{background:linear-gradient(180deg,#006aa7 0 38%,#fecc00 38% 62%,#006aa7 62%);height:12px;bottom:84px}
.foot{background:#006aa7;color:#fff}
.badge{background:rgba(0,38,77,.9)} .badge .en{color:#fecc00}
"""
# ONE highlight colour per card, Swedish yellow OR Swedish blue, whichever suits the photo (owner, 2026-12-14: «لە یەک
# پۆستدا دوو ڕەنگ بۆ هایلایتی تێکست بەکار مەهێنە … هەر پۆستێک و ڕەنگێک بۆ هایلایت بە پێی وێنەکەی»); the blue is a
# brighter shade of the flag's, so it reads on a dark photo. Both headlines use the same colour.
# owner, 2026-12-14 (later): ANY colour that suits the photo, on every page («ئیتر خۆت بە پێی بەکگراوندەکە بزانە کامە ڕەنگ
# گونجاوە … دەستت ئاوەڵایە»). Each page lists its own flag colours first (a small preference), then the full palette.
FREE_HI_COLORS = [("#ffc400", 46, 0.02), ("#ff4d4d", 2, 0.04), ("#3ea6ff", 210, 0.04), ("#22d3ee", 188, 0.05),
                  ("#4ade80", 142, 0.05), ("#ff8a3d", 24, 0.06), ("#ff6fae", 330, 0.06), ("#c084fc", 275, 0.07),
                  ("#a3e635", 84, 0.07)]
SE_HI_COLORS = [("#fecc00", 48, 0.0), ("#3ea6ff", 210, 0.01)] + FREE_HI_COLORS
# Kurdemalan DE (owner, 2026-12-14: «هایلایتەکانی بگۆڕە لە ئەو هایلایتە پانەوە بۆ ڕەنگی فۆنت»): no more red box; ONE
# coloured-word colour per card, German gold or a bright German red, whichever suits the photo.
DE_HI_COLORS = [("#ffce00", 48, 0.0), ("#ff4d4d", 2, 0.01)] + FREE_HI_COLORS
# region pill: the Swedish name only (as the German page shows the state's German name); "se" = all Sweden, no pill
# all 21 Swedish counties (län) by their official letter codes; the pill shows the Swedish name, never translated
# (owner, 2026-12-14: «لە هەواڵەکانی سوێدیشدا ناوچە و پارێزگاکان بنووسە»); "city" adds the town: «Malmö · Skåne»
SE_REGIONS_KMR = {"se": "Hemû Swêd", "ab": "Stockholm", "c": "Uppsala", "d": "Södermanland", "e": "Östergötland",
                  "f": "Jönköping", "g": "Kronoberg", "h": "Kalmar", "i": "Gotland", "k": "Blekinge", "m": "Skåne",
                  "n": "Halland", "o": "Västra Götaland", "s": "Värmland", "t": "Örebro", "u": "Västmanland",
                  "w": "Dalarna", "x": "Gävleborg", "y": "Västernorrland", "z": "Jämtland", "ac": "Västerbotten",
                  "bd": "Norrbotten"}
_SE_COL = ["#1f5fa8", "#00838f", "#2e7d32", "#c62828", "#6a1b9a", "#ad5a00", "#455a64"]
SE_REGIONS = {k: ("", "#006aa7" if k == "se" else _SE_COL[i % len(_SE_COL)]) for i, k in enumerate(SE_REGIONS_KMR)}
BRANDS["se"] = dict(BRANDS["de"], **{"en": "KURDEMALAN SE", "en_kmr": "SWÊD", "handle": "@kurdemalan.se",
    "flag_prefix": "se-", "colors": {"sweden": "#006aa7"}, "regions": SE_REGIONS, "regions_kmr": SE_REGIONS_KMR, "duo_css": DUO_SE_CSS})
COUNTRY_BRANDS = ("de", "se")  # duo pages for one country (Kurdemalan DE, Kurdemalan SE)

KM_REGION_EN = {"bc": "British Columbia", "on": "Ontario", "qc": "Québec"}  # official names, never translated

# "text_pos": "top" (owner, 2026-12-14: «مەرج نیە تێکستەکە هەمیشە لە خوارەوە بێت», faces must never be under the text):
# the headlines sit at the top, under the logo, and the photo shows below them.
DUO_TOP_CSS = """
body.texttop{background:radial-gradient(circle at 75% 10%,#23262d 0,#0a0a0c 65%)}
body.texttop .fade{display:none}
body.textsplit .fade{background:linear-gradient(180deg,rgba(10,10,12,.92) 0,rgba(10,10,12,.78) 22%,rgba(10,10,12,0) 40%,
  rgba(10,10,12,0) 58%,rgba(10,10,12,.8) 76%,#0a0a0c 100%)}
body.textsplit .block.b1{top:150px;bottom:auto}
body.textsplit.has-st .block.b1{top:190px}
body.textsplit .block.b2 .bar{margin-top:0}
.tph{position:absolute;left:0;right:0;bottom:84px;top:700px;background:#0a0a0c center/cover no-repeat}
.tph:before{content:"";position:absolute;left:0;right:0;top:0;height:90px;background:linear-gradient(180deg,#0a0a0c,rgba(10,10,12,0))}
body.texttop .block{top:150px;bottom:auto}
body.texttop.has-st .block{top:190px}
body.texttop .cr{top:auto;bottom:108px;left:18px}
body.hitext h1 .hi,body.hitext h2 .hi{background:none!important;padding:0;color:var(--hic,#ff3b30);
  text-shadow:0 2px 3px rgba(0,0,0,.9),0 3px 18px rgba(0,0,0,.7)}
body.hitext.hi-gold{--hic:#ffc400} body.hitext.hi-red{--hic:#ff3b30}
"""

DUO_FIT_JS = """(() => {
  const b = document.querySelector('.block'), tt = document.body.classList.contains('texttop'),
        top = document.body.classList.contains('nophoto') ? 150 : 400;
  const sp = document.body.classList.contains('textsplit'), b2 = document.querySelector('.block.b2');
  const over = () => (sp ? (b.getBoundingClientRect().bottom > 560 || b2.getBoundingClientRect().top < 820 || b2.scrollWidth > b2.clientWidth + 1)
                      : tt ? b.getBoundingClientRect().bottom > 760 : b.firstElementChild.getBoundingClientRect().top < top)
                     || b.scrollWidth > b.clientWidth + 1;
  const fit = (() => {
    if (!over()) return 1;
    const els = [...document.querySelectorAll('h1, h2')].map(e => [e, parseFloat(getComputedStyle(e).fontSize)]);
    for (let s = 0.95; s >= 0.66; s -= 0.035) { els.forEach(([e, f]) => e.style.fontSize = (f * s) + 'px'); if (!over()) return s; }
    return 0; })();
  const ph = document.querySelector('.tph');  // text at the top: the photo fills the space under the text, never behind it
  if (ph) ph.style.top = (b.getBoundingClientRect().bottom + 28) + 'px';
  return fit; })()"""


def _hi(text, word):
    t = html.escape(text)
    w = html.escape(word or "")
    t = t.replace(w, f'<span class="hi">{w}</span>', 1) if w and w in t else t
    # numbers with % or a currency sign stay left-to-right inside a Sorani line («2.4%», not «%2.4»)
    return re.sub(r"(?<![\w.,])(\$?\d[\d.,]*(?:\s?[%٪€])?)", r'<bdi dir="ltr">\1</bdi>', t)


KM_BRAND = {"name": "کوردەماڵان", "en": "KURDEMALAN CANADA", "handle": "@kurdemalan.ca"}


def duo_html(p, iso_date, photo_uri=None, brand="de"):
    e = html.escape
    B = BRANDS.get(brand) if brand in COUNTRY_BRANDS else BRANDS["de"]
    km = p["kmr"]
    if brand not in COUNTRY_BRANDS:  # Kurdemalan (Canada)
        B = KM_BRAND
        r = (p.get("region") or "ca").lower()
        col = REGIONS.get(r, ("", "#c8102e"))[1]
        st = ""
        if r != "ca" and r in KM_REGION_EN:  # the province's official name; none for news about all of Canada
            fl = HERE / "flags" / f"{r}.svg"
            flag = f'<img src="{fl.resolve().as_uri()}" style="object-position:{FLAG_POS.get(r, "50% 50%")}">' if fl.exists() else ""
            st = f'<div class="st" style="--r:{col}">{flag}<span>{e(KM_REGION_EN[r])}</span></div>'
        return _duo_page(p, km, B, st, photo_uri, DUO_KM_CSS, f"--foot:{col}")
    r = (p.get("region") or brand).lower()
    st = ""
    if r != brand:  # the state's own German name (Nordrhein-Westfalen), never translated; other places: "region_de"
        name = p.get("region_de") or p.get("region_local") or B["regions_kmr"].get(r) or km.get("region_name") or p.get("region_name") or ""
        if p.get("city") and name and p["city"] != name:  # Kurdemalan SE: «Botkyrka · Stockholm», «Malmö · Skåne»
            name = f'{p["city"]} · {name}'
        elif p.get("city"):
            name = p["city"]
        col = B["regions"].get(r, ("", "#455a64"))[1]
        fl = HERE / "flags" / f"{B['flag_prefix']}{r}.svg"
        flag = f'<img src="{fl.resolve().as_uri()}">' if fl.exists() else ""
        if name:
            st = f'<div class="st" style="--r:{col}">{flag}<span>{e(name)}</span></div>'
    return _duo_page(p, km, B, st, photo_uri, B.get("duo_css", ""))


HI_STYLE = ""  # posts.json top-level "hi_style" sets it for the whole run

# Coloured highlight words (owner, 2026-12-14: «the color of the words should change, not the background … It depends on
# your background … see where which color fits more»). Kurdemalan cards pick, per card, the colour that clashes least with
# the photo behind the headlines; "hi_color": "#hex" on a post overrides it.
HI_COLORS = [("#ffc400", 46, 0.0)] + FREE_HI_COLORS[1:]  # Kurdemalan Canada: any colour that suits the photo


def auto_hi_color(photo, text_pos=None, pos=None, colors=None):
    """The highlight colour that stands out most from the photo under the text (gold when the photo has little colour)."""
    HI_COLORS = colors or globals()["HI_COLORS"]
    if text_pos == "top":  # the text sits on the plain dark top, not on the photo
        return HI_COLORS[0][0]
    try:
        from PIL import Image
        import colorsys
        im = Image.open(photo).convert("RGB")
    except Exception:
        return HI_COLORS[0][0]
    w, h = im.size
    if w / h > 0.8:  # cover-crop to the card's 4:5, honouring photo.pos ("25% 50%")
        nw = int(h * 0.8)
        fx = float((pos or "50%").split()[0].rstrip("%") or 50) / 100 if pos else 0.5
        x0 = int((w - nw) * fx); im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / 0.8); y0 = (h - nh) // 2; im = im.crop((0, y0, w, y0 + nh))
    im = im.resize((90, 112))
    rows = [(0, 50), (62, 106)] if text_pos == "split" else [(56, 106)]
    px = [im.getpixel((x, y)) for a, b in rows for y in range(a, b) for x in range(90)]
    hues = []
    for r, g, b in px:
        hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if ss > 0.25 and vv > 0.18:
            hues.append(hh * 360)
    if len(hues) < len(px) * 0.04:
        return HI_COLORS[0][0]
    def clash(c):
        return sum(1 for x in hues if min(abs(x - c), 360 - abs(x - c)) < 35) / len(px)
    return min(HI_COLORS, key=lambda c: clash(c[1]) + c[2])[0]


def swipe(color, top):
    """The arrow on a carousel's cover and slides, so people see there is more to swipe to (the owner, 2026-12-21)."""
    return (f'<div style="position:absolute;right:26px;top:{top}px;width:104px;height:104px;border-radius:50%;background:{color};color:#10131c;'
            'display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 7px rgba(255,255,255,.28),0 6px 22px rgba(0,0,0,.55);z-index:9">'
            '<svg viewBox="0 0 24 24" width="66" height="66"><path d="M4 12h15m0 0l-6.5-6.5M19 12l-6.5 6.5" fill="none" stroke="currentColor" '
            'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')


# The same arrow on an AI4Kurdistan carousel (the owner, 2026-12-22), on every card but the last. Those cards are full of text, so it is
# placed after the text has its final size: on the photo just above the panel, or in the free band between headline and points
# (else under the last point). Returns false when there is no free place for it.
AI4K_SWIPE_JS = """((html) => {
  const box = e => e.getBoundingClientRect(), h1 = box(document.querySelector('h1'));
  const lis = [...document.querySelectorAll('.main li, .main .row, .main .note')].map(box);
  const ph = document.querySelector('body.panel .ph'), foot = box(document.querySelector('.stripe')).top;
  let bands;
  if (ph) { const low = Math.max(...[...ph.children].map(e => box(e).bottom)); bands = [[low, box(document.querySelector('.main')).top]]; }
  else bands = [[h1.bottom, lis.length ? lis[0].top : foot], [lis.length ? lis[lis.length - 1].bottom : h1.bottom, foot]];
  for (const [a, b] of bands) {
    const size = Math.min(104, b - a - 14);
    if (size < 72) continue;
    const top = ph ? b - size - 22 : (a + b - size) / 2;
    document.body.insertAdjacentHTML('beforeend', html);
    const el = document.body.lastElementChild;
    el.style.top = Math.max(top, a + 7) + 'px'; el.style.width = el.style.height = size + 'px';
    return true;
  }
  return false; })"""


def _duo_page(p, km, B, st, photo_uri, extra_css="", body_vars=""):
    e = html.escape
    logo = (f'<div class="badge">{sun()}<div><div class="nm">{e(B["name"])}</div><div class="en">{e(B["en"])}</div></div></div>')
    src_ck, src_km = p.get("source_name_orig") or p.get("source_name", ""), ""
    credit = e((p.get("photo") or {}).get("credit", ""))
    body_cls = ({"top": "texttop", "split": "textsplit"}.get(p.get("text_pos"), "")) if photo_uri else "nophoto"
    # owner, 2026-12-14: «the color of the words should change, not the background» -> "hi_style": "red" | "gold"
    hs = p.get("hi_style") or HI_STYLE
    if hs in ("red", "gold"):
        body_cls = (body_cls + f" hitext hi-{hs}").strip()
    elif hs != "box" and (p.get("hi_color") or p.get("_hic")):
        body_cls = (body_cls + " hitext").strip()
        body_vars = (body_vars + ";" if body_vars else "") + f"--hic:{p.get('hi_color') or p['_hic']}"
    pos = (p.get("photo") or {}).get("pos")  # e.g. "25% 50%": which part of a wide photo the card keeps
    bg = (f' style="background-image:url(&quot;{photo_uri}&quot;){";background-position:" + e(pos) if pos else ""}"'
          if photo_uri else "")
    big = "" if photo_uri else sun("#ffffff").replace("<svg ", '<svg class="sunbg" ')
    tph = ""
    if "texttop" in body_cls.split():  # the photo goes in its own box under the headlines
        tph = f'<div class="tph"{bg}></div>'
        bg = ""
    if body_vars:
        bg = (bg[:-1] + ";" + body_vars + '"') if bg else f' style="{body_vars}"'
    return (f'<!DOCTYPE html><html lang="und"><head><meta charset="utf-8"><style>{DUO_CSS}{DUO_TOP_CSS}{extra_css}</style></head>'
            f'<body class="{body_cls}{" has-st" if st else ""}"{bg}>{tph}<div class="fade"></div>{big}{logo}{st}'
            + (f'<div class="cr">{credit}</div>' if photo_uri and credit else "")
            + (f'<div class="block b1"><h1>{_hi(p["title"], p.get("highlight"))}</h1></div>'
               f'<div class="block b2"><div class="bar"></div><h2>{_hi(km["title"], km.get("highlight"))}</h2></div>'
               if "textsplit" in body_cls else
               f'<div class="block"><h1>{_hi(p["title"], p.get("highlight"))}</h1><div class="bar"></div>'
               f'<h2>{_hi(km["title"], km.get("highlight"))}</h2></div>')
            + (swipe(p.get("hi_color") or p.get("_hic") or "#fecc00", 540) if p.get("slides") else "")
            + f'<div class="stripe"></div><div class="foot"><span class="src">Çavkanî/<bdi>سەرچاوە</bdi>: <b>{e(src_ck)}</b></span>'
              f'<span class="h">{e(B["handle"])}</span></div></body></html>')


# Carousel slides after the cover and the Instagram Story picture (owner's rules for Kurdemalan SE, 2026-12-15).
# posts.json: "slides": [{"title", "text", "kmr": {"title", "text"}}, ...] (3 or 4; the cover is slide 1), and
# "format": "story" for a minor item that goes out as a Story instead of a feed post.
SLIDE_WORDS = 20  # both dialects together, so it stays readable on a phone
SLIDE_CSS = """
body.slide .fade{background:rgba(8,12,22,.86)}
.blur{position:absolute;inset:-60px;background:center/cover no-repeat;filter:blur(22px)}
.cnt{position:absolute;top:44px;left:44px;font-family:Slab;font-size:34px;color:#fff;background:rgba(0,0,0,.45);padding:8px 24px;border-radius:34px}
.sl{position:absolute;left:70px;right:70px;top:190px;bottom:130px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.sl h1{font-size:88px;color:var(--hic,#fecc00)} .sl .tx{direction:rtl;font-size:64px;line-height:1.5;margin-top:14px}
.sl h2{font-size:76px;color:var(--hic,#fecc00)} .sl .tk{direction:ltr;font-family:Slab;font-size:56px;line-height:1.4;margin-top:14px}
.sl .bar{margin:44px 0 38px}
"""
KM_SLIDE_CSS = "html body.slide .fade{background:rgba(8,12,22,.58)} html body.slide .blur{filter:blur(9px)}"  # Canada: the photo stays visible
SLIDE_FIT_JS = """(() => { const b = document.querySelector('.sl'), els = [...b.querySelectorAll('h1,h2,.tx,.tk')].map(e => [e, parseFloat(getComputedStyle(e).fontSize)]);
  const over = () => b.scrollHeight > b.clientHeight + 1 || b.scrollWidth > b.clientWidth + 1;
  for (let s = 1; s >= 0.7; s -= 0.05) { els.forEach(([e, f]) => e.style.fontSize = (f * s) + 'px'); if (!over()) return s; }
  return 0; })()"""


def slide_words(s):
    k = s.get("kmr") or {}
    return sum(len(str(x).split()) for x in (s.get("title", ""), s.get("text", ""), k.get("title", ""), k.get("text", "")))


def slide_html(p, s, n, total, photo_uri, brand):
    e = html.escape
    k = s["kmr"]
    B = BRANDS[brand] if brand in COUNTRY_BRANDS else {**KM_BRAND, "duo_css": DUO_KM_CSS + KM_SLIDE_CSS}  # else: Kurdemalan (Canada)
    foot = "" if brand in COUNTRY_BRANDS else ";--foot:" + REGIONS.get((p.get("region") or "ca").lower(), ("", "#c8102e"))[1]
    own = s.get("photo") or {}  # a slide may have its own photo (owner, 2026-12-21): shown sharp, with its credit
    photo_uri = own.get("_uri") or photo_uri
    pos = f';background-position:{e(own["pos"])}' if own.get("pos") else ""
    own_css = ("html body.slide .blur{filter:none;inset:0} html body.slide .fade{background:linear-gradient(rgba(8,12,22,.25),rgba(8,12,22,.68) 24%,rgba(8,12,22,.68) 76%,rgba(8,12,22,.45))}"
               ".cr2{position:absolute;top:118px;left:46px;font-family:Slab;font-size:17px;color:#fff;background:rgba(0,0,0,.45);padding:3px 10px;border-radius:4px}") if own.get("_uri") else ""
    return (f'<!DOCTYPE html><html lang="und"><head><meta charset="utf-8"><style>{DUO_CSS}{B.get("duo_css", "")}{SLIDE_CSS}{own_css}</style></head>'
            f'<body class="slide" style="--hic:{p.get("hi_color") or p.get("_hic") or "#fecc00"}{foot}">'
            f'<div class="blur" style="background-image:url(&quot;{photo_uri}&quot;){pos}"></div><div class="fade"></div>'
            f'{"<div class=cr2>" + e(own.get("credit", "")) + "</div>" if own.get("_uri") and own.get("credit") else ""}'
            f'<div class="badge">{sun()}<div><div class="nm">{e(B["name"])}</div><div class="en">{e(B["en"])}</div></div></div>'
            f'<div class="cnt">{n}/{total}</div><div class="sl"><h1>{_hi(s["title"], "")}</h1><div class="tx">{_hi(s.get("text", ""), "")}</div>'
            f'<div class="bar"></div><h2>{_hi(k["title"], "")}</h2><div class="tk">{_hi(k.get("text", ""), "")}</div></div>'
            + (swipe(p.get("hi_color") or p.get("_hic") or "#fecc00", 1112) if n < total else "") +
            f'<div class="stripe"></div><div class="foot"><span class="src">Çavkanî/<bdi>سەرچاوە</bdi>: '
            f'<b>{e(p.get("source_name_orig") or p.get("source_name", ""))}</b></span><span class="h">{e(B["handle"])}</span></div></body></html>')


def extra_pictures(pg, out, slug, p, photo_uri, brand):
    """The slides after the cover ({slug}-s2.jpg ...) and the 9:16 Story picture ({slug}-story.jpg). Returns what does not fit."""
    bad = []
    for old in [*out.glob(f"{slug}-s[0-9].jpg"), *out.glob(f"{slug}-story.jpg")]:
        old.unlink()  # from an earlier render
    slides = p.get("slides") or []
    if slides and not 3 <= len(slides) <= 4:
        raise SystemExit(f"{slug}: a carousel has 4 or 5 slides, so \"slides\" needs 3 or 4 (the cover is slide 1).")
    for n, s in enumerate(slides, 2):
        w = slide_words(s)
        if w > SLIDE_WORDS:
            print(f"{slug} slide {n}: {w} words, at most {SLIDE_WORDS} (both dialects together)"); bad.append(f"{slug}-s{n}")
        if (s.get("photo") or {}).get("file"):
            sp = pathlib.Path(s["photo"]["file"])
            sp = sp if sp.is_absolute() else pathlib.Path(p.get("_dir") or out) / sp
            if not sp.exists():
                raise SystemExit(f"{slug} slide {n}: photo file not found: {sp}")
            s = {**s, "photo": {**s["photo"], "_uri": sp.resolve().as_uri()}}
        h = out / f"{slug}-s{n}.html"
        h.write_text(slide_html(p, s, n, len(slides) + 1, photo_uri, brand), encoding="utf-8")
        pg.goto(h.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        fit = pg.evaluate(SLIDE_FIT_JS)
        pg.screenshot(path=str(out / f"{slug}-s{n}.jpg"), type="jpeg", quality=92)
        print(("ok " if fit else "OVERFLOW ") + str(out / f"{slug}-s{n}.jpg"))
        if not fit:
            bad.append(f"{slug}-s{n}")
    if p.get("format") == "story":  # the card in the middle of a 9:16 picture, its own blurred copy behind it
        u = (out / f"{slug}.jpg").as_uri()
        h = out / f"{slug}-story.html"
        h.write_text(f'<body style="margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;background:#0a0a0c">'
                     f'<img src="{u}" style="position:absolute;left:-210px;top:-60px;height:2040px;width:1500px;object-fit:cover;filter:blur(38px) brightness(.5)">'
                     f'<img src="{u}" style="position:absolute;left:54px;top:277px;width:972px;border-radius:28px"></body>', encoding="utf-8")
        pg.set_viewport_size({"width": 1080, "height": 1920})
        pg.goto(h.as_uri()); pg.wait_for_timeout(300)
        pg.screenshot(path=str(out / f"{slug}-story.jpg"), type="jpeg", quality=92)
        pg.set_viewport_size({"width": 1080, "height": 1350})
        print("ok " + str(out / f"{slug}-story.jpg"))
    return bad


def launch_chromium(pw):
    """Launch Chromium. If the browser build that this Playwright version expects is not
    installed (e.g. pip installed a newer Playwright than the pre-installed browser), fall
    back to any Chromium already on the machine (/opt/pw-browsers, ~/.cache/ms-playwright)."""
    try:
        return pw.chromium.launch()
    except Exception as first:
        if "Executable doesn't exist" not in str(first):
            raise
        import glob, os
        roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or "", "/opt/pw-browsers",
                 os.path.expanduser("~/.cache/ms-playwright")]
        pats = ["chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
                "chromium-*/chrome-linux*/chrome", "chromium/chrome-linux*/chrome"]
        cands = sorted({c for r in roots if r for pat in pats for c in glob.glob(os.path.join(r, pat))},
                       reverse=True)
        for exe in cands:
            try:
                br = pw.chromium.launch(executable_path=exe)
                print(f"(render: using pre-installed browser {exe})", file=sys.stderr)
                return br
            except Exception:
                continue
        raise SystemExit("render: no Chromium found. Run: python -m playwright install chromium") from first


def main():
    from playwright.sync_api import sync_playwright
    import fontcheck; fontcheck.check()
    posts_file = pathlib.Path(sys.argv[1]).resolve()
    data = json.loads(posts_file.read_text(encoding="utf-8"))
    global HI_STYLE
    HI_STYLE = data.get("hi_style", "")
    out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
    lang = data.get("lang", "ckb")
    if lang not in LANGS:
        raise SystemExit(f'posts.json "lang" must be one of {list(LANGS)}')
    date_label = kurdish_date(data["date"], lang)
    if data.get("brand") == "ai4k":
        pick_look(data["posts"])
        posts_file.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")  # keep the chosen looks
    bad = []
    with sync_playwright() as pw:
        br = launch_chromium(pw)
        pg = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        jobs = []
        for i, p in enumerate(data["posts"], 1):
            if data.get("brand") == "ai4k" and p.get("slides"):
                # AI4Kurdistan carousel (the owner, 2026-12-22): cover + 2-4 slides {"title", "points", "photo"}; {slug}-s2.jpg ...
                if not 2 <= len(p["slides"]) <= (4 if p.get("category") == "learn" else 9):
                    raise SystemExit(f'{p["slug"]}: an AI4K carousel is the cover + 2 to 4 "slides" (a course: its Telegram album holds 10 cards; a big report may have up to 9).')
                jobs.append((i, {**p, "more": False, "_arrow": True}, p.get("lang") or lang, ""))
                for n, s in enumerate(p["slides"], 2):
                    last = n == len(p["slides"]) + 1
                    q = {k: v for k, v in p.items() if k not in ("photo", "layout", "table", "note", "more")}
                    q.update(s, _arrow=not last, layout="panel" if s.get("photo") else "classic")
                    if not last:
                        q["more"] = False  # only the last card says that the rest is in the caption
                    jobs.append((i, q, p.get("lang") or lang, f"-s{n}"))
                continue
            jobs.append((i, p, p.get("lang") or lang, ""))
            if p.get("latin"):  # AI4Kurdistan: slide 2 = the same post in Latin letters
                jobs.append((i, {**p, **p["latin"]}, "ckb-latn", "-latin"))
        for i, p, lang, suffix in jobs:
            date_label = kurdish_date(data["date"], lang)
            slug = f'{i:02d}-{p["slug"]}{suffix}'
            h = out / f"{slug}.html"
            photo_uri = None
            if (p.get("photo") or {}).get("file"):
                ph = pathlib.Path(p["photo"]["file"])
                ph = ph if ph.is_absolute() else posts_file.parent / ph
                if not ph.exists():
                    raise SystemExit(f"{slug}: photo file not found: {ph}")
                if not p["photo"].get("credit") and not p["photo"].get("owner"):  # owner-supplied photo: no credit needed
                    raise SystemExit(f"{slug}: photo needs a credit (author / licence)")
                photo_uri = ph.resolve().as_uri()
            brand = p.get("brand") or data.get("brand")
            if not photo_uri and not str(brand or "").startswith("ai4k"):
                # the owner, 2026-12-14: «هەواڵەکان بێوێنە بڵاو مەکەوە»; a photo from any website is fine (PROMPT.md §3b)
                raise SystemExit(f"{slug}: no photo. Every post needs one (owner, 2026-12-14): take the source article's "
                                 "og:image or any good photo from the web, see PROMPT.md §3b / DE_PROMPT.md «Photos»")
            if brand == "ai4k":
                brand = "ai4k-" + p["look"]
            if isinstance(p.get("kmr"), dict) and not str(brand or "").startswith("ai4k"):
                # two-dialect card: Dengikurd, and Kurdemalan Sorani page (owner, 2026-12-14)
                # coloured words per photo on every page (owner, 2026-12-14): Kurdemalan Canada, SE and, since the same day, DE
                if photo_uri and not p.get("hi_color"):
                    p["_hic"] = auto_hi_color(ph, p.get("text_pos"), (p.get("photo") or {}).get("pos"),
                                              {"se": SE_HI_COLORS, "de": DE_HI_COLORS}.get(brand))
                h.write_text(duo_html(p, data["date"], photo_uri, brand if brand in COUNTRY_BRANDS else "km"), encoding="utf-8")
                pg.goto(h.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
                fit = pg.evaluate(DUO_FIT_JS)
                pg.screenshot(path=str(out / f"{slug}.jpg"), type="jpeg", quality=92)
                print(("OVERFLOW " if not fit else "ok ") + str(out / f"{slug}.jpg"))
                if not fit:
                    bad.append(slug)
                # carousels on every Kurdemalan page; Canada («km») since 2026-12-21 (guides to Canadian life)
                p["_dir"] = str(posts_file.parent)
                bad += extra_pictures(pg, out, slug, p, photo_uri, brand if brand in COUNTRY_BRANDS else "km")
                continue
            h.write_text(card_html(p, date_label, photo_uri, lang, brand), encoding="utf-8")
            pg.goto(h.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            if lang == "ckb" and CKB_SCALE != 1:
                pg.evaluate(GROW_JS + f"({CKB_SCALE})")  # bigger Sorani text, so it reads as well as the Kurmanji card
            if lang == "ckb" and not CKB_STROKE:
                pg.evaluate(UNSTROKE_JS)  # Rudaw is drawn as it is, with no outline round the Kurdish letters
            pg.evaluate(FIT_JS)  # if the text no longer fits, shrink it a little (down to 64%) until it does
            # overflow check: footer must end inside the card, spacer must not be negative
            over = pg.evaluate("(() => { const f=document.querySelector('.foot').getBoundingClientRect();"
                               " const m=document.querySelector('.main');"
                               " return f.bottom > 1351 || m.scrollHeight > m.clientHeight + 1; })()")
            if str(brand or "").startswith("ai4k") and (p.get("_arrow") or data.get("carousel") and i < len(data["posts"])):
                if not pg.evaluate(AI4K_SWIPE_JS + f"({json.dumps(swipe('#c9a227', 0))})"):
                    print(f"NO ROOM for the carousel arrow on {slug}: shorten the text")
                    bad.append(slug)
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
