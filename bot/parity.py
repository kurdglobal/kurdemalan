"""Check that the Kurmanji page carries exactly the stories the Sorani page carries for one run.

    python bot/parity.py $WORK $WORK-kmr

Compares the two publish-log.json files (written by publish.py) by post slug and prints every story that is
live on one page but not on the other. Exit code 0 = parallel, 1 = not parallel (re-run the Kurmanji publish
once: publish.py skips what is already live and posts only what is missing), 2 = a log is missing.

    python bot/parity.py --recent

Catch-up (owner, 2026-12-09: "the Kurmanji part has not uploaded in parallel"): every run of today and yesterday (UTC)
in images/ whose Sorani posts are live but whose Kurmanji twins are not all live, with the command that publishes the
missing ones. Exit 0 = nothing missing, 1 = something to catch up.
"""
import json, pathlib, re, sys


def live_slugs(d):
    f = pathlib.Path(d) / "publish-log.json"
    if not f.exists():
        print(f"MISSING {f}"); sys.exit(2)
    return {re.sub(r"^\d+-", "", e["slug"]): e.get("permalink", "") for e in json.loads(f.read_text(encoding="utf-8"))
            if e.get("media_id")}


def recent():
    import datetime
    root = pathlib.Path(__file__).resolve().parent.parent / "images"
    today = datetime.datetime.now(datetime.timezone.utc).date()
    days = {str(today), str(today - datetime.timedelta(days=1))}
    todo = 0
    for d in sorted(root.iterdir()):
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})(-[a-z])?", d.name)
        k = root / f"{d.name}-kmr"
        if not m or m.group(1) not in days or not (d / "publish-log.json").exists() or not (k / "posts.json").exists():
            continue
        ckb = live_slugs(d)
        kmr = live_slugs(k) if (k / "publish-log.json").exists() else {}
        prepared = {p["slug"] for p in json.loads((k / "posts.json").read_text(encoding="utf-8")).get("posts", [])}
        miss = [s for s in ckb if s not in kmr and s in prepared]
        if miss:
            todo += 1
            print(f"CATCH-UP images/{k.name}: {', '.join(miss)}")
            print(f"  python bot/publish.py images/{k.name}/posts.json images/{k.name}")
    print("Kurmanji catch-up:", f"{todo} run(s) to finish" if todo else "nothing missing")
    sys.exit(1 if todo else 0)


if "--recent" in sys.argv:
    recent()
ckb, kmr = live_slugs(sys.argv[1]), live_slugs(sys.argv[2])
only_ckb = [s for s in ckb if s not in kmr]
only_kmr = [s for s in kmr if s not in ckb]
for s in only_ckb:
    print(f"NOT ON KURMANJI: {s} ({ckb[s]})")
for s in only_kmr:
    print(f"NOT ON SORANI: {s} ({kmr[s]})")
print(f"Sorani {len(ckb)} / Kurmanji {len(kmr)} posts:", "PARALLEL" if not (only_ckb or only_kmr) else "NOT PARALLEL")
sys.exit(1 if only_ckb or only_kmr else 0)
