"""The 9-a-day line of @kurdemalan.ca and @kurdemalan.de (the owner, 2026-12-28): stories are MADE three at a time and
PUBLISHED one at a time, at the page's own hours. See bot/DAILY9.md.

    python bot/slot.py add $WORK [--first] [--until 2026-12-31T18:00]   # a maker run: check a finished story and put it in the line
    python bot/slot.py list                                             # what waits, what is live today, the next hours
    python bot/slot.py publish                                          # the publisher run: post what is due now (at most 1 per page)
    python bot/slot.py publish --dry-run                                # say what it would post, post nothing

The line = images/**/queue.json: {"page","form","state": waiting|publishing|published|skipped|failed|expired,"added","first","until",…}.
--first: news that must not wait goes before the others. --until (the page's local time): after that the story is not posted any more.
A Reel's video waits on a side branch claude/reel-media-q-<page>-<number> (*.mp4 is git-ignored); the next video takes the place of one that is live
(the cloud may not delete branches, so the places are used again).
A story is claimed (state "publishing", pushed to main) before it is posted, so two runs can never post it twice. Nothing is ever retried
by itself: "failed" stays in the list for a person or a maker run to look at. Never print, log or search for any token.
"""
import datetime as dt, hashlib, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
HOURS = [7, 9, 11, 12, 14, 16, 18, 19, 21]       # local time, both pages; 9 stories a day
PAGES = {"ca": ROOT / "images", "de": ROOT / "images" / "de"}
ACCOUNT = {"ca": ("ckb", ""), "de": ("de", "kurdemalan.de")}      # posts.json "account"
GAP = 40                                         # minutes between two posts of one page
UTC = dt.timezone.utc


def local(page, now=None):
    now = now or dt.datetime.now(UTC)
    if page == "ca":                             # B.C. is UTC-7 all year since 2026
        return now.astimezone(dt.timezone(dt.timedelta(hours=-7)))
    y = now.year                                 # Germany: summer time from the last Sunday of March to the last of October, 01:00 UTC
    last = lambda m: max(dt.datetime(y, m, d, 1, tzinfo=UTC) for d in range(25, 32) if dt.date(y, m, d).weekday() == 6)
    return now.astimezone(dt.timezone(dt.timedelta(hours=2 if last(3) <= now < last(10) else 1)))


def items(page=None):
    out = []
    for pg, base in PAGES.items():
        if page in (None, pg):
            for f in sorted(base.glob("*/queue.json")):
                q = json.loads(f.read_text(encoding="utf-8"))
                if q.get("page") == pg:
                    out.append((f.parent, q))
    return sorted(out, key=lambda x: (not x[1].get("first"), x[1]["added"]))


def live_today(page, now=None):
    from today import stories
    t = local(page, now).date()
    return [s for s in stories(page, t) if s[0] == t]


def last_time(page):
    ts = [q["published_at"] for _, q in items(page) if q.get("published_at")]
    return dt.datetime.fromisoformat(max(ts)) if ts else None


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), "-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", *a],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def push(msg, *paths):
    git("add", *[str(p) for p in paths]); git("commit", "-q", "-m", msg)
    for _ in range(4):
        git("fetch", "-q", "origin", "main")
        r = git("rebase", "-q", "origin/main")
        if r.returncode:
            git("rebase", "--abort"); raise SystemExit("git rebase failed: " + r.stderr[-300:])
        if git("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0:
            return
    raise SystemExit(f"Could not push «{msg}» to GitHub.")


def save(d, q):
    (d / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def went_live(d):
    f = d / "publish-log.json"
    return [e for e in json.loads(f.read_text(encoding="utf-8")) if e.get("media_id")] if f.exists() else []


def add(d, first, until):
    d = d.resolve(); data = json.loads((d / "posts.json").read_text(encoding="utf-8"))
    page = "de" if data.get("account") == "de" else "ca" if data.get("account", "ckb") == "ckb" else ""
    if not page or d.parent != PAGES[page].resolve():
        raise SystemExit("STOP: only @kurdemalan.ca (images/<run>) and @kurdemalan.de (images/de/<run>) use the line.")
    if (d / "queue.json").exists() or went_live(d):
        raise SystemExit("STOP: this folder is already in the line or live.")
    if len(data["posts"]) != 1:
        raise SystemExit("STOP: one folder = one story.")
    p = data["posts"][0]; reel = data.get("type") == "reels"
    form = "reel" if reel else "carousel" if p.get("slides") else "post"
    if form == "post":
        raise SystemExit("STOP: the owner wants Reels and carousels only (2026-12-28): add \"slides\" or make a Reel.")
    if p.get("subject") not in ("service", "law", "season", "news"):
        raise SystemExit('STOP: "subject" must be service, law, season or news.')
    if until:
        dt.datetime.fromisoformat(until)
    files = [d / "posts.json"] + ([d / "reel.json"] if reel else [])
    for f in files:
        rc, out = run("bot/wordcheck.py", f)
        if rc:
            raise SystemExit(f"STOP: wordcheck {f.name}:\n{out[-1500:]}")
    rc, out = run("bot/reel.py", d, "--dry-run") if reel else run("bot/publish.py", d / "posts.json", d, "--dry-run")
    print(out[-6000:])
    f = d / "publish-log.json"                   # publish.py --dry-run writes one; without a media_id it means nothing
    if f.exists() and not went_live(d):
        f.unlink()
    if rc or "SKIP" in out:
        raise SystemExit("STOP: the dry run did not pass (see above). Nothing was put in the line.")
    q = {"page": page, "form": form, "state": "waiting", "slug": p["slug"], "added": dt.datetime.now(UTC).isoformat(timespec="seconds"),
         "first": first, "until": until}
    if reel:
        import reel as rl
        v = d / p["video"]
        busy = {x.get("branch") for _, x in items(page) if x["state"] in ("waiting", "publishing", "failed")}
        key = next(f"q-{page}-{n}" for n in range(1, 99) if f"claude/reel-media-q-{page}-{n}" not in busy)   # a free place, used again and again
        q["branch"] = f"claude/reel-media-{key}"
        q["sha256"] = hashlib.sha256(v.read_bytes()).hexdigest()
        rl.host(str(ROOT), v, key)
    save(d, q); push(f"line: {page} {form} {p['slug']}", d)
    print(f"IN THE LINE: {page} {form} {p['slug']} ({len([1 for _, x in items(page) if x['state'] == 'waiting'])} waiting)")


def fetch_video(d, q):
    v = d / json.loads((d / "posts.json").read_text(encoding="utf-8"))["posts"][0]["video"]
    if not v.exists():
        r = git("fetch", "-q", "origin", q["branch"])
        if r.returncode:
            raise SystemExit("the video branch is missing: " + r.stderr[-200:])
        blob = git("ls-tree", "FETCH_HEAD").stdout.split()[2]
        with open(v, "wb") as out:
            subprocess.run(["git", "-C", str(ROOT), "cat-file", "blob", blob], stdout=out, check=True)
    if hashlib.sha256(v.read_bytes()).hexdigest() != q["sha256"]:
        raise SystemExit("the video is not the one that was checked (sha256)")


HOLD = {"de": "2027-01-02T08:45:00+00:00"}      # page -> UTC time until which the owner stops it, e.g. {"de": "2027-01-02T09:00:00+00:00"}; the line waits


def publish_one(page, dry, now=None):
    now = now or dt.datetime.now(UTC); lt = local(page, now)
    if page in HOLD and now < dt.datetime.fromisoformat(HOLD[page]):
        print(f"{page}: ON HOLD until {HOLD[page]} (the owner): nothing is posted"); return 0
    due = sum(lt.hour >= h for h in HOURS); live = len(live_today(page, now)); last = last_time(page)
    wait = [(d, q) for d, q in items(page) if q["state"] == "waiting"]
    head = f"{page}: {lt:%Y-%m-%d %H:%M} local, {live} live today, {due} due by now, {len(wait)} waiting"
    if not HOURS[0] <= lt.hour <= 22 or live >= min(due, 9):
        print(head, "-> nothing due"); return 0
    if last and (now - last).total_seconds() < GAP * 60:
        print(head, f"-> the last one went out at {last:%H:%M} UTC, less than {GAP} minutes ago: nothing now"); return 0
    for d, q in wait:
        if q.get("until") and lt.replace(tzinfo=None) > dt.datetime.fromisoformat(q["until"]):
            print(head, f"-> EXPIRED {q['slug']} (until {q['until']})")
            if not dry:
                q["state"] = "expired"; save(d, q); push(f"line: expired {q['slug']}", d / "queue.json")
            continue
        print(head, f"-> {q['form']} {q['slug']} ({d.name})")
        if dry:
            return 0
        try:
            if q["form"] == "reel":
                fetch_video(d, q)
        except SystemExit as e:
            q.update(state="failed", error=str(e)[:300]); save(d, q); push(f"line: failed {q['slug']}", d / "queue.json")
            print("FAILED before posting:", e); return 1
        q["state"] = "publishing"; save(d, q); push(f"line: publishing {q['slug']}", d / "queue.json")
        rc, out = run("bot/reel.py", d) if q["form"] == "reel" else run("bot/publish.py", d / "posts.json", d)
        ok = went_live(d)
        if not ok:
            q.update(state="skipped" if "SKIP" in out and not rc else "failed", error=out[-300:]); save(d, q)
            push(f"line: {q['state']} {q['slug']}", d / "queue.json")
            print(out[-1500:]); print(f"{q['state'].upper()}: nothing is live for {q['slug']}"); return 1
        q.update(state="published", published_at=dt.datetime.now(UTC).isoformat(timespec="seconds"), permalink=ok[0].get("permalink"))
        print("LIVE on Instagram:", q["permalink"])
        bad = 0
        if page == "ca":                         # Telegram only for t.me/kurdemalan_ca (the owner, 2026-12-21)
            rc, out = run("bot/tg_reel.py", d) if q["form"] == "reel" else run("bot/tg_de.py", d, "--km")
            tl = d / "telegram-log.json"
            q["telegram"] = json.loads(tl.read_text(encoding="utf-8"))[0].get("link") if tl.exists() else None
            print("Telegram:", q["telegram"] or "NOT POSTED", "\n" + out[-800:] if rc or not q["telegram"] else ""); bad = int(bool(rc) or not q["telegram"])
        save(d, q); push(f"line: published {q['slug']}", d / "queue.json")
        return bad
    print(head, "-> THE LINE IS EMPTY: a maker run is needed"); return 0


def finish_telegram(dry):
    """A story of the last 2 days whose card is on t.me/kurdemalan_ca without its text (the connection broke): add the text."""
    if not HOURS[0] <= local("ca").hour <= 22:      # no message at night
        return
    for d, q in items("ca"):
        tl = d / "telegram-log.json"
        if q["state"] != "published" or not tl.exists() or dt.datetime.now(UTC) - dt.datetime.fromisoformat(q["published_at"]) > dt.timedelta(days=2):
            continue
        if any(e.get("text_id", 0) is None for e in json.loads(tl.read_text(encoding="utf-8"))):
            print("Telegram: the text is missing under", q["telegram"], "-> adding it")
            if not dry:
                rc, out = run("bot/tg_de.py", d, "--km", "--finish"); print(out[-400:])
                if not rc:
                    push(f"telegram text {q['slug']}", tl)


def main():
    a = sys.argv[1:]; dry = "--dry-run" in a
    if a[:1] == ["add"]:
        add(pathlib.Path(a[1]), "--first" in a, a[a.index("--until") + 1] if "--until" in a else None)
    elif a[:1] == ["list"]:
        for pg in PAGES:
            lt = local(pg); print(f"== {pg}: {lt:%a %H:%M} local, {len(live_today(pg))} of 9 live today; hours {HOURS}")
            for d, q in items(pg):
                if q["state"] != "published":
                    print(f"  {q['state']:10} {q['form']:8} {q['slug']} ({d.name})" + (f" until {q['until']}" if q.get("until") else "")
                          + (f" ERROR {q.get('error', '')[-120:]}" if q["state"] == "failed" else ""))
    elif a[:1] == ["publish"]:
        bad = 0
        try:
            finish_telegram(dry)
        except (SystemExit, Exception) as e:     # never stops the day's posts
            print("Telegram text: ERROR", e)
        for pg in PAGES:
            try:
                bad += publish_one(pg, dry)
            except SystemExit as e:              # one page's problem must not stop the other page
                print(f"{pg}: ERROR {e}"); bad += 1
        sys.exit(1 if bad else 0)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
