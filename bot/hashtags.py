"""Hashtag rules for Kurdemalan and AI4Kurdistan (the owner, 2026-12-11).

Instagram allows at most 5 hashtags per post (since December 2025), and says a few specific hashtags work better
than many general ones. Hashtags help people find a post in search; they do not raise reach by themselves.
So every caption ends with at most 5 hashtags, most useful first:
  1. the most searched English tag for the place or topic (#Vancouver, #TorontoEvents, #CanadaImmigration, #IRCC)
  2. the event's or programme's own name when there is one (#ŞevaHenarî, #CanadaChildBenefit)
  3. a Kurdish-community or topic tag people really use (#Kurdish, #KurdishCanadian, #KurdishCulture, #AI)
  4. a seasonal tag only in its season (#ŞewÇile and #YaldaNight in December, #Newroz in March)
  5. a big tag of the Kurdish community, last: #Kurdistan, #Kurdish, #Kurd, #کوردستان, #کورد
NO BRAND TAG on any page (the owner, 2026-12-24: «لە هەشتەگەکاندا کوردەماڵان مەنووسە. هەشتەگێک دابنێ کە خەڵک زۆر بەکاری دەهێنن»):
never #کوردەماڵان, #Kurdemalan, #KurdemalanDE: nobody searches for them. Only tags that many people really use.
AI4Kurdistan (the owner, 2026-12-21, replaces the fixed line of 2026-12-11): Kurdish and Farsi hashtags chosen for EACH
story, never the same line every time; 4 or 5 tags, at most 2 of them general AI tags, the rest about this story's own
subject. Sorani posts: Sorani + Farsi. Kurmanji posts: Kurmanji + Turkish (the owner, 2026-12-22). See AI4K_PROMPT.md §5.
Dengikurd (owner, 2026-12-14): a mix of the three languages, exactly like
  #Kindergeld #Deutschland #کوردستان #KurdênAlman #Kurdistan
  (German topic or place tags first, then one Sorani tag, one Kurmanji tag, a big Kurdish tag last).
Never a "free" hashtag (#بەخۆڕایی, #بەلاش, #Belaş, #Free), never a brand tag.

    python bot/hashtags.py check posts.json      # what wordcheck.py runs
    python bot/hashtags.py retro ckb|kmr [OUT.md]
        lists the posts live on that Instagram account (needs the Instagram auth, as publish.py) and gives each one a
        new hashtag line by these rules, for the owner to paste in the Instagram app (the API cannot edit captions).
"""
import json, pathlib, re, sys

MAX = 5
TAG = re.compile(r"#[^\s#]+")
BIG_KU = ["#Kurdistan", "#کوردستان", "#Kurdish", "#Kurd", "#کورد"]   # the most used tags of the Kurdish community
KU_LATIN = {"#kurdistan", "#kurd", "#kurdi", "#kurdish"}
OLD_BRAND = {"#کوردەماڵان", "#کوردانی_کەنەدا", "#Kurdemalan", "#KurdênKanadayê", "#AI4Kurdistan", "#Dengikurd", "#KurdemalanDE", "#KurdemalanSE"}
BANNED = {"#بەخۆڕایی", "#بەلاش", "#بێبەرامبەر", "#belaş", "#free", "#freeevent", "#freeevents"}
DEFAULT_EN = {"ckb": "#Canada", "kmr": "#Canada", "de": "#Deutschland", "se": "#Sverige"}
# AI4Kurdistan: the general AI tags. At most 2 per post, so that at least 2 tags are about the story itself.
AI4K_GENERAL = {"#ژیریی_دەستکرد", "#ژیری_دەستکرد", "#jîriyaçêkirî", "#هوش_مصنوعی", "#yapayzeka"}
# Kurmanji posts (@ai4kurdistan_k): "Use trending Kurmanji and Turkish AI sector hashtags for the new page" (the owner, 2026-12-22).
# Both are written in Latin letters: a tag with ê î û x w q counts as Kurmanji, one with ğ ı ö ü as Turkish, the others by these lists.
KMR_TAGS = {"#kurdistan", "#zanist", "#ziman", "#werger", "#zarok", "#malbat", "#kar", "#pere", "#civak", "#deng", "#huner", "#dadgeh",
            "#perwerde", "#roman", "#dan", "#kurs", "#çav"}
TR_TAGS = {"#yapayzeka", "#teknoloji", "#teknolojihaberleri", "#yapayzekaetiği", "#yapayzekanedir", "#bilim", "#robotik", "#radyoloji",
           "#ekonomi", "#verimlilik", "#ebeveyn", "#kodlama", "#matematik", "#biyoloji", "#psikoloji", "#hukuk", "#oyuncak", "#eticaret",
           "#sahteuygulama", "#sesklonlama", "#girişimcilik", "#çeviri", "#işilanları"}
AI4K_REPEAT_DAYS = 14  # no other story of the last 14 days may have the same set of tags


def dialect(caption):
    # Ignore the hashtags: the Kurmanji line has Arabic-script tags too.
    text = TAG.sub("", caption or "")
    return "ckb" if any("\u0600" <= c <= "\u06ff" for c in text) else "kmr"


def tags(caption):
    seen, out = set(), []
    for t in TAG.findall(caption or ""):
        t = t.rstrip(".,،;:!?»)")
        if t.lower() not in seen:
            seen.add(t.lower()); out.append(t)
    return out


def latin(t):
    return bool(re.search(r"[A-Za-z]", t))


def script(t):
    """Language of a hashtag: "ckb", "fa", "ar" or "latin" (by its letters)."""
    if not re.search(r"[\u0600-\u06ff]", t):
        return "latin"
    if re.search(r"[ێۆەڕڵڤ]|وو|کورد|[#_]ئ", t):
        return "ckb"
    if re.search(r"[ةيكىأإؤ]", t) or re.match(r"#ال", t):
        return "ar"
    return "fa"


def ai4k_kmr_problems(ts):
    err, low = [], [t.lower() for t in ts]
    if not 4 <= len(ts) <= MAX:
        err.append(f"{len(ts)} hashtags: AI4Kurdistan uses 4 or 5")
    if sum(t in AI4K_GENERAL for t in low) > 2:
        err.append("at most 2 general AI tags (#JîriyaÇêkirî, #YapayZeka): use tags about this story's own subject")
    tr = [t for t in low if t in TR_TAGS or re.search(r"[ğıöü]", t)]
    ku = [t for t in low if t not in tr and (t in KMR_TAGS or re.search(r"[êîûxwq]", t))]
    if len(ku) < 2:
        err.append("add Kurmanji tags, at least 2 (e.g. #Fêrbûn, #Ewlehî, #Tenduristî)")
    if not tr:
        err.append("add a Turkish tag people really use (e.g. #YapayZeka, #Teknoloji, #SiberGüvenlik)")
    bad = [t for t in ts if re.search(r"[\u0600-\u06ff]", t)]
    if bad:
        err.append(f"Kurmanji posts: Kurmanji and Turkish hashtags only (the owner, 2026-12-22), not {' '.join(bad)}")
    if any("-" in t for t in ts):
        err.append("Instagram cuts a hashtag at a hyphen")
    bad = [t for t in ts if t in OLD_BRAND]
    if bad:
        err.append(f"no brand tag on AI4Kurdistan: {' '.join(bad)}")
    return err


def ai4k_problems(ts, lang):
    if lang == "kmr":
        return ai4k_kmr_problems(ts)
    err, kinds = [], [script(t) for t in ts]
    if not 4 <= len(ts) <= MAX:
        err.append(f"{len(ts)} hashtags: AI4Kurdistan uses 4 or 5")
    general = [t for t in ts if t.lower() in AI4K_GENERAL]
    if len(general) > 2:
        err.append(f"at most 2 general AI tags, not {' '.join(general)}: use tags about this story's own subject")
    if lang not in [{"latin": "kmr"}.get(k, k) for k in kinds]:
        err.append("add a tag in the post's own dialect (" + ("Sorani" if lang == "ckb" else "Kurmanji") + ")")
    if "fa" not in kinds:
        err.append("add a Farsi tag (e.g. #امنیت_سایبری, #برنامه_نویسی, #آموزش_هوش_مصنوعی)")
    bad = [t for t, k in zip(ts, kinds) if k == "ar" or t.lower() in ("#yapayzeka", "#yapayzekâ")
           or (k == "latin" and lang == "ckb")]
    if bad:
        err.append(f"Kurdish and Farsi hashtags only (the owner, 2026-12-21), not {' '.join(bad)}")
    if any("\u200c" in t or "-" in t for t in ts):
        err.append("Instagram cuts a hashtag at a short space (ZWNJ) or a hyphen: join the words with «_»")
    bad = [t for t in ts if t in OLD_BRAND]
    if bad:
        err.append(f"no brand tag on AI4Kurdistan: {' '.join(bad)}")
    return err


def ai4k_repeats(path, data):
    """Errors for AI4Kurdistan stories whose hashtags are the same set as another story's (this run or the last 14 days)."""
    import datetime
    path, seen = pathlib.Path(path).resolve(), {}
    folder = pathlib.Path(__file__).resolve().parent.parent / "images/ai4k"
    today = datetime.date.fromisoformat(data["date"]) if data.get("date") else datetime.date.today()
    for f in sorted(folder.glob("*/posts.json")):
        m = re.match(r"\d{4}-\d\d-\d\d", f.parent.name)
        if f.resolve() == path or not m or abs((today - datetime.date.fromisoformat(m.group(0))).days) > AI4K_REPEAT_DAYS:
            continue
        try:
            old = json.loads(f.read_text(encoding="utf-8")).get("posts", [])
        except (ValueError, OSError):
            continue
        for p in old:
            seen.setdefault(frozenset(t.lower() for t in tags(p.get("caption", ""))), p.get("slug"))
    err = []
    for p in data.get("posts", []):
        key = frozenset(t.lower() for t in tags(p.get("caption", "")))
        if key and seen.get(key, p.get("slug")) != p.get("slug"):
            err.append((p.get("slug"), f"the same hashtags as the story «{seen[key]}»: choose tags for this story"))
        seen.setdefault(key, p.get("slug"))
    return err


def problems(caption, edition, duo=False):
    """Errors that must stop publishing, and warnings."""
    ts, err, warn = tags(caption), [], []
    if edition == "ai4k":
        return ai4k_problems(ts, dialect(caption)), warn
    if len(ts) > MAX:
        err.append(f"{len(ts)} hashtags: Instagram allows {MAX}. Keep the {MAX} most useful (see bot/hashtags.py)")
    bad = [t for t in ts if t.lower() in BANNED]
    if bad:
        err.append(f"no 'free' hashtag: {' '.join(bad)}")
    brands = [t for t in ts if t in OLD_BRAND]
    if brands:
        err.append(f"no brand tag (the owner, 2026-12-24), not {' '.join(brands)}: use a tag many people use, e.g. {' '.join(BIG_KU)}")
    if edition in ("de", "se"):  # Kurdemalan SE (2026-12-14): the same mix with Swedish tags. Dengikurd (owner, 2026-12-14): «تێکەڵێک لە هەشتەگی سۆرانی و کرمانجی و ئەڵمانی»
        body = [t for t in ts if t not in OLD_BRAND]
        ck = [t for t in body if re.search(r"[\u0600-\u06ff]", t)]
        km = [t for t in body if re.search(r"[êîûçşÊÎÛÇŞ]", t) or t.lower() in KU_LATIN]
        de = [t for t in body if latin(t) and t not in km]
        local = ("German (e.g. #Kindergeld, #Köln, #Deutschland)" if edition == "de" else
                 "Swedish (e.g. #Sverige, #Stockholm, #Migrationsverket)")
        for name, got in (("Sorani (e.g. #کوردانی_ئاڵمان)", ck), ("Kurmanji (e.g. #KurdênAlman, #Kurdistan)", km),
                          (local, de)):
            if not got:
                err.append(f"{'Kurdemalan DE' if edition == 'de' else 'Kurdemalan SE'} mixes Sorani, Kurmanji and "
                           f"{'German' if edition == 'de' else 'Swedish'} hashtags: add a {name} tag")
        if any("\u200c" in t for t in ck):
            err.append("no zero-width joiner inside a Sorani hashtag (Instagram cuts the tag there): use «_» between words")
        return err, warn
    if edition == "ckb" and duo:
        # the owner, 2026-12-14: «Make sure to use different language hashtags … People search by hashtags.»
        # Kurdemalan Canada two-dialect posts: English + one Sorani + one Kurmanji tag (or #Kurdistan, #Kurd ...), no brand tag
        body = [t for t in ts if t not in OLD_BRAND]
        ck = [t for t in body if re.search(r"[\u0600-\u06ff]", t)]
        km = [t for t in body if re.search(r"[êîûçşÊÎÛÇŞ]", t) or t.lower() in KU_LATIN]
        en = [t for t in body if latin(t) and t not in km]
        for name, got in (("English (e.g. #Vancouver, #Toronto, #CanadaImmigration)", en),
                          ("Sorani (e.g. #هەواڵی_کەنەدا, #تەندروستی)", ck), ("Kurmanji (e.g. #Tenduristî, #Kurdistan, #Kurd)", km)):
            if not got:
                err.append(f"Kurdemalan mixes English, Sorani and Kurmanji hashtags: add a {name} tag")
        return err, warn
    if ts and not any(latin(t) for t in ts if t not in OLD_BRAND):
        warn.append("no English hashtag: add the most searched English tag for the place or topic")
    return err, warn


def new_line(old, edition, caption=""):
    """A rule-following hashtag line built from a post's old hashtags (for posts already live)."""
    keep = [t for t in old if t not in OLD_BRAND and t.lower() not in BANNED]
    en = [t for t in keep if latin(t)]
    ku = [t for t in keep if not latin(t)]
    if not en:
        en = [DEFAULT_EN[edition]]
    pick = (en[:3] + ku)[:MAX - 1]
    return " ".join(pick + [next(t for t in BIG_KU if t.lower() not in {x.lower() for x in pick})])


def edition_of(data, p):
    if data.get("brand") == "ai4k" or p.get("account") == "ai4k":
        return "ai4k"
    if data.get("brand") == "se" or data.get("account") == "se":
        return "se"  # Kurdemalan SE, @kurdemalan.se (owner, 2026-12-14): Swedish search tags
    if data.get("brand") == "de" or data.get("account") == "de":
        return "de"  # Dengikurd, @kurdemalan.de (owner, 2026-12-12): German search tags
    return "kmr" if (p.get("lang") or data.get("lang")) == "kmr" else "ckb"


def check_file(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    bad = 0
    for p in data.get("posts", []):
        cap = p.get("caption", "") + "\n\n" + ((p.get("kmr") or {}).get("caption", "") if isinstance(p.get("kmr"), dict) else "")
        err, warn = problems(cap, edition_of(data, p), isinstance(p.get("kmr"), dict))  # duo post: the hashtags end the Kurmanji half
        for e in err:
            bad += 1; print(f'{p.get("slug")} hashtags: {e}')
        for w in warn:
            print(f'WARN {p.get("slug")} hashtags: {w}')
    if data.get("brand") == "ai4k":
        for slug, e in ai4k_repeats(path, data):
            bad += 1; print(f"{slug} hashtags: {e}")
    return bad


def retro(edition, out=None):
    if edition == "ai4k":
        raise SystemExit("AI4Kurdistan: the hashtags are chosen by hand for each story since 2026-12-21; no automatic line.")
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import publish as P  # Instagram auth as in publish.py (never printed)
    ig = P.check(edition)
    media, after = [], None
    while True:
        kw = {"fields": "id,permalink,timestamp,caption", "limit": 100}
        if after:
            kw["after"] = after
        r = P.api("GET", f"{ig}/media", **kw)
        media += r.get("data", [])
        after = (r.get("paging") or {}).get("cursors", {}).get("after")
        if not after or not r.get("data") or not (r.get("paging") or {}).get("next"):
            break
    name = {"ckb": "@kurdemalan.ca", "kmr": "@kurdemalan.ca_k", "ai4k": "@ai4kurdistan", "de": "@kurdemalan.de", "se": "@kurdemalan.se"}[edition]
    lines = [f"# {name}: new hashtag lines ({len(media)} live posts)", "",
             "Open each link, tap ⋯ › Edit, delete the old hashtag line at the end of the caption and paste the new one.",
             "Posts marked OK already follow the rules.", ""]
    todo = 0
    for m in sorted(media, key=lambda m: m.get("timestamp", ""), reverse=True):
        old = tags(m.get("caption", ""))
        err, _ = problems(m.get("caption", ""), edition)
        first = next((l for l in (m.get("caption") or "").split("\n") if any(c.isalpha() for c in l)), "")[:70]
        if not err:
            lines += [f"- OK {m.get('timestamp', '')[:10]} {m.get('permalink')} {first}"]
            continue
        todo += 1
        lines += [f"## {m.get('timestamp', '')[:10]} · {first}", m.get("permalink", ""), "", "Old: " + " ".join(old),
                  "", "New:", "", "```", new_line(old, edition, m.get("caption", "")), "```", ""]
    lines.insert(2, f"{todo} posts to change.")
    text = "\n".join(lines) + "\n"
    if out:
        pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(out).write_text(text, encoding="utf-8")
    print(f"{name}: {len(media)} live posts, {todo} to change" + (f" -> {out}" if out else ""))
    return text


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "check":
        n = check_file(sys.argv[2])
        print("OK: hashtags" if not n else f"{n} hashtag problem(s)")
        sys.exit(1 if n else 0)
    elif len(sys.argv) > 2 and sys.argv[1] == "retro":
        retro(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print(__doc__)
