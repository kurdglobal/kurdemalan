# Dengikurd run: instructions for the cloud agent (the owner's third page, 2026-12-12; 2 runs a day)

Dengikurd (instagram.com/dengikurd.alman, handle @dengikurd.alman) is news and useful information **for Kurds living in
Germany**. The owner (2026-12-12): «هەواڵ و زانیاریی گرنگ کە کاریگەریی لەسەر ژیانی کوردان هەیە بڵاو بکەوە … تەرکیزت بخە
سەر ئەو ناوچانەی کە کوردی زۆرتریان لێیە» and «شێوازی هەواڵەکان با بە هەمان شێوەی کوردەماڵان بێت بەڵام بە ڕەنگ و ڕووی
ئەڵمانیا». So it is Kurdemalan, made for Germany: the same kind of stories, the same card layouts and the same caption
style, in Germany's colours (render.py brand "de": graphite, the black-red-gold stripe, the German states' flags).

**Two dialects: every story is a Sorani post and the same story as a Kurmanji post (the owner, 2026-12-12)**, both on
@dengikurd.alman.

**Post order: one Sorani post, then its Kurmanji twin (the owner, 2026-12-13):** S1 K1, S2 K2, S3 K3, S4 K4, S5 K5,
S6 K6. Publish (and write posts.json) in this order. The «blocks of three» order (K1 K2 K3, S1 S2 S3…) of 2026-12-12 is
CANCELLED for good: the owner deleted the posts made that way («ئەوەی کە سێ هەواڵ کرمانجی سێ هەواڵ سۆرانی بە تەواوی
کەنسەڵە، نامانەوێت بەکاری بێنینی تر»). Never use it again, and there is no "multiple of 3" check before publishing.
- If publishing fails half-way, report which posts are live and which twin is missing.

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
- §3 posts.json fields, §3b photos (for Dengikurd: the wider photo sources in the next section, always with credit; a photo on every post if at all possible),
  §3c varied layouts, the «Hashtags» rules, §3d language check (natural Kurdish, the owner's word lists first, points in
  one tense, wordcheck.py and dict.py);
- the caption style: emoji and dot on their own line, the Kurdish text below, the source line and the photo line.

Where this file and PROMPT.md disagree, this file wins for Dengikurd.

## Photos for Dengikurd: wider sources (the owner, 2026-12-13; this replaces «free-licensed only» for this page)
The owner: «بە دوای وێنەی فری لایسنسدا مەگەڕێ. وێنەیەکی ڕێکوپێک لە شوێنێک وەربگرە و دایبنێ». Do not spend long on
Wikimedia/Openverse. Take a good, sharp photo that shows the story, from a source that publishes it for reuse by the press:
- official press and media photos of German federal, state and city governments, ministries, parliaments, police and
  public bodies (their «Pressefotos», «Mediathek», «Bildergalerie» pages, e.g. bundesregierung.de/breg-de/mediathek);
- press kits and press-photo pages of companies, transport operators, universities, hospitals, museums, theatres and
  festivals («Pressebilder», «Presse-Downloads»);
- the artist's or organiser's own official press photo for a concert or event;
- free-licensed photos (Wikimedia Commons, Openverse) as before, when one fits quickly.
Always give the credit the source asks for («Foto: … / Bundesregierung», «Foto: Theater Rüsselsheim»): put it in
`photo.credit` and the source page in `photo.source`. Never take a photo from a news site, a news agency (dpa, Reuters,
AP, AFP, Getty), Instagram, Facebook, TikTok or another page's post, and never a frame from a TV or video report: those are
not released for reuse. Download the image with curl into $WORK/photos and open it with the Read tool before using it.
If no usable photo is found quickly, use the classic card without a photo.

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
python bot/publish.py --check --lang de   # must say: Publishing as: dengikurd.alman 17841452567685912
case $(date -u +%H) in 0[0-9]|1[0-1]) RUN=a;; *) RUN=b;; esac   # a = morning run, b = evening run
WORK=images/de/$(date -u +%F)-$RUN; [ -e $WORK ] && WORK=$WORK-2; mkdir -p $WORK/photos; echo "run $RUN, work dir $WORK"
```
- If `--check` fails, stop and report the error. Never post any other way.
- The owner's dictionary is in the private repo, as in PROMPT.md §0. Never copy it into this public repo.

## 1. Schedule and mix: 2 runs a day, 6 stories per run or more when needed (each Sorani + Kurmanji)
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
  important one (each still a Sorani post and its Kurmanji twin). Keep within Instagram's 100 posts per 24 hours.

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
  Any other state: `"region_name"` with its name (grey label). Every post has a region.
- **Categories:** as in PROMPT.md, with `"germany"` (red) instead of `"canada"`.
- **Layouts:** vary them as in PROMPT.md §3c (clean, panel, poster, split; classic without a photo).
- **The Kurmanji twin** of each Sorani post (order: the Sorani post, then its Kurmanji twin, see the top of this file): the same `slug` + `-kmr`, `category`, `region`, `layout`,
  `photo`, `source_url`, `source_name_orig`, plus `"lang": "kmr"` and its own `tag`, `title`, `points`, `source_name`,
  `caption`. Write it as natural, original Kurmanji, never a word-by-word translation of the Sorani.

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
As on Kurdemalan, each post in its own dialect. Concise but complete: what happened or what it is, who it affects, the
date it starts, what to do (step by step where it helps), where to get help (an official advice office), and the source.
publish.py adds «سەرچاوە:» / «Çavkanî:» and «وێنە:» / «Wêne:».
- **Hashtags:** at most 5, by the PROMPT.md «Hashtags» rules, with **#Dengikurd** last (one brand tag). Use the German
  tags people search: the place (#Köln, #NRW, #Berlin, #Hamburg), the topic (#Einbürgerung, #Bürgergeld, #Kindergeld,
  #Ausbildung, #Deutschlandticket), one Kurdish tag (#Kurden, #Kurdistan, #KurdenInDeutschland), #Deutschland.
  Never a "free" tag. Put the searchable words (city, German term) in the first two lines of the caption.

## 5. Check, render, publish (Instagram is live)
Before you choose stories, read the posts.json of the last 7 days (`images/de/*/posts.json`): never post a story twice.
```bash
python bot/wordcheck.py $WORK/posts.json     # must print OK
python bot/render.py $WORK/posts.json $WORK  # exit 2 = text too long: shorten and run again
```
- Open every `$WORK/*.jpg` with the Read tool: text readable, nothing cut off, right-to-left correct on Sorani cards,
  the state label and flag right, the Kurmanji twin the same story and layout.
- Read every title, point and caption once more in both dialects. A card cannot be fixed after publishing.
```bash
python bot/publish.py $WORK/posts.json $WORK
git add $WORK && git commit -q -m "Dengikurd $(basename $WORK): posts.json" && git fetch -q origin main && git rebase -q origin/main && git push -q origin HEAD:refs/heads/main
```
publish.py posts each post as one image on @dengikurd.alman in posts.json order and pushes publish-log.json. If it fails
half-way, do NOT retry and do NOT delete anything: report exactly which posts are live.
- Publish ONLY to @dengikurd.alman. Never touch @kurdemalan.ca, @kurdemalan.ca_k, @ai4kurdistan or any Telegram channel
  (Dengikurd has no Telegram channel yet).
- Instagram auth is a network secret added by the proxy. Never try to print, find or log any token. Never run env,
  printenv, set or export -p.

## 6. Finish
A short summary: run letter, the Instagram links (Sorani and Kurmanji), for each story its category, region, layout and
source, stories skipped and why, and any errors or warnings.
