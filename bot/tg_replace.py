"""Replace the Sorani card of a story already on the Telegram channel, in place (editMessageMedia; owner, 2026-12-07:
"change it where it is"). The album, its place in the channel, the Kurmanji card and the caption stay the same.

    python bot/tg_replace.py <Sorani run dir> <Kurmanji run dir> <slug> <new card .jpg>

e.g. python bot/tg_replace.py images/2026-12-07-c images/2026-12-07-c-kmr ford-escape-bronco-sport-recall-canada \
         images/2026-12-07-c-tgfix/05-ford-escape-bronco-sport-recall-canada.jpg

The message id comes from images/*/telegram-log.json (the album's first photo = the Sorani card, which carries the caption).
The caption is rebuilt from the two run dirs' posts.json exactly as telegram.py builds it, because editMessageMedia
replaces the caption too. Auth: env TELEGRAM_BOT_TOKEN, as in telegram.py (never print it).
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import telegram as T  # noqa: E402

ck_dir, km_dir, slug, card = sys.argv[1:5]
if not pathlib.Path(card).is_file():
    sys.exit(f"no such card: {card}")
ck, km = T.load(ck_dir), T.load(km_dir)
a, b = ck.get(slug), km.get(slug)
if not a:
    sys.exit(f"{slug} is not in {ck_dir}")
mid = T.already_posted().get(a[0].get("source_url", ""))
if not mid:
    sys.exit(f"{slug} is not on Telegram (no message id in images/*/telegram-log.json)")
cap = T.caption_for(a[0], b[0] if b else None)
T.check()
media = {"type": "photo", "media": "attach://p0", "caption": cap, "parse_mode": "HTML"}
T.api("editMessageMedia", {"chat_id": T.CHANNEL, "message_id": mid, "media": json.dumps(media, ensure_ascii=False)},
      {"p0": card})
print(f"REPLACED Sorani card of {slug}: https://t.me/{T.CHANNEL.lstrip('@')}/{mid}")
