"""Correct stories already on the Telegram channel, IN PLACE (owner, 2026-12-08: fix the posts with wrong words on Telegram;
"change it where it is"). Nothing is deleted or posted anew: the album keeps its place and its link.

    python bot/tg_fix.py images/_tgfix/manifest.json --dry-run   # print what would change and every new caption
    python bot/tg_fix.py images/_tgfix/manifest.json             # do it

Manifest: a list of {"slug", "ck": <Sorani run>, "km": <Kurmanji run>, "mid": <album's first message id>,
  "ck_fix"/"km_fix": <dir with the corrected posts.json>, "ck_card"/"km_card": true when that card was redrawn}.
A redrawn card is <fix dir>/card-<slug>.jpg. The album is [Sorani card (with the caption), Kurmanji card] = [mid, mid + 1].
- Sorani card redrawn  -> editMessageMedia(mid) with the new card and the new caption
- otherwise            -> editMessageCaption(mid) with the new caption ("not modified" = already right)
- Kurmanji card redrawn -> editMessageMedia(mid + 1), no caption (the Kurmanji card never carries one)
Auth: env TELEGRAM_BOT_TOKEN, as in telegram.py (never print it).
"""
import json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import telegram as T  # noqa: E402

man = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
dry = "--dry-run" in sys.argv


def post(item, lang):
    d = pathlib.Path(item.get(lang + "_fix") or f"images/{item[lang]}")
    data = json.loads((d / "posts.json").read_text(encoding="utf-8"))
    return next(p for p in data["posts"] if p["slug"] == item["slug"])


if not dry:
    T.check()
done = 0
for it in man:
    slug, mid = it["slug"], it["mid"]
    cap = T.caption_for(post(it, "ck"), post(it, "km"))
    if T.cap_len(cap) > 1024:
        sys.exit(f"{slug}: caption is {T.cap_len(cap)} characters (max 1024)")
    ck_card = pathlib.Path(it["ck_fix"]) / f"card-{slug}.jpg" if it.get("ck_card") else None
    km_card = pathlib.Path(it["km_fix"]) / f"card-{slug}.jpg" if it.get("km_card") else None
    for c in (ck_card, km_card):
        if c and not c.is_file():
            sys.exit(f"{slug}: missing {c}")
    what = ("Sorani card + caption" if ck_card else "caption") + (" + Kurmanji card" if km_card else "")
    if dry:
        print(f"--- {slug} (message {mid}): {what}\n{cap}\n"); continue
    try:
        if ck_card:
            T.api("editMessageMedia", {"chat_id": T.CHANNEL, "message_id": mid,
                  "media": json.dumps({"type": "photo", "media": "attach://p0", "caption": cap, "parse_mode": "HTML"}, ensure_ascii=False)},
                  {"p0": str(ck_card)})
        else:
            try:
                T.api("editMessageCaption", {"chat_id": T.CHANNEL, "message_id": mid, "caption": cap, "parse_mode": "HTML"})
            except SystemExit as e:
                if "not modified" not in str(e):
                    raise
        time.sleep(3)
        if km_card:
            T.api("editMessageMedia", {"chat_id": T.CHANNEL, "message_id": mid + 1,
                  "media": json.dumps({"type": "photo", "media": "attach://p0"})}, {"p0": str(km_card)})
            time.sleep(3)
        done += 1
        print(f"FIXED {slug} ({what}): https://t.me/{T.CHANNEL.lstrip('@')}/{mid}", flush=True)
    except SystemExit as e:
        print(f"ERROR {slug}: {e}", flush=True)
print(f"{done} of {len(man)} fixed" if not dry else f"{len(man)} stories (dry run)")
