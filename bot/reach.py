"""Weekly reach report for @kurdemalan.ca, @ai4kurdistan, @kurdemalan.de and @kurdemalan.se (the owner, 2026-12-11;
Germany and Sweden added 2026-12-19 for the owner's hashtag plan, bot/OWNER_PLAN.md; @kurdemalan.ca_k is stopped).

    python bot/reach.py [DAYS]        # default 7; writes reports/reach-YYYY-MM-DD.md, commits and pushes it

For every post of the last DAYS days it reads Instagram Insights (reach, views, likes, comments, shares, saves) and shows:
the posts that reached most and least people, the average reach by topic (category), and by hashtag (tags used on 2+
posts). The bots read the newest report when they choose topics and hashtags. Auth as in publish.py (never printed).
"""
import datetime as dt, json, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import publish as P  # noqa: E402
import hashtags as H  # noqa: E402

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 7
ROOT = pathlib.Path(P.repo_root() or ".")
METRICS = ["reach", "views", "likes", "comments", "shares", "saved"]
NAMES = {"ckb": "@kurdemalan.ca", "ai4k": "@ai4kurdistan", "de": "@kurdemalan.de", "se": "@kurdemalan.se"}


def repo_posts():
    """media_id -> (category, slug) from the repo's publish logs and posts.json files."""
    out = {}
    for log in ROOT.glob("images/**/publish-log.json"):
        try:
            entries = json.loads(log.read_text(encoding="utf-8"))
            data = json.loads((log.parent / "posts.json").read_text(encoding="utf-8"))
        except Exception:
            continue
        by_slug = {}
        for i, p in enumerate(data.get("posts", []), 1):
            by_slug[f'{i:02d}-{p.get("slug")}'] = p
        for e in entries:
            p = by_slug.get(e.get("slug"), {})
            if e.get("media_id"):
                out[e["media_id"]] = (p.get("category", "?"), e.get("slug", ""))
    return out


def insights(mid):
    got = {}
    try:
        r = P.api("GET", f"{mid}/insights", metric=",".join(METRICS))
    except SystemExit:  # one metric not available for this post: ask one by one
        r = {"data": []}
        for m in METRICS:
            try:
                r["data"] += P.api("GET", f"{mid}/insights", metric=m).get("data", [])
            except SystemExit:
                pass
    for d in r.get("data", []):
        v = d.get("values") or [{}]
        got[d.get("name")] = v[0].get("value", d.get("total_value", {}).get("value", 0)) or 0
    return got


def edition(lang, since, known):
    ig = P.check(lang)
    rows, after = [], None
    while True:
        kw = {"fields": "id,permalink,timestamp,caption", "limit": 50}
        if after:
            kw["after"] = after
        r = P.api("GET", f"{ig}/media", **kw)
        page = r.get("data", [])
        new = [m for m in page if m.get("timestamp", "") >= since]
        for m in new:
            i = insights(m["id"])
            cat = known.get(m["id"], ("?", ""))[0]
            first = next((l for l in (m.get("caption") or "").split("\n") if any(c.isalpha() for c in l)), "")[:60]
            rows.append({**i, "id": m["id"], "date": m["timestamp"][:10], "link": m.get("permalink", ""),
                         "first": first, "cat": cat, "tags": H.tags(m.get("caption", ""))})
        after = (r.get("paging") or {}).get("cursors", {}).get("after")
        if len(new) < len(page) or not after or not (r.get("paging") or {}).get("next"):
            break
    return rows


def avg(rows, key):
    groups = {}
    for r in rows:
        for k in (r[key] if isinstance(r[key], list) else [r[key]]):
            groups.setdefault(k, []).append(r.get("reach", 0))
    return sorted(((k, sum(v) / len(v), len(v)) for k, v in groups.items() if len(v) >= 2), key=lambda x: -x[1])


def main():
    now = dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%S")
    known = repo_posts()
    out = [f"# Reach report {now:%Y-%m-%d} (last {DAYS} days)", "",
           "Reach = how many different accounts saw the post. Averages by topic and hashtag use only groups with 2+ posts.", ""]
    summary = []
    for lang in NAMES:
        try:
            rows = edition(lang, since, known)
        except SystemExit as e:
            out += [f"## {NAMES[lang]}", "", f"Could not read: {str(e)[:200]}", ""]
            summary.append(f"{NAMES[lang]}: error"); continue
        if not rows:
            out += [f"## {NAMES[lang]}", "", "No posts in this period.", ""]; continue
        tot = sum(r.get("reach", 0) for r in rows)
        rows.sort(key=lambda r: -r.get("reach", 0))
        out += [f"## {NAMES[lang]}: {len(rows)} posts, average reach {tot / len(rows):.0f}", "",
                "| reach | views | likes | shares | saves | date | topic | post |", "|---|---|---|---|---|---|---|---|"]
        for r in rows[:10] + ([] if len(rows) <= 13 else [None]) + (rows[-3:] if len(rows) > 13 else rows[10:]):
            if r is None:
                out.append("| … | | | | | | | |"); continue
            out.append(f"| {r.get('reach', 0)} | {r.get('views', '')} | {r.get('likes', '')} | {r.get('shares', '')} | "
                       f"{r.get('saved', '')} | {r['date']} | {r['cat']} | [{r['first'].replace('|', '/')}]({r['link']}) |")
        out += ["", "Average reach by topic: " + ", ".join(f"{k} {v:.0f} ({n})" for k, v, n in avg(rows, "cat")), "",
                "Average reach by hashtag: " + ", ".join(f"{k} {v:.0f} ({n})" for k, v, n in avg(rows, "tags")[:15]), ""]
        best = rows[0]
        summary.append(f"{NAMES[lang]}: {len(rows)} posts, avg reach {tot / len(rows):.0f}, best {best.get('reach', 0)} "
                       f"«{best['first'][:40]}»")
    f = ROOT / "reports" / f"reach-{now:%Y-%m-%d}.md"
    f.parent.mkdir(exist_ok=True)
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(summary)); print("Report:", f)
    if "--no-push" not in sys.argv:
        g = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
        g("add", str(f))
        g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"reach report {now:%Y-%m-%d}")
        g("pull", "-q", "--rebase", "origin", "main")
        print("Pushed the report." if g("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0
              else "Could not push the report (saved locally).")


if __name__ == "__main__":
    main()
