"""Post an AI4Kurdistan run to the Telegram channel t.me/AI4Kurdistan (owner, 2026-12-09).

    python bot/tg_ai4k.py --check                   # the bot can post to the channel?
    python bot/tg_ai4k.py $WORK --dry-run           # print every message, post nothing
    python bot/tg_ai4k.py $WORK                     # post
    python bot/tg_ai4k.py $WORK --owner-asked       # also post stories that are not courses: ONLY when the owner asks

ONLY COURSES go to the channel (the owner, 2026-12-21: «بەڵێ، تەنها کۆرس»): a story whose slug does not start with
"course-" is skipped. News, lessons and safety stories go to Instagram only.

Since 2026-12-10 (owner) a story is a Sorani post followed by its Kurmanji twin (same slug, "lang": "kmr") in posts.json:
the two become ONE Telegram story: an album of the Sorani and the Kurmanji card, then one text message with the Sorani
text, «— — —», and the Kurmanji text (each with its own source/photo lines: سەرچاوە/وێنە, Çavkanî/Wêne).

Before that, every post became two messages:
  1. an album of the two cards (Kurdish letters, then Latin letters) with the title in both alphabets under it;
  2. right after it, one text message with the full explanation: the post's "telegram" text (fuller and more detailed
     than the Instagram caption, owner 2026-12-09; the caption if there is none), then «— — —», then latin.telegram. Each part ends with its source and photo lines, small (italic quote block), where the source
     name is the link (no link for Kurdish news outlets: config.json name_only_domains). No hashtags.
SIGN-UP (the owner, 2026-12-21: «لینک و شتەی خۆتۆمارکردنی دابنێ»): every course story has a "signup" object on its Sorani
post: how to register, step by step, in both dialects, with the link, and one or two link buttons under the text:
  "signup": {"url": "https://…",            # where one registers, or starts if no account is needed
             "account": true,                # false = the course needs no registration
             "course_url": "https://…",      # optional: the course page, when it is not the same as url
             "ckb": ["…", "…"], "kmr": ["…", "…"]}   # 1-3 short steps, checked on the course's own page
Without it a course is not posted.
Telegram's limits: 1024 characters under an album, 4096 in a text message, so nothing is cut.

A source already in any images/ai4k/*/telegram-log.json is skipped, so a run never posts twice.
Auth: env TELEGRAM_BOT_TOKEN, the same bot as t.me/kurdemalan_ca (never print it, never commit it).
Channel: config.json editions.ai4k.telegram_channel. The bot must be a channel admin with "Post messages".
"""
import html, json, pathlib, re, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from publish import CONFIG, name_only, repo_root  # shared helpers
import telegram as tg                              # api() (token-safe errors), tg_len()

CHANNEL = CONFIG.get("editions", {}).get("ai4k", {}).get("telegram_channel", "@AI4Kurdistan")
E = lambda t: html.escape(t, quote=False)


def check():
    me = tg.api("getMe")
    print("Bot:", "@" + me.get("username", "?"))
    chat = tg.api("getChat", {"chat_id": CHANNEL})
    print("Channel:", chat.get("title"), "| t.me/" + (chat.get("username") or "?"))
    m = tg.api("getChatMember", {"chat_id": CHANNEL, "user_id": me["id"]})
    ok = m.get("status") == "creator" or (m.get("status") == "administrator" and m.get("can_post_messages"))
    print("Bot can post:", bool(ok))
    if not ok:
        raise SystemExit("The bot is not an admin of the channel with 'Post messages'.")


def body(caption):
    """A caption without its hashtag paragraphs and bare link lines (the source link goes in the quote block)."""
    paras = [q.strip() for q in caption.strip().split("\n\n") if q.strip()]
    paras = [q for q in paras if not q.lstrip().startswith("#")]
    out = []
    for q in paras:
        lines = [l for l in q.split("\n") if not re.match(r"^\s*(🔗\s*)?https?://\S+\s*$", l)]
        if lines:
            out.append("\n".join(lines))
    return "\n\n".join(out)


def foot(src_label, photo_label, name, src, credit, has_src):
    link = src.startswith("http") and not name_only(src)
    lines = []
    if name and not has_src:
        lines.append(f"{src_label}: " + (f'<a href="{html.escape(src)}">{E(name)}</a>' if link else E(name)))
    if credit:
        lines.append(f"{photo_label}: {E(credit)}")
    return "<blockquote><i>" + "\n".join(lines) + "</i></blockquote>" if lines else ""


def messages(p, km=None):
    """(album caption, full text) for one post (and its Kurmanji twin, if given), both HTML."""
    lat = p.get("latin") or {}
    if km:
        lat = {"title": km.get("telegram_title") or km["title"], "source_name": km.get("source_name_orig") or km.get("source_name"),
               "telegram": km.get("telegram") or km["caption"]}
    src = p.get("source_url", "")
    credit = ((p.get("photo") or {}).get("credit") or "").removeprefix("Photo:").strip()
    album = "\n".join(f"<b>{E(t)}</b>" for t in (p.get("telegram_title") or p["title"], lat.get("title")) if t)
    ck = body(p.get("telegram") or p["caption"])  # "telegram": a fuller text for the channel (owner, 2026-12-09)
    # The source's own name, as the source writes it (house rule: «سەرچاوە: Anthropic», not a Kurdish rendering)
    orig = (p.get("source_name_orig") or lat.get("source_name") or p.get("source_name", "")).strip()
    parts = [E(ck), signup_block(p, "ckb"), foot("سەرچاوە", "وێنە", orig, src, credit, "سەرچاوە:" in ck)]
    if lat.get("telegram") or lat.get("caption"):
        lc = body(lat.get("telegram") or lat["caption"])
        sl, pl = ("Çavkanî", "Wêne") if km else ("Serçawe", "Wêne")
        parts += ["— — —", E(lc), signup_block(p, "kmr"), foot(sl, pl, orig, src, credit, f"{sl}:" in lc)]
    text = "\n\n".join(x for x in parts if x)
    return album, text


def signup_block(p, lang):
    """How to register, with the link in plain sight (the owner, 2026-12-21)."""
    s = p.get("signup")
    if not s:
        return ""
    head = {"ckb": ("چۆن خۆت تۆمار دەکەیت؟", "خۆتۆمارکردنی ناوێت"),
            "kmr": ("Tu çawa xwe tomar dikî?", "Tomarkirin ne pêwîst e")}[lang][0 if s.get("account", True) else 1]
    return f"<b>📝 {head}</b>\n" + "\n".join(E(x) for x in s[lang]) + "\n🔗 " + E(s["url"])


def buttons(p):
    """The link buttons under the text: register (or start), and the course page if it is another one."""
    s = p.get("signup")
    if not s:
        return None
    rows = [[{"text": "📝 خۆت تۆمار بکە · Xwe tomar bike" if s.get("account", True) else "▶️ دەست پێ بکە · Dest pê bike",
              "url": s["url"]}]]
    if s.get("course_url") and s["course_url"] != s["url"]:
        rows.append([{"text": "🎓 پەڕەی کۆرسەکە · Rûpela kursê", "url": s["course_url"]}])
    return {"inline_keyboard": rows}


def signup_problems(p):
    s = p.get("signup") or {}
    if not p["slug"].startswith("course-"):
        return []
    bad = [k for k in ("url", "ckb", "kmr") if not s.get(k)]
    bad += [k for k in ("url", "course_url") if s.get(k) and not s[k].startswith("https://")]
    return bad


def visible(s):
    return tg.tg_len(html.unescape(re.sub(r"<[^>]+>", "", s)))


def already_posted():
    found = {}
    root = repo_root()
    if root:
        for f in pathlib.Path(root).glob("images/ai4k/*/telegram-log.json"):
            try:
                found.update({e["source_url"]: e["message_id"] for e in json.loads(f.read_text(encoding="utf-8"))
                              if e.get("message_id")})
            except (ValueError, OSError, KeyError):
                pass
    return found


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
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    g("add", str(f.resolve()))
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"ai4k telegram log {f.parent.name}")
    g("fetch", "-q", "origin", "main"); g("rebase", "-q", "origin/main")
    print("Pushed telegram log." if g("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0
          else "Could not push the telegram log (saved locally).")


def main():
    if "--check" in sys.argv:
        check(); return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    # --text-only=<album message id>: the album of the FIRST story went out but its text did not (connection error);
    # send only that text and log it with the album id.
    text_only = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--text-only=")), None)
    d = pathlib.Path(args[0])
    posts = json.loads((d / "posts.json").read_text(encoding="utf-8"))["posts"]
    if not dry:
        check()
    posted = {} if dry else already_posted()
    log = []
    try:
        for i, p in enumerate(posts, 1):
            slug = f'{i:02d}-{p["slug"]}'
            src = p.get("source_url", "")
            if p.get("lang") == "kmr" and i > 1 and posts[i - 2]["slug"] == p["slug"]:
                continue  # the Kurmanji twin went out with its Sorani post
            if not p["slug"].startswith("course-") and "--owner-asked" not in sys.argv:
                print(f"SKIP {slug}: only courses go to Telegram (the owner, 2026-12-21). This is correct, not an error."); continue
            if signup_problems(p):
                raise SystemExit(f"{slug}: a course needs its \"signup\" object ({', '.join(signup_problems(p))} missing or wrong): "
                                 "how to register + the link, checked on the course's own page. See the top of bot/tg_ai4k.py.")
            km = posts[i] if i < len(posts) and posts[i].get("lang") == "kmr" and posts[i]["slug"] == p["slug"] else None
            if src in posted:
                print(f"SKIP {slug}: already on Telegram."); continue
            twin = d / f'{i + 1:02d}-{p["slug"]}.jpg' if km else d / f"{slug}-latin.jpg"
            cards = []
            for c, q in ((d / f"{slug}.jpg", p), (twin, km or {})):  # Sorani card(s), then the Kurmanji twin's
                if c.exists():
                    cards.append(c)
                for n in range(2, len(q.get("slides") or []) + 2):  # a carousel post (owner, 2026-12-21): all its slides, one album
                    f = d / f"{c.stem}-s{n}.jpg"
                    if not f.exists():
                        raise SystemExit(f"{slug}: slide {n} is missing ({f.name}).")
                    cards.append(f)
            if len(cards) > 10:
                raise SystemExit(f"{slug}: {len(cards)} pictures; a Telegram album holds 10.")
            if not cards:
                print(f"SKIP {slug}: no rendered card."); continue
            album, text = messages(p, km)
            if visible(album) > 1024 or visible(text) > 4096:
                raise SystemExit(f"{slug}: too long for Telegram ({visible(album)}/1024, {visible(text)}/4096).")
            print(f"--- {slug} ({len(cards)} cards, album {visible(album)}, text {visible(text)} chars)\n{album}\n\n{text}\n")
            if dry:
                continue
            if text_only:
                r = [{"message_id": text_only}]
            else:
                media = [{"type": "photo", "media": f"attach://p{k}"} for k in range(len(cards))]
                media[0]["caption"], media[0]["parse_mode"] = album, "HTML"
                r = tg.api("sendMediaGroup", {"chat_id": CHANNEL, "media": json.dumps(media, ensure_ascii=False)},
                           {f"p{k}": c for k, c in enumerate(cards)})
                time.sleep(2)
            msg = {"chat_id": CHANNEL, "text": text, "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}}
            if buttons(p):
                msg["reply_markup"] = buttons(p)
            t = tg.api("sendMessage", msg)
            link = f"https://t.me/{CHANNEL.lstrip('@')}/{r[0]['message_id']}"
            print(f"PUBLISHED {slug}: {link}")
            log.append({"slug": slug, "source_url": src, "message_id": r[0]["message_id"],
                        "text_id": t["message_id"], "link": link})
            posted[src] = r[0]["message_id"]
            if text_only:
                break
            time.sleep(4)
    finally:
        if not dry:
            save(d, log)


if __name__ == "__main__":
    main()
