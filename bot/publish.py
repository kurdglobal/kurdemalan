"""Publish rendered Kurdemalan cards to Instagram (Instagram API with Instagram Login).

Usage:
  python publish.py posts.json IMAGES_DIR            # publish
  python publish.py posts.json IMAGES_DIR --dry-run  # check everything, publish nothing
  python publish.py --check                          # check token + account only
  python publish.py --check --lang kmr               # same for the Kurmanji account (@kurdemalan.ca_k)
posts.json "lang": "kmr" publishes to the Kurmanji account with Kurmanji caption labels; default "ckb" = @kurdemalan.ca.

Auth: either a cloud "network secret" for graph.facebook.com (Authorization: Bearer <token>, added by
      the environment's proxy, so the token never appears here), or env IG_ACCESS_TOKEN.
Env: IG_ACCESS_TOKEN (optional with a network secret), IG_USER_ID (optional; looked up if missing),
     IG_GRAPH_HOST (optional; auto: IGAA... tokens -> graph.instagram.com, others -> graph.facebook.com)

Two token kinds work:
- "Unified login" system-user token from the app dashboard (never expires) -> graph.facebook.com,
  account ID from GET /me/assigned_instagram_accounts
- "Instagram login" user token (IGAA..., 60 days, refreshable) -> graph.instagram.com, ID from GET /me

Reference (Meta docs):
  https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/authentication
  https://developers.facebook.com/documentation/instagram-platform/content-publishing
Images must be JPEG on a public URL; 100 API posts per 24h; containers expire after 24h.
"""
import json, os, pathlib, re, subprocess, sys, time, urllib.parse, urllib.request

VER = os.environ.get("IG_GRAPH_VERSION", "v27.0")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()
IG_LOGIN = TOKEN.startswith("IG")  # Instagram-login user token
GRAPH = "https://" + (os.environ.get("IG_GRAPH_HOST") or ("graph.instagram.com" if IG_LOGIN else "graph.facebook.com"))
CONFIG = json.loads((pathlib.Path(__file__).with_name("config.json")).read_text(encoding="utf-8"))
# Per-language caption labels. "kmr" = Kurmanji edition @kurdemalan.ca_k (owner, 2026-12-07).
LABELS = {"ckb": {"src": "سەرچاوە", "photo": "وێنە"}, "kmr": {"src": "Çavkanî", "photo": "Wêne"}}


def account(lang):
    """(username, known IG user id) for a language edition."""
    if lang == "ckb":
        return CONFIG.get("instagram_username", "kurdemalan.ca"), CONFIG.get("ig_user_id")
    a = CONFIG.get("editions", {}).get(lang)
    if not a:
        raise SystemExit(f"No Instagram account for lang {lang!r} in config.json editions.")
    if a["instagram_username"].lower() in STOPPED:
        raise SystemExit(f"STOP: the owner stopped posting on @{a['instagram_username']} (2026-12-14). Publish nothing there; "
                         "the Kurmanji text goes in the two-dialect posts on @kurdemalan.ca.")
    return a["instagram_username"], a.get("ig_user_id")


def kmr_edition(acct):
    """The edition that gets the Kurmanji twins of this one («ai4k» -> «ai4k_k»), or None when they share one page."""
    return CONFIG.get("editions", {}).get(acct or "", {}).get("kmr_edition")


STOPPED = {"kurdemalan.ca_k"}  # the owner, 2026-12-14: «stop posting on instagram.com/kurdemalan.ca_k»


def api(method, path, **params):
    if TOKEN:  # otherwise the environment's network secret adds the Authorization header
        params["access_token"] = TOKEN
    url = f"{GRAPH}/{path}" if path.startswith(("refresh_access_token", "access_token")) else f"{GRAPH}/{VER}/{path}"
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise SystemExit(f"Instagram API error {e.code} on {path}: {body}")


def rtl_fix(caption):
    """Instagram mis-aligns Kurdish lines that start with an emoji/symbol. House style:
    put the emoji and a dot on their own line, then the text on the next line:
        "🇨🇦 لە 1ی دیسەمبەر..."  ->  "🇨🇦." + newline + "لە 1ی دیسەمبەر..."
    Link lines (🔗 https://...) and hashtag lines are left alone.
    So is a line that opens with a quotation mark or bracket («بۆکس» was split in two, 2026-12-22)."""
    out = []
    for line in caption.split("\n"):
        i = 0
        while i < len(line) and not line[i].isspace() and not line[i].isalnum():
            i += 1
        lead, rest = line[:i], line[i:].strip()
        if (lead.strip("«»‹›“”„‘’\"'()[]") and rest and not lead.startswith("#") and not rest.startswith(("http", "#"))
                and any(c.isalpha() for c in rest)):  # a line of only symbols (the «— — —» separator) stays as it is
            out.append(lead.rstrip(".") + ".")
            out.append(rest)
        else:
            out.append(line)
    return "\n".join(out)


def add_block(caption, block):
    """Insert a paragraph before the closing hashtag paragraph (or at the end if there is none)."""
    parts = caption.rstrip().split("\n\n")
    if len(parts) > 1 and parts[-1].lstrip().startswith("#"):
        return "\n\n".join(parts[:-1] + [block, parts[-1]])
    return caption.rstrip() + "\n\n" + block


def name_only(url):
    """Kurdish news outlets (config name_only_domains) are credited by name only, never with a link (owner's rule)."""
    host = urllib.parse.urlparse(url.strip()).netloc.lower().removeprefix("www.")
    return bool(host) and any(host == d or host.endswith("." + d) for d in CONFIG.get("name_only_domains", []))


def strip_news_links(caption):
    """Remove 🔗/bare link lines that point to name-only (Kurdish news) sites."""
    keep = []
    for line in caption.split("\n"):
        urls = re.findall(r"https?://\S+", line)
        if urls and all(name_only(u) for u in urls) and not re.sub(r"https?://\S+|🔗", "", line).strip():
            continue
        keep.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip()


def repo_root():
    return subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()


def repo_dir(root, img_dir):
    """img_dir's path inside the repo (images/<day> for Kurdemalan, images/ai4k/<day> for AI4Kurdistan).
    A run dir outside the repo maps to images/<its name>, as before."""
    try:
        return pathlib.Path(img_dir).resolve().relative_to(pathlib.Path(root).resolve())
    except ValueError:
        return pathlib.Path("images") / pathlib.Path(img_dir).name


def cap_lang(text):
    """'ckb' if the caption has Kurdish (Arabic-script) letters, else 'kmr' (Latin)."""
    return "ckb" if re.search(r"[\u0600-\u06ff]", text or "") else "kmr"


def already_posted(recent):
    """(source_url, lang) of posts that are still live on Instagram: links in recent captions, plus
    images/*/publish-log.json entries whose media_id is still among the account's recent media.
    A post the owner deleted no longer counts, so it can be reposted. The language is part of the key, because
    AI4Kurdistan posts each story twice on one account: Sorani, then Kurmanji (owner, 2026-12-10)."""
    live = {m.get("id") for m in recent}
    found = {(u, cap_lang(m.get("caption"))) for m in recent for u in re.findall(r"https?://\S+", m.get("caption") or "")}
    root = repo_root()
    if root:
        for f in [*pathlib.Path(root).glob("images/*/publish-log.json"), *pathlib.Path(root).glob("images/*/*/publish-log.json")]:
            try:
                for e in json.loads(f.read_text(encoding="utf-8")):
                    if (e.get("media_id") in live or e.get("story")) and e.get("source_url"):  # a Story is never in the media list
                        found.add((e["source_url"], e.get("lang") or ("kmr" if f.parent.name.endswith("-kmr") else "ckb")))
            except (ValueError, OSError):
                pass
    return found


def save_log(img_dir, log):
    """Write publish-log.json next to the images and into the repo (images/<day>/) and push it, so later
    runs know which sources are live (captions of Kurdish-news posts carry no link to match)."""
    root = repo_root()
    old = []
    for f in [img_dir / "publish-log.json"] + ([pathlib.Path(root) / repo_dir(root, img_dir) / "publish-log.json"] if root else []):
        try:
            old += [e for e in json.loads(f.read_text(encoding="utf-8")) if e.get("media_id")]
        except (ValueError, OSError):
            pass
    seen, merged = set(), []
    for e in old + log:  # keep earlier runs' entries; a re-run only adds what it newly published
        k = e.get("media_id") or ("dry", e.get("slug"))
        if k not in seen:
            seen.add(k); merged.append(e)
    log = sorted(merged, key=lambda e: e.get("slug", ""))
    body = json.dumps(log, ensure_ascii=False, indent=1)
    (img_dir / "publish-log.json").write_text(body, encoding="utf-8")
    if not root or not any(e.get("media_id") for e in log):
        return
    dest = pathlib.Path(root) / repo_dir(root, img_dir)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "publish-log.json").write_text(body, encoding="utf-8")
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    g("add", str(dest / "publish-log.json"))
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"publish log {img_dir.name}")
    for target in ("main", g("symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "main"):
        g("fetch", "-q", "origin", target)
        g("rebase", "-q", f"origin/{target}")
        if g("push", "-q", "origin", f"HEAD:refs/heads/{target}").returncode == 0:
            print("Pushed publish log to", target); return
    print("Could not push the publish log (it is still saved locally).")


def _curl(args):
    out = subprocess.run(["curl", "-sS", "--max-time", "90"] + args, capture_output=True, text=True, timeout=120)
    return out.stdout.strip()


def _is_jpeg_url(url):
    """True if the URL is public and serves a JPEG (what Instagram needs)."""
    # Instagram fetches with cURL, so check with cURL too.
    out = subprocess.run(["curl", "-sS", "-L", "--max-time", "60", "-o", "-", url], capture_output=True, timeout=90)
    return out.stdout[:3] == b"\xff\xd8\xff"


def github_publish_images(img_dir):
    """Commit+push the day's JPEGs to this (public) GitHub repo. Returns {filename: raw URL} or {}."""
    repo = os.environ.get("KM_GITHUB_REPO") or CONFIG.get("github_repo", "")
    if not repo:
        return {}
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not root:
        return {}
    rel = repo_dir(root, img_dir)
    dest = pathlib.Path(root) / rel
    dest.mkdir(parents=True, exist_ok=True)
    for j in sorted(img_dir.glob("*.jpg")):
        if j.resolve() != (dest / j.name).resolve():
            (dest / j.name).write_bytes(j.read_bytes())
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
    g("add", str(dest))
    g("-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", f"images {img_dir.name}")
    sha = g("rev-parse", "HEAD").stdout.strip()
    g("fetch", "-q", "origin")
    on_remote = bool(g("branch", "-r", "--contains", sha).stdout.strip())
    if not on_remote:
        # Cloud checkouts are often a detached HEAD: push to an explicit branch.
        branch = g("symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "main"
        pushed = False
        for target in (branch, "main", "claude/kurdemalan-images"):
            push = g("push", "origin", f"HEAD:refs/heads/{target}")
            if push.returncode == 0:
                print("Pushed images to branch", target); pushed = True; break
            print(f"git push to {target} failed:", push.stderr[-300:])
        if not pushed:
            return {}
    urls = {j.name: f"https://raw.githubusercontent.com/{repo}/{sha}/{rel.as_posix()}/{j.name}"
            for j in dest.glob("*.jpg")}
    for _ in range(12):  # raw.githubusercontent.com can take a few seconds
        if all(_is_jpeg_url(u) for u in urls.values()):
            return urls
        time.sleep(10)
    print("GitHub raw URLs not reachable yet; falling back to other hosts.")
    return {}


def host_image(path, github_urls=None):
    """Return a public direct URL for a JPEG: GitHub raw first, then backup hosts."""
    if github_urls and pathlib.Path(path).name in github_urls:
        return github_urls[pathlib.Path(path).name]
    tries = []
    # backup 1) litterbox.catbox.moe (kept 72h)
    tries.append(_curl(["-F", "reqtype=fileupload", "-F", "time=72h", "-F", f"fileToUpload=@{path}",
                        "https://litterbox.catbox.moe/resources/internals/api.php"]))
    # backup 2) catbox.moe (permanent)
    tries.append(_curl(["-F", "reqtype=fileupload", "-F", f"fileToUpload=@{path}",
                        "https://catbox.moe/user/api.php"]))
    for u in tries:
        if u.startswith("https://") and _is_jpeg_url(u):
            return u
    raise SystemExit(f"All image hosts failed for {path}: {tries}")


def check(lang="ckb"):
    """Check the token and return the Instagram account ID to publish to."""
    print("API host:", GRAPH, "| auth:", "IG_ACCESS_TOKEN" if TOKEN else "network secret (proxy)", "| edition:", lang)
    want, known_id = account(lang)
    if IG_LOGIN:
        me = api("GET", "me", fields="user_id,username,account_type")
        print("Account:", me)
        r = api("GET", "refresh_access_token", grant_type="ig_refresh_token")
        days = int(r.get("expires_in", 0)) // 86400
        print(f"Token refreshed; valid for about {days} more days.")
        if r.get("access_token") and r["access_token"] != TOKEN:
            print("WARNING: Instagram returned a NEW token string. Update IG_ACCESS_TOKEN in the cloud environment.")
        ig_id = me.get("user_id")
    else:
        # Unified-login system-user token: /me is the system user, not the Instagram account.
        accts = api("GET", "me/assigned_instagram_accounts", fields="id,username").get("data", [])
        if not accts:
            # A normal user token (Graph API Explorer, Facebook Login) has no assigned accounts:
            # check the known account ID directly (works when the token's user can manage it).
            known = os.environ.get("IG_USER_ID") or known_id
            if known:
                try:
                    a = api("GET", known, fields="id,username")
                    if a.get("username"):
                        accts = [a]
                except SystemExit as e:
                    print("Direct account check failed:", str(e)[:200])
        print("Instagram accounts on this token:", [a.get("username") for a in accts])
        pick = [a for a in accts if (a.get("username") or "").lower() == want.lower()]
        if not pick and lang == "ckb":
            pick = accts
        if not pick:
            raise SystemExit("No Instagram account is assigned to this token.")
        ig_id = pick[0]["id"]
        print("Publishing as:", pick[0].get("username"), ig_id)
    ig_id = os.environ.get("IG_USER_ID") or ig_id or known_id
    if not ig_id:
        raise SystemExit("Could not find the Instagram account ID.")
    return ig_id


def main():
    if "--check" in sys.argv:
        check(sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "ckb"); return
    posts_file, img_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    dry = "--dry-run" in sys.argv
    if "--repost" in sys.argv and (img_dir / "REPOSTED").exists():  # a repost is done ONCE; never post the same cards again
        raise SystemExit(f"STOP: {img_dir} was already reposted ({(img_dir / 'REPOSTED').read_text(encoding='utf-8').strip()}). "
                         "Publish nothing; report this line.")
    data = json.loads(posts_file.read_text(encoding="utf-8"))
    lang = data.get("lang", "ckb")
    if lang not in LABELS:
        raise SystemExit(f'posts.json "lang" must be one of {list(LABELS)}')
    lab = LABELS[lang]
    ig_id = check(data.get("account") or lang)  # "account": "ai4k" -> @AI4Kurdistan (Sorani, two alphabets)
    lim = api("GET", f"{ig_id}/content_publishing_limit", fields="quota_usage,config")
    print("Publishing limit:", lim)
    recent = api("GET", f"{ig_id}/media", fields="id,caption,timestamp", limit=50).get("data", [])
    posted = already_posted(recent)
    # Kurmanji twins on their own page (AI4Kurdistan, the owner, 2026-12-22): checked before anything is published
    kid, ke = ig_id, kmr_edition(data.get("account"))
    if ke and any(p.get("lang") == "kmr" for p in data["posts"]):
        kid = check(ke)
        krec = api("GET", f"{kid}/media", fields="id,caption,timestamp", limit=50).get("data", [])
        posted = {k for k in posted if k[1] != "kmr"} | {k for k in already_posted(krec) if k[1] == "kmr"}
    gh = github_publish_images(img_dir)
    print("GitHub image hosting:", "on" if gh else "off")
    log = []
    try:
        publish_all(data, img_dir, lab, lang, ig_id, posted, gh, dry, log, kid)
    finally:
        save_log(img_dir, log)  # also when a post fails half-way, so the posts already live are recorded


def live_twin(ig_id, caption):
    """The account's newest post with this caption (same first 60 characters) from the last 10 minutes, or None."""
    import datetime
    try:
        recent = api("GET", f"{ig_id}/media", fields="id,caption,timestamp,permalink", limit=5).get("data", [])
    except SystemExit:
        return None
    now = datetime.datetime.now(datetime.timezone.utc)
    for m in recent:
        t = datetime.datetime.strptime(m.get("timestamp", "1970-01-01T00:00:00+0000"), "%Y-%m-%dT%H:%M:%S%z")
        if (m.get("caption") or "").strip()[:60] == caption.strip()[:60] and (now - t).total_seconds() < 600:
            return m
    return None


def publish_all(data, img_dir, lab, lang, main_id, posted, gh, dry, log, kmr_id=None):
    for i, p in enumerate(data["posts"], 1):
        slug = p.get("_slug") or f'{i:02d}-{p["slug"]}'
        src = p.get("source_url", "")
        if not src.startswith("http") or not p.get("source_name"):
            raise SystemExit(f"{slug}: every post needs source_name and source_url.")
        plang = p.get("lang") or lang  # AI4Kurdistan (owner, 2026-12-10): a Sorani post, then its Kurmanji twin, same account
        plab = LABELS[plang]
        ig_id = kmr_id if kmr_id and p.get("lang") == "kmr" else main_id
        if (src, plang) in posted and "--repost" not in sys.argv:  # --repost: a re-made card (the owner deletes the old post)
            print(f"SKIP {slug}: already posted (this source is in a live {plang} post).")
            continue
        caption = p["caption"].strip()
        duo = p.get("kmr") if isinstance(p.get("kmr"), dict) else None  # Dengikurd: both dialects in one post (owner, 2026-12-14)
        tg_note = CONFIG.get("editions", {}).get(data.get("account") or "", {})
        if duo and tg_note.get("telegram_note_ckb") and tg_note["telegram_note_ckb"] not in caption:
            caption = add_block(caption, tg_note["telegram_note_ckb"])  # «more on Telegram», before the source lines
        if name_only(src):  # Kurdish news outlet: name only, no link
            caption = strip_news_links(caption)
            if plab["src"] not in caption:
                caption = add_block(caption, f"{plab['src']}: {p['source_name']}")
        elif src not in caption:
            caption = add_block(caption, f"{plab['src']}: {p['source_name']}\n🔗 {src}")
        credit = (p.get("photo") or {}).get("credit")
        credit = credit.removeprefix("Photo:").strip() if credit else ""
        if credit and credit not in caption:
            caption = add_block(caption, f"{plab['photo']}: {credit}")
        if (p.get("latin") or {}).get("caption"):  # AI4Kurdistan: the same caption in Latin letters, after the Kurdish one
            # The Kurdish part carries the link; the Latin part repeats source and photo in Latin letters and ends with
            # the hashtags (so write hashtags only in latin.caption, never in caption).
            lc = p["latin"]["caption"].strip()
            if "Serçawe" not in lc:
                lc = add_block(lc, f"Serçawe: {p['latin'].get('source_name', p['source_name'])}")
            if credit and credit not in lc:
                lc = add_block(lc, f"Wêne: {credit}")
            caption = caption.rstrip() + "\n\n— — —\n\n" + lc
        if duo:  # Sorani part (with the link), «— — —», then the Kurmanji part, which ends with the hashtags
            kc = (duo.get("caption") or "").strip()
            if not kc:
                raise SystemExit(f"{slug}: kmr.caption is missing.")
            if tg_note.get("telegram_note_kmr") and tg_note["telegram_note_kmr"] not in kc:
                kc = add_block(kc, tg_note["telegram_note_kmr"])
            if "Çavkanî" not in kc:
                kc = add_block(kc, f"Çavkanî: {duo.get('source_name') or p.get('source_name_orig') or p['source_name']}")
            # the photo credit is already in the Sorani half: once is enough in one caption
            caption = rtl_fix(caption) + "\n\n— — —\n\n" + kc
        elif plang == "ckb":  # right-to-left alignment fix; Kurmanji (Latin, left-to-right) needs none
            caption = rtl_fix(caption)
        if len(caption) > 2200:
            raise SystemExit(f"{slug}: caption is {len(caption)} chars (Instagram max 2200).")
        if len(set(t.lower() for t in re.findall(r"#[^\s#]+", caption))) > 5:  # Instagram's limit (owner, 2026-12-11)
            raise SystemExit(f"{slug}: more than 5 hashtags (Instagram's limit). Run bot/wordcheck.py and fix it.")
        jpg = img_dir / f"{slug}.jpg"
        url = host_image(jpg, gh)
        print(f"{slug}: hosted at {url}")
        latin = img_dir / f"{slug}-latin.jpg"  # AI4Kurdistan: slide 2 in Latin letters -> a 2-slide carousel
        url2 = host_image(latin, gh) if latin.exists() else None
        if url2:
            print(f"{slug}: slide 2 hosted at {url2}")
        # Kurdemalan SE (owner's rules, 2026-12-15): a guide is a carousel (cover + 3-4 slides), a minor item is a Story
        story = p.get("format") == "story"
        more = [url2] if url2 else []
        for n in range(2, len(p.get("slides") or []) + 2):
            f = img_dir / f"{slug}-s{n}.jpg"
            if not f.exists():
                raise SystemExit(f"{slug}: slide {n} is not rendered. Run bot/render.py again.")
            more.append(host_image(f, gh)); print(f"{slug}: slide {n} hosted at {more[-1]}")
        if story:
            f = img_dir / f"{slug}-story.jpg"
            if not f.exists():
                raise SystemExit(f"{slug}: the Story picture is not rendered. Run bot/render.py again.")
            url, more = host_image(f, gh), []
            print(f"{slug}: goes out as an Instagram STORY (no caption): {url}")
        if dry:
            print(f"--- caption ({len(caption)} of 2200 characters)\n{caption}\n---")
            log.append({"slug": slug, "image_url": url, "image_url_2": url2, "published": False}); continue

        def ready(cid):
            for _ in range(30):
                st = api("GET", cid, fields="status_code").get("status_code")
                if st == "FINISHED":
                    return
                if st in ("ERROR", "EXPIRED"):
                    raise SystemExit(f"{slug}: container status {st}")
                time.sleep(10)
        try:
            if story:
                cid = api("POST", f"{ig_id}/media", image_url=url, media_type="STORIES")["id"]
            elif more:  # carousel: one item container per slide, then one CAROUSEL container with the caption
                kids = []
                for u in (url, *more):
                    k = api("POST", f"{ig_id}/media", image_url=u, is_carousel_item="true")["id"]
                    ready(k); kids.append(k)
                cid = api("POST", f"{ig_id}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)["id"]
            else:
                cid = api("POST", f"{ig_id}/media", image_url=url, caption=caption)["id"]
            ready(cid)
            m = api("POST", f"{ig_id}/media_publish", creation_id=cid)
            link = api("GET", m["id"], fields="permalink").get("permalink")
        except SystemExit as e:
            # 2026-12-09, run 2026-12-08-c on @kurdemalan.ca_k: Instagram answered 403 "action is blocked" (subcode 2207051)
            # and yet published the post. So look first: a post that is live is logged (parity and later runs need it), and
            # the run goes on; BLOCKED (stop, no retry) only when the post did not go up.
            live = None if story else live_twin(ig_id, caption)
            if live:
                print(f"PUBLISHED {slug}: {live['permalink']}  (Instagram answered with an error, but the post is live)")
                log.append({"slug": slug, "media_id": live["id"], "permalink": live["permalink"], "source_url": src, "lang": plang})
                # 2026-12-09: on @kurdemalan.ca_k every publish answered 403/2207051 and every one went live anyway.
                # So go on, slowly; stop only when a post really did not go up.
                print("  Instagram error, but the post is live: waiting 2 minutes before the next one.", flush=True)
                time.sleep(120)
                continue
            if "2207051" in str(e) or "error 403" in str(e):
                raise SystemExit(f"BLOCKED: Instagram is blocking publishing on this account for now. Stop: do not retry in "
                                 f"this run (retrying makes a block longer). The next run publishes what is missing "
                                 f"(PROMPT 5b, step 0).\n{e}")
            raise
        print(f"PUBLISHED {slug}: {link}")
        log.append({"slug": slug, "media_id": m["id"], "permalink": link, "source_url": src, "lang": plang,
                    **({"story": True} if story else {})})
        time.sleep(20)


if __name__ == "__main__":
    main()
