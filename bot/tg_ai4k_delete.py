"""Delete listed stories from t.me/AI4Kurdistan (only when the owner asks; deleting cannot be undone).

    python bot/tg_ai4k_delete.py LIST.json --check     # may the bot delete? how many messages? deletes nothing
    python bot/tg_ai4k_delete.py LIST.json --first     # deletes only the first story, as a test
    python bot/tg_ai4k_delete.py LIST.json             # deletes every message in "delete"

LIST.json: {"channel", "delete": [{"slug", "ids"}], "keep": [{"slug", "ids"}]}. Auth as in tg_ai4k.py (never print it).
"""
import json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import telegram as tg
from tg_ai4k import CHANNEL

data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
ids = [i for r in data["delete"] for i in r["ids"]]
if data["channel"] != CHANNEL or set(ids) & {i for r in data["keep"] for i in r["ids"]}:
    raise SystemExit("Wrong channel, or a message is in both lists. Nothing deleted.")
me = tg.api("getMe")
m = tg.api("getChatMember", {"chat_id": CHANNEL, "user_id": me["id"]})
ok = m.get("status") == "administrator" and bool(m.get("can_delete_messages"))
print(f"Channel {CHANNEL} | {len(data['delete'])} stories, {len(ids)} messages | Bot can delete: {ok}")
if not ok:
    raise SystemExit("The bot has no 'Delete messages' right in the channel. Nothing deleted.")
if "--check" in sys.argv:
    sys.exit()
if "--first" in sys.argv:
    ids = data["delete"][0]["ids"]
for k in range(0, len(ids), 60):
    part = ids[k:k + 60]
    r = tg.api("deleteMessages", {"chat_id": CHANNEL, "message_ids": json.dumps(part)})
    print(f"deleteMessages {part[0]}..{part[-1]} ({len(part)}): {r}")
    time.sleep(2)
