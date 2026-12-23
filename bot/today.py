"""What this page already has today and what is still missing (the owner, 2026-12-23: 3 posts a day, one of each form).

    python bot/today.py ai4k | ca | de

Prints: today's stories with their form (post, carousel, reel), the forms and subjects still to do, the stories of the last
7 days (never repeat one), and the look, theme and music of the last Reels (the next one must differ).
"""
import datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "images"
DIRS = {"ai4k": ROOT / "ai4k", "de": ROOT / "de", "ca": ROOT}
SUBJECTS = {"ai4k": {"news": ("ai-news", "ai-kurdistan"), "course": ("learn",), "safety": ("safety",)}}


def day(page):
    """The page's own date: Vancouver for ca (UTC-7 all year), UTC for the others."""
    now = datetime.datetime.now(datetime.timezone.utc)
    return (now - datetime.timedelta(hours=7 if page == "ca" else 0)).date()


def runs(page):
    for d in sorted(DIRS[page].iterdir() if DIRS[page].is_dir() else []):
        try:
            when = datetime.date.fromisoformat(d.name[:10])
            data = json.loads((d / "posts.json").read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        yield when, d, data


def form(data, p):
    return "reel" if data.get("type") == "reels" else "carousel" if p.get("slides") else "post"


def stories(page, first):
    for when, d, data in runs(page):
        seen = set()
        for p in data.get("posts", []):
            key = p.get("slug", "").removesuffix("-kmr")
            if p.get("extra"):          # made on the owner's request, on top of the day's three
                continue
            if when >= first and key not in seen and (d / "publish-log.json").exists():
                seen.add(key); yield when, d.name, form(data, p), p


def subject(page, p):
    if p.get("subject"):
        return p["subject"]
    for s, cats in SUBJECTS.get(page, {}).items():
        if p.get("category") in cats:
            return s
    return ""


def reels(page=None):
    """reel.json files, oldest first: (folder, the file's contents)."""
    out = []
    for f in list(ROOT.glob("*/reel*.json")) + list(ROOT.glob("*/*/reel*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if page is None or r.get("brand") == page:
            out.append((f.parent, r))
    return sorted(out, key=lambda x: x[0].name)


def main():
    page = sys.argv[1] if len(sys.argv) > 1 else ""
    if page not in DIRS:
        raise SystemExit("use: python bot/today.py ai4k | ca | de")
    t = day(page); now = [x for x in stories(page, t) if x[0] == t]
    print(f"== {page}, {t}: {len(now)} of 3 stories live")
    for _, d, f, p in now:
        print(f"  {f:8} {subject(page, p) or '-':8} {p.get('slug')}  ({d})")
    have = [x[2] for x in now]
    print("Forms still to do today:", ", ".join(f for f in ("post", "carousel", "reel") if f not in have) or "none")
    if page in SUBJECTS:
        got = {subject(page, x[3]) for x in now}
        print("Subjects still to do today:", ", ".join(s for s in SUBJECTS[page] if s not in got) or "none")
    if len(now) >= 3:
        print("THE DAY IS COMPLETE (3 stories): publish nothing in this run and say so.")
    print("== last 7 days (never repeat one; read also the folders with «reel» in the name)")
    for when, _, f, p in stories(page, t - datetime.timedelta(days=7)):
        first = next((l for l in p.get("caption", "").split("\n") if sum(c.isalpha() for c in l) > 3), "")
        print(f"  {when} {f:8} {p.get('slug')}: {(p.get('title') or first)[:80]}")
    print("== last Reels of this page (look, theme, move, music): the next one must be different")
    for d, r in reels(page)[-6:]:
        print(f"  {d.name}: {r.get('look')}, {r.get('theme')}, {r.get('move')}, {(r.get('music') or {}).get('mood')} #{(r.get('music') or {}).get('seed')}")


if __name__ == "__main__":
    main()
