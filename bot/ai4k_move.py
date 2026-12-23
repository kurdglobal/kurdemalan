"""Move AI4Kurdistan's Kurmanji posts to their own page @ai4kurdistan_k (the owner, 2026-12-22).

    python bot/ai4k_move.py N --dry-run    # show the next N posts, publish nothing
    python bot/ai4k_move.py N              # publish the next N, oldest first, with the saved cards and captions, and new hashtags
                                           # («پێویست ناکات نوێیان بکەیتەوە»: the cards are not made again)
At most 20 posts a day (the owner, 2026-12-22: «هەر ڕۆژ 20 پۆستی بگوازەوە و لەوێ پۆستی نوێ دامەنێ تا هەموویان دەگوازیتەوە»):
the script counts the day itself. Until all are moved, new Kurmanji posts still go to @ai4kurdistan and are moved in their turn;
when none is left, the script switches the new page on in config.json ("kmr_edition") and from then on they go there directly.
Instagram has no "move": each post goes out again on the new page; the owner deletes the old ones from @ai4kurdistan.
A post that is no longer live on @ai4kurdistan is left out. Log: images/ai4k/moved-kmr/publish-log.json, so nothing goes out twice.
"""
import datetime, json, pathlib, re, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import publish as P  # noqa: E402

PER_DAY = 20
MORE = {"2026-12-22": 100, "2026-12-23": 100}  # the owner on the 22nd: 40, then 30 more, then «باقیەکەی بگوازەوە» (all the rest)
GAP = 60  # seconds between two posts: a new page that posts fast can be blocked


TAGS = pathlib.Path(__file__).with_name("ai4k_move_tags.json")
# The owner, 2026-12-22: "while moving give them good hashtags". The old posts carry a general line (some with 8 tags, Turkish and
# Arabic too); ai4k_move_tags.json has 5 Kurmanji + Turkish AI tags for each post. A post that is not in the file
# (published after 2026-12-22) already follows the rules of AI4K_PROMPT.md §5 and keeps its own tags.


def new_tags(caption, key):
    """The saved caption with this post's new hashtag line in place of the old one; nothing else is changed."""
    line = json.loads(TAGS.read_text(encoding="utf-8")).get(key)
    if line:
        rows = caption.rstrip().split("\n")
        if not rows[-1].split() or not all(w.startswith("#") for w in rows[-1].split()) or "#" in "\n".join(rows[:-1]):
            raise SystemExit(f"{key}: the hashtags are not one line at the end of the caption. Stopped; report this line.")
        caption = "\n".join(rows[:-1] + [line])
    if len(set(re.findall(r"#[^\s#]+", caption))) > 5:
        raise SystemExit(f"{key}: more than 5 hashtags. Stopped; report this line.")
    return caption.rstrip()


def today():
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=7)).strftime("%Y-%m-%d")  # Vancouver


def switch_on(root):
    """All moved: new Kurmanji posts go straight to the new page from now on."""
    f = root / "bot/config.json"
    s = f.read_text(encoding="utf-8")
    if '"kmr_edition"' in s:
        return
    a = '"telegram_channel": "@AI4Kurdistan"'
    if s.count(a) != 1:
        raise SystemExit("All posts are moved, but config.json could not be switched to the new page. Report this line.")
    f.write_text(s.replace(a, a + ',\n   "kmr_edition": "ai4k_k"'), encoding="utf-8")
    g = lambda *x: P.subprocess.run(["git", "-C", str(root), *x], capture_output=True, text=True)
    g("add", "bot/config.json")
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-qm", "AI4K: all Kurmanji posts moved, new ones go to @ai4kurdistan_k")
    for _ in range(3):
        g("fetch", "-q", "origin", "main"); g("rebase", "-q", "origin/main")
        if g("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0:
            print("SWITCHED ON: new Kurmanji posts go to @ai4kurdistan_k from now on."); return
    raise SystemExit("All posts are moved, but the switch to the new page could not be pushed. Report this line.")


def live_ids(ig):
    ids, after = set(), None
    while True:
        r = P.api("GET", f"{ig}/media", fields="id", limit=100, **({"after": after} if after else {}))
        ids |= {m["id"] for m in r.get("data", [])}
        pg = r.get("paging") or {}
        after = (pg.get("cursors") or {}).get("after")
        if not r.get("data") or not after or not pg.get("next"):
            return ids


def born(permalink):
    """Instagram's post number, read from the link's short code: it grows with time, so it sorts posts by when they came out."""
    n = 0
    for c in permalink.rstrip("/").rsplit("/", 1)[1]:
        n = n * 64 + "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_".index(c)
    return n


def saved(root):
    """Every Kurmanji post in the logs, oldest first: (day folder, log entry, its posts.json entry)."""
    out = []
    for f in sorted((root / "images/ai4k").glob("*/publish-log.json")):
        if f.parent.name == "moved-kmr":
            continue
        log = [e for e in json.loads(f.read_text(encoding="utf-8")) if e.get("lang") == "kmr" and e.get("media_id")]
        if log:
            posts = json.loads((f.parent / "posts.json").read_text(encoding="utf-8"))["posts"]
            out += [(f.parent, e, posts[int(e["slug"][:2]) - 1]) for e in log if e.get("account") != "ai4k_k"]
    return sorted(out, key=lambda x: born(x[1]["permalink"]))  # the owner: «لە کۆنەوە بۆ تازە»


def main():
    n, dry = int(sys.argv[1]), "--dry-run" in sys.argv
    root = pathlib.Path(P.repo_root() or ".")
    moved = root / "images/ai4k/moved-kmr"
    log = json.loads((moved / "publish-log.json").read_text(encoding="utf-8")) if (moved / "publish-log.json").exists() else []
    done = {e["from"] for e in log}
    used = sum(e.get("moved", "2026-12-22") == today() for e in log)
    most = MORE.get(today(), PER_DAY)
    if used >= most and not dry:
        print(f"DAILY LIMIT: {used} posts moved today, the owner wants at most {most} today. Finished for today."); return
    n = min(n, most - used) if not dry else n
    new = P.check("ai4k_k")
    print("Publishing limit:", P.api("GET", f"{new}/content_publishing_limit", fields="quota_usage,config"))
    live = live_ids(P.check("ai4k"))
    todo = [x for x in saved(root) if x[1]["media_id"] in live and x[1]["permalink"] not in done]
    print(f"{len(todo)} posts left to move; {used} moved today; this time {min(n, len(todo))}.")
    if not todo and not dry:
        switch_on(root); return
    sha = P.subprocess.run(["git", "rev-parse", "origin/main"], cwd=root, capture_output=True, text=True).stdout.strip()
    moved.mkdir(parents=True, exist_ok=True)
    for k, (d, e, p) in enumerate(todo[:n]):
        if p["slug"] != e["slug"][3:]:
            raise SystemExit(f"{d.name}/{e['slug']}: posts.json has another post there. Stopped; nothing more was posted.")
        urls = {f.name: f"https://raw.githubusercontent.com/{P.CONFIG['github_repo']}/{sha}/{f.relative_to(root).as_posix()}"
                for f in d.glob(f"{e['slug']}*.jpg")}
        got = []
        try:
            P.publish_all({"account": "ai4k_k", "posts": [{**p, "_slug": e["slug"], "caption": new_tags(p["caption"], f"{d.name}/{e['slug']}")}]}, d, P.LABELS["kmr"], "kmr", new, set(), urls, dry, got)
        finally:
            if not dry and got:
                got[0].update(slug=f"{d.name}/{e['slug']}", account="ai4k_k", moved=today(), **{"from": e["permalink"]})
                P.save_log(moved, got)
        if not dry and k + 1 < min(n, len(todo)):
            time.sleep(GAP)
    print("Left after this:", max(0, len(todo) - (0 if dry else n)))


if __name__ == "__main__":
    main()
