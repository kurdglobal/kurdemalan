# Nine a day on @kurdemalan.ca and @kurdemalan.de (the owner, 2026-12-28). For these two pages this file wins over every older line, also over DAILY3.md §1

**MAKER RUN, FIRST COMMAND (2026-12-31; it replaces «read DAILY3.md, then PROMPT.md / DE_PROMPT.md» in the task's prompt):** `python bot/brief.py ca` or
`python bot/brief.py de`. It prints the parts of those files that this run needs, and today.py. Do NOT open DAILY3.md, PROMPT.md or DE_PROMPT.md
yourself: the rest is old and costs a lot. If brief.py says «PAUSED», stop at once and say so. (The publisher run does not need it.)

The owner's words: «هەواڵ و زانیاریەکانی بی‌سی و کەنەدا و هەروەها پەیجی ئەڵمانیا زیاتر بکە هەریەکەیان 9 پۆست بەڵام با هەر بەشێوەی ڕیڵز و
کارەسۆڵ بن، زیاتر ڕیڵز. لە مووزیکی جیاواز بەپێی هەیەجانی هەواڵەکە کەڵک وەربگرە. لە هەشتەگی گونجاویش کەڵک وەربگرە. بەڵام با هەواڵ و زانیاریی
بەسوود بن. سەردێڕەکانیش با فەرمی بن و بەشێوەی ئەمری و تاکەکەسی نەبن.»

## 1. The rule
- **Each of the two pages gets 9 stories a day: 6 Reels and 3 carousels.** No single-card posts any more.
- They go out at 7, 9, 11, 12, 14, 16, 18, 19 and 21 o'clock, local time (Vancouver / Germany).
- **Two kinds of runs:**
  - a **maker run** (3 a day per page) makes THREE stories: Reel, carousel, Reel. It puts each one in the line and publishes nothing itself;
  - the **publisher run** (small, many times a day) only runs `python bot/slot.py publish`: it posts the next one from the line when its hour has come.
- **The owner wants all nine («هەر 9 بێت», 2026-12-30, after a day with only 7 in Canada). Every run makes THREE stories.** When an idea falls away
  (already posted, not verifiable), do not stop at two: take another SUBJECT, not another search for the same one. `bot/SPARE_IDEAS.md` has subjects with their
  official page that are good on any day. Two is allowed only when three spare subjects in a row failed too; name them in the report.
  This also replaces the sentence «two good stories are better than three weak ones» in the task's prompt.
- When today.py says the day is short, make one Reel more (folder `d`).
- **Useful, never filler.** A story must change something in the reader's life or teach something they can use. An everyday right or service explained
  well is better than a weak news item.

## 1b. Use little of the plan (the owner, 2026-12-31: «دەستی پێوە بگرە»)
All pages share one small weekly limit, and every tool call re-reads the whole conversation. **The number of calls is the cost. Aim at 45 calls for three stories, never above 60.**
- Several things in one Bash call, several tool calls in one message. Never one call per word, per photo or per check.
- Ideas: at most 4 searches. An official page you know is better than a search. An idea already posted: take the next one, do not search on.
- Photos: collect the links first, then ONE `python bot/pics.py a1=<page or picture link> a2=... ` for all stories, and look at ONE sheet. A second round only for what is missing.
- Words: all the words to look up in one loop. Write all the files of the run in one or two calls, then run all the checks in one call.
- Look once at each finished picture sheet; repair everything together; look again only at what changed. A long command: wait for it in one call.
- Never save on: opening the official source, reading both dialects word by word, looking at the finished pictures. Report: at most 12 lines.

## 2. The start of a maker run
```bash
python bot/publish.py --check                 # Germany: --check --lang de
python bot/today.py ca                        # or de: live today, waiting, what to make now, the last 14 days, the last Reels
B=images/$(date -u +%F)-$(date -u +%H)        # Germany: B=images/de/$(date -u +%F)-$(date -u +%H)
mkdir -p ${B}a/photos ${B}b/photos ${B}c/photos      # a = Reel, b = carousel, c = Reel: one folder = one story
```
If today.py says «nothing: 6 or more are waiting», stop there and say so.
**Work economically** (all the pages share one usage limit): choose all three stories first in ONE round of research, verify each on its own official page,
then write all three, then the photos of all three. Read each rule file once. Do not open the same page twice. Never save on the checks of
facts, words and pictures.

## 3. What to choose, and the music
- The three stories of one run are of **three different kinds** (service, law, season; news when it is really useful: DAILY3.md §2), and over the
  day the kinds stay in balance: today.py shows «Subjects so far». Three different corners of life too: not twice money, not twice weather.
- They go out 1 to 10 hours later. So write dates, never «ئەمڕۆ / سبەی / îro / sibê». Something that cannot wait goes in with
  `--first`; something that ends gets `--until` (§5).
- **Reel** = what one can feel or picture: a warning, a place, a custom, a surprise, a new right, «5 شت لەبارەی …». **Carousel** = steps, documents,
  who / what / how much / until when, a comparison.
- **The music follows the FEELING of the story** («هەیەجانی هەواڵەکە»). First name the feeling in one word, then take its mood (12 moods:
  the list at the top of bot/reel_music.py): urgent, tense, pulse, calm, hope, lift, epic, bright, feast, playful, warm, tender. A storm
  is never «bright», an open door is never «tense». The theme and movement fit the same feeling (a warning: dark, `wipe`; a feast: light, `zoom`).
  Never the mood of the page's last Reel (reel_make.py stops it), so the two Reels of one run have two different feelings; a new seed every time.
- `look` + `theme` also differ from the last Reel.

## 4. The headline: formal, never an order, never personal
DAILY3.md §3a holds, and one thing more: **a headline does not speak to «you»** (تۆ، ـەکەت، خۆت، دەتوانیت / tu, te, hûn, we). It tells who does or gets
what. wordcheck.py stops both. This is for the card's title and the first scene; the caption and the later scenes may speak to the reader, politely.

| never | write |
|---|---|
| پارەی بانکەکەت تا 100 هەزار دۆلار بیمە کراوە | پارەی ناو بانک لە کەنەدا تا 100 هەزار دۆلار بیمەکراوە |
| مۆڵەتی شۆفێری دەچێتە ناو مۆبایلەکەت | مۆڵەتی شۆفێری لە ئاڵمان دەچێتە سەر مۆبایل |
| ئەگەر کارەکەت کۆتایی دێت، لە 3 ڕۆژدا خۆت تۆمار بکە | کرێکار دەبێت لە ماوەی 3 ڕۆژدا کۆتاییهاتنی کارەکەی ڕابگەیەنێت |
| Heta 100 hezar dolar ji pereyê te sîgorte ye | Pereyê di bankê de heta 100 hezar dolar sîgortekirî ye |

**Hashtags:** at most 5, in three languages, no brand tag (PROMPT.md «Hashtags», bot/hashtags.py). Chosen for THIS story: 1 or 2 for the place or the programme
in the local language, 1 or 2 for the subject, 1 that very many Kurds use. Never the same five as the story before.

## 5. Each story: make, check, put in the line
- **Carousel:** posts.json with `"slides"` (3 or 4, a different photo on each), `python bot/wordcheck.py`, `python bot/render.py $W/posts.json $W`, look at every picture.
- **Reel:** DAILY3.md §4, steps 1 to 6 (reel.json, `--check`, look, the video, look again, posts.json). One video at a time.
  The two videos can be made in the background while you write the captions.
- posts.json: `"account": "ckb"` for @kurdemalan.ca, `"de"` for @kurdemalan.de; exactly ONE post in it; `"subject"`, `"title"`, `"source_url"`, `"source_name"`, `"kmr"`.
  Caption, both dialects together, at most 2,200 characters.
- Then, one folder after the other, never publish.py or reel.py yourself:
  ```bash
  python bot/slot.py add $W                               # normal
  python bot/slot.py add $W --first                       # news that must not wait
  python bot/slot.py add $W --until 2026-12-31T18:00      # pointless after this hour (the page's local time)
  ```
  It checks the words, prints the finished caption (read it once more, both dialects), saves the video and says «IN THE LINE». «STOP» =
  nothing was put in the line: fix what it says and run it again. A source link that is already in a live post is refused: link the
  exact page of this story, or take another story.
- At the end `python bot/slot.py list`. A story in the state «failed» from an earlier run: name it in the report, do not post it yourself.
- Report: the stories (form, subject, headline, source), each Reel's length, look, theme, music and feeling, what you dropped and why, errors.

## 6. The publisher run
`python bot/slot.py publish`, once. Nothing else: write nothing, change nothing, never run it a second time, never publish in another way. Report its lines.
