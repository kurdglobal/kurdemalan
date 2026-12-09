# AI4Kurdistan run: instructions for the cloud agent (live since 2026-12-09; scheduled 2 runs a day)

AI4Kurdistan (instagram.com/AI4Kurdistan, handle @AI4Kurdistan) is the owner's second page. It is made by the same bot and code as Kurdemalan.
Its aim (the owner, 2026-12-09) is to publish the latest important, valuable AI news, and to **introduce AI to the people of Kurdistan**.
The audience is people in the Kurdistan Region and Kurds everywhere, not Canada: no Canadian news, no Canada flags or provinces.

**One dialect, two alphabets (the owner, 2026-12-09).** AI4Kurdistan is in **Sorani (Central Kurdish) only**: no Kurmanji edition.
But every post is written in **both alphabets**:
- **Instagram:** 2 slides per post (a carousel). Slide 1 is the card in Kurdish letters; slide 2 is the same card in Latin letters.
- **Caption:** the Kurdish-letter text first, then a «— — —» line, then the same text in Latin letters.

See §3a.

Everything in PROMPT.md that is not about Canada applies here word for word. In particular:
- §2 accuracy: verify every fact on the original or a major source and link it.
- §3b photos: free-licensed only, with credit.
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
python -m pip install -q playwright && python -m playwright install --with-deps chromium
python bot/publish.py --check --lang ai4k   # must say: Publishing as: ai4kurdistan 17841413209655159
case $(date -u +%H) in 0[0-9]|1[0-1]) RUN=a;; *) RUN=b;; esac   # a = 05:00 UTC run, b = 16:00 UTC run
WORK=images/ai4k/$(date -u +%F)-$RUN; [ -e $WORK ] && WORK=$WORK-2; mkdir -p $WORK/photos; echo "run $RUN, work dir $WORK"
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0 (`python bot/dict.py …`; if it says "Dictionary not found", set KM_DICT with the `find` line there). Never copy it into this public repo.
- The work dir is inside the repo (images/ai4k/…), because publish.py serves the slides from there.

## 1. Schedule and mix: 2 runs a day, 3 posts per run
- Runs at **05:00 and 16:00 UTC** (the owner, 2026-12-09): 9:00 a.m. and 10:00 p.m. in Vancouver, the owner's time, which is 8:00 and 19:00 in Erbil.
- Each run makes 3 posts, normally:
  1. **News** (`"category": "ai-news"`): the most important AI news of the last 36 hours, for example:
     - new models and products from the big labs (Anthropic, OpenAI, Google DeepMind, Meta, Microsoft, Mistral, DeepSeek…);
     - research from universities (MIT, Stanford, Oxford…);
     - laws and rules (EU AI Act, US, UN);
     - AI in medicine and science;
     - chips and data centres.

     Pick what matters to ordinary people, not hype. Never post rumours or "leaks".
  2. **Learn AI** (`"category": "learn"`): one clear lesson for beginners, for example:
     - what AI, a language model or training is;
     - how to write a good prompt;
     - how to use AI for study, work, translation, health questions (with its limits) or a small business;
     - how to check an AI answer.

     Build lessons as a series over the days (simple first, then deeper), and never repeat a lesson you have already posted (check `images/ai4k/*/posts.json`).
  3. **Safety, or AI in Kurdistan**, taking turns:
     - Safety (`"category": "safety"`): deepfakes, voice-clone scams, fake news, privacy, protecting children, phishing with AI.
     - AI in Kurdistan (`"category": "ai-kurdistan"`): AI at Kurdistan universities, companies and government, Kurdish-language AI tools, the AI Olympiad. Sources are Rudaw and Kurdistan24 (name only, no link, as in PROMPT.md) and the institution's own page.
- If a day has no real news, use 2 learn posts instead. Never fill the slot with weak news.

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
- Still put a free-licensed photo on a post whenever there is one, since the photo templates make the page varied.

### 3a. The Latin-letter version (every post)
Each post has `"latin": {"tag", "title", "points", "sub" (if the post has one), "source_name", "caption", "names"}`. It is the **same text**, not a new translation: same words, same order, same tense. Write it yourself, word by word.

**Letters** (confirmed by the owner, 2026-12-09: ڕ = **ř** and ڵ = **ł**, never rr or ll):

| Kurdish | Latin | Kurdish | Latin | Kurdish | Latin |
|---|---|---|---|---|---|
| ا | a | ڕ | ř | ێ | ê |
| ب | b | ز | z | ۆ | o |
| پ | p | ژ | j | وو | û |
| ت | t | س | s | ی | î or y |
| ج | c | ش | ş | و | w, u or û |
| چ | ç | ع | ' | و alone ("and") | û |
| ح | ḧ | غ | ẍ | ئ | not written |
| خ | x | ف | f | ە | e |
| د | d | ڤ | v | ه | h |
| ر | r | ق | q | | |
| ک | k | گ | g | | |
| ل | l | ڵ | ł | | |
| م | m | ن | n | | |

- Write the short unwritten «i» (bizroke) where it is spoken: «کرد» = «kird», «پرسیار» = «pirsyar», «بپشکنیت» = «bipişkinît».
- Start each sentence and each name with a capital letter.
- Use Latin digits.

**Names** that have a Latin form (MIT, OpenAI, Claude, ChatGPT, Google, Erbil→Hewlêr as ckb.wikipedia writes it) are written in that form on the Latin slide. List each in `"names": {"ئێم ئای تی": "MIT"}`.

**Check before rendering:** `python bot/latin.py check $WORK/posts.json` must say `Latin check: OK`. It compares every field letter by letter with the Kurdish text and shows every word that differs. `python bot/latin.py guess "<Kurdish>"` gives a rough starting point, but it does not add the «i»: always correct it yourself.

render.py makes `NN-slug.jpg` (Kurdish letters) and `NN-slug-latin.jpg` (Latin letters) in the same look. publish.py posts both slides as one carousel.

Tags on the card (Kurdish slide / Latin slide):
- ai-news: «هەواڵی ژیریی دەستکرد» / «Hewałî jîrîy destkird»
- learn: «فێربوونی ژیریی دەستکرد» / «Fêrbûnî jîrîy destkird»
- safety: «ئاسایش و ژیریی دەستکرد» / «Asayiş û jîrîy destkird»
- ai-kurdistan: «ژیریی دەستکرد لە کوردستان» / «Jîrîy destkird le Kurdistan»

## 4. Words
- Artificial intelligence = «ژیریی دەستکرد», in Latin letters «jîrîy destkird».
- (For a later Kurmanji use only, the owner chose «Jîriya Çêkirî». The page itself is Sorani only.)
- The AI word list: once the owner approves it, it goes to the private repo as dict/glossary_ai.json, and dict.py shows it first, like the sports list.
  - Until then, take each term from Rudaw, Kurdistan24 or ckb.wikipedia.
  - Never build a word from English.
  - If you can't find a word, keep the English term in brackets after a short Kurdish explanation.
- Company and product names stay as they are (Claude, ChatGPT, Gemini…), written in Kurdish letters in Sorani text: «کلۆد»، «چات جی پی تی»، «جێمینای».

## 5. Captions
As in PROMPT.md: the emoji and dot on their own line, the Kurdish text below, the source line and the photo line. For AI4Kurdistan:
- End **learn** posts with one practical «هەوڵ بدە:» (try it) line.
- Hashtags: #ژیریی_دەستکرد #AI4Kurdistan #کوردستان plus 2–4 relevant ones.
- Two alphabets:
  - `caption` holds the Kurdish-letter text only, with no hashtags.
  - `latin.caption` holds the Latin-letter text and ends with the hashtag paragraph.
  - publish.py joins them with «— — —». It adds the source and link and «وێنە:» to the Kurdish part, and «Serçawe:» and «Wêne:» to the Latin part.
  - Instagram's limit is 2200 characters for both parts together, so each part may be up to about 1000 characters.
- **Fuller explanations in the caption (the owner, 2026-12-09):** «با شرۆڤەکان زۆر کورت نەبن», and «جارێ سلاید زیاد نەکەیت، هەر لە کەپشنا زیاتر بنووسیت باشترە». So a post stays 2 slides (Kurdish letters, Latin letters), and the caption explains more than the card:
  - what it is or what happened;
  - why it matters to people in Kurdistan;
  - how to use it or what to do, step by step where it helps;
  - its limits, and what is proven and what is not.

  Aim for about 600–1000 characters in each part, in short paragraphs. Every fact still needs the source.
- Sample: G:/My Drive/Kurdemalan/AI4Kurdistan (sample-two-alphabets.jpg, sample-caption-two-alphabets.txt).

## 6. Check, render, publish (Instagram is live)
Before you choose stories, read the posts.json of the last 7 days (`images/ai4k/*/posts.json`): never post the same news or the same lesson twice.

```bash
python bot/latin.py check $WORK/posts.json   # must say: Latin check: OK
python bot/wordcheck.py $WORK/posts.json     # must print OK
python bot/render.py $WORK/posts.json $WORK  # exit 2 = text too long: shorten and run again
```
- Open every `$WORK/*.jpg` with the Read tool, both slides of every post: text readable, nothing cut off, right-to-left correct on the Kurdish slide, the Latin slide the same text, the look d or e. Fix and re-render if not.
- Read every title, point and caption once more, in both alphabets (PROMPT.md §3d). A card cannot be fixed after publishing.

```bash
python bot/publish.py $WORK/posts.json $WORK
git add $WORK && git commit -q -m "AI4Kurdistan $(basename $WORK): posts.json" && git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:refs/heads/main
```
publish.py pushes the slides, posts each story as a 2-slide carousel on @ai4kurdistan, prints each link and pushes publish-log.json. If it fails half-way, do NOT retry and do NOT delete anything: report exactly which posts are live.

- Publish ONLY to @ai4kurdistan. Never touch @kurdemalan.ca, @kurdemalan.ca_k or the Kurdemalan Telegram channel.
- **Telegram:** AI4Kurdistan has no channel yet. Skip Telegram.
- Instagram auth is a network secret added by the proxy for graph.facebook.com. Never try to print, find or log any token. Never run env, printenv, set or export -p.

## 7. Finish
A short summary: run letter, the 3 Instagram links, for each post its category, look and source, stories skipped and why, and any errors or warnings.
