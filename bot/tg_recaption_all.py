"""Rewrite the caption of every story already on the Telegram channel with the current caption style (owner, 2026-12-08:
the source and photo lines small, in an italic quote block, and the source name as the link). Nothing is posted or deleted;
only captions change (editMessageCaption), so every album keeps its place, its link and its cards.

    python bot/tg_recaption_all.py --dry-run   # build every caption, print where each one's text comes from; post nothing
    python bot/tg_recaption_all.py             # do it
    python bot/tg_recaption_all.py --only 139,141   # only these message ids

Text comes from the CORRECTED posts.json where a story was fixed (images/_tgfix*/manifest.json), so no fix is undone.
Otherwise: the Sorani run whose telegram-log.json holds the story, and the Kurmanji twin from the backfill manifest,
<run>-kmr, or any Kurmanji posts.json with the same source. Auth: env TELEGRAM_BOT_TOKEN, as in telegram.py (never print it).
"""
import json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import telegram as T  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "images"
dry = "--dry-run" in sys.argv
only = None
if "--only" in sys.argv:
    only = {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")}


def posts(d):
    f = pathlib.Path(d) / "posts.json"
    if not f.is_file():
        return {}, None
    data = json.loads(f.read_text(encoding="utf-8"))
    return {p["slug"]: p for p in data.get("posts", [])}, data.get("lang", "ckb")


fixes = {}
for m in (IMG / "_tgfix" / "manifest.json", IMG / "_tgfix2" / "manifest.json"):  # later files win
    if m.is_file():
        for it in json.loads(m.read_text(encoding="utf-8")):
            fixes[it["slug"]] = it
backfill = {}
bf = IMG / "_live" / "telegram-backfill.json"
if bf.is_file():
    backfill = {it["slug"]: it for it in json.loads(bf.read_text(encoding="utf-8"))}
kmr_dirs = [d for d in sorted(IMG.iterdir()) if d.is_dir() and not d.name.startswith("_") and posts(d)[1] == "kmr"]


def pick(slug, src, cands, lang):
    for d in cands:
        if d is None:
            continue
        ps, lg = posts(ROOT / d if not str(d).startswith(str(ROOT)) else d)
        if slug in ps and (lg or "ckb") == lang:
            return ps[slug], str(d)
    if lang == "kmr":  # any Kurmanji post with the same source
        for d in kmr_dirs:
            ps, _ = posts(d)
            for p in ps.values():
                if p.get("source_url") == src:
                    return p, str(d.relative_to(ROOT))
    return None, None


stories = []
for log in sorted(IMG.glob("*/telegram-log.json")):
    run = log.parent.name
    for e in json.loads(log.read_text(encoding="utf-8")):
        if e.get("message_id"):
            stories.append((e["message_id"], e["slug"], e.get("source_url", ""), run))
stories.sort()
if only:
    stories = [s for s in stories if s[0] in only]

if not dry:
    T.check()
done = bad = 0
for mid, slug, src, run in stories:
    fx, b = fixes.get(slug, {}), backfill.get(slug, {})
    ck, ck_from = pick(slug, src, [fx.get("ck_fix"), f"images/{fx['ck']}" if fx.get("ck") else None, f"images/{run}",
                                   f"images/{b['ck']}" if b.get("ck") else None], "ckb")
    km, km_from = pick(slug, src, [fx.get("km_fix"), f"images/{fx['km']}" if fx.get("km") else None,
                                   f"images/{b['km']}" if b.get("km") else None, f"images/{run}-kmr"], "kmr")
    if not ck and not km:
        print(f"ERROR {mid} {slug}: no posts.json found"); bad += 1; continue
    cap = T.caption_for(ck, km)
    if T.cap_len(cap) > 1024:
        print(f"ERROR {mid} {slug}: caption is {T.cap_len(cap)} characters"); bad += 1; continue
    if dry:
        print(f"--- {mid} {slug}\n    ckb: {ck_from}\n    kmr: {km_from}\n{cap}\n")
        continue
    try:
        T.api("editMessageCaption", {"chat_id": T.CHANNEL, "message_id": mid, "caption": cap, "parse_mode": "HTML"})
        print(f"RECAPTIONED {mid} {slug}", flush=True); done += 1
    except SystemExit as e:
        if "not modified" in str(e):
            print(f"UNCHANGED {mid} {slug}", flush=True)
        else:
            print(f"ERROR {mid} {slug}: {e}", flush=True); bad += 1
    time.sleep(3)
print(f"{len(stories)} stories, {done} recaptioned, {bad} errors" + (" (dry run)" if dry else ""))
sys.exit(1 if bad else 0)
