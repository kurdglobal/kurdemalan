"""List the posts that are live on an edition's Instagram account (id, permalink, time, first caption line).

Usage: python bot/list_live.py [ckb|kmr] [OUT.json]
Matches each live post to its repo entry (images/*/publish-log.json -> posts.json) when it can.
Auth as in publish.py (network secret for graph.facebook.com).
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import publish as P  # noqa: E402

lang = sys.argv[1] if len(sys.argv) > 1 else "ckb"
ig = P.check(lang)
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

where = {}
root = pathlib.Path(P.repo_root() or ".")
for f in root.glob("images/*/publish-log.json"):
    for i, e in enumerate(json.loads(f.read_text(encoding="utf-8"))):
        if e.get("media_id"):
            where[e["media_id"]] = {"dir": f.parent.name, "slug": e.get("slug"), "source_url": e.get("source_url")}

out = []
for m in sorted(media, key=lambda m: m.get("timestamp", "")):
    out.append({"id": m["id"], "permalink": m.get("permalink"), "timestamp": m.get("timestamp"),
                "first_line": (m.get("caption") or "").split("\n")[0][:80], **where.get(m["id"], {})})
print(json.dumps(out, ensure_ascii=False, indent=1))
print(len(out), "live posts;", sum(1 for o in out if "dir" in o), "matched to the repo", file=sys.stderr)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
