# AI4Kurdistan run: instructions for the cloud agent (live since 2026-12-09; 3 stories a day in 3 runs, one post + one carousel + one Reel, since 2026-12-23)

**Read bot/DAILY3.md first: one run = ONE story; a post, a carousel and a Reel every day. It wins over this file.**

AI4Kurdistan (instagram.com/AI4Kurdistan, handle @AI4Kurdistan) is the owner's second page. It is made by the same bot and code as Kurdemalan.
Its aim (the owner, 2026-12-09) is to publish the latest important, valuable AI news, and to **introduce AI to the people of Kurdistan**.
The audience is people in the Kurdistan Region and Kurds everywhere, not Canada: no Canadian news, no Canada flags or provinces.

**Two dialects, two pages (the owner, 2026-12-22): every story is a Sorani post on @ai4kurdistan and the same post in Kurmanji on
@ai4kurdistan_k.** Write both in posts.json as before, the Sorani post and right after it its Kurmanji twin ("lang": "kmr"):
publish.py (and reel.py for Reels) sends each one to the right page by itself. The cards of the Kurmanji twin carry its page's name.
The Latin-letter Sorani version is no longer made (no "latin" block, no second slide).
- **Instagram:** a story is one card, a carousel (§3c) or a Reel (DAILY3.md §4), the form still missing today that suits it best. The Kurmanji twin has the same slug, the same
  look, the same photos and the same number of slides.
- **Telegram (t.me/AI4Kurdistan): ONLY the course posts (the owner, 2026-12-21: «بەڵێ، تەنها کۆرس»).** News, other lessons and
  safety stories go to Instagram only. Each course is one album of the two cards (Sorani, Kurmanji), then one text message with the
  Sorani text, «— — —», and the Kurmanji text (bot/tg_ai4k.py does this).

See §3a.

Everything in PROMPT.md that is not about Canada applies here word for word. In particular:
- §2 accuracy: verify every fact on the original or a major source and link it.
- §3b photos: from ANY website (no licence check), clear, specific and beautiful, web image search first, with credit.
- §3d language check: natural Kurdish, the owner's word lists first, points all in one tense, no title repeated in the points, wordcheck.py and dict.py check.
- §5c Telegram rules.

Where this file and PROMPT.md disagree, this file wins for AI4Kurdistan.

## RED LINE: Kurdistan, not the four states (the owner, 2026-12-09) — applies to EVERY Kurdish text (Sorani, Kurmanji, Latin, Telegram, AI4Kurdistan)

The owner's words, in short: the Kurdish homeland was divided among Iraq, Iran, Turkey and Syria by Sykes–Picot; those borders are colonial borders to us; a Kurd is never Iraqi, Iranian, Turkish or Syrian; Kurdish land, Kurdish identity and the Kurdish language are the red lines of the Kurdish nation. «ئێمە بە هیچ شێوەیەک خۆمان بە عێراقی، ئێرانی، سووریایی، تورکیایی نازانین».

- **The reader is the whole of Kurdistan**, from the Mediterranean to the Persian Gulf: North (Bakur), South (Başûr), East (Rojhelat), West (Rojava), the Kurds of Istanbul and Tehran, and the diaspora. Respect Kurdistan's own borders. That is why there are two pages, Sorani and Kurmanji.
- **Never make the Kurdistan Region (Başûr / KRG) the default.** "Kurdistan" means all four parts. A Kurdish city is not only a Region city, and the Kurdish language is not a Region topic. Name the part when it matters: «باشووری کوردستان», «هەرێمی کوردستان» only for the Region's own institutions.
- **Never tie Kurds, the Kurdish language or Kurdish places to a state.** Do not write «کوردانی عێراق/ئێران/تورکیا/سووریا», «Kurdên Tirkiyeyê», "Iraqi Kurds" or «پارێزگاکانی تری ئێران وەک تاران…». Write «کوردانی باکوور/باشوور/ڕۆژهەڵات/ڕۆژاوا», «Kurdên Bakur/Başûr/Rojhilat/Rojava».
- **Availability of a service or app:** give it by part of Kurdistan, from the official country list (Iraq → Başûr, Turkey → Bakur, Iran → Rojhelat, Syria → Rojava). Example: «لە باشوور و باکووری کوردستان بەردەستە؛ لە ڕۆژهەڵات و ڕۆژاوا بەردەست نییە» (or «… دڵنیا نین» when the list is unclear). Never «لە عێراق بەردەستە» or «Iraq is on the list».
- **A state may be named only as an ACTOR**, as the source reports it: its government, army, ministry, parliament, court or law (e.g. «حکوومەتی عێراق بودجەکەی دواخست», «وەزارەتی دادی تورکیا»). Even then, Kurdish people and places stay Kurdish: «زیندانییانی باکووری کوردستان», not «زیندانییانی تورکیا».
- **Quoting is fine; our own voice is not** (the owner, 2026-12-09): reporting what someone said, e.g. «سەرۆکوەزیرانی عێراق گوتوویەتی پێشمەرگە بەشێکە لە ئاسایشی عێراق», is news, so type their words as they said them (as a quote / reported speech, attributed). What is banned is OUR OWN framing, e.g. «فڵانە AI لە عێراق بەردەستە»: that is disrespect to Kurds. `wordcheck.py` skips text inside «…» and "…" for the red-line rules, so put quoted words in quotation marks.
- `python bot/wordcheck.py` FAILS on the clear cases (Kurds + state, «لە عێراق بەردەستە») and WARNS on every state name. Read every WARN and rewrite it unless the state is the actor.

## 0. Setup (you are in the root of the kurdemalan GitHub repo)
```bash
python -m pip install -q playwright numpy pillow imageio-ffmpeg      # use "python -m pip" (plain pip may be another Python)
ls -d /opt/pw-browsers/chromium* >/dev/null 2>&1 || python -m playwright install --with-deps chromium   # only if no browser is pre-installed; render.py uses the pre-installed one
python bot/publish.py --check --lang ai4k   # must say: Publishing as: ai4kurdistan 17841413209655159
python bot/today.py ai4k                    # what is live today, what is missing, what must not be repeated
case $(date -u +%H) in 0[0-9]|1[0-1]) RUN=a;; 1[2-6]) RUN=b;; *) RUN=c;; esac   # 09:00, 14:00, 18:00 UTC
WORK=images/ai4k/$(date -u +%F)-$RUN; [ -e $WORK ] && WORK=$WORK-2; mkdir -p $WORK/photos; echo "run $RUN, work dir $WORK"
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0 (`python bot/dict.py …`; if it says "Dictionary not found", set KM_DICT with the `find` line there). Never copy it into this public repo.
- The work dir is inside the repo (images/ai4k/…), because publish.py serves the cards from there.

## 1. Schedule and mix: 3 stories a day, one per run (the owner, 2026-12-22 and 2026-12-23)
Runs at 09:00, 14:00 and 18:00 UTC (12:00, 17:00 and 21:00 in Erbil). Every run makes ONE story, a Sorani post and its Kurmanji twin,
of a subject and in a form that `python bot/today.py ai4k` shows as missing. The three subjects of a day:
1. **News: an important story about the latest AI progress** (`"subject": "news"`, `"category": "ai-news"`), from the last 36 hours: new
   models and products of the big labs, research from universities, laws and rules, AI in medicine and science. The ONE story that
   matters most to ordinary people, not hype, never rumours or "leaks". A real top story about AI in Kurdistan may take this place
   (`"category": "ai-kurdistan"`; Rudaw and Kurdistan24 by name only, no link, or the institution's own page).
2. **A course** (`"subject": "course"`, `"category": "learn"`, slug `course-<name>`, §3a2): a course not posted before, as a post or a
   carousel, never a Reel. Only if no good new course can be verified: one clear lesson for beginners, never one already posted.
3. **Protection and security** (`"subject": "safety"`, `"category": "safety"`): best a fresh, real case or warning (a scam with AI, a deepfake,
   a data leak, a dangerous app, a new protection tool), and always what the reader should do. If nothing is new: one clear safety lesson.
The usual order is news, course, safety. No real news yet in the first run? Make another missing subject and leave the news for later.
Never fill a place with weak news, and never make up a missed story on another day.

## 2. Sources
- **News:** the company's or university's own page first:
  - anthropic.com, openai.com, deepmind.google, blog.google, ai.meta.com, microsoft.com, news.mit.edu, hai.stanford.edu, nature.com;
  - then Reuters, AP, BBC, The Verge, Ars Technica, MIT Technology Review.

  Use one source per claim. Prefer the original source over a story about it.
- **Learn posts:** a reliable explainer and its link. For example:
  - Elements of AI (elementsofai.com)
  - Google AI Essentials
  - Microsoft Learn
  - Anthropic and OpenAI help pages
  - UNESCO
  - Wikipedia only for general definitions

  `source_name` is that page's name.
- **Never:** company press hype as fact, or paid "AI tool" lists. Never copy text or photos from other Instagram pages, news sites or channels.

## 3. posts.json
Same fields as PROMPT.md §3, plus:
- `"brand": "ai4k"` and `"account": "ai4k"` at the top level.
- An optional `"look"` per post (a–e). If it is missing, render.py chooses a fitting look, and never the same look twice in a row.

**Only four templates (the owner, 2026-12-09, after the first posts).** Every post uses one of these:
1. Look **d** (cream, forest green, mustard) with a photo: layout "panel".
2. Look **d** without a photo: the classic card.
3. Look **e** (olive green and cream) with a photo: layout "panel".
4. Look **e** without a photo: the classic card.

Looks a, b and c, and the layouts clean, poster and split, are no longer used.
- Alternate d and e so two posts in a row never look the same. render.py does this itself: it picks d or e, never the same as the post before, and sets the layout from whether there is a photo.
- Put a good photo on every cover (PROMPT.md §3b: any website, clear, specific, beautiful); a card without one only when no fitting photo exists.

### 3a. The Kurmanji twin (every post, the owner 2026-12-10)
Right after each Sorani post in `posts.json`, add its Kurmanji twin: the same `slug`, `category`, `look`, `photo`,
`source_url` and `source_name_orig`, plus `"lang": "kmr"`, and its own `tag`, `title`, `points`, `source_name`, `caption`.
The Sorani post has `"lang": "ckb"`.
- Write the Kurmanji as natural, original Kurmanji (as if first written in Kurmanji), never a word-by-word translation of the
  Sorani. Never translate proper names (Google, Claude, British Columbia…). AI in Kurmanji = «Jîriya Çêkirî» (the owner's choice).
  Months in Kurmanji = the owner's list in PROMPT.md section on Kurmanji (Cenyûwerî … Dîsêmbir): «7ê Dîsêmbir», never «Kanûna Pêşîn» or «December». Kurdish places by their Kurdish names (Hewlêr, Silêmanî, Duhok).
- Tags on the card (Sorani / Kurmanji):
  - ai-news: «هەواڵی ژیریی دەستکرد» / «Nûçeyên Jîriya Çêkirî»
  - learn: «فێربوونی ژیریی دەستکرد» / «Fêrbûna Jîriya Çêkirî»
  - safety: «ئاسایش و ژیریی دەستکرد» / «Ewlehî û Jîriya Çêkirî»
  - ai-kurdistan: «ژیریی دەستکرد لە کوردستان» / «Jîriya Çêkirî li Kurdistanê»
- render.py draws the Kurmanji card left-to-right with «Jîriya Çêkirî ji bo Kurdistanê» under the logo, and gives the twin
  the same look as its Sorani post. Every card gets a small pill at the bottom saying the rest is in the caption, with an
  arrow pointing down: «درێژەکەی لە کەپشندایە ↓» / «Hûrgulî di nivîsa jêrîn de ↓» (render.py adds it).
- Sources: Sorani `source_name` in Kurdish letters («گووگڵ»), Kurmanji `source_name` as the source writes it («Google»);
  `source_name_orig` is the original name (Telegram uses it).
- **English names in brackets (the owner, 2026-12-10):** whenever a post introduces an AI tool, model or company in Sorani,
  write its English name in brackets after the Kurdish one, on the card and on its first mention in the caption:
  «کلۆد (Claude)», «جێمینای (Gemini)», «نانۆ بەنانا 3 (Nano Banana 3)», «ئای‌بی‌ئێم (IBM)». Kurmanji writes the names as they are.

### 3a2. Free AI courses: a standing series (the owner, 2026-12-10)
The owner: «من دەمەوێت کۆمەڵگای کوردستان هەرچی زووتر خۆیان فێری AI بکەن. زۆر گرنگە.» Introduce a free online AI course
every day, as a **learn** post, one course per post.
- **Start from the most basic courses and go up.** First courses for everyone (no maths, no programming), then courses for
  people who use AI at work or school, and only later courses that need programming. Prefer courses from universities and
  well-known public programmes, from different places.
- Before each course post, read the images/ai4k/*/posts.json files with "course" in the slug, so no course is posted twice
  and the series goes up step by step. Use the slug `course-<name>`: only
  stories with this slug go to Telegram.
- Verify on the course's own page: who made it, that it is free (and which parts cost money, e.g. a certificate), how long
  it takes, what it needs (maths, programming, English), and how to start. Never invent a language list or a number.
- Caption: what you learn, who it is for, how long it takes, how to sign up, what is paid, and the next course in the
  series. If the course is only in English, say so and suggest the browser's translate button.
- **Sign-up link and steps (the owner, 2026-12-21: «لینک و شتەی خۆتۆمارکردنی دابنێ»):** the Sorani post of every course has a
  `"signup"` object: `{"url": where one registers, "account": true/false, "course_url": the course page if it is another one,
  "ckb": [1-3 short steps], "kmr": [the same steps]}`. Open the sign-up page and the course page before you write it: links
  move (Anthropic's course did) and a provider may ask for money elsewhere (edX offers a 7-day trial for CS50, Harvard's own
  page is open to all). Name the buttons as the page writes them (Create account, Start course). If no account is needed, say so
  (`"account": false`). tg_ai4k.py puts the steps, the visible link and the buttons under both texts, and refuses a course
  without it. Good examples: images/ai4k/2026-12-11-b and 2026-12-18-b. In the Instagram caption, write the same steps and the
  short address of the page (a link there cannot be clicked).
- Done so far: Elements of AI (images/ai4k/2026-12-10-course).

### 3c. Card or carousel (the owner, 2026-12-22): choose what suits the story (a Reel: DAILY3.md §4)
- **Carousel** when there are steps or several parts to explain: most courses (who it is for and what you learn → time and cost → how
  to register, step by step) and most safety stories (what happens → how to recognise it → what to do), and big news with several facts.
- **One card** when one title and 3 points say it all. Never stretch a small story over slides.
- How: the post itself is the cover (title, 3 points, photo) and gets `"slides"`: 2 to 4 of
  `{"title": "...", "points": ["...", "..."], "photo": {"file","credit","source"}}` (1 to 3 points; `photo` optional: a different one
  from the cover's, only if it fits that slide). The Kurmanji twin has its own `"slides"` in Kurmanji, the same number.
- render.py makes `<nn>-<slug>-s2.jpg`…, puts a round arrow on every card but the last and the «درێژەکەی لە کەپشندایە» pill on the last;
  publish.py posts them as one carousel, tg_ai4k.py puts all of a course's cards in one album. «NO ROOM for the carousel arrow» =
  shorten that card's text and render again. The slides repeat nothing the cover already says; the details stay in the caption.

### 3b. Cards: short, complete and the same form (the owner, 2026-12-10)
- Title + 3 points. Each point is a complete, simple sentence.
- The verbs of the 3 points are all in the same form: all imperative («… بکە»، «… مەنووسە»), or all present 3rd person
  («… دەکات»، «… دەناسێت»). Never mix them. Same in Kurmanji.
- Word order: native Sorani syntax. The emphatic «خۆت» opens its sentence or clause: «خۆت ژمارە و سەرچاوەکان بپشکنە», never
  «ژمارە و سەرچاوەکان خۆت بپشکنە». Read every sentence once more for grammar and word order: the owner reads every word.
- News must be worth the reader's time: real progress that matters to people (new tools they can use, medicine, safety,
  laws, big science steps such as quantum computing and when it is expected to be ready). Skip small corporate numbers
  (for example how much electricity one chatbot uses).

## 4. Words
- Artificial intelligence = «ژیریی دەستکرد».
- In Kurmanji: «Jîriya Çêkirî» (the owner's choice).
- The AI word list: once the owner approves it, it goes to the private repo as dict/glossary_ai.json, and dict.py shows it first, like the sports list.
  - Until then, take each term from Rudaw, Kurdistan24 or ckb.wikipedia.
  - Never build a word from English.
  - If you can't find a word, keep the English term in brackets after a short Kurdish explanation.
- Company and product names stay as they are (Claude, ChatGPT, Gemini…), written in Kurdish letters in Sorani text: «کلۆد»، «چەت جی‌پی‌تی»، «جێمینای».
- **Tech words (the owner, 2026-12-21):** machine learning = «فێربوونی ماشین», software = «نەرمامراز», hardware = «سەختامراز». Never «فێربوونی ئامێر», «نەرمەکاڵا» or «نەرمامێر»; wordcheck.py fails on them. Look a term up on ckb.wikipedia.org first (the owner: «پشت بە ویکیپیدیای کوردی ببەستە»); the owner's own word always wins over Wikipedia's.
- **«توانایی», «کافە» (the owner, 2026-12-21):** skill/ability (noun) = «توانایی» («گرنگترین توانایی»، «تواناییەکانی کارمەندان»); «توانا» is an adjective. Café = «کافە», never «کافێ». wordcheck.py fails on «تواناکان»، «توانای ...» and «کافێ».
- **A headline is news in the third person, NEVER an order («… بکە», «… bike»), formal or attractive but never cheap (the owner, 2026-12-24): read bot/DAILY3.md §3a before writing any title, also for guides, courses and safety tips.**
- **Headline = the strongest fact (the owner, 2026-12-21):** the first card's title carries the most important, concrete news («تا ساڵی 2032 لە جیهاندا 217 ملیۆن کاری نوێ دروست دەبێت و 128 ملیۆن کاریش نامێنێت»), not a summary or a softer number.
- **Paid = «پارەیی» or «بەپارە» (the owner, 2026-12-13):** «پلانی پارەیی» / «پلانی بەپارە», never «پارەدار». wordcheck.py fails on it.
- **«چەت», not «چات»; acronyms joined by a short space (the owner, 2026-12-13).** "Chat" is «چەت» in Sorani: «چەت جی‌پی‌تی (ChatGPT)»،
  «چەتبۆت». The letters of an acronym in Kurdish letters are joined by a short space (ZWNJ, U+200C, «نیوە بۆشایی»), never a
  normal space: «جی‌پی‌تی»، «ئای‌بی‌ئێم»، «ئێف‌بی‌ئای»، «ئێم‌ئای‌تی»، «ئۆپن ئەی‌ئای (OpenAI)». Normal spaces stay between real words
  («چەت» + «جی‌پی‌تی»، «ئۆپن» + «ئەی‌ئای»). `python bot/wordcheck.py` FAILS on «چات» and on acronym letters with normal
  spaces; `python bot/wordcheck.py --fix-acronyms $WORK/posts.json` fixes both in the Sorani posts.

## 5. Captions
As in PROMPT.md: the emoji and dot on their own line, the Kurdish text below, the source line and the photo line. For AI4Kurdistan:
- End **learn** posts with one practical «تاقی بکەوە:» line (Kurmanji «Biceribîne:»), a small task the reader can do now (the owner, 2026-12-12: NEVER «هەوڵ بدە:», a calque of "Try").
- Course (the owner, 2026-12-12): always «کۆرس» / «Kurs», NEVER «خول» / «Qurs» («کۆرسی ژیریی دەستکرد»، «Kursa jîriya çêkirî»). bot/wordcheck.py fails on them.
- **Hashtags: Sorani posts Kurdish and Farsi, Kurmanji posts Kurmanji and Turkish (the owner, 2026-12-22), different for every story (the owner, 2026-12-21; replaces the fixed 5-tag line).** The owner:
  «نەک هەمیشە هەمان هەشتەگ، بە پێی هەواڵەکە هەشتەگی جیاواز دانە لە بواری ئایدا». One line at the end of each caption, 4 or 5
  tags (Instagram allows 5):
  - At most 2 general AI tags: #ژیریی_دەستکرد and #هوش_مصنوعی (Kurmanji post: #JîriyaÇêkirî and #YapayZeka).
  - The other 2 or 3 are about THIS story's own subject: the tool, the skill, the danger, the profession or the field. Ask:
    what would someone who needs this post type into search? Mix the post's two languages. Prefer short, common phrases that people
    really use; never invent a long tag nobody searches.
  - Sorani post: Sorani + Farsi tags. Kurmanji twin: trending Kurmanji + Turkish AI and tech tags on the same subject (the owner,
    2026-12-22: "Use trending Kurmanji and Turkish AI sector hashtags for the new page"): at least 2 Kurmanji tags, #YapayZeka on
    most posts, then the Turkish subject tag people use (#Teknoloji, #YapayZekaAraçları, #SiberGüvenlik, #Yazılım, #Sağlık) or the
    tool's name (#ChatGPT, #Gemini, #Claude). No Farsi or other Arabic-letter tags on a Kurmanji post.
  - No Turkish tags on a Sorani post, no Arabic tags anywhere, no brand tag (#AI4Kurdistan), no "free" tag. #کوردستان / #Kurdistan only when it helps the story.
  - Join words with «_», never a short space (ZWNJ) or a hyphen: Instagram cuts the tag there.
  - Never the same set as another story of the last 14 days. Read the newest reports/reach-*.md and prefer subjects that reached
    more people. bot/hashtags.py (run by wordcheck.py) checks all this.
  Examples to learn from, NOT lines to copy:
  - jobs report: `#ژیریی_دەستکرد #کوردستان #هوش_مصنوعی #بازار_کار #آینده_شغلی`
  - a fake-message scam: `#ژیریی_دەستکرد #ئاسایش #کلاهبرداری_اینترنتی #امنیت_سایبری`
  - its Kurmanji twin: `#Ewlehî #Xapandin #YapayZeka #SiberGüvenlik #Dolandırıcılık`
  - a programming course: `#فێربوون #بەرنامەسازی #هوش_مصنوعی #برنامه_نویسی #پایتون`
  - a ChatGPT tip: `#ژیریی_دەستکرد #چەت_جی_پی_تی #چت_جی_پی_تی #آموزش_هوش_مصنوعی`
  (The Instagram API can neither edit a live caption nor comment with this token; the owner changes old posts by hand.)
- Each post has its own caption in its own dialect (Sorani post: Sorani caption; Kurmanji post: Kurmanji caption). publish.py
  adds «سەرچاوە:» / «Çavkanî:» with the link, and «وێنە:» / «Wêne:» with the photo credit.
- **Concise but complete (the owner, 2026-12-10):** «زۆر درێژ نەبێت، بەڵام کورتیش نەبێت، زانیاری پێویستی تێدا بێت». About
  600–1000 characters per caption (up to about 1800 for a big topic), in short paragraphs:
  - what it is or what happened;
  - why it matters to people in Kurdistan;
  - how to use it or what to do, step by step where it helps;
  - its limits, and what is proven and what is not.
  Every fact still needs the source.

## 6. Check, render, publish (Instagram is live)
Before you choose the story, read what `python bot/today.py ai4k` lists: never post the same news or the same lesson twice.
**A Reel is made, checked and published as in DAILY3.md §4 (reel_make.py, reel.py), not with render.py and publish.py.** For a post or a carousel:

```bash
python bot/wordcheck.py $WORK/posts.json     # must print OK (checks Sorani and Kurmanji posts with their own rules)
python bot/render.py $WORK/posts.json $WORK  # exit 2 = text too long: shorten and run again
```
- Open every `$WORK/*.jpg` with the Read tool: text readable, nothing cut off, right-to-left correct on the Sorani card,
  the Kurmanji twin the same story and the same look, the look d or e, the «درێژەکەی لە کەپشندایە ↓» pill there (on a carousel: only on the last card, and the arrow on all the others).
- Read every title, point and caption once more, in both dialects (PROMPT.md §3d). A card cannot be fixed after publishing.

```bash
python bot/publish.py $WORK/posts.json $WORK
python bot/tg_ai4k.py $WORK                  # posts ONLY the course- stories to t.me/AI4Kurdistan, skips the rest
git add $WORK && git commit -q -m "AI4Kurdistan $(basename $WORK): posts.json" && git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:refs/heads/main
```
publish.py pushes the cards, posts each post (one image, or a carousel when it has "slides") in posts.json order: the Sorani posts on @ai4kurdistan, the Kurmanji twins on @ai4kurdistan_k, prints each link and pushes publish-log.json. tg_ai4k.py posts only the course stories to Telegram and pushes telegram-log.json; «SKIP … only courses» is correct, also when it skips every story (the owner, 2026-12-21; this wins over any older line that says to post every story). Never use --owner-asked in a scheduled run. If it fails half-way, do NOT retry and do NOT delete anything: report exactly which posts are live.

- Publish ONLY to @ai4kurdistan (Sorani) and @ai4kurdistan_k (Kurmanji). bot/ai4k_move.py is not part of a daily run: never start it here. Never touch @kurdemalan.ca, @kurdemalan.ca_k or the Kurdemalan Telegram channel.
- **Telegram:** t.me/AI4Kurdistan, only with bot/tg_ai4k.py (env TELEGRAM_BOT_TOKEN; never print it). Never post to the Kurdemalan channel.
- Instagram auth is a network secret added by the proxy for graph.facebook.com. Never try to print, find or log any token. Never run env, printenv, set or export -p.

## 7. Finish
A short summary: run letter, the Instagram links (Sorani and Kurmanji), the Telegram links, for each post its category, look and source, stories skipped and why, and any errors or warnings.
