"""Kurdemalan SE: which of the 12 daily posting slots is this run? (the owner's rules of 2026-12-15 and 2026-12-17, SE_PROMPT.md §1)

    python bot/se_slot.py                 # prints the slot (Swedish local time) and the work dir to use
    python bot/se_slot.py --wait 1300     # sleeps until 13:00 Swedish time (at most 45 minutes), then returns

The cloud tasks start about 25 minutes before each slot, so the post can be prepared, checked and published on time.
"""
import datetime, sys, time
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Stockholm")
START = datetime.date(2026, 12, 16)  # the first day of the 6-slot plan
SLOTS = {"0730": "Morning commute: Sweden Overnight Briefing (3 quick points)",
         "0900": "Start of the work day: important Swedish news (politics, economy, authorities)",
         "1030": "Mid-morning fika: high-impact Homeland Update (all four parts of Kurdistan)",
         "1145": "Before lunch: AI and technology in Sweden, or important Swedish news",
         "1300": "Lunch: practical Swedish guide (carousel, 4-5 slides)",
         "1430": "Early afternoon: migration, laws and authorities (carousel when it has steps)",
         "1600": "Afternoon commute: diaspora & travel utility",
         "1730": "Home from work: economy, prices, jobs and money",
         "1900": "Evening peak: Swedish politics & diaspora representation",
         "2015": "Evening: important Swedish or world news of the day, or AI in Sweden",
         "2130": "Night wind-down: culture, community spotlight or trending discussion",
         "2230": "Late evening: explainer carousel on the day's most important story"}


def at(slot, day):
    return datetime.datetime(day.year, day.month, day.day, int(slot[:2]), int(slot[2:]), tzinfo=TZ)


def main():
    now = datetime.datetime.now(TZ)
    if "--wait" in sys.argv:
        left = (at(sys.argv[sys.argv.index("--wait") + 1], now.date()) - now).total_seconds()
        if left > 45 * 60:
            raise SystemExit(f"The slot is {left / 60:.0f} minutes away: wrong slot? Not waiting.")
        if left > 0:
            print(f"Waiting {left / 60:.1f} minutes for the slot.", flush=True); time.sleep(left)
        print("Now", datetime.datetime.now(TZ).strftime("%H:%M"), "in Sweden: publish."); return
    if now.date() < START:
        print(f"STOP: the 6-slot plan starts on {START}. Publish nothing."); return
    slot = min(SLOTS, key=lambda s: abs((at(s, now.date()) - now).total_seconds()))
    print(f"SLOT={slot}\nWORK=images/se/{now.date()}-{slot}\n# {now:%H:%M} in Sweden. {SLOTS[slot]}")


if __name__ == "__main__":
    main()
