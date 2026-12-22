"""Post a run's stories to the Telegram channel t.me/kurdemalan_ca: ONE channel, both dialects together (owner, 2026-12-07).

    python bot/telegram.py $WORK $WORK-kmr             # post
    python bot/telegram.py $WORK $WORK-kmr --dry-run   # build and print every caption, post nothing
    python bot/telegram.py --check                     # check the bot token and that the bot can post to the channel
    python bot/telegram.py $WORK $WORK-kmr --recaption # rewrite the captions of albums already posted (editMessageCaption)

Each story becomes one album: the Sorani card, then the Kurmanji card, with one short caption under it
(the owner chose "two photos + short text"):

    <first paragraph of the Sorani caption>

    <first paragraph of the Kurmanji caption>

    ┃ Çavkanî/سەرچاوە: <source name>    ← quote block in italics (owner, 2026-12-08: this part small; Telegram has
    ┃ وێنە: <photo credit>                 no small type). The source name, as the source writes it, IS the link (HTML
                                           caption, parse_mode HTML); no link for Kurdish news outlets (config.json name_only_domains)
Captions already on the channel are rewritten in this style by bot/tg_recaption_all.py.

Stories are paired by slug (the NN- prefix is ignored); the Sorani run decides which stories are posted.
A story with no Kurmanji twin is posted with the Sorani card only.
A source already in any images/*/telegram-log.json is skipped, so re-running a run never posts twice.

Auth: env TELEGRAM_BOT_TOKEN (set by the owner in the cloud environment; never print it, never commit it).
Channel: config.json "telegram_channel" (default @kurdemalan_ca). The bot must be a channel admin with "Post messages".
Limits: caption 1024 characters; about 20 posts a minute per channel.
Reference: https://core.telegram.org/bots/api#sendmediagroup
"""
import html, json, os, pathlib, re, sys, time, urllib.error, urllib.request, uuid

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from publish import CONFIG, name_only, repo_root  # shared helpers

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHANNEL = CONFIG.get("telegram_channel", "@kurdemalan_ca")
LEAD_MAX = 420  # characters per dialect, so the two leads + source + credit stay under 1024


def tg_len(s):
    """Telegram counts caption length in UTF-16 code units."""
    return len(s.encode("utf-16-le")) // 2


def cap_len(cap):
    """Length Telegram counts for an HTML caption: the visible text only (tags and the link addresses are not counted)."""
    return tg_len(html.unescape(re.sub(r"<[^>]+>", "", cap)))


def clean(msg):
    return str(msg).replace(TOKEN, "<token>") if TOKEN else str(msg)


def api(method, fields=None, files=None):
    if not TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN is not set in this environment.")
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    if files:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in (fields or {}).items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, path in files.items():
            body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{pathlib.Path(path).name}"\r\n'
                     f"Content-Type: {'video/mp4' if str(path).endswith('.mp4') else 'image/jpeg'}\r\n\r\n").encode() + pathlib.Path(path).read_bytes() + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, data=json.dumps(fields or {}).encode(), headers={"Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())["result"]
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                retry = json.loads(body).get("parameters", {}).get("retry_after")
            except ValueError:
                retry = None
            if e.code == 429 and retry and attempt < 3:
                time.sleep(int(retry) + 1); continue
            raise SystemExit(f"Telegram API error {e.code} on {method}: {clean(body)}")
        except Exception as e:  # never let the token reach the log through an exception message
            raise SystemExit(f"Telegram request failed on {method}: {clean(e)}")


def check():
    me = api("getMe")
    print("Bot:", "@" + me.get("username", "?"))
    chat = api("getChat", {"chat_id": CHANNEL})
    print("Channel:", chat.get("title"), "| t.me/" + (chat.get("username") or "?"))
    m = api("getChatMember", {"chat_id": CHANNEL, "user_id": me["id"]})
    ok = m.get("status") == "administrator" and m.get("can_post_messages")
    print("Bot can post:", bool(ok))
    if not ok:
        raise SystemExit("The bot is not a channel admin with 'Post messages'.")


def load(d):
    """{bare slug: (post, jpg path)} for a run directory."""
    d = pathlib.Path(d)
    f = d / "posts.json"
    if not f.exists():
        return {}
    out = {}
    for i, p in enumerate(json.loads(f.read_text(encoding="utf-8"))["posts"], 1):
        jpg = d / f'{i:02d}-{p["slug"]}.jpg'
        if not jpg.exists():
            hits = sorted(d.glob(f'*-{p["slug"]}.jpg'))
            jpg = hits[0] if hits else None
        out[p["slug"]] = (p, jpg)
    return out


def lead(caption, max_lines=99):
    """The opening of a caption: the headline paragraph and the paragraph after it, without hashtags, source or link
    lines. Too long -> whole lines are kept while they fit (a line is cut only at a sentence end), never mid-word."""
    lines = caption.strip().split("\n")
    for i in range(len(lines) - 1):  # Instagram house style "🇨🇦." + newline + text -> "🇨🇦 text" on Telegram
        if lines[i].strip() and not any(ch.isalnum() for ch in lines[i]) and lines[i + 1].strip():
            lines[i], lines[i + 1] = "", lines[i].strip().rstrip(".") + " " + lines[i + 1].strip()
    paras = [q.strip() for q in re.sub(r"\n(?=\n)", "\n", "\n".join(lines)).split("\n\n") if q.strip()]
    paras = [q for q in paras if not q.startswith(("#", "🔗", "http", "سەرچاوە", "Çavkanî", "وێنە", "Wêne"))]
    out = []
    for q in paras[:2]:
        for k, line in enumerate(l for l in q.split("\n") if not re.match(r"^\s*(🔗|https?://)", l)):
            piece = ("\n\n" if out and k == 0 else "\n" if out else "") + line
            if len(out) >= max_lines:
                return "".join(out).strip()
            if tg_len("".join(out) + piece) <= LEAD_MAX:
                out.append(piece); continue
            room = LEAD_MAX - tg_len("".join(out)) - 2
            ends = [m.end() for m in re.finditer(r"[.!?؟](\s|$)", line[:room])]
            if ends and ends[-1] > 60:
                out.append(piece[: len(piece) - len(line)] + line[:ends[-1]].strip())
            text = "".join(out).strip()
            return re.sub(r"\n[^\n]*:\s*$", "", text) if text.endswith(":") and "\n" in text else text
    return "".join(out).strip()


# The source's own name, as the source writes it (owner, 2026-12-08: «Çavkanî/سەرچاوە: CTV News», «… HealthLink BC»),
# for posts written before posts.json had "source_name_orig" and whose Kurmanji source_name is a translation.
# First matching URL part wins.
ORIG_NAMES = [
    ("canada.ca/en/revenue-agency", "Canada Revenue Agency"), ("canada.ca/en/canadian-heritage", "Canadian Heritage"),
    ("canada.ca/en/transport-canada", "Transport Canada"), ("canada.ca/en/immigration-refugees-citizenship", "IRCC"),
    ("ircc.canada.ca", "IRCC"), ("pm.gc.ca", "Prime Minister of Canada"), ("news.gov.bc.ca", "BC Gov News"),
    ("gov.bc.ca", "Government of British Columbia"), ("ontario.ca", "Government of Ontario"),
    ("quebec.ca/en/", "Government of Québec"), ("quebec.ca", "Gouvernement du Québec"),
    ("montreal.ca/en/", "City of Montréal"), ("montreal.ca", "Ville de Montréal"), ("tpl.ca", "Toronto Public Library"),
    ("toronto.ca", "City of Toronto"), ("surreylibraries.ca", "Surrey Libraries"), ("surrey.ca", "City of Surrey"),
    ("portcoquitlam.ca", "City of Port Coquitlam"), ("coquitlam.ca", "City of Coquitlam"),
    ("vpd.ca", "Vancouver Police Department"), ("dal.ca", "Dalhousie University"),
    ("thedistillerywintervillage.com", "The Distillery Winter Village"), ("rudaw.net", "Rudaw"),
    ("kurdistan24.net", "Kurdistan24"),
]


def orig_name(ck, km):
    """The source name for the Telegram source line: "source_name_orig" if the post has it, else the URL map above,
    else the Kurmanji source_name (proper names are kept as the source writes them), else the Sorani one."""
    for q in (ck, km):
        if q and (q.get("source_name_orig") or "").strip():
            return q["source_name_orig"].strip()
    src = ((ck or km).get("source_url") or "").lower()
    for part, nm in ORIG_NAMES:
        if part in src:
            return nm
    return ((km or {}).get("source_name") or (ck or {}).get("source_name") or "").strip()


def caption_for(ck, km):
    """ck/km: the Sorani and Kurmanji post dicts (km may be None)."""
    p = ck or km
    src, name = p.get("source_url", ""), p.get("source_name", "")
    a, b = (lead(ck["caption"]) if ck else ""), (lead(km["caption"]) if km else "")
    nlines = lambda x: len([l for l in x.split("\n") if l.strip()])
    if a and b and nlines(a) != nlines(b):  # keep the two dialects parallel: the same number of lines
        n = min(nlines(a), nlines(b))
        a, b = lead(ck["caption"], n), lead(km["caption"], n)
    E = lambda t: html.escape(t, quote=False)
    parts = [E(x) for x in (a, b) if x]
    # The source and photo lines go small (owner, 2026-12-08): Telegram has no small type, so (owner's choice) they sit in a
    # quote block in italics. One source line for both dialects, «Çavkanî/سەرچاوە: <name>», where the name (as the source
    # itself writes it: orig_name) is the link; then «وێنە: <credit>». No separate 🔗 line.
    link = src.startswith("http") and not name_only(src)
    nm = lambda t: f'<a href="{html.escape(src)}">{E(t)}</a>' if link else E(t)
    sname = orig_name(ck, km)
    srclines = [f"Çavkanî/سەرچاوە: {nm(sname)}"] if sname else []
    credit = ((p.get("photo") or {}).get("credit") or "").removeprefix("Photo:").strip()
    if credit:
        srclines.append(f"وێنە: {E(credit)}")
    foot = "<blockquote><i>" + "\n".join(srclines) + "</i></blockquote>"
    cap = "\n\n".join(parts + [foot])
    while cap_len(cap) > 1024 and len(parts[0]) > 60:  # shorten the Sorani lead first, then retry
        parts[0] = parts[0][: int(len(parts[0]) * 0.85)].rsplit(" ", 1)[0] + "…"
        parts[0] = re.sub(r"&[a-z#0-9]*…$", "…", parts[0])  # never cut an HTML entity in half
        cap = "\n\n".join(parts + [foot])
    return cap


def already_posted():
    """{source_url: message_id of the album's first photo} for everything already on the channel."""
    found = {}
    root = repo_root()
    if root:
        for f in pathlib.Path(root).glob("images/*/telegram-log.json"):
            try:
                found.update({e["source_url"]: e["message_id"] for e in json.loads(f.read_text(encoding="utf-8"))
                              if e.get("message_id")})
            except (ValueError, OSError, KeyError):
                pass
    return found


def save(ck_dir, log):
    """telegram-log.json next to the Sorani run and in the repo (images/<run>/), merged with earlier runs' entries."""
    import subprocess
    ck_dir = pathlib.Path(ck_dir)
    root = repo_root()
    targets = [ck_dir / "telegram-log.json"] + ([pathlib.Path(root) / "images" / ck_dir.name / "telegram-log.json"] if root else [])
    old = []
    for f in targets:
        try:
            old += [e for e in json.loads(f.read_text(encoding="utf-8")) if e.get("message_id")]
        except (ValueError, OSError):
            pass
    seen, merged = set(), []
    for e in old + log:
        k = e.get("message_id") or ("dry", e.get("slug"))
        if k not in seen:
            seen.add(k); merged.append(e)
    body = json.dumps(sorted(merged, key=lambda e: e.get("slug", "")), ensure_ascii=False, indent=1)
    for f in targets:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(body, encoding="utf-8")
    if not root or not any(e.get("message_id") for e in merged):
        return
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    g("add", str(targets[-1]))
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"telegram log {ck_dir.name}")
    g("fetch", "-q", "origin", "main"); g("rebase", "-q", "origin/main")
    print("Pushed telegram log." if g("push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0
          else "Could not push the telegram log (saved locally).")


def main():
    if "--check" in sys.argv:
        check(); return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    ck, km = load(args[0]), load(args[1]) if len(args) > 1 else {}
    if not dry:
        check()
    posted = {} if dry else already_posted()
    if "--recaption" in sys.argv:  # rewrite the captions of albums already on the channel (editMessageCaption)
        for slug in (list(ck) if ck else list(km)):
            a, b = ck.get(slug), km.get(slug)
            mid = posted.get((a or b)[0].get("source_url", ""))
            if not mid:
                print(f"SKIP {slug}: not on Telegram."); continue
            cap = caption_for(a[0] if a else None, b[0] if b else None)
            try:
                api("editMessageCaption", {"chat_id": CHANNEL, "message_id": mid, "caption": cap, "parse_mode": "HTML"})
                print(f"RECAPTIONED {slug}: https://t.me/{CHANNEL.lstrip('@')}/{mid}")
            except SystemExit as e:
                if "not modified" not in str(e):
                    raise
                print(f"UNCHANGED {slug}")
            time.sleep(3)
        return
    log = []
    try:
        # The Sorani run decides the stories; a Kurmanji folder may hold more (e.g. a day's backfill): only twins are used.
        # With no Sorani posts.json (only a Kurmanji folder given) the Kurmanji stories are posted alone.
        for slug in (list(ck) if ck else list(km)):
            a, b = ck.get(slug), km.get(slug)
            p = (a or b)[0]
            src = p.get("source_url", "")
            if src in posted:
                print(f"SKIP {slug}: already on Telegram."); continue
            photos = [x[1] for x in (a, b) if x and x[1]]
            if not photos:
                print(f"SKIP {slug}: no rendered card."); continue
            cap = caption_for(a[0] if a else None, b[0] if b else None)
            if cap_len(cap) > 1024:
                raise SystemExit(f"{slug}: caption is {cap_len(cap)} characters (Telegram max 1024).")
            print(f"--- {slug} ({len(photos)} card{'s' if len(photos) > 1 else ''}, {cap_len(cap)} chars)\n{cap}\n")
            if dry:
                log.append({"slug": slug, "source_url": src, "published": False}); continue
            if len(photos) == 1:
                r = [api("sendPhoto", {"chat_id": CHANNEL, "caption": cap, "parse_mode": "HTML"}, {"photo": photos[0]})]
            else:
                media = [{"type": "photo", "media": f"attach://p{i}"} for i in range(len(photos))]
                media[0]["caption"], media[0]["parse_mode"] = cap, "HTML"
                r = api("sendMediaGroup", {"chat_id": CHANNEL, "media": json.dumps(media, ensure_ascii=False)},
                        {f"p{i}": ph for i, ph in enumerate(photos)})
            link = f"https://t.me/{CHANNEL.lstrip('@')}/{r[0]['message_id']}"
            print(f"PUBLISHED {slug}: {link}")
            log.append({"slug": slug, "source_url": src, "message_id": r[0]["message_id"], "link": link})
            posted[src] = r[0]["message_id"]
            time.sleep(4)
    finally:
        if not dry:
            save(args[0], log)


if __name__ == "__main__":
    main()
