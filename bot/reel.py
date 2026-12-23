"""Publish a ready-made video as an Instagram Reel (owner, 2026-12-14: «Christmas in Banff» video on @kurdemalan.ca).

    python bot/reel.py $WORK --dry-run     # print the caption and the hashtag check, post nothing
    python bot/reel.py $WORK               # post every video in $WORK/posts.json, push publish-log.json

$WORK/posts.json:
  {"date": "2026-12-14", "account": "ckb", "type": "reels",
   "posts": [{"slug": "...", "video": "01-....mp4", "source_url": "https://...",
              "caption": "Sorani text", "kmr": {"caption": "Kurmanji text, hashtags at the end"}}]}
A two-dialect post's caption is the Sorani text, «— — —», the Kurmanji text (as on the picture posts).
The video is finished before this runs (title burned in, checked by eye): this script only hosts and posts it.
A run makes the video itself with bot/reel_make.py (our own music, no voice), since 2026-12-23.
AI4Kurdistan: a Sorani Reel and its Kurmanji twin are two posts ("lang": "ckb" / "kmr"); the twin goes to @ai4kurdistan_k.
Hosting: Instagram fetches the video from raw.githubusercontent.com. The video is pushed to a side branch of this public repo
(claude/reel-media-<edition>), which holds only the newest video, so four Reels a day do not swell main (*.mp4 is git-ignored).
A video already in publish-log.json is never posted twice.
Auth: as publish.py (the environment's secret). Never print, log or search for any token.
"""
import json, pathlib, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from publish import api, check, kmr_edition, rtl_fix, repo_dir, CONFIG   # shared helpers (account guard: @kurdemalan.ca_k stays stopped)
import hashtags


def git(root, *a):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)


def push(root, msg):
    git(root, "-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", "commit", "-m", msg)
    for _ in range(3):
        git(root, "fetch", "-q", "origin", "main"); git(root, "rebase", "-q", "origin/main")
        if git(root, "push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0:
            return git(root, "rev-parse", "HEAD").stdout.strip()
        time.sleep(5)
    raise SystemExit("Could not push to GitHub, so the video has no public URL. Nothing was posted.")


def host(root, v, edition):
    """Push the video alone, as one commit without history, to our own side branch; return its commit (main is not touched)."""
    def g(*a, stdin=None):
        x = subprocess.run(["git", "-C", root, "-c", "user.name=kurdemalan-bot", "-c", "user.email=bot@kurdemalan.ca", *a],
                           capture_output=True, text=True, input=stdin)
        if x.returncode:
            raise SystemExit(f"Could not host the video ({a[0]}): {x.stderr.strip()[-300:]}. Nothing was posted.")
        return x.stdout.strip()
    blob = g("hash-object", "-w", str(v.resolve()))
    sha = g("commit-tree", g("mktree", stdin=f"100644 blob {blob}\t{v.name}\n"), "-m", f"reel video {v.name}")
    g("push", "-q", "--force", "origin", f"{sha}:refs/heads/claude/reel-media-{edition}")
    return sha


def reachable(url, size):
    out = subprocess.run(["curl", "-sSIL", "--max-time", "60", url], capture_output=True, text=True, timeout=90).stdout
    return " 200" in out and f"content-length: {size}" in out.lower()


def caption_of(p):
    ck, km = p["caption"].strip(), (p.get("kmr") or {}).get("caption", "").strip()
    return (ck if p.get("lang") == "kmr" else rtl_fix(ck)) + ("\n\n— — —\n\n" + km if km else "")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    d = pathlib.Path(args[0])
    data = json.loads((d / "posts.json").read_text(encoding="utf-8"))
    edition = data.get("account") or data.get("lang", "ckb")
    ig_ids = {}
    for p in data["posts"]:                                  # AI4Kurdistan: the Kurmanji Reel goes to the Kurmanji page
        p["_ed"] = (kmr_edition(edition) if p.get("lang") == "kmr" else None) or edition
        if p["_ed"] not in ig_ids:
            ig_ids[p["_ed"]] = check(p["_ed"])
        if not (d / p["video"]).is_file() and not (d / "publish-log.json").exists():
            raise SystemExit(f"{p['slug']}: {p['video']} is not in {d}. Make it with bot/reel_make.py first.")
    logf = d / "publish-log.json"
    log = json.loads(logf.read_text(encoding="utf-8")) if logf.exists() else []
    done = {e.get("video") for e in log if e.get("media_id")}
    root = git(".", "rev-parse", "--show-toplevel").stdout.strip()
    repo = CONFIG.get("github_repo", "")
    for p in data["posts"]:
        cap = caption_of(p)
        err, warn = hashtags.problems(cap, "ckb" if edition == "ckb" else edition, duo=bool(p.get("kmr")))
        for w in warn:
            print("hashtags (warning):", w)
        if err:
            raise SystemExit(f"{p['slug']}: hashtags: {err}")
        if len(cap) > 2200:
            raise SystemExit(f"{p['slug']}: caption is {len(cap)} characters; Instagram allows 2200.")
        print(f"--- {p['slug']} ({len(cap)} of 2200 characters)\n{cap}\n---")
        if p["video"] in done:
            print(f"SKIP {p['slug']}: already posted."); continue
        if dry:
            continue
        v, ig_id = d / p["video"], ig_ids[p["_ed"]]
        repo_dir(root, d)                                    # the run's folder must be inside the repo (the log goes there)
        url = f"https://raw.githubusercontent.com/{repo}/{host(root, v, p['_ed'])}/{v.name}"
        for _ in range(18):
            if reachable(url, v.stat().st_size):
                break
            time.sleep(10)
        else:
            raise SystemExit(f"{url} is not reachable yet. Nothing was posted.")
        print("Video hosted at", url)
        cid = api("POST", f"{ig_id}/media", media_type="REELS", video_url=url, caption=cap, share_to_feed="true",
                  **({"thumb_offset": p["thumb_offset"]} if p.get("thumb_offset") else {}))["id"]  # cover = the frame at this many ms
        for _ in range(60):  # a video takes a few minutes to process
            st = api("GET", cid, fields="status_code,status").get("status_code")
            if st == "FINISHED":
                break
            if st in ("ERROR", "EXPIRED"):
                raise SystemExit(f"{p['slug']}: Instagram could not process the video ({st}). Nothing was posted.")
            time.sleep(10)
        else:
            raise SystemExit(f"{p['slug']}: the video was still processing after 10 minutes. Nothing was posted.")
        m = api("POST", f"{ig_id}/media_publish", creation_id=cid)
        link = api("GET", m["id"], fields="permalink").get("permalink")
        print(f"PUBLISHED {p['slug']}: {link}")
        log.append({"slug": p["slug"], "video": p["video"], "media_id": m["id"], "permalink": link, "lang": p.get("lang", ""),
                    "source_url": p.get("source_url", "")})
        logf.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
        git(root, "add", str(logf.resolve()), str((d / "posts.json").resolve()))
        push(root, f"publish log {d.name} (reel)")


if __name__ == "__main__":
    main()
