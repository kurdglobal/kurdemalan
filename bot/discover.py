"""Story IDEAS from other Instagram pages and hashtags, via the official Instagram Graph API.

Usage: python bot/discover.py            # watch_accounts + 3 of watch_hashtags (rotates daily)
       python bot/discover.py --all-tags

Reads config.json: watch_accounts (business/creator usernames), watch_hashtags.
Uses Business Discovery (other pages' public posts) and Hashtag Search (max 30 unique hashtags / 7 days).
These are IDEAS ONLY: never copy their text or photos, and verify every fact on a reliable source.
If the API refuses (missing permission), it prints the error and goes on.
"""
import datetime, sys
import publish

FIELDS = "caption,timestamp,permalink,media_type"


def short(t, n=220):
    return " ".join((t or "").split())[:n]


def main():
    ig_id = publish.check()
    cfg = publish.CONFIG
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=48)
    for u in cfg.get("watch_accounts", []):
        print(f"\n=== @{u} ===")
        try:
            r = publish.api("GET", ig_id, fields=f"business_discovery.username({u}){{media.limit(10){{{FIELDS}}}}}")
        except SystemExit as e:
            print("  (not available)", str(e)[:200]); continue
        for m in r.get("business_discovery", {}).get("media", {}).get("data", []):
            ts = datetime.datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00"))
            if ts >= since:
                print(f"- {m['timestamp'][:16]} {m.get('permalink','')}\n  {short(m.get('caption'))}")
    tags = cfg.get("watch_hashtags", [])
    if "--all-tags" not in sys.argv and tags:
        d = datetime.date.today().toordinal()
        tags = [tags[(d * 3 + i) % len(tags)] for i in range(min(3, len(tags)))]
    for t in tags:
        print(f"\n=== #{t} ===")
        try:
            hid = publish.api("GET", "ig_hashtag_search", user_id=ig_id, q=t)["data"][0]["id"]
            r = publish.api("GET", f"{hid}/top_media", user_id=ig_id, fields=FIELDS, limit=15)
        except (SystemExit, KeyError, IndexError) as e:
            print("  (not available)", str(e)[:200]); continue
        for m in r.get("data", []):
            print(f"- {m.get('timestamp','')[:16]} {m.get('permalink','')}\n  {short(m.get('caption'))}")


if __name__ == "__main__":
    main()
