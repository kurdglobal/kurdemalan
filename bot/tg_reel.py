"""Post a Reel (bot/reel.py's $WORK) to t.me/kurdemalan_ca: the video with both titles, then the full text (2026-12-22).

    python bot/tg_reel.py $WORK --dry-run     # print both messages, post nothing
    python bot/tg_reel.py $WORK               # post, push telegram-log.json
    python bot/tg_reel.py $WORK --replace     # already on the channel: swap the video in the same message, post nothing new

Run it after bot/reel.py. The same two messages as a two-dialect picture post (tg_de.py --km), with the video as the card.
A source that any run already posted on the channel is skipped. Auth: as telegram.py. Never print or log the token.
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
if "--km" not in sys.argv:
    sys.argv.append("--km")      # tg_de.py reads it at import: the channel is t.me/kurdemalan_ca
import tg_de
import telegram as tg


def main():
    d = pathlib.Path([a for a in sys.argv[1:] if not a.startswith("--")][0])
    dry = "--dry-run" in sys.argv
    done = {e.get("slug"): e["message_id"] for f in d.parent.glob("*/telegram-log.json") for e in json.loads(f.read_text(encoding="utf-8")) if e.get("message_id")}
    for p in json.loads((d / "posts.json").read_text(encoding="utf-8"))["posts"]:
        head, text = tg_de.messages(p)
        print(f"--- {p['slug']} (caption {tg_de.visible(head)} of 1024, text {tg_de.visible(text)} of 4096)\n{head}\n\n{text}\n---")
        if tg_de.visible(head) > 1024 or tg_de.visible(text) > 4096:
            raise SystemExit("Too long for Telegram. Nothing was posted.")
        if "--replace" in sys.argv:
            mid = done.get(p["slug"])
            if not mid:
                raise SystemExit("This Reel is not in any telegram-log.json. Nothing was changed.")
            print("REPLACE the video in", tg_de.msg_link(mid))
            if not dry:
                media = {"type": "video", "media": "attach://video", "caption": head, "parse_mode": "HTML",
                         "width": 1080, "height": 1920, "supports_streaming": True}
                tg.api("editMessageMedia", {"chat_id": tg_de.CHANNEL, "message_id": mid,
                                            "media": json.dumps(media, ensure_ascii=False)}, {"video": d / p["video"]})
                print("REPLACED on Telegram:", tg_de.msg_link(mid))
            continue
        if p["slug"] in done:
            print("SKIP: already on the channel."); continue
        if dry:
            continue
        v = tg.api("sendVideo", {"chat_id": tg_de.CHANNEL, "caption": head, "parse_mode": "HTML", "width": 1080,
                                 "height": 1920, "supports_streaming": "true"}, {"video": d / p["video"]})
        log = {"slug": p["slug"], "source_url": p.get("source_url", ""), "message_id": v["message_id"],
               "link": tg_de.msg_link(v["message_id"]), "duo": True, "text_id": None}      # null = the text is still missing (tg_de.py --finish)
        try:
            t = tg.api("sendMessage", {"chat_id": tg_de.CHANNEL, "text": text, "parse_mode": "HTML",
                                       "link_preview_options": {"is_disabled": True}})
            log["text_id"] = t["message_id"]
        finally:
            tg_de.save(d, [log])
        print("PUBLISHED on Telegram:", tg_de.msg_link(v["message_id"]))


if __name__ == "__main__":
    main()
