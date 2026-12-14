# Kurdemalan SE run: instructions for the cloud agent (the owner's fourth page, 2026-12-14; 2 runs a day)

Kurdemalan SE (instagram.com/kurdemalan.se, handle @kurdemalan.se, name «Kurdemalan - Swêd * کوردەماڵان - سوید», bio
«ھەواڵ و زانیاریی بۆ کوردانی سوید / Nûçe û agahî ji bo Kurdên Swêd») is news and useful information **for Kurds living in
Sweden**. It is Kurdemalan DE made for Sweden: the same kind of stories, the same two-dialect card and the same caption
style, in Sweden's colours (render.py brand "se": the key words in a COLOURED FONT, the blue-yellow bar, a blue footer,
badge «کوردەماڵان» / KURDEMALAN SE). Read bot/DE_PROMPT.md once: everything in it applies here, except what this file
changes. Where the two disagree, THIS file wins for Kurdemalan SE.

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
case $(date -u +%H) in 0[0-9]|1[0-1]) RUN=a;; *) RUN=b;; esac   # a = morning run, b = evening run
WORK=images/se/$(date -u +%F)-$RUN; [ -e $WORK ] && WORK=$WORK-2; mkdir -p $WORK/photos; echo "run $RUN, work dir $WORK"
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0. Never copy it into this public repo.

## The Kurdish community in Sweden is big: cover ITS news (the owner, 2026-12-14)
The owner: "The Kurdish community in Sweden is a big one. The Kurdish community there has its own news, and make sure
to cover them. So make sure to have a good coverage of the news in that country." So every run:
- **Scan the Kurdish news about Sweden first**, before choosing stories: Rudaw's diaspora section
  (rudaw.net/sorani/categories/diaspora and Rudaw Kurmancî), Kurdistan24 (Sorani and Kurmancî), Sveriges Radio's Kurdish
  service (SR Kurdiska, Sorani and Kurmanji), Kurdnation, Basnews, and the Kurdish associations' own sites and pages
  (Kurdiska Riksförbundet, local Kurdish föreningar, Kurdish libraries and cultural centres in Stockholm, Göteborg,
  Malmö, Uppsala). Also search the Swedish press for «kurd», «kurdisk», «kurder».
- **At least 2 of the 6 stories each run are about Kurds in Sweden** (`"category": "community"`, `"events"`, `"culture"`,
  `"sports"`, `"politics"`): Kurdish members of the Riksdag, regions and councils and what they do; Kurdish
  associations' public events (Newroz, Yalda/Şeva Yeldayê, concerts, book fairs, language classes); Kurdish writers,
  artists, athletes, researchers and entrepreneurs in Sweden and their achievements; Kurdish mother-tongue teaching;
  decisions by Swedish authorities that hit Kurds in particular (asylum for Kurds from Rojhelat, deportations, the
  extradition debate), reported as facts and the law, never as rumours.
- **Verify, then name:** a Kurdish outlet is named only, no link (PROMPT.md: «سەرچاوە: ڕووداو»). Confirm the fact on the
  organiser's, the person's, the party's or the authority's own page, or in the Swedish press, and link that.
- Stay neutral between Kurdish parties and organisations; give every part of Kurdistan's community its place
  (Bakur, Başûr, Rojhelat, Rojava). No symbols or pictures that are banned in Sweden.
- Swedish national news still comes first when it changes daily life; a good day has both.

## 1. Schedule and mix: 2 runs a day, 6 stories per run (each one post, both dialects)
- The runs start at 07:45 and 16:45 UTC (about 9:00 and 18:00 Swedish time in winter), half an hour after Kurdemalan DE.
- Each run, 6 stories, a balanced mix (never 6 of one kind):
  1. **One or two stories that change daily life** (one when there are two Kurdish community stories) (`"category": "sweden"`, `"money"`, `"housing"`, `"health"`…): new laws and
     the dates they start; residence permits (uppehållstillstånd), citizenship (medborgarskap), asylum and family
     reunion rules; barnbidrag, bostadsbidrag, försörjningsstöd, pensions, taxes; rent and electricity prices; health
     care (1177, vårdcentral); strikes in transport; severe weather warnings (SMHI).
  2. **One opportunity** (`"jobs"`, `"community"`): jobs, SFI and Swedish courses, validation of foreign qualifications
     and diplomas, CSN study support, programmes for newcomers, with the deadline and how to apply.
  3. **One practical guide** (`"community"`): step by step: getting a personnummer, registering with Skatteverket, BankID,
     choosing a vårdcentral, a förskola place, exchanging a driving licence, a tax return, renewing a permit at
     Migrationsverket. Build guides as a series and never repeat one (check `images/se/*/posts.json`).
  4. **One story from a region where many Kurds live** (it may be Kurdish community news from that city) (`"region"` below): local news that matters to residents.
  5. **Two Kurdish community stories** (see «The Kurdish community in Sweden is big» above): people, politics,
     associations, events, culture, sports and achievements of Kurds in Sweden. Kurdish outlets are named only, no link;
     verify on the organiser's or the person's own page. On a day with less Kurdish news, one is enough; on a big day,
     more (add posts rather than drop one).
- **Focus on where most Kurds live:** the Stockholm region (Stockholm, Botkyrka, Södertälje, Huddinge, Järfälla,
  Sundbyberg), Uppsala, Västra Götaland (Göteborg), Skåne (Malmö), Örebro, Västmanland (Västerås), Östergötland
  (Norrköping, Linköping). National news that affects everyone comes first.
- Big news too, not only services: the day's important Swedish political, economic and sports news (Riksdag and
  government decisions, the economy and prices, the national teams), reported neutrally; a rare, very important world
  event gets a post (`"category": "world"`).
- If there is not enough real news, use another practical guide or opportunity. Never fill a slot with weak news.
  More than 6 stories is allowed when the day needs it.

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
- **`caption` / `kmr.caption` (Instagram):** the key facts in 3–5 short paragraphs: what it is, who it affects, the date,
  what to do. About 500–700 characters per dialect; the whole caption must stay under Instagram's 2200 characters,
  publish.py stops if it is longer. Emoji and dot on their own line. Hashtags only at the end of `kmr.caption`.
- **`telegram` / `kmr.telegram` (Telegram):** the full story: everything in the caption plus the background, every
  condition and step, deadlines, where to get help. Up to about 1800 characters per dialect. No hashtags.
- publish.py adds, in each half, «📲 وردەکاریی زیاتر لە کەناڵی تێلێگرامەکەماندایە: t.me/kurdemalan_se» /
  «📲 Hûrguliyên zêdetir…» (config.json editions.se), «سەرچاوە:» with the link, «Çavkanî:», and «وێنە:» once. Do not
  write these yourself.
- **Hashtags: a mix of Sorani, Kurmanji and Swedish.** At most 5, at the end of `kmr.caption`, in this order:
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
publish.py posts each post as one image on @kurdemalan.se in posts.json order and pushes publish-log.json. If it fails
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
A short summary: run letter, the Instagram links and the Telegram links, for each story its category, region and source, stories skipped and
why, and any errors or warnings.
