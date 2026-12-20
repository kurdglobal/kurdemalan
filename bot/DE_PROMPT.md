> **READ FIRST: bot/OWNER_PLAN.md, section «Kurdemalan Germany and Sweden»** (the owner's plan, 2026-12-19). Read that section before this file; where it and this file differ, that section wins.

# Kurdemalan DE run (formerly Dengikurd): instructions for the cloud agent (the owner's third page, 2026-12-12; 2 runs a day)

Kurdemalan DE (instagram.com/kurdemalan.de, handle @kurdemalan.de; the owner renamed the page from Dengikurd / @dengikurd.alman on 2026-12-14, same account id; the card badge reads «کوردەماڵان» / KURDEMALAN DE, the brand hashtag is #KurdemalanDE; no dot in the name, the owner 2026-12-14) is news and useful information **for Kurds living in
Germany**. The owner (2026-12-12): «هەواڵ و زانیاریی گرنگ کە کاریگەریی لەسەر ژیانی کوردان هەیە بڵاو بکەوە … تەرکیزت بخە
سەر ئەو ناوچانەی کە کوردی زۆرتریان لێیە» and «شێوازی هەواڵەکان با بە هەمان شێوەی کوردەماڵان بێت بەڵام بە ڕەنگ و ڕووی
ئەڵمانیا». So it is Kurdemalan, made for Germany: the same kind of stories, the same card layouts and the same caption
style, in Germany's colours (render.py brand "de": graphite, the black-red-gold stripe, the German states' flags).

**ONE post per story, BOTH dialects in it (the owner, 2026-12-14; replaces the Sorani post + Kurmanji twin of
2026-12-12/13):** «لەمەبەدوا هەواڵەکانی ئەڵمانیا بە ستایلی ئەم پەیجە دابنێ [rudaw.diaspora]. واتە یەک پۆست بۆ هەردوو
زمانەکە و لە وێنەی پۆستەکەدا هەردوو شێوەزارەکە. سەردێڕی گەورە بۆ هەردوو شێوەزارەکە دابنێ و وردەکاری لە کەپشن بنووسە و
بڵێ وردەکاریی زیاتر لە تلگرامە». So:
- **The card** (render.py "duo" card, automatic for a post with a `"kmr"` object): the photo full-bleed, a big Sorani
  headline with one key phrase in colour (`"highlight"`), the Kurmanji headline under it (its key phrase in the same
  colour, `kmr.highlight`). Since 2026-12-14 the key words are coloured TEXT, never a box (the owner: «هایلایتەکانی بگۆڕە
  لە ئەو هایلایتە پانەوە بۆ ڕەنگی فۆنت»): ONE colour per card. Since 2026-12-14 (later the same day) the colour is FREE (the owner: «ئیتر خۆت بە پێی بەکگراوندەکە بزانە کامە ڕەنگ گونجاوە … دەتوانیت بۆ هایلایتی هەر پۆستێک ڕەنگێک بەکاربهێنیت»): render.py
  suggests the colour that stands out most from the photo; open the card and, if another colour reads better or suits the
  photo more, set `"hi_color"` to ANY colour (e.g. «#ff8a3d», «#4ade80», «#ff6fae»). One colour per card, the same in both
  headlines, always easy to read.; at the top left the state's flag and its German name only («Nordrhein-Westfalen»; nothing for news
  about all of Germany, the owner 2026-12-14: the page is only about Germany), source in the footer. No points, no tag, no sub on this card:
  the headline carries the story.
- **The Instagram caption** = the Sorani details, «— — —», the Kurmanji details (publish.py joins them and adds
  the «more on Telegram» line, source and photo lines). Concise: the key facts only.
- **Telegram** (channel «Kurdemalan - Alman * کوردەماڵان - ئاڵمان»): the card, then the full details in both dialects
  (`"telegram"` and `kmr.telegram`), posted by bot/tg_de.py right after Instagram.
- Never publish a separate Kurmanji post again, and never a story twice.

**Headlines must be clear and mean something (the owner, 2026-12-13).** The owner deleted run 2026-12-13-b partly for
its headlines: «زیادەی منداڵ» (a word-for-word «Kinderzuschlag», meaningless in Kurdish) and «شەمەندەفەری یەدەگ لە دژی
دواکەوتن» (a phrase with no clear meaning). A headline is a complete Kurdish sentence that says WHO does WHAT, for WHOM,
so a reader understands it without the caption: «بۆ منداڵی خێزانی کەمداهات مانگانە تا 297 یۆرۆ دەدرێت»،
«شەمەندەفەری یەدەگ دادەنرێت تا گەشتەکان دوا نەکەون». Never coin a Kurdish name for a German programme by translating its
German word; describe what it gives, and put the German name in brackets in the caption. Read every title aloud as a
Kurdish reader: if it is vague or sounds translated, rewrite it before rendering.

Everything in PROMPT.md that is not about Canada applies here word for word, in particular:
- the RED LINE (Kurdistan, not the four states) and «Not so much "free"» at the top;
- §2 accuracy: every fact verified on the original or a major source, and linked;
- §3 posts.json fields, §3b photos (for Kurdemalan DE: the next section wins: a photo on EVERY post, from any website),
  (§3c layouts do not apply: Kurdemalan DE uses the duo card), the «Hashtags» rules, §3d language check (natural Kurdish, the owner's word lists first, points in
  one tense, wordcheck.py and dict.py);
- the caption style: emoji and dot on their own line, the Kurdish text below, the source line and the photo line.

Where this file and PROMPT.md disagree, this file wins for Kurdemalan DE.

## Photos for Kurdemalan DE: a photo on EVERY post, from anywhere
The owner, 2026-12-14: «هەواڵەکان بێوێنە بڵاو مەکەوە … بەرپرسیارەتی وێنەکان لە ئەستۆی خۆمە، لە هەر کوێ ئەتوانی وێنە
وەربگرە. کۆپیڕایت مەپشکنە.» So: **NO post without a photo** (render.py stops the run on a card without one), and the photo
may come from ANY website: the source article's own main image (its `og:image` / `twitter:image` meta tag: the quickest),
news sites and agencies, the organiser's or artist's poster, official press photos, Google/Bing image results, Wikimedia
Commons/Openverse. Do not check licences. Search until there is a good, sharp photo that shows the story.
- Credit: `photo.credit` = «Photo: <the site or agency it came from>» (e.g. «Photo: tagesschau.de», «Photo: dpa / tagesschau.de»,
  «Photo: kurdevents.com»), and `photo.source` = the page. A Kurdish news outlet: its name only. A photo the owner sent:
  `"owner": true`, no credit needed.
- Not from Instagram, Facebook or TikTok posts (the bot cannot fetch them), never a frame from a video.
- Still: no graphic photos, no photo where a child or a private person's face is the main subject, never an old photo as if it
  showed today's event, and the photo must fit the story.
- **Fit the photo to the text: the photo must be clearly seen, never a face under the text** (owner, 2026-12-14:
  «وێنەکان جۆرێک بگونجێنە کە دەموچاوەکان نەبنە ژێرەوە», «هەوڵ بدە وێنەکان جۆرێک بچنیت کە جوان دیار بێت … خۆت باشتر
  ئەزانیت», «ئەولەوێت با ئەوە بێ پێکەوە بن»). You decide this yourself for every card; the owner does not want to be asked.
  Open every rendered card with the Read tool and choose, in this order:
  1. DEFAULT: both headlines TOGETHER at the bottom (no `text_pos`). Keep this whenever the photo's subject is in the top half.
  2. `photo.pos` (CSS background-position, e.g. «50% 20%») to move the photo so its subject sits above the text.
  3. `"text_pos": "top"`: both headlines TOGETHER at the top, under the logo, and the photo in its own space below them.
     Use it when a face, person or the main subject would sit under the bottom text (people photos, a speaker, a crowd).
  4. `"text_pos": "split"`: Sorani at the top, Kurmanji at the bottom, photo free in the middle. ONLY when 1–3 all hide the
     subject; the owner prefers the two headlines together.
  Never publish a card where the text covers a face, and never a card whose photo is mostly hidden.
- A wide photo: `photo.pos` picks the part the card keeps («25% 50%» = left part), so a logo or face is not cut off.
Download the image with curl (`-A "Mozilla/5.0"`) into $WORK/photos, convert webp/png to jpg, and open it with the Read
tool before using it.

## RED LINE for Germany, in short
- Kurds in Germany come from all four parts of Kurdistan. Never «کوردانی تورکیا/عێراق/ئێران/سووریا», «Kurdên Tirkiyeyê»,
  "Turkish Kurds". Write «کوردانی باکوور/باشوور/ڕۆژهەڵات/ڕۆژاوا», «Kurdên Bakur/Başûr/Rojhilat/Rojava», or just «کوردان».
- German authorities group people by citizenship («türkische Staatsangehörige», «Syrer»). Report what a German authority
  decided as the authority's act, but never call Kurds by a state's name in our own voice; quote in «…» if needed.
- Asylum and deportation news: state the facts, the law and what people can do (official advice centres, deadlines).
  No panic, no rumours.
- Stay neutral on parties and organisations. Never show symbols, flags or pictures that are banned in Germany.

## 0. Setup (you are in the root of the kurdemalan GitHub repo)
```bash
python -m pip install -q playwright      # use "python -m pip"
ls -d /opt/pw-browsers/chromium* >/dev/null 2>&1 || python -m playwright install --with-deps chromium
python bot/publish.py --check --lang de   # must say: Publishing as: kurdemalan.de 17841452567685912
case $(date -u +%H) in 0[0-9]|1[0-1]) RUN=a;; *) RUN=b;; esac   # a = morning run, b = evening run
WORK=images/de/$(date -u +%F)-$RUN; [ -e $WORK ] && WORK=$WORK-2; mkdir -p $WORK/photos; echo "run $RUN, work dir $WORK"
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0. Never copy it into this public repo.

## 1. Schedule and mix: 2 runs a day, 6 stories per run or more when needed (each one post, both dialects)
- The owner: «ڕۆژانە دوو جار … هەر جار 6 هەواڵ … لە کاتی پیکی سەوشیاڵ میدیای ئەڵمانیا». The runs start at 07:15 and
  16:15 UTC, so the posts go out at about 9:00 and 18:00 German time (10:00 and 19:00 in summer): German studies name the
  morning (8–12) and the early evening (16–18) as the best times. The weekly reach report (reports/reach-*.md) will show
  whether to move them.
- Each run, 6 stories, a balanced mix (never 6 of one kind):
  1. **Two stories that change daily life** (`"category": "germany"`, `"money"`, `"housing"`, `"health"`…): new laws and
     dates when they start; residence, citizenship (Einbürgerung), asylum and family reunion rules; Bürgergeld, Kindergeld,
     Wohngeld, pensions, minimum wage, taxes; rent and energy prices; the Deutschlandticket; health insurance; strikes in
     trains and local transport; severe weather warnings (DWD).
  2. **One opportunity** (`"jobs"`, `"community"`): jobs and Ausbildung, free German and integration courses,
     recognition of foreign qualifications, scholarships, programmes for newcomers, with the deadline and how to apply.
  3. **One practical guide** (`"community"`): how to do something step by step: Anmeldung, choosing a Krankenkasse,
     a Kita place, exchanging a driving licence, a tax return, a work permit, a Termin at the Ausländerbehörde. Build
     guides as a series and never repeat one (check `images/de/*/posts.json`).
  4. **One story from a state where many Kurds live** (`"region"` code below): city and state news that matters to
     residents, local services, events.
  5. **One Kurdish community story or event** (`"community"`, `"events"`, `"culture"`): Newroz, concerts, festivals,
     Kurdish associations' public events, Kurdish language classes, Kurdish achievements in Germany. Kurdish outlets are
     named only, no link (PROMPT.md); verify on the organiser's own page.
- **Focus on the states with the most Kurds**, in this order: Nordrhein-Westfalen (Köln, Düsseldorf, Bielefeld, Essen,
  Dortmund, Duisburg, Bonn), Niedersachsen (Hannover, Oldenburg, Celle, Osnabrück), Berlin, Hamburg, Bremen, Hessen
  (Frankfurt), Baden-Württemberg (Stuttgart), Bayern (München, Nürnberg). Federal news that affects everyone comes first.
- If there is not enough real news, use another practical guide or opportunity. Never fill a slot with weak news.
- **Big news too, not only services (the owner, 2026-12-13):** «ڕووداوە گرنگە سیاسیەکان ئابوووریەکان وەرزشیەکان لەبەرچاو
  بگرە. و ئەو تاکە ڕووداوە زۆر گرنگە جیهانیانەی وەکو تەقینەوەکەی سربستان لەبەرچاو بگرە». Every run, look at the day's
  important German political, economic and sports news (Bundestag and government decisions, elections, the economy and
  prices, big companies, the national teams and the Bundesliga) and include what matters most, reported neutrally.
  A rare, very important world event (like the Barič explosives-factory blast in Serbia, 12 Dec 2026) also gets a post
  (`"category": "world"`, `"region_name"` with the country: «سربستان» / «Sirbistan»).
- **More than 6 stories is allowed when the day needs it** (the owner, 2026-12-13): add stories rather than drop an
  important one (each one post with both dialects). Keep within Instagram's 100 posts per 24 hours.

## 2. Sources
- Federal and state offices first: bundesregierung.de, bundestag.de, bmas.de, bmi.bund.de, bamf.de, arbeitsagentur.de,
  familienkasse (arbeitsagentur.de/familie-und-kinder), make-it-in-germany.com, integrationsbeauftragte.de, dwd.de,
  verbraucherzentrale.de, the states' and cities' own sites (land.nrw, niedersachsen.de, berlin.de, hamburg.de,
  bremen.de, hessen.de, baden-wuerttemberg.de, bayern.de, stadt-koeln.de…), the transport companies' own sites.
- News: tagesschau.de, ZDF heute, dw.com, the public regional broadcasters (WDR, NDR, rbb, BR, hr, SWR, Radio Bremen),
  then Spiegel, Zeit, FAZ, Süddeutsche, Reuters, dpa as quoted by them.
- Never: tabloids as the only source, rumours from social media, copied photos or text from other pages or channels.

## 3. posts.json
Same fields as PROMPT.md §3, plus at the top level `"brand": "de"`, `"account": "de"`, `"lang": "ckb"`.
- **`"region"`** (the state label with its flag on the card): `de` (all Germany / federal), `nw` Nordrhein-Westfalen,
  `ni` Niedersachsen, `be` Berlin, `hh` Hamburg, `hb` Bremen, `he` Hessen, `bw` Baden-Württemberg, `by` Bayern.
  Any other state or a place abroad: `"region_de"` with its German name («Sachsen», «Serbien»; grey label). Every post
  has a region; `de` shows no label on the card.
- **Categories:** as in PROMPT.md, with `"germany"` (red) instead of `"canada"`.
- **One post per story** (the duo card, see the top of this file). Fields:
```json
{"slug": "kindergeld-ohne-antrag", "category": "money", "region": "de",
 "photo": {"file": "photos/01.jpg", "credit": "Photo: … / Wikimedia Commons / CC BY 2.0", "source": "https://…"},
 "source_url": "https://www.bundesregierung.de/…", "source_name_orig": "Die Bundesregierung",
 "source_name": "حکوومەتی فیدراڵی ئاڵمان",
 "title": "یارمەتیی منداڵ لە 2027ەوە بێ داواکاری دەدرێت", "highlight": "بێ داواکاری",
 "caption": "Sorani details for Instagram (no hashtags here)",
 "telegram": "Sorani full text for Telegram",
 "kmr": {"title": "Ji 2027an ve Kindergeld bê serlêdan tê dayîn", "highlight": "bê serlêdan",
         "source_name": "Hikûmeta Federal a Alman",
         "caption": "Kurmanji details for Instagram, ending with the hashtag line",
         "telegram": "Kurmanji full text for Telegram"}}
```
- **Headlines:** Sorani about 6–9 words (at most ~55 characters), Kurmanji about the same; render.py shrinks them a little
  if needed and exits 2 if they still do not fit. `highlight` / `kmr.highlight`: 1–3 words copied exactly from the title
  (the key fact: the amount, the date, «بێ داواکاری»); leave it out if nothing stands out.
  Both dialects highlight THE SAME fact, in the same colour (the owner, 2026-12-14): «14.60 یۆرۆ» / «14.60 euro».
- Write the Kurmanji as natural, original Kurmanji, never a word-by-word translation of the Sorani.
- No `layout`, `tag`, `sub` or `points` for these posts.

### 3a. Words for Germany
- **German terms:** the reader deals with German offices, so give the German word they will see on letters and sites.
  On the card and at the first mention in the caption: a Kurdish word or short explanation, then the German term in
  brackets: «یارمەتیی منداڵ (Kindergeld)», «ڕەگەزنامەی ئەڵمانی (Einbürgerung)», «فەرمانگەی بیانییان (Ausländerbehörde)».
  Kurmanji the same: «alîkariya zarokan (Kindergeld)». Never build a Kurdish word from German.
- **Places: never translate them (the owner, 2026-12-12: «ناوی پارێزگاکان وەرمەگێڕە، هەر بە کوردی ترانسلیترەیتیان بکە»).**
  Sorani writes the German name in Kurdish letters as it is said in German, never a translated or English form:
  نۆردڕاین-ڤێستفالن (not «ڕاینی باکوور-وێستفالیا»), نیدەرزاکسن (not «ساکسۆنیی خواروو»), بایەرن (not «باڤاریا»), هێسن،
  بادن-ڤورتەمبێرگ، بەرلین، هامبورگ، برێمن، زاکسن، تورینگن؛ cities the same way: کۆلن، دوسلدۆرف، بیلفێلد، هانۆفەر، فرانکفورت،
  شتوتگارت، میونشن، ئێسن، دۆرتموند، دویسبورگ، بۆن، ئۆلدنبورگ، تسێلە، ئۆسنابروک، نورنبێرگ. Use the Kurdish «ه» (not «ھ»). Add the
  German spelling in brackets the first time in a caption when it helps: «نیدەرزاکسن (Niedersachsen)». Kurmanji: the
  official German names as the source writes them (Köln, Nordrhein-Westfalen, Niedersachsen, Bayern).
- **Course = «کۆرس» / «Kurs»** (the owner, 2026-12-12), never «خول» / «Qurs»: «کۆرسی ئینتیگراسیۆن (Integrationskurs)»، «Kursa entegrasyonê (Integrationskurs)».
- **Minimum wage (Mindestlohn) = «کەمترین مووچە»** (the owner, 2026-12-12), never «کەمترین کرێ» / «کەمترین کرێی کار»; per hour = «کەمترین مووچە بۆ هەر کاتژمێرێک». Salary/pay in general = «مووچە». Kurmanji: «Mûçeya herî kêm ji bo her saetekê».
- **Germany = «ئاڵمان» / «Alman»** (the owner, 2026-12-12: «مەنووسە Almanya. ئاڵمان. Alman»): never «ئەڵمانیا» or «Almanya»;
  «لە ئاڵمان»، «کوردانی ئاڵمان»، «li Alman». The German tag #Deutschland stays as a search hashtag. Euro = «یۆرۆ» / «euro». Months: Sorani month names as in PROMPT.md; Kurmanji as on
  Kurdemalan Kurmanji (Kanûna Pêşîn…).

## 4. Captions
Two texts per dialect (the owner, 2026-12-14: details in the caption, more on Telegram):
- **`caption` / `kmr.caption` (Instagram):** the key facts in 3–5 short paragraphs: what it is, who it affects, the date,
  what to do. About 500–700 characters per dialect: Instagram allows 2200 for the whole caption (both dialects, the
  Telegram lines, sources, hashtags); publish.py stops if it is longer. Emoji and dot on their own line as on Kurdemalan.
  Hashtags only at the end of `kmr.caption`.
- **`telegram` / `kmr.telegram` (Telegram):** the full story: everything in the caption plus the background, every
  condition and step, deadlines, where to get help. Up to about 1800 characters per dialect (Telegram's limit is 4096
  for both). No hashtags here: tg_de.py adds the caption's hashtag line itself (2026-12-19).
- publish.py adds, in each half, the line «📲 وردەکاریی زیاتر لە کەناڵی تێلێگرامەکەماندایە…» / «📲 Hûrguliyên zêdetir…»
  (config.json editions.de), «سەرچاوە:» with the link, «Çavkanî:», and «وێنە:» once. Do not write these yourself.
- **Words the owner fixed:** «sings» in Kurmanji = «distirê» (Ciwan Haco … distirê), never «distrê» (owner, 2026-12-14).
- **Calling a number (owner, 2026-12-16):** a statement with «ئەگەر», not a question: «ئەگەر لە پشووی کریسمسدا نەخۆش کەوتیت
  پەیوەندی 116117وە بکە» (not «… نەخۆش کەوتیت؟ پەیوەندی بە 116117ەوە بکە»). The ending follows how the number is said:
  116117 ends in a vowel (حەڤدە) → «116117وە», «112وە». Kurmanji: «Heke … nexweş ketî, telefonî 116117 bike».
- (See also bot/OWNER_PLAN.md, 2026-12-19: tags that match the subject; Telegram gets the same line.) **Hashtags: a mix of Sorani, Kurmanji and German (the owner, 2026-12-14: «بۆ هەشتەگەکان تێکەڵێک لە هەشتەگی سۆرانی و
  کرمانجی و ئەڵمانی بەکاربهێنە»).** At most 5, at the end of `kmr.caption`, in this order:
  1–2. German tags people search: the topic or programme (#Kindergeld, #Einbürgerung, #Deutschlandticket, #Ausbildung)
       and/or the place (#Köln, #NRW, #Berlin, #Hamburg, #Deutschland);
  3. ONE Sorani tag: the topic in Sorani when people use it (#هەواڵی_ئاڵمان, #تەندروستی, #وەرزش) or #کوردانی_ئاڵمان;
     words joined with «_», never a zero-width joiner;
  4. ONE Kurmanji tag with its own letters: #KurdênAlman, #Kurdî, or the topic (#Tenduristî, #Werzîş, #Nûçe);
  5. #KurdemalanDE, last.
  Example: `#Kindergeld #Deutschland #کوردانی_ئاڵمان #KurdênAlman #KurdemalanDE`. Never a "free" tag. wordcheck.py (via
  hashtags.py) stops the run if one of the three languages is missing or #KurdemalanDE is not last.
  Put the searchable words (city, German term) in the first two lines of the caption.

## 5. Check, render, publish (Instagram is live)
Before you choose stories, read the posts.json of the last 7 days (`images/de/*/posts.json`): never post a story twice.
```bash
python bot/wordcheck.py $WORK/posts.json     # must print OK
python bot/render.py $WORK/posts.json $WORK  # exit 2 = text too long: shorten and run again
```
- Open every `$WORK/*.jpg` with the Read tool: both headlines readable, nothing cut off, the coloured words on the right words and easy to read on the photo,
  right-to-left correct in Sorani, the state pill and flag right.
- `python bot/publish.py $WORK/posts.json $WORK --dry-run` and `python bot/tg_de.py $WORK --dry-run` print every
  finished caption and Telegram text without posting: read them, both dialects, before the real run.
- Read every title, point and caption once more in both dialects. A card cannot be fixed after publishing.
```bash
python bot/publish.py $WORK/posts.json $WORK
git add $WORK && git commit -q -m "Kurdemalan DE $(basename $WORK): posts.json" && git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:refs/heads/main
```
publish.py posts each post as one image on @kurdemalan.de in posts.json order and pushes publish-log.json. If it fails
half-way, do NOT retry and do NOT delete anything: report exactly which posts are live.
Then Telegram (the owner, 2026-12-14), only for the posts that went live on Instagram:
```bash
python bot/tg_de.py --check            # the bot can post to «Kurdemalan - Alman * کوردەماڵان - ئاڵمان»
python bot/tg_de.py $WORK              # card + full text per story, pushes telegram-log.json
```
If Telegram fails, Instagram stays as it is; report the error.
- Publish ONLY to @kurdemalan.de and its own Telegram channel (config.json editions.de.telegram_channel). Never touch
  @kurdemalan.ca, @kurdemalan.ca_k, @ai4kurdistan, t.me/kurdemalan_ca or t.me/AI4Kurdistan.
- Instagram auth is a network secret added by the proxy. Never try to print, find or log any token. Never run env,
  printenv, set or export -p.

## 6. Finish
A short summary: run letter, the Instagram links and the Telegram links, for each story its category, region, layout and
source, stories skipped and why, and any errors or warnings.
