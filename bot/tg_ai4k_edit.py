"""Rewrite the text messages of the course stories that are already on t.me/AI4Kurdistan from their posts.json
(first use: the sign-up steps, link and buttons; the owner, 2026-12-21). Edits texts only, never deletes or posts.

    python bot/tg_ai4k_edit.py --dry-run        # print each text and its length
    python bot/tg_ai4k_edit.py --first          # edit only the newest course (a test)
    python bot/tg_ai4k_edit.py                  # edit all; "not modified" is fine
"""
import json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import telegram as tg
from tg_ai4k import CHANNEL, buttons, messages, signup_problems, visible
from publish import repo_root


def main():
    dry, first = "--dry-run" in sys.argv, "--first" in sys.argv
    jobs = []
    for f in sorted(pathlib.Path(repo_root()).glob("images/ai4k/*/telegram-log.json"), reverse=True):
        posts = json.loads((f.parent / "posts.json").read_text(encoding="utf-8"))["posts"]
        for e in json.loads(f.read_text(encoding="utf-8")):
            slug = e.get("slug", "").split("-", 1)[-1]
            if not slug.startswith("course-") or not e.get("text_id"):
                continue
            p = next(x for x in posts if x["slug"] == slug and x.get("lang") != "kmr")
            km = next((x for x in posts if x["slug"] == slug and x.get("lang") == "kmr"), None)
            jobs.append((e["text_id"], slug, p, km, e["message_id"]))
    jobs.sort(key=lambda j: -j[0])
    bad = 0
    for tid, slug, p, km, aid in jobs[:1] if first else jobs:
        album, text = messages(p, km)
        if signup_problems(p) or visible(text) > 4096:
            print(f"BAD {tid} {slug}: signup {signup_problems(p)}, {visible(text)}/4096"); bad += 1; continue
        # a corrected headline ("telegram_title") also goes under the album
        retitle = bool(p.get("telegram_title") or (km or {}).get("telegram_title"))
        if dry:
            if retitle:
                print(f"--- {aid} {slug} caption\n{album}")
            print(f"--- {tid} {slug} ({visible(text)} chars)\n{text}\n{json.dumps(buttons(p), ensure_ascii=False)}\n"); continue
        calls = [(tid, "editMessageText", {"text": text, "link_preview_options": {"is_disabled": True}, "reply_markup": buttons(p)})]
        if retitle:
            calls.append((aid, "editMessageCaption", {"caption": album}))
        for mid, method, fields in calls:
            try:
                tg.api(method, {"chat_id": CHANNEL, "message_id": mid, "parse_mode": "HTML", **fields})
                print(f"EDITED {mid} {slug}")
            except SystemExit as x:  # tg.api gives token-safe messages
                if "not modified" in str(x):
                    print(f"SAME {mid} {slug}")
                else:
                    print(f"FAILED {mid} {slug}: {x}"); bad += 1
            time.sleep(3)
    print(f"{len(jobs[:1] if first else jobs)} courses, {bad} problems")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
