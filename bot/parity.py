"""Check that the Kurmanji page carries exactly the stories the Sorani page carries for one run.

    python bot/parity.py $WORK $WORK-kmr

Compares the two publish-log.json files (written by publish.py) by post slug and prints every story that is
live on one page but not on the other. Exit code 0 = parallel, 1 = not parallel (re-run the Kurmanji publish
once: publish.py skips what is already live and posts only what is missing), 2 = a log is missing.
"""
import json, pathlib, re, sys


def live_slugs(d):
    f = pathlib.Path(d) / "publish-log.json"
    if not f.exists():
        print(f"MISSING {f}"); sys.exit(2)
    return {re.sub(r"^\d+-", "", e["slug"]): e.get("permalink", "") for e in json.loads(f.read_text(encoding="utf-8"))
            if e.get("media_id")}


ckb, kmr = live_slugs(sys.argv[1]), live_slugs(sys.argv[2])
only_ckb = [s for s in ckb if s not in kmr]
only_kmr = [s for s in kmr if s not in ckb]
for s in only_ckb:
    print(f"NOT ON KURMANJI: {s} ({ckb[s]})")
for s in only_kmr:
    print(f"NOT ON SORANI: {s} ({kmr[s]})")
print(f"Sorani {len(ckb)} / Kurmanji {len(kmr)} posts:", "PARALLEL" if not (only_ckb or only_kmr) else "NOT PARALLEL")
sys.exit(1 if only_ckb or only_kmr else 0)
