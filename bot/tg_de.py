"""Post a Kurdemalan DE run (formerly Dengikurd) to its Telegram channel «Kurdemalan - Alman * کوردەماڵان - ئاڵمان» (owner, 2026-12-14).

    python bot/tg_de.py --edition se ...        # Kurdemalan SE: the same, on t.me/kurdemalan_se (owner, 2026-12-14);
                                                #   every command below takes it (default: de)
    python bot/tg_de.py --check                 # the bot can post to the channel?
    python bot/tg_de.py $WORK --dry-run         # print every message, post nothing
    python bot/tg_de.py $WORK                   # post
    python bot/tg_de.py --set-title "<title>"   # rename the channel (needs the bot's 'Change channel info' right)
    python bot/tg_de.py $WORK --km              # Kurdemalan two-dialect run on t.me/kurdemalan_ca: deletes the story's old
                                                #   album (Sorani + Kurmanji card) and posts the two-dialect version
    python bot/tg_de.py $WORK --replace         # a story already on the channel: swap in this run's card (same message,
                                                #   editMessageMedia), e.g. a card re-made with a photo; posts nothing new

The owner (2026-12-14): one post per story with both dialects, details in the Instagram caption, «more details on
Telegram». So every story becomes two Telegram messages:
  1. the card (both headlines on it) with the two headlines in bold under it;
  2. right after it, the full text: the post's "telegram" text (fuller than the Instagram caption; the caption if there
     is none), its source and photo lines small (italic quote block), «— — —», then the same in Kurmanji (kmr.telegram).
No hashtags. Telegram's limits: 1024 characters under a photo, 4096 in a text message.

A source already in any images/de/*/telegram-log.json is skipped, so a run never posts twice.
Auth: env TELEGRAM_BOT_TOKEN, the same bot as t.me/kurdemalan_ca (never print it, never commit it).
Channel: config.json editions.de.telegram_channel (a private channel: its id). The bot is an admin with "Post messages".
"""
import json, pathlib, sys, time, re

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from publish import CONFIG, repo_root   # shared helpers
import telegram as tg                   # api() (token-safe errors)
from tg_ai4k import body, foot, visible, E

KM = "--km" in sys.argv  # Kurdemalan two-dialect posts (owner, 2026-12-14) on t.me/kurdemalan_ca
EDN = sys.argv[sys.argv.index("--edition") + 1] if "--edition" in sys.argv else "de"  # de | se
ED = {} if KM else CONFIG.get("editions", {}).get(EDN, {})
CHANNEL = tg.CHANNEL if KM else ED.get("telegram_channel", "")
LOGS = "images/*/telegram-log.json" if KM else f"images/{EDN}/*/telegram-log.json"


def msg_link(mid):
    c = str(CHANNEL)
    return f"https://t.me/c/{c[4:]}/{mid}" if c.startswith("-100") else f"https://t.me/{c.lstrip('@')}/{mid}"


def check():
    me = tg.api("getMe")
    print("Bot:", "@" + me.get("username", "?"))
    chat = tg.api("getChat", {"chat_id": CHANNEL})
    print("Channel:", chat.get("title"), "|", ("t.me/" + chat["username"]) if chat.get("username") else "private")
    m = tg.api("getChatMember", {"chat_id": CHANNEL, "user_id": me["id"]})
    ok = m.get("status") == "creator" or (m.get("status") == "administrator" and m.get("can_post_messages"))
    print("Bot can post:", bool(ok))
    if not ok:
        raise SystemExit("The bot is not an admin of the channel with 'Post messages'.")


def messages(p):
    """(photo caption, full text), both HTML, for one duo post."""
    km = p["kmr"]
    src = p.get("source_url", "")
    credit = ((p.get("photo") or {}).get("credit") or "").removeprefix("Photo:").strip()
    orig = (p.get("source_name_orig") or p.get("source_name", "")).strip()
    head = f"<b>{E(p['title'])}</b>\n\n<b>{E(km['title'])}</b>"
    ck = body(p.get("telegram") or p["caption"])
    kc = body(km.get("telegram") or km["caption"])
    for note in (ED.get("telegram_note_ckb"), ED.get("telegram_note_kmr")):  # «more on Telegram» makes no sense here
        if note:
            ck, kc = ck.replace(note, "").strip(), kc.replace(note, "").strip()
    parts = [E(ck), foot("سەرچاوە", "وێنە", orig, src, credit, "سەرچاوە:" in ck), "— — —",
             E(kc), foot("Çavkanî", "Wêne", orig, src, credit, "Çavkanî:" in kc)]
    return head, "\n\n".join(x for x in parts if x)


def already_posted():
    found = {}
    root = repo_root()
    if root:
        for f in pathlib.Path(root).glob(LOGS):
            try:
                for e in json.loads(f.read_text(encoding="utf-8")):
                    if not e.get("message_id"):
                        continue
                    if not KM:
                        found[e["source_url"]] = e["message_id"]
                    elif not found.get(e["source_url"], (0, False))[1]:  # a two-dialect post wins over the old album
                        found[e["source_url"]] = (e["message_id"], bool(e.get("duo")))
            except (ValueError, OSError, KeyError):
                pass
    return found


def logged_ids():
    """Every Telegram message id any run logged (so deleting an old album never touches the next story)."""
    ids, root = set(), repo_root()
    for f in pathlib.Path(root or ".").glob(LOGS):
        try:
            ids |= {e[k] for e in json.loads(f.read_text(encoding="utf-8")) for k in ("message_id", "text_id") if e.get(k)}
        except (ValueError, OSError):
            pass
    return ids


def save(d, log):
    import subprocess
    f = pathlib.Path(d) / "telegram-log.json"
    old = []
    try:
        old = json.loads(f.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        pass
    f.write_text(json.dumps(old + log, ensure_ascii=False, indent=1), encoding="utf-8")
    root = repo_root()
    if not root or not any(e.get("message_id") for e in log):
        return
    try:  # a work dir outside the repo (the daily Kurdemalan run uses /tmp): keep the log in images/<run>/ too
        pathlib.Path(d).resolve().relative_to(pathlib.Path(root).resolve())
    except ValueError:
        g = pathlib.Path(root) / "images" / pathlib.Path(d).name / "telegram-log.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        prev = json.loads(g.read_text(encoding="utf-8")) if g.exists() else []
        seen = {e.get("source_url") for e in prev}
        g.write_text(json.dumps(prev + [e for e in old + log if e.get("source_url") not in seen], ensure_ascii=False,
                                indent=1), encoding="utf-8")
        f = g
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    g("add", str(f.resolve()))
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"{'km' if KM else EDN} telegram log {f.parent.name}")
    g("fetch", "-q", "origin", "main"); g("rebase", "-q", "origin/main")
    print("Pushed telegram log." if g("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0
          else "Could not push the telegram log (saved locally).")


def finish(d):
    """The card is on the channel but its text is not (the connection broke in between): send the text now, as a reply to the card."""
    f = pathlib.Path(d) / "telegram-log.json"; log = json.loads(f.read_text(encoding="utf-8"))
    posts = {p["slug"]: p for p in json.loads((pathlib.Path(d) / "posts.json").read_text(encoding="utf-8"))["posts"]}
    for e in log:
        if e.get("text_id", 0) is not None:      # only an entry that says "text_id": null
            continue
        p = posts.get(e["slug"]) or posts[re.sub(r"^\d\d-", "", e["slug"])]
        t = tg.api("sendMessage", {"chat_id": CHANNEL, "text": messages(p)[1], "parse_mode": "HTML",
                                   "reply_parameters": {"message_id": e["message_id"]}, "link_preview_options": {"is_disabled": True}})
        e["text_id"] = t["message_id"]; print("TEXT ADDED under", msg_link(e["message_id"]))
        f.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    if ED.get("telegram_stopped"):  # the owner, 2026-12-21: only t.me/kurdemalan_ca and t.me/AI4Kurdistan stay
        print(f"STOP: Telegram for edition {EDN!r} is stopped ({ED['telegram_stopped'][:10]}). Post nothing to Telegram."); return
    if not CHANNEL:
        raise SystemExit(f"config.json editions.{EDN}.telegram_channel is not set.")
    if "--check" in sys.argv:
        check(); return
    if "--set-title" in sys.argv:  # the owner, 2026-12-14: the channel is renamed with the page (Kurdemalan DE)
        title = sys.argv[sys.argv.index("--set-title") + 1]
        tg.api("setChatTitle", {"chat_id": CHANNEL, "title": title})
        print("Channel title now:", tg.api("getChat", {"chat_id": CHANNEL}).get("title")); return
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a != EDN]
    dry = "--dry-run" in sys.argv
    d = pathlib.Path(args[0])
    if "--finish" in sys.argv:
        finish(d); return
    posts = json.loads((d / "posts.json").read_text(encoding="utf-8"))["posts"]
    if not dry:
        check()
    posted = already_posted() if (not dry or KM or "--replace" in sys.argv) else {}
    live = None  # Kurdemalan DE/SE: only stories that are live on Instagram (publish-log.json has their media_id)
    if not KM and "--replace" not in sys.argv:
        try:
            live = {e.get("slug") for e in json.loads((d / "publish-log.json").read_text(encoding="utf-8")) if e.get("media_id")}
        except (ValueError, OSError):
            live = set()
    log = []
    try:
        for i, p in enumerate(posts, 1):
            slug = f'{i:02d}-{p["slug"]}'
            if not isinstance(p.get("kmr"), dict):
                print(f"SKIP {slug}: not a two-dialect post."); continue
            if live is not None and slug not in live:
                print(f"SKIP {slug}: not live on Instagram yet (publish-log.json)."); continue
            src = p.get("source_url", "")
            card = d / f"{slug}.jpg"
            if not card.exists():
                print(f"SKIP {slug}: no rendered card."); continue
            cards = [card] + [d / f"{slug}-s{n}.jpg" for n in range(2, len(p.get("slides") or []) + 2)]
            lost = [c.name for c in cards if not c.exists()]
            if lost:
                raise SystemExit(f"{slug}: slides are not rendered: {lost}. Run bot/render.py again.")
            head, text = messages(p)
            if "--replace" in sys.argv:
                mid = posted.get(src)
                if KM:  # only a two-dialect post's card is swapped; an old 2-card album is never edited here
                    mid = mid[0] if mid and mid[1] else None
                if dry or not mid:
                    print(f"{'DRY ' if dry else 'SKIP '}{slug}: replace {'message ' + str(mid) if mid else '(no two-dialect post on Telegram)'}")
                    continue
                media = {"type": "photo", "media": "attach://photo", "caption": head, "parse_mode": "HTML"}
                tg.api("editMessageMedia", {"chat_id": CHANNEL, "message_id": mid, "media": json.dumps(media)},
                       {"photo": card})
                print(f"REPLACED {slug}: {msg_link(mid)}")
                time.sleep(3)
                continue
            if KM and src in posted and not posted[src][1]:
                # the owner (2026-12-14): the old album (Sorani card + Kurmanji card) is replaced by the two-dialect post
                old = posted[src][0]
                ids = [old] + ([old + 1] if old + 1 not in logged_ids() else [])  # a 2-card album, or 1 card
                print(f"{'DRY ' if dry else ''}DELETE old post {ids}")
                if not dry:
                    try:
                        tg.api("deleteMessages", {"chat_id": CHANNEL, "message_ids": json.dumps(ids)})
                    except (SystemExit, Exception) as ex:  # never stop the new post because a delete failed
                        print(f"WARNING {slug}: could not delete old post {ids}: {ex}")
                    time.sleep(1)
            elif src in posted:
                print(f"SKIP {slug}: already on Telegram."); continue
            if visible(head) > 1024 or visible(text) > 4096:
                raise SystemExit(f"{slug}: too long for Telegram ({visible(head)}/1024, {visible(text)}/4096).")
            print(f"--- {slug} ({len(cards)} picture(s), photo caption {visible(head)}, text {visible(text)} chars)\n{head}\n\n{text}\n")
            if dry:
                continue
            if len(cards) > 1:  # a guide carousel: all its slides in one album
                media = [{"type": "photo", "media": f"attach://p{k}"} for k in range(len(cards))]
                media[0]["caption"], media[0]["parse_mode"] = head, "HTML"
                r = tg.api("sendMediaGroup", {"chat_id": CHANNEL, "media": json.dumps(media, ensure_ascii=False)},
                           {f"p{k}": c for k, c in enumerate(cards)})[0]
            else:
                r = tg.api("sendPhoto", {"chat_id": CHANNEL, "caption": head, "parse_mode": "HTML"}, {"photo": card})
            time.sleep(2)
            link = msg_link(r["message_id"])
            log.append({"slug": slug, "source_url": src, "message_id": r["message_id"], "text_id": None,      # null = the text is still missing (--finish)
                        "link": link, **({"duo": True} if KM else {})})
            t = tg.api("sendMessage", {"chat_id": CHANNEL, "text": text, "parse_mode": "HTML",
                                       "link_preview_options": {"is_disabled": True}})
            log[-1]["text_id"] = t["message_id"]
            print(f"PUBLISHED {slug}: {link}")
            posted[src] = (r["message_id"], True) if KM else r["message_id"]
            time.sleep(4)
    finally:
        if not dry and "--replace" not in sys.argv:
            save(d, log)


if __name__ == "__main__":
    main()
