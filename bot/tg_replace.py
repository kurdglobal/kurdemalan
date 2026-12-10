"""Replace the Sorani card of a story already on the Telegram channel, in place (editMessageMedia; owner, 2026-12-07:
"change it where it is"). The album, its place in the channel, the Kurmanji card and the caption stay the same.

    python bot/tg_replace.py <Sorani run dir> <Kurmanji run dir> <slug> [<new card .jpg>] [--both] [--dry]

Without a card path the Sorani run dir's own card is used. --both also replaces the Kurmanji card (the album's second
photo, message id + 1) with the Kurmanji run dir's card (owner, 2026-12-09: titles redone without "free").
--dry only prints what would change.

e.g. python bot/tg_replace.py images/2026-12-07-c images/2026-12-07-c-kmr ford-escape-bronco-sport-recall-canada \
         images/2026-12-07-c-tgfix/05-ford-escape-bronco-sport-recall-canada.jpg

The message id comes from images/*/telegram-log.json (the album's first photo = the Sorani card, which carries the caption).
The caption is rebuilt from the two run dirs' posts.json exactly as telegram.py builds it, because editMessageMedia
replaces the caption too. Auth: env TELEGRAM_BOT_TOKEN, as in telegram.py (never print it).
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import telegram as T  # noqa: E402

flags = {x for x in sys.argv[1:] if x.startswith("--")}
args = [x for x in sys.argv[1:] if not x.startswith("--")]
ck_dir, km_dir, slug = args[:3]
ck, km = T.load(ck_dir), T.load(km_dir)
a, b = ck.get(slug), km.get(slug)
if not a:
    sys.exit(f"{slug} is not in {ck_dir}")
card = args[3] if len(args) > 3 else str(a[1] or "")
if not pathlib.Path(card).is_file():
    sys.exit(f"no such card: {card}")
km_card = str(b[1] or "") if b else ""
if "--both" in flags and not pathlib.Path(km_card).is_file():
    sys.exit(f"--both: no Kurmanji card for {slug} in {km_dir}")
mid = T.already_posted().get(a[0].get("source_url", ""))
if not mid:
    sys.exit(f"{slug} is not on Telegram (no message id in images/*/telegram-log.json)")
cap = T.caption_for(a[0], b[0] if b else None)
if T.cap_len(cap) > 1024:
    sys.exit(f"{slug}: caption is {T.cap_len(cap)} characters (Telegram max 1024).")
if "--dry" in flags:
    print(f"DRY {slug}: message {mid}" + (f" + {mid + 1}" if "--both" in flags else "") + f"\n{card}\n{km_card}\n{cap}")
    sys.exit(0)
T.check()
media = {"type": "photo", "media": "attach://p0", "caption": cap, "parse_mode": "HTML"}
T.api("editMessageMedia", {"chat_id": T.CHANNEL, "message_id": mid, "media": json.dumps(media, ensure_ascii=False)},
      {"p0": card})
print(f"REPLACED Sorani card of {slug}: https://t.me/{T.CHANNEL.lstrip('@')}/{mid}")
if "--both" in flags:
    T.api("editMessageMedia", {"chat_id": T.CHANNEL, "message_id": mid + 1,
                               "media": json.dumps({"type": "photo", "media": "attach://p0"})}, {"p0": km_card})
    print(f"REPLACED Kurmanji card of {slug}: https://t.me/{T.CHANNEL.lstrip('@')}/{mid + 1}")
