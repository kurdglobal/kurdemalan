"""Publish rendered Kurdemalan cards to Instagram (Instagram API with Instagram Login).

Usage:
  python publish.py posts.json IMAGES_DIR            # publish
  python publish.py posts.json IMAGES_DIR --dry-run  # check everything, publish nothing
  python publish.py --check                          # check token + account only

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
import json, os, pathlib, subprocess, sys, time, urllib.parse, urllib.request

VER = os.environ.get("IG_GRAPH_VERSION", "v27.0")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()
IG_LOGIN = TOKEN.startswith("IG")  # Instagram-login user token
GRAPH = "https://" + (os.environ.get("IG_GRAPH_HOST") or ("graph.instagram.com" if IG_LOGIN else "graph.facebook.com"))
CONFIG = json.loads((pathlib.Path(__file__).with_name("config.json")).read_text(encoding="utf-8"))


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
    Link lines (🔗 https://...) and hashtag lines are left alone."""
    out = []
    for line in caption.split("\n"):
        i = 0
        while i < len(line) and not line[i].isspace() and not line[i].isalnum():
            i += 1
        lead, rest = line[:i], line[i:].strip()
        if lead and rest and not lead.startswith("#") and not rest.startswith(("http", "#")):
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
    dest = pathlib.Path(root) / "images" / img_dir.name
    dest.mkdir(parents=True, exist_ok=True)
    for j in sorted(img_dir.glob("*.jpg")):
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
    urls = {j.name: f"https://raw.githubusercontent.com/{repo}/{sha}/images/{img_dir.name}/{j.name}"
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


def check():
    """Check the token and return the Instagram account ID to publish to."""
    print("API host:", GRAPH, "| auth:", "IG_ACCESS_TOKEN" if TOKEN else "network secret (proxy)")
    want = CONFIG.get("instagram_username", "kurdemalan.ca")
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
        print("Instagram accounts on this token:", [a.get("username") for a in accts])
        pick = [a for a in accts if a.get("username") == want] or accts
        if not pick:
            raise SystemExit("No Instagram account is assigned to this token.")
        ig_id = pick[0]["id"]
        print("Publishing as:", pick[0].get("username"), ig_id)
    ig_id = os.environ.get("IG_USER_ID") or ig_id or CONFIG.get("ig_user_id")
    if not ig_id:
        raise SystemExit("Could not find the Instagram account ID.")
    return ig_id


def main():
    if "--check" in sys.argv:
        check(); return
    posts_file, img_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    dry = "--dry-run" in sys.argv
    data = json.loads(posts_file.read_text(encoding="utf-8"))
    ig_id = check()
    lim = api("GET", f"{ig_id}/content_publishing_limit", fields="quota_usage,config")
    print("Publishing limit:", lim)
    recent = api("GET", f"{ig_id}/media", fields="caption,timestamp", limit=30).get("data", [])
    recent_text = "\n".join(m.get("caption", "") for m in recent)
    gh = github_publish_images(img_dir)
    print("GitHub image hosting:", "on" if gh else "off")
    log = []
    for i, p in enumerate(data["posts"], 1):
        slug = f'{i:02d}-{p["slug"]}'
        src = p.get("source_url", "")
        if not src.startswith("http") or not p.get("source_name"):
            raise SystemExit(f"{slug}: every post needs source_name and source_url.")
        if src in recent_text:
            print(f"SKIP {slug}: already posted (source link found in a recent caption).")
            continue
        caption = p["caption"].strip()
        if src not in caption:
            caption = add_block(caption, f"سەرچاوە: {p['source_name']}\n🔗 {src}")
        credit = (p.get("photo") or {}).get("credit")
        credit = credit.removeprefix("Photo:").strip() if credit else ""
        if credit and credit not in caption:
            caption = add_block(caption, f"وێنە: {credit}")
        caption = rtl_fix(caption)
        if len(caption) > 2200:
            raise SystemExit(f"{slug}: caption is {len(caption)} chars (Instagram max 2200).")
        jpg = img_dir / f"{slug}.jpg"
        url = host_image(jpg, gh)
        print(f"{slug}: hosted at {url}")
        if dry:
            log.append({"slug": slug, "image_url": url, "published": False}); continue
        c = api("POST", f"{ig_id}/media", image_url=url, caption=caption)
        cid = c["id"]
        for _ in range(30):
            st = api("GET", cid, fields="status_code").get("status_code")
            if st == "FINISHED":
                break
            if st in ("ERROR", "EXPIRED"):
                raise SystemExit(f"{slug}: container status {st}")
            time.sleep(10)
        m = api("POST", f"{ig_id}/media_publish", creation_id=cid)
        link = api("GET", m["id"], fields="permalink").get("permalink")
        print(f"PUBLISHED {slug}: {link}")
        log.append({"slug": slug, "media_id": m["id"], "permalink": link, "source_url": src})
        time.sleep(20)
    (img_dir / "publish-log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
