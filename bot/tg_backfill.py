"""Post older stories to the Telegram channel, oldest first, with bot/telegram.py (owner, 2026-12-07: "post all the news").

    python bot/tg_backfill.py images/_live/telegram-backfill.json            # post
    python bot/tg_backfill.py images/_live/telegram-backfill.json --dry-run  # captions only

The manifest is a list of {"ck": "<Sorani run dir>", "km": "<Kurmanji dir>", "slug": "<story slug>"} in posting order.
Stories are grouped by Sorani run (first-seen order); each group is copied to /tmp/tgb/<run> (+ its Kurmanji twins to
/tmp/tgb-kmr/<run>) so telegram.py posts exactly these stories and writes images/<run>/telegram-log.json.
Stories already on the channel are skipped by telegram.py itself.
"""
import json, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
items = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
extra = [a for a in sys.argv[2:] if a.startswith("--")]
groups = {}
for it in items:
    groups.setdefault(it["ck"], []).append(it)

for run, its in groups.items():
    ck_tmp, km_tmp = pathlib.Path("/tmp/tgb") / run, pathlib.Path("/tmp/tgb-kmr") / run
    for d in (ck_tmp, km_tmp):
        shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for tmp, key in ((ck_tmp, "ck"), (km_tmp, "km")):
        posts = []
        for it in its:
            src = ROOT / "images" / it[key]
            data = json.loads((src / "posts.json").read_text(encoding="utf-8"))
            p = next((p for p in data["posts"] if p["slug"] == it["slug"]), None)
            jpgs = sorted(src.glob(f'*-{it["slug"]}.jpg'))
            if p is None or not jpgs:
                print(f"MISSING {key} {it['slug']} in {it[key]}"); continue
            posts.append(p)
            shutil.copy(jpgs[0], tmp / jpgs[0].name)
        (tmp / "posts.json").write_text(json.dumps({"posts": posts}, ensure_ascii=False), encoding="utf-8")
    print(f"=== {run}: {len(its)} stories", flush=True)
    r = subprocess.run([sys.executable, str(ROOT / "bot" / "telegram.py"), str(ck_tmp), str(km_tmp), *extra], cwd=ROOT)
    if r.returncode:
        sys.exit(f"telegram.py failed for {run} (exit {r.returncode}); re-run this script once: it skips what is posted.")
