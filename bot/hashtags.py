"""Hashtag rules for Kurdemalan and AI4Kurdistan (the owner, 2026-12-11).

Instagram allows at most 5 hashtags per post (since December 2025), and says a few specific hashtags work better
than many general ones. Hashtags help people find a post in search; they do not raise reach by themselves.
So every caption ends with at most 5 hashtags, most useful first:
  1. the most searched English tag for the place or topic (#Vancouver, #TorontoEvents, #CanadaImmigration, #IRCC)
  2. the event's or programme's own name when there is one (#ŞevaHenarî, #CanadaChildBenefit)
  3. a Kurdish-community or topic tag people really use (#Kurdish, #KurdishCanadian, #KurdishCulture, #AI)
  4. a seasonal tag only in its season (#ŞewÇile and #YaldaNight in December, #Newroz in March)
  5. ONE brand tag, last: #کوردەماڵان (Sorani page), #Kurdemalan (Kurmanji page)
AI4Kurdistan (the owner, 2026-12-19, bot/OWNER_PLAN.md; replaces the fixed Farsi/Turkish/Arabic line of 2026-12-11):
  Kurdish and English tags that match the news item, at most 5, #AI4Kurdistan last, e.g.
  #Deepfake #AISafety #ئاسایش #JîriyaÇêkirî #AI4Kurdistan
Dengikurd (owner, 2026-12-14): a mix of the three languages, exactly like
  #Kindergeld #Deutschland #کوردانی_ئاڵمان #KurdênAlman #KurdemalanDE
  (German topic or place tags first, then one Sorani tag, one Kurmanji tag, #KurdemalanDE last (Kurdemalan DE, renamed from Dengikurd 2026-12-14)).
Never a "free" hashtag (#بەخۆڕایی, #بەلاش, #Belaş, #Free), never two brand tags.
All pages (the owner, 2026-12-19, bot/OWNER_PLAN.md): searchable tags that match the post's subject; a warning when the
only English/German/Swedish tag is the general one (#Canada, #Deutschland, #Sverige, #AI). Telegram posts carry the same
hashtag line (tg_de.py and tg_ai4k.py call telegram_line()).

    python bot/hashtags.py check posts.json      # what wordcheck.py runs
    python bot/hashtags.py tg posts.json         # the hashtag line each story gets on Telegram
    python bot/hashtags.py retro ckb|kmr|ai4k [OUT.md]
        lists the posts live on that Instagram account (needs the Instagram auth, as publish.py) and gives each one a
        new hashtag line by these rules, for the owner to paste in the Instagram app (the API cannot edit captions).
"""
import json, pathlib, re, sys

MAX = 5
TAG = re.compile(r"#[^\s#]+")
BRAND = {"ckb": "#کوردەماڵان", "kmr": "#Kurdemalan", "ai4k": "#AI4Kurdistan", "de": "#KurdemalanDE", "se": "#KurdemalanSE"}
OLD_BRAND = {"#کوردەماڵان", "#کوردانی_کەنەدا", "#Kurdemalan", "#KurdênKanadayê", "#AI4Kurdistan", "#Dengikurd", "#KurdemalanDE", "#KurdemalanSE"}
BANNED = {"#بەخۆڕایی", "#بەلاش", "#بێبەرامبەر", "#belaş", "#free", "#freeevent", "#freeevents"}
DEFAULT_EN = {"ckb": "#Canada", "kmr": "#Canada", "de": "#Deutschland", "se": "#Sverige"}
# AI4Kurdistan's old fixed line (2026-12-11 to 2026-12-19): the Farsi, Turkish and Arabic AI tags are no longer used
AI4K_OLD = {"#هوش_مصنوعی", "#yapayzeka", "#الذكاء_الاصطناعي"}
# retro: a generic new line for old AI4Kurdistan posts (new posts choose tags that match the story)
AI4K = {"ckb": "#ArtificialIntelligence #AI #ژیریی_دەستکرد #JîriyaÇêkirî #AI4Kurdistan",
        "kmr": "#ArtificialIntelligence #AI #JîriyaÇêkirî #ژیریی_دەستکرد #AI4Kurdistan"}
# Tags too general to find the right readers on their own (the owner, 2026-12-19: tags that match the subject)
GENERIC = {"#canada", "#deutschland", "#germany", "#sverige", "#sweden", "#ai", "#news", "#kurdish", "#kurd"}
KMR_LETTERS = r"[êîûçşÊÎÛÇŞ]"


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


def problems(caption, edition, duo=False):
    """Errors that must stop publishing, and warnings."""
    ts, err, warn = tags(caption), [], []
    if edition == "ai4k":
        # the owner, 2026-12-19 (bot/OWNER_PLAN.md): Kurdish and English tags that match the news item, brand last
        if len(ts) > MAX:
            err.append(f"{len(ts)} hashtags: Instagram allows {MAX}")
        old = [t for t in ts if t in AI4K_OLD]
        if old:
            err.append(f"no Farsi, Turkish or Arabic tags any more (owner, 2026-12-19): drop {' '.join(old)}")
        body = [t for t in ts if t not in OLD_BRAND and t not in AI4K_OLD]
        ku = [t for t in body if re.search(r"[\u0600-\u06ff]", t) or re.search(KMR_LETTERS, t)]
        en = [t for t in body if latin(t) and t not in ku]
        if not en:
            err.append("AI4Kurdistan mixes English and Kurdish hashtags: add an English tag on the subject "
                       "(e.g. #ChatGPT, #AISafety, #FutureOfWork)")
        if not ku:
            err.append("AI4Kurdistan mixes English and Kurdish hashtags: add a Kurdish tag (e.g. #ژیریی_دەستکرد, #JîriyaÇêkirî)")
        if not ts or ts[-1] != BRAND["ai4k"]:
            err.append(f"{BRAND['ai4k']} comes last")
        if en and all(t.lower() in GENERIC or t in ("#ArtificialIntelligence",) for t in en):
            warn.append("only general English tags: add one that names the subject (the product, company or topic)")
        return err, warn
    if len(ts) > MAX:
        err.append(f"{len(ts)} hashtags: Instagram allows {MAX}. Keep the {MAX} most useful (see bot/hashtags.py)")
    bad = [t for t in ts if t.lower() in BANNED]
    if bad:
        err.append(f"no 'free' hashtag: {' '.join(bad)}")
    brands = [t for t in ts if t in OLD_BRAND]
    if len(brands) > 1:
        err.append(f"one brand tag only ({BRAND.get(edition, brands[0])}), not {' '.join(brands)}")
    if edition in ("de", "se"):  # Kurdemalan SE (2026-12-14): the same mix with Swedish tags. Dengikurd (owner, 2026-12-14): «تێکەڵێک لە هەشتەگی سۆرانی و کرمانجی و ئەڵمانی»
        body = [t for t in ts if t not in OLD_BRAND]
        ck = [t for t in body if re.search(r"[\u0600-\u06ff]", t)]
        km = [t for t in body if re.search(r"[êîûçşÊÎÛÇŞ]", t)]
        de = [t for t in body if latin(t) and t not in km]
        local = ("German (e.g. #Kindergeld, #Köln, #Deutschland)" if edition == "de" else
                 "Swedish (e.g. #Sverige, #Stockholm, #Migrationsverket)")
        for name, got in (("Sorani (e.g. #کوردانی_ئاڵمان)", ck), ("Kurmanji, with ê î û ç ş (e.g. #KurdênAlman)", km),
                          (local, de)):
            if not got:
                err.append(f"{'Kurdemalan DE' if edition == 'de' else 'Kurdemalan SE'} mixes Sorani, Kurmanji and "
                           f"{'German' if edition == 'de' else 'Swedish'} hashtags: add a {name} tag")
        if ts and ts[-1] != BRAND[edition]:
            err.append(f"{BRAND[edition]} comes last")
        if de and all(t.lower() in GENERIC for t in de):
            warn.append(f"the only {'German' if edition == 'de' else 'Swedish'} tag is general ({' '.join(de)}): "
                        "add the topic, authority or city people search (owner, 2026-12-19)")
        if any("\u200c" in t for t in ck):
            err.append("no zero-width joiner inside a Sorani hashtag (Instagram cuts the tag there): use «_» between words")
        return err, warn
    if edition == "ckb" and duo:
        # the owner, 2026-12-14: «Make sure to use different language hashtags … People search by hashtags.»
        # Kurdemalan Canada two-dialect posts: English + one Sorani + one Kurmanji tag, #کوردەماڵان last
        body = [t for t in ts if t not in OLD_BRAND]
        ck = [t for t in body if re.search(r"[\u0600-\u06ff]", t)]
        km = [t for t in body if re.search(r"[êîûçşÊÎÛÇŞ]", t)]
        en = [t for t in body if latin(t) and t not in km]
        for name, got in (("English (e.g. #Vancouver, #Toronto, #CanadaImmigration)", en),
                          ("Sorani (e.g. #هەواڵی_کەنەدا, #تەندروستی)", ck), ("Kurmanji, with ê î û ç ş (e.g. #Nûçe, #Tenduristî)", km)):
            if not got:
                err.append(f"Kurdemalan mixes English, Sorani and Kurmanji hashtags: add a {name} tag")
        if ts and ts[-1] != BRAND["ckb"]:
            err.append(f"{BRAND['ckb']} comes last")
        if en and all(t.lower() in GENERIC for t in en):
            warn.append(f"the only English tag is general ({' '.join(en)}): add the place or topic people search "
                        "(e.g. #Vancouver, #BCHousing, #AIJobs; owner, 2026-12-19)")
        return err, warn
    if ts and not any(latin(t) for t in ts if t not in OLD_BRAND):
        warn.append("no English hashtag: add the most searched English tag for the place or topic")
    return err, warn


def new_line(old, edition, caption=""):
    """A rule-following hashtag line built from a post's old hashtags (for posts already live)."""
    if edition == "ai4k":
        return AI4K[dialect(caption)]
    keep = [t for t in old if t not in OLD_BRAND and t.lower() not in BANNED]
    en = [t for t in keep if latin(t)]
    ku = [t for t in keep if not latin(t)]
    if not en:
        en = [DEFAULT_EN[edition]]
    pick = (en[:3] + ku)[:MAX - 1]
    return " ".join(pick + [BRAND[edition]])


def telegram_line(captions, edition):
    """The hashtag line for a Telegram text message (the owner, 2026-12-19: Telegram gets matching hashtags too):
    the tags of the given captions, each once, in order, the page's brand tag last. "" when there are none."""
    seen, out = set(), []
    for c in captions:
        for t in tags(c):
            if t.lower() not in seen and t.lower() not in BANNED and t not in AI4K_OLD:
                seen.add(t.lower()); out.append(t)
    brand = BRAND.get(edition)
    out = [t for t in out if t not in OLD_BRAND] + ([brand] if brand and out else [])
    return " ".join(out)


def edition_of(data, p):
    if data.get("brand") == "ai4k" or p.get("account") == "ai4k":
        return "ai4k"
    if data.get("brand") == "se" or data.get("account") == "se":
        return "se"  # Kurdemalan SE, @kurdemalan.se (owner, 2026-12-14): #KurdemalanSE last, Swedish search tags
    if data.get("brand") == "de" or data.get("account") == "de":
        return "de"  # Dengikurd, @kurdemalan.de (owner, 2026-12-12): #KurdemalanDE last, German search tags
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
    return bad


def retro(edition, out=None):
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
    elif len(sys.argv) > 2 and sys.argv[1] == "tg":
        data = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
        for p in data.get("posts", []):
            km = p.get("kmr") if isinstance(p.get("kmr"), dict) else {}
            print(p.get("slug"), "|", telegram_line([p.get("caption", ""), km.get("caption", "")], edition_of(data, p)))
    elif len(sys.argv) > 2 and sys.argv[1] == "retro":
        retro(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print(__doc__)
