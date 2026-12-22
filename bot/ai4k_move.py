"""Move AI4Kurdistan's Kurmanji posts to their own page @ai4kurdistan_k (the owner, 2026-12-22).

    python bot/ai4k_move.py N --dry-run    # show the next N posts, publish nothing
    python bot/ai4k_move.py N              # publish the next N, oldest first, with the saved cards and captions as they are
                                           # («پێویست ناکات نوێیان بکەیتەوە»: the cards are not made again)
Instagram has no "move": each post goes out again on the new page; the owner deletes the old ones from @ai4kurdistan.
A post that is no longer live on @ai4kurdistan is left out. Log: images/ai4k/moved-kmr/publish-log.json, so nothing goes out twice.
"""
import json, pathlib, re, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import publish as P  # noqa: E402

GAP = 60  # seconds between two posts: a new page that posts fast can be blocked


EXTRA = ("#ژیریی_دەستکرد", "#YapayZeka", "#الذكاء_الاصطناعي")  # three posts of 2026-12-11 have 8 tags; Instagram now takes 5


def five_tags(caption):
    if len(set(re.findall(r"#[^\s#]+", caption))) > 5:
        for t in EXTRA:
            caption = re.sub(re.escape(t) + r"(?!\S) ?", "", caption)
    return caption.rstrip()


def live_ids(ig):
    ids, after = set(), None
    while True:
        r = P.api("GET", f"{ig}/media", fields="id", limit=100, **({"after": after} if after else {}))
        ids |= {m["id"] for m in r.get("data", [])}
        pg = r.get("paging") or {}
        after = (pg.get("cursors") or {}).get("after")
        if not r.get("data") or not after or not pg.get("next"):
            return ids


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
    return out


def main():
    n, dry = int(sys.argv[1]), "--dry-run" in sys.argv
    root = pathlib.Path(P.repo_root() or ".")
    moved = root / "images/ai4k/moved-kmr"
    log = json.loads((moved / "publish-log.json").read_text(encoding="utf-8")) if (moved / "publish-log.json").exists() else []
    done = {e["from"] for e in log}
    new = P.check("ai4k_k")
    print("Publishing limit:", P.api("GET", f"{new}/content_publishing_limit", fields="quota_usage,config"))
    live = live_ids(P.check("ai4k"))
    todo = [x for x in saved(root) if x[1]["media_id"] in live and x[1]["permalink"] not in done]
    print(f"{len(todo)} posts left to move; this time {min(n, len(todo))}.")
    sha = P.subprocess.run(["git", "rev-parse", "origin/main"], cwd=root, capture_output=True, text=True).stdout.strip()
    moved.mkdir(parents=True, exist_ok=True)
    for k, (d, e, p) in enumerate(todo[:n]):
        if p["slug"] != e["slug"][3:]:
            raise SystemExit(f"{d.name}/{e['slug']}: posts.json has another post there. Stopped; nothing more was posted.")
        urls = {f.name: f"https://raw.githubusercontent.com/{P.CONFIG['github_repo']}/{sha}/{f.relative_to(root).as_posix()}"
                for f in d.glob(f"{e['slug']}*.jpg")}
        got = []
        try:
            P.publish_all({"account": "ai4k_k", "posts": [{**p, "_slug": e["slug"], "caption": five_tags(p["caption"])}]}, d, P.LABELS["kmr"], "kmr", new, set(), urls, dry, got)
        finally:
            if not dry and got:
                got[0].update(slug=f"{d.name}/{e['slug']}", account="ai4k_k", **{"from": e["permalink"]})
                P.save_log(moved, got)
        if not dry and k + 1 < min(n, len(todo)):
            time.sleep(GAP)
    print("Left after this:", max(0, len(todo) - (0 if dry else n)))


if __name__ == "__main__":
    main()
