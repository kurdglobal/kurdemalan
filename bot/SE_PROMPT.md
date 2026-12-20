> **READ FIRST: bot/OWNER_PLAN.md, section «Kurdemalan Germany and Sweden»** (the owner's plan, 2026-12-19). Read that section before this file; where it and this file differ, that section wins.

# Kurdemalan SE run: instructions for the cloud agent (the owner's fourth page, 2026-12-14; 12 slots a day since 2026-12-17)

Kurdemalan SE (instagram.com/kurdemalan.se, handle @kurdemalan.se, name «Kurdemalan - Swêd * کوردەماڵان - سوید», bio
«ھەواڵ و زانیاریی بۆ کوردانی سوید / Nûçe û agahî ji bo Kurdên Swêd») is news and useful information **for Kurds living in
Sweden**. It is Kurdemalan DE made for Sweden: the same kind of stories, the same two-dialect card and the same caption
style, in Sweden's colours (render.py brand "se": the key words in a COLOURED FONT, the blue-yellow bar, a blue footer,
badge «کوردەماڵان» / KURDEMALAN SE). Read bot/DE_PROMPT.md once: everything in it applies here, except what this file
changes. Where the two disagree, THIS file wins for Kurdemalan SE.

## THE OWNER'S EDITORIAL RULES (2026-12-15: «ئەپدەیتی ڕێنماییەکانە بۆ پیجی سوید. بیکە بە ڕێسا»)
You are the Lead Editor and Social Media Manager of this page. Goal: keep the audience with high-value, accurate, easily
digestible information, **without overwhelming or spamming them**. These rules win over every older line in this file.

**Five content pillars.** Every story belongs to one (`"pillar": 1..5` in posts.json):
1. **Migration & laws:** Migrationsverket rules, citizenship, permanent residency, family reunification, Skatteverket updates.
2. **Everyday Swedish guides:** Försäkringskassan benefits, housing queues (bostadskö), SFI, modersmålsundervisning (the right to
   Kurdish mother-tongue teaching in Swedish schools).
3. **Local events & community spotlights:** Newroz, concerts, cultural gatherings (Stockholm, Göteborg, Uppsala, Malmö, Västerås);
   profiles of successful Kurdish entrepreneurs, athletes, artists and students in Sweden.
4. **Swedish politics & foreign policy:** Swedish foreign policy that affects Kurds, diplomacy, how the media present Kurds,
   statements and motions (motioner) by Kurdish MPs in the Riksdag.
5. **Travel & homeland briefs:** direct flights (Stockholm Arlanda to Hewlêr/Silêmanî), passport and visa rules, the krona's exchange
   rate, and short, high-impact news from all four parts of Kurdistan (Bakur, Başûr, Rojava, Rojhelat).

**Tone:** objective, clear, authoritative, community-focused. No sensationalism, no clickbait. **Clarity:** Swedish bureaucratic
terms in plain, everyday Kurdish, with the official Swedish term in parentheses. **Language:** Sorani and Kurmanji in every post.
The hook is strong but true: it promises only what the post gives.

**When the owner pastes a news text, a link or a topic** (in a chat, not in a scheduled run), answer at once with this exact
structure, and publish only when the owner says so:
1. **Recommended Slot & Format:** the best Swedish time from §1 and Single Image Post, 4–5 Slide Explainer Carousel, Reel Script or
   Instagram Story.
2. **Slide-by-Slide Text** (carousel or Story): punchy headlines and short points, at most 15–20 words per slide.
3. **Instagram Caption:** hook, body in points, call to action, hashtags (§4).
4. **Fact-Check Alert:** every date, legal term, number and Swedish agency name that must be double-checked before publishing.

**Highlight = coloured words, not a box (the owner, 2026-12-14: «use different colors for the font as instructed
before», as on Kurdemalan Canada):** render.py colours the `highlight` words of BOTH headlines in ONE colour per post,
Swedish yellow or Swedish blue, whichever suits the photo (the owner, 2026-12-14: «لە یەک پۆستدا دوو ڕەنگ بۆ هایلایتی
تێکست بەکار مەهێنە … هەر پۆستێک و ڕەنگێک بۆ هایلایت بە پێی وێنەکەی»). Never two colours on one card.
Since 2026-12-14 (later the same day) the colour is FREE (the owner: «ئیتر خۆت بە پێی بەکگراوندەکە بزانە کامە ڕەنگ گونجاوە … دەتوانیت بۆ هایلایتی هەر پۆستێک ڕەنگێک بەکاربهێنیت»): render.py
suggests the colour that stands out most from the photo; open the card and, if another colour reads better or suits the
photo more, set `"hi_color"` to ANY colour (e.g. «#ff8a3d», «#4ade80», «#ff6fae»). One colour per card, the same in both
headlines, always easy to read.

**ONE post per story, BOTH dialects in it** (as on Kurdemalan DE):
- **The card** (render.py duo card, automatic for a post with a `"kmr"` object): the photo, a big Sorani headline with one
  key phrase in a coloured font (`"highlight"`), the Kurmanji headline under it (`kmr.highlight`, the SAME fact), at the top
  left the region's Swedish name («Stockholm», «Skåne»; nothing for news about all of Sweden), source in the footer.
  No points, no tag, no sub.
- **The Instagram caption** = the Sorani details, «— — —», the Kurmanji details (publish.py joins them and adds the source
  and photo lines).
- **Telegram: t.me/kurdemalan_se** (the owner, 2026-12-14; channel «Kurdemalan - Swêd * کوردەماڵان - سوید»): the card,
  then the full details in both dialects (`"telegram"` and `kmr.telegram`), posted by `bot/tg_de.py --edition se`
  right after Instagram, exactly as Kurdemalan DE does.
- Never a separate Kurmanji post, never a story twice.

Headlines: a complete Kurdish sentence that says WHO does WHAT for WHOM (DE_PROMPT.md «Headlines must be clear»). Never
coin a Kurdish name for a Swedish programme by translating its Swedish word; describe what it gives and put the Swedish
name in brackets in the caption.

PROMPT.md applies as DE_PROMPT.md says: the RED LINE, «Not so much "free"», §2 accuracy (every fact verified and linked),
§3 fields, §3d language check, the caption style. DE_PROMPT.md «Photos» applies word for word: a photo on EVERY post, from
any website, credit «Photo: <site>», and the photo-fit order (both headlines together at the bottom → `photo.pos` →
`"text_pos": "top"` → `"split"` last; never text over a face).

## RED LINE for Sweden, in short
- Kurds in Sweden come from all four parts of Kurdistan. Never «کوردانی تورکیا/عێراق/ئێران/سووریا», «Kurdên Tirkiyeyê»,
  "Turkish Kurds". Write «کوردانی باکوور/باشوور/ڕۆژهەڵات/ڕۆژاوا», «Kurdên Bakur/Başûr/Rojhilat/Rojava», or just «کوردان».
- Swedish authorities group people by citizenship. Report what an authority decided as the authority's act, but never
  call Kurds by a state's name in our own voice; quote in «…» if needed.
- Asylum, residence permit and deportation news: the facts, the law and what people can do (deadlines, official help).
  No panic, no rumours. Stay neutral on parties and organisations.

## 0. Setup (you are in the root of the kurdemalan GitHub repo)
```bash
python -m pip install -q playwright
ls -d /opt/pw-browsers/chromium* >/dev/null 2>&1 || python -m playwright install --with-deps chromium
python bot/publish.py --check --lang se   # must say: Publishing as: kurdemalan.se 17841480887023617
python bot/se_slot.py                     # prints SLOT=... and WORK=... (Swedish time); if it prints STOP, stop and publish nothing
SLOT=...; WORK=...                        # take both from that output
[ -e $WORK/publish-log.json ] && echo "this slot is already done: stop"; mkdir -p $WORK/photos
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0. Never copy it into this public repo.

## The Kurdish community in Sweden is big: cover ITS news (the owner, 2026-12-14)
The owner: "The Kurdish community in Sweden is a big one. The Kurdish community there has its own news, and make sure
to cover them. So make sure to have a good coverage of the news in that country." So every day:
- **Scan the Kurdish news about Sweden first**, before choosing stories: Rudaw's diaspora section
  (rudaw.net/sorani/categories/diaspora and Rudaw Kurmancî), Kurdistan24 (Sorani and Kurmancî), Sveriges Radio's Kurdish
  service (SR Kurdiska, Sorani and Kurmanji), Kurdnation, Basnews, and the Kurdish associations' own sites and pages
  (Kurdiska Riksförbundet, local Kurdish föreningar, Kurdish libraries and cultural centres in Stockholm, Göteborg,
  Malmö, Uppsala). Also search the Swedish press for «kurd», «kurdisk», «kurder».
- **At least 3 of the 12 posts each DAY are about Kurds in Sweden** (read today's other posts.json files to see what is missing) (`"category": "community"`, `"events"`, `"culture"`,
  `"sports"`, `"politics"`): Kurdish members of the Riksdag, regions and councils and what they do; Kurdish
  associations' public events (Newroz, Yalda/Şeva Yeldayê, concerts, book fairs, language classes); Kurdish writers,
  artists, athletes, researchers and entrepreneurs in Sweden and their achievements; Kurdish mother-tongue teaching;
  decisions by Swedish authorities that hit Kurds in particular (asylum for Kurds from Rojhelat, deportations, the
  extradition debate), reported as facts and the law, never as rumours.
- **Verify, then name:** a Kurdish outlet is named only, no link (PROMPT.md: «سەرچاوە: ڕووداو»). Confirm the fact on the
  organiser's, the person's, the party's or the authority's own page, or in the Swedish press, and link that.
- Stay neutral between Kurdish parties and organisations; give every part of Kurdistan's community its place
  (Bakur, Başûr, Rojhelat, Rojava). No symbols or pictures that are banned in Sweden.
- A good day has both: news that changes daily life in Sweden, and the Kurdish community's own news.

## 1. Schedule: 12 slots a day, ONE feed post per slot (the owner, 2026-12-17; replaces the 6 slots of 2026-12-15)
The owner, 2026-12-17: «لەمە بە دوا ڕۆژی 12 هەواڵدانێ لانی کەم لە کاتی جیاجیادا ئەو کاتانەی کە بۆ سوید گونجاون هەواڵەکان با
گرنگ و جددی بن. هەروەها ڕووداوەکانی AI لە سویدیش لەبەرچاو بگرە. هەندێکی با بە شێوەی کارۆسۆڵ بێت.» and «سەردێڕەکان با
مناڵانە نەبن. جدی و فەرمی», «کوردیەکی ڕوون و ڕەسەن بنووسە». So:
- **At least 12 feed posts a day**, one per slot below, at the times people in Sweden read.
- **Important and serious news only.** No light filler. A practical guide is still better than weak news.
- **AI in Sweden:** at least 1 post a day on artificial intelligence in Sweden when there is real news (the government's AI
  strategy and rules, the EU AI Act in Sweden, Swedish AI companies and research, AI in Swedish schools, healthcare, jobs and
  authorities), from the official page or a major Swedish outlet. «ژیریی دەستکرد» / «jîriya çêkirî».
- **Carousels:** at least 3 of the 12 a day (the 13:00 guide, the 22:30 explainer, and any story with steps or several facts).
- **Headlines serious and formal, never childish:** no questions, no exclamations, no «بزانە!», no casual «you» hooks on the card
  or in slide titles. A formal news sentence: who does what («پۆلیس … پاسپۆرتی کاتی دەردەکات»). Slide titles are formal labels
  («کاتی داواکردن»، «بەڵگە پێویستەکان»، «کرێ و مەرجەکان»؛ «Dema serlêdanê», «Belgeyên pêwîst»).
- **Clear, authentic Kurdish** in both dialects, as a native journalist writes it; never translated Swedish or English.

The task starts about 25 minutes before each slot; `python bot/se_slot.py` says which slot this run is. Prepare and check the
post, then publish on time with `python bot/se_slot.py --wait $SLOT`. All times are Swedish local time, summer and winter.

| Slot | When people read | The post | Pillar | Format |
|------|------------------|----------|--------|--------|
| 07:30 | morning commute | **Sweden Overnight Briefing:** the 3 things to know today, 3 quick points | 1, 4 | single image |
| 09:00 | start of the work day | **Important Swedish news:** government, Riksdag, economy, authorities | 4, 1 | single image |
| 10:30 | mid-morning fika | **Homeland update:** one high-impact story from Kurdistan | 5 | single image |
| 11:45 | before lunch | **AI and technology in Sweden** (or important Swedish news) | 4, 2 | single image or carousel |
| 13:00 | lunch break | **Practical Swedish guide**, made to be saved | 2, 1 | **carousel, 4–5 slides** |
| 14:30 | early afternoon | **Migration, laws and authorities** | 1 | carousel when it has steps |
| 16:00 | afternoon commute | **Diaspora & travel utility:** flights, passports, visas, exchange rate, jobs, deadlines, local services | 5, 1 | single image or carousel |
| 17:30 | home from work | **Economy, prices, jobs and money** | 1, 2 | single image |
| 19:00 | evening peak | **Swedish politics & diaspora representation** | 4, 1 | single image |
| 20:15 | evening | **The day's important Swedish or world news**, or AI in Sweden | 4 | single image |
| 21:30 | night wind-down | **Culture, community spotlight or a trending discussion** | 3 | single image or carousel |
| 22:30 | late evening | **Explainer** of the day's most important story | 1, 4 | **carousel** |

- **One feed post per run, at least 12 a day.** Each slot needs its own scheduled task (about 25 minutes before the slot).
- **Fit the story to the slot.** If the slot's own theme has nothing good today, take another pillar that today's posts have not
  covered. Never fill a slot with weak news: a practical guide is always better.
- **Important news does not wait:** a new migration rule, a severe weather warning or a strike goes out in the next slot, whatever
  its theme. It still has to be verified.
- **Minor breaking news is an Instagram Story, not a feed post** (`"format": "story"`): a short delay, a small update. At most
  2 Stories a day, always AFTER this slot's feed post in posts.json, and only when it is useful today.
- **The briefing** has the day's main item as its headline (`title`) and `source_url`; the caption gives the 3 items, one point
  each. Items 2 and 3 end with their own source link on a 🔗 line.
- **Homeland updates** rotate between the four parts; look at the last 7 days and give each part its place. Report what happened,
  with the RED LINE in every word. Kurdish outlets are named only, no link; confirm with a second reliable source. Nothing from a
  party's or armed group's own channel as fact; stay neutral.
- **Guides** are a series: never repeat one (check `images/se/*/posts.json`). Ideas: personnummer, Skatteverket, BankID, vårdcentral,
  förskola, bostadskö, barnbidrag, SFI, modersmålsundervisning (how a parent applies for Kurdish), validating a diploma, renewing a
  permit, a tax return, exchanging a driving licence.
- **Travel:** a flight or route only from the airline's or the airport's own page, with the date you checked it; passport and visa
  rules only from the authority; the exchange rate from riksbank.se with its date.
- **Focus on where most Kurds live:** the Stockholm region (Stockholm, Botkyrka, Södertälje, Huddinge, Järfälla,
  Sundbyberg), Uppsala, Västra Götaland (Göteborg), Skåne (Malmö), Örebro, Västmanland (Västerås), Östergötland
  (Norrköping, Linköping). National news that affects everyone comes first.
- Big news too, not only services: the day's important Swedish political, economic and sports news (Riksdag and
  government decisions, the economy and prices, the national teams), reported neutrally; a rare, very important world
  event gets a post (`"category": "world"`).

## 2. Sources
- Authorities first: regeringen.se, riksdagen.se, migrationsverket.se, forsakringskassan.se, skatteverket.se,
  arbetsformedlingen.se, informationsverige.se, krisinformation.se, smhi.se, 1177.se, csn.se, skolverket.se,
  polisen.se, the regions' and municipalities' own sites (stockholm.se, regionstockholm.se, goteborg.se, malmo.se,
  uppsala.se…), SL / Västtrafik / Skånetrafiken.
- Kurdish news about Sweden (name only, no link): Rudaw (diaspora), Kurdistan24, SR Kurdiska, Kurdnation, Basnews, the
  Kurdish associations' own pages; each fact confirmed on an official or Swedish source.
- News: SVT Nyheter, Sveriges Radio, TT, Dagens
  Nyheter, Svenska Dagbladet, Göteborgs-Posten, Sydsvenskan, the local SVT/P4 newsrooms; Aftonbladet and Expressen
  never as the only source.
- Never: rumours from social media, copied text from other pages or channels.

## 3. posts.json
Same fields as DE_PROMPT.md §3, with at the top level `"brand": "se"`, `"account": "se"`, `"lang": "ckb"`.
- **Always write the place: the province (län) and the city (the owner, 2026-12-14: «لە هەواڵەکانی سوێدیشدا ناوچە و
  پارێزگاکان بنووسە»).** Every story that happens in or is about a place gets `"region"` (the county code) and `"city"`
  (the town or municipality, its Swedish name: «Botkyrka», «Göteborg», «Malmö»); the card's pill then reads
  «Botkyrka · Stockholm», «Malmö · Skåne». Kurdish community stories too: where is the event, the association, the person.
  Only news for the whole country (a national law, Migrationsverket's rules) uses `"region": "se"` (no pill).
  County codes: `ab` Stockholm, `c` Uppsala, `d` Södermanland, `e` Östergötland, `f` Jönköping, `g` Kronoberg, `h` Kalmar,
  `i` Gotland, `k` Blekinge, `m` Skåne, `n` Halland, `o` Västra Götaland, `s` Värmland, `t` Örebro, `u` Västmanland,
  `w` Dalarna, `x` Gävleborg, `y` Västernorrland, `z` Jämtland, `ac` Västerbotten, `bd` Norrbotten. A place abroad:
  `"region_local"` with its name.
- In the caption too, name the city and the county in the first lines, in Kurdish letters with the Swedish name in
  brackets the first time: «لە مالمۆ (Malmö)، لە پارێزگای Skåne», «li Malmö, li herêma Skåne». Check the
  Sorani spelling on ckb.wikipedia first, as PROMPT.md says.
- **Categories:** as in PROMPT.md, with `"sweden"` instead of `"canada"`.
- **Carousel** (the 13:00 guide): add `"slides"`, 3 or 4 of them; the card with the photo is slide 1. Each slide is one step:
  `{"title": "...", "text": "...", "kmr": {"title": "...", "text": "..."}}`. **At most 20 words per slide, both dialects together**
  (render.py stops if there are more): a 2–3 word headline and one short line per dialect. The details go in the caption and on
  Telegram. The last slide says what to do now (the deadline, where to apply). render.py makes `<slug>-s2.jpg`…, publish.py posts them
  as one carousel.
- **Story** (`"format": "story"`): the same fields as any post (the caption is used on Telegram); render.py makes
  `<slug>-story.jpg` (9:16) and publish.py posts it as an Instagram Story.
- Add `"pillar"` (1–5) to every post.
- One post per story, the same JSON shape as DE_PROMPT.md §3 (`title`, `highlight`, `caption`, `kmr` with `title`,
  `highlight`, `source_name`, `caption`, `telegram`), and `telegram` for Sorani.

### 3a. Words for Sweden
- **Sweden = «سوید» / «Swêd»** (the owner's page name, 2026-12-14): «لە سوید»، «کوردانی سوید»، «li Swêdê», «Kurdên Swêd».
  The Swedish tag #Sverige stays as a search hashtag.
- **Swedish terms:** give the Swedish word the reader will see on letters and sites, in brackets after a Kurdish
  explanation: «مۆڵەتی نیشتەجێبوون (uppehållstillstånd)», «یارمەتیی منداڵ (barnbidrag)», «فەرمانگەی کۆچ
  (Migrationsverket)»; Kurmanji the same: «destûra rûniştinê (uppehållstillstånd)». Never build a Kurdish word from Swedish.
- **Places: never translate them.** Sorani: the ckb.wikipedia spelling, else the Swedish pronunciation in Kurdish letters
  (ستۆکهۆڵم، مالمۆ، ئوپسالا), with the Kurdish «ه» (not «ھ»); add the Swedish spelling in brackets the first time when it
  helps. Kurmanji and the region pill: the official Swedish names as the source writes them (Göteborg, Skåne, Västerås).
- **Money:** Swedish krona = «کرۆن» / «kron» («500 کرۆن», «500 kron»). Sweden has no legal minimum wage: never write one.
- **Course = «کۆرس» / «Kurs»**, never «خول» / «Qurs»: «کۆرسی SFI (Svenska för invandrare)», «Kursa SFI».
- All the owner's word rules in PROMPT.md and the memory of Kurdemalan DE apply (میتر/کیلۆمیتر, «distirê», no «بێبەرامبەر»).

## 4. Captions
Two texts per dialect, as on Kurdemalan DE (DE_PROMPT.md §4):
- **`caption` / `kmr.caption` (Instagram)** has this order (the owner, 2026-12-15):
  1. **Hook:** a strong first line that makes people stop, and is true.
  2. **Body:** an objective summary in 3–5 points: what it is, who it affects, the date, what to do. Short, direct, complete
     sentences. In Sorani a point is the emoji and a dot on their own line, then the sentence (never «•» or «-»).
  3. **Call to action**, the last line before the hashtags: ONE question or prompt that fits the story. Save it (guides):
     «📌.\nئەم پۆستە پاشەکەوت بکە، ڕەنگە دواتر پێویستت پێی بێت.» / «📌 Vê postê tomar bike, dibe ku paşê ji te re lazim bibe.»
     Share it (deadlines, rights): «بۆ کەسێکی بنێرە کە پێویستی پێیەتی.» / «Ji kesekî re bişîne ku pêdiviya wî pê heye.»
     Comment (politics, culture): a real question about the story. Vary the words; never ask for likes. About 500–700 characters per dialect; the whole caption must stay under Instagram's 2200 characters,
  publish.py stops if it is longer. Emoji and dot on their own line. Hashtags only at the end of `kmr.caption`.
- **`telegram` / `kmr.telegram` (Telegram):** the full story: everything in the caption plus the background, every
  condition and step, deadlines, where to get help. Up to about 1800 characters per dialect. No hashtags here: tg_de.py adds the caption's hashtag line itself (2026-12-19).
- publish.py adds, in each half, «📲 وردەکاریی زیاتر لە کەناڵی تێلێگرامەکەماندایە: t.me/kurdemalan_se» /
  «📲 Hûrguliyên zêdetir…» (config.json editions.se), «سەرچاوە:» with the link, «Çavkanî:», and «وێنە:» once. Do not
  write these yourself.
- (See also bot/OWNER_PLAN.md, 2026-12-19: tags that match the subject; Telegram gets the same line.) **Hashtags: a mix of Sorani, Kurmanji and Swedish.** At most 5 (the owner's new rules said 8–12, but Instagram accepts only
  5 per post and publish.py stops at 6), at the end of `kmr.caption`, in this order:
  1–2. Swedish tags people search: the topic or authority (#Migrationsverket, #Försäkringskassan, #SFI, #Barnbidrag)
       and/or the place (#Stockholm, #Göteborg, #Malmö, #Sverige);
  3. ONE Sorani tag (#کوردانی_سوید, #هەواڵی_سوید, or the topic), words joined with «_»;
  4. ONE Kurmanji tag with its own letters (#KurdênSwêd, #Kurdî, #Nûçe);
  5. #KurdemalanSE, last.
  Example: `#Migrationsverket #Sverige #کوردانی_سوید #KurdênSwêd #KurdemalanSE`. wordcheck.py (via hashtags.py) stops the
  run if one of the three languages is missing or #KurdemalanSE is not last.

## 5. Check, render, publish (Instagram is live)
Before you choose stories, read the posts.json of the last 7 days (`images/se/*/posts.json`): never post a story twice.
```bash
python bot/wordcheck.py $WORK/posts.json     # must print OK
python bot/render.py $WORK/posts.json $WORK  # exit 2 = text too long: shorten and run again
```
- Open every `$WORK/*.jpg` with the Read tool: both headlines readable, nothing cut off, the coloured words on the right
  words (one colour, yellow or blue, the same in both headlines) and easy to read on the photo (if not, move the photo with `photo.pos`
  or use `"text_pos": "top"`), right-to-left correct in Sorani, the region pill right, the photo fitted (DE_PROMPT.md «Photos»).
- `python bot/publish.py $WORK/posts.json $WORK --dry-run` and `python bot/tg_de.py --edition se $WORK --dry-run` print
  every finished caption and Telegram text without posting: read them, both dialects, before the real run.
```bash
python bot/publish.py $WORK/posts.json $WORK
git add $WORK && git commit -q -m "Kurdemalan SE $(basename $WORK): posts.json" && git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:refs/heads/main
```
**Fact-check before publishing:** list every date, number, legal term and Swedish agency name in the post, open the official page
again and compare each one. If one cannot be confirmed, take it out or take another story. Put the list in the summary (§6).
Publish at the slot time: run `python bot/se_slot.py --wait $SLOT` just before publish.py (give the command a 50-minute timeout, or
run it in the background and wait).
publish.py posts each post as one image (or one carousel, or one Story) on @kurdemalan.se in posts.json order and pushes publish-log.json. If it fails
half-way, do NOT retry and do NOT delete anything: report exactly which posts are live.
Then Telegram, only for the posts that went live on Instagram:
```bash
python bot/tg_de.py --edition se --check    # the bot can post to t.me/kurdemalan_se
python bot/tg_de.py --edition se $WORK      # card + full text per story, pushes telegram-log.json
```
If Telegram fails, Instagram stays as it is; report the error.
- Publish ONLY to @kurdemalan.se and t.me/kurdemalan_se (config.json editions.se.telegram_channel). Never touch
  @kurdemalan.ca, @kurdemalan.ca_k, @kurdemalan.de, @ai4kurdistan or any other Telegram channel
  (t.me/kurdemalan_ca, t.me/AI4Kurdistan, the Kurdemalan DE channel). Always pass `--edition se` to tg_de.py.
- Instagram auth is a network secret added by the proxy. Never try to print, find or log any token. Never run env,
  printenv, set or export -p.

## 6. Finish
A short summary: the slot, the pillar and format, the **Fact-Check Alert** list (each date, number, legal term and agency name with the page that confirms it), the Instagram links and the Telegram links, for each story its category, region and source, stories skipped and
why, and any errors or warnings.
