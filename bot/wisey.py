"""Publish ONE approved post on @wiseykurdi (Wişey Kurdî). Not a Kurdemalan page: no news rules, nothing is added to the text.

    python bot/wisey.py images/wisey/<slug> --dry-run   # check everything, post nothing
    python bot/wisey.py images/wisey/<slug>             # post it, push publish-log.json

The folder holds:
  post.json     {"approved": "2026-12-24", "video_url": "https://... (Reel only)", "thumb_offset": 0}
  caption.txt   the caption, posted word for word
  01.jpg ...    1 to 10 JPEG pictures in order (not for a Reel); two or more make a carousel
"approved" is the day the owner said yes to this exact text and these pictures. Without it nothing is posted.
A folder with publish-log.json, or a caption that is already live, is never posted again.
Auth: as publish.py (the environment's secret). Never print, log or search for any token.
"""
import json, pathlib, re, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from publish import api, repo_dir, CONFIG
from reel import git, push

NAME, IG_ID = "wiseykurdi", "17841443819493727"


def stop(why):
    raise SystemExit(f"STOP: {why} Nothing was posted.")


def load(d):
    if (d / "publish-log.json").exists():
        stop(f"{d.name} was already posted.")
    post = json.loads((d / "post.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(post.get("approved", ""))):
        stop("post.json has no approval date from the owner.")
    cap = (d / "caption.txt").read_text(encoding="utf-8").strip()
    tags = re.findall(r"#[^\s#]+", cap)
    if not cap or len(cap) > 2200 or len(tags) > 5:
        stop(f"the caption has {len(cap)} characters (1-2200) and {len(tags)} hashtags (at most 5).")
    pics = sorted(d.glob("*.jpg"))
    if bool(post.get("video_url")) == bool(pics) or len(pics) > 10:
        stop("the folder needs 1-10 .jpg pictures or a video_url, not both.")
    for p in pics:
        if p.read_bytes()[:3] != b"\xff\xd8\xff":
            stop(f"{p.name} is not a JPEG.")
    return post, cap, pics


def reachable(url):
    for _ in range(12):
        out = subprocess.run(["curl", "-sSIL", "--max-time", "30", url], capture_output=True, text=True).stdout
        if re.search(r"^HTTP/\S+ 200", out, re.M):
            return
        time.sleep(5)
    stop(f"{url} is not reachable.")


def container(**kw):
    cid = api("POST", f"{IG_ID}/media", **kw)["id"]
    for _ in range(60):
        st = api("GET", cid, fields="status_code").get("status_code")
        if st == "FINISHED":
            return cid
        if st in ("ERROR", "EXPIRED"):
            stop(f"Instagram could not process the file ({st}).")
        time.sleep(5)
    stop("Instagram was still processing the file after 5 minutes.")


def live(cap):
    """The live post with exactly this caption, or None."""
    return next((m for m in api("GET", f"{IG_ID}/media", fields="id,caption,permalink", limit=50).get("data", [])
                 if (m.get("caption") or "").strip() == cap), None)


def main():
    d, dry = pathlib.Path(sys.argv[1]).resolve(), "--dry-run" in sys.argv
    post, cap, pics = load(d)
    me = api("GET", IG_ID, fields="id,username")
    if me.get("username") != NAME:
        stop(f"the account is {me.get('username')!r}, not {NAME}.")
    if (m := live(cap)):
        stop(f"this caption is already live: {m['permalink']}")
    root = git(str(d), "rev-parse", "--show-toplevel").stdout.strip()
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    base = f"https://raw.githubusercontent.com/{CONFIG['github_repo']}/{sha}/{pathlib.Path(repo_dir(root, d)).as_posix()}"
    urls = [post["video_url"]] if post.get("video_url") else [f"{base}/{p.name}" for p in pics]
    for u in urls:
        reachable(u); print("Hosted:", u)
    print(f"Account: @{NAME} | {'Reel' if post.get('video_url') else f'{len(pics)} picture(s)'} | approved {post['approved']}")
    print(f"--- caption ({len(cap)} characters)\n{cap}\n---")
    if dry:
        print("DRY RUN: nothing was posted."); return
    if post.get("video_url"):
        cid = container(media_type="REELS", video_url=urls[0], caption=cap, share_to_feed="true",
                        **({"thumb_offset": post["thumb_offset"]} if post.get("thumb_offset") else {}))
    elif len(urls) == 1:
        cid = container(image_url=urls[0], caption=cap)
    else:
        kids = [container(image_url=u, is_carousel_item="true") for u in urls]
        cid = container(media_type="CAROUSEL", children=",".join(kids), caption=cap)
    try:
        mid = api("POST", f"{IG_ID}/media_publish", creation_id=cid)["id"]
        link = api("GET", mid, fields="permalink").get("permalink")
    except SystemExit as e:  # Instagram sometimes answers with an error although the post went up: look, never retry
        time.sleep(10)
        m = live(cap)
        if not m:
            raise SystemExit(f"Instagram refused and the post is not live. Do not retry; report this.\n{e}")
        mid, link = m["id"], m["permalink"]
    print("PUBLISHED:", link)
    logf = d / "publish-log.json"
    logf.write_text(json.dumps({"media_id": mid, "permalink": link, "approved": post["approved"]}, indent=1), encoding="utf-8")
    git(root, "add", str(logf)); push(root, f"publish log {d.name} (wiseykurdi)")


if __name__ == "__main__":
    main()
