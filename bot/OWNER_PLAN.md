# The owner's plan for every page (Kourosh, 2026-12-19)

Every run reads ITS OWN section of this file first, before its prompt file:

| run | prompt file | read this section |
|---|---|---|
| Kurdemalan Canada (@kurdemalan.ca, @kurdemalan.ca_k, t.me/kurdemalan_ca) | bot/PROMPT.md | **Kurdemalan Canada** |
| Kurdemalan Germany (@kurdemalan.de) | bot/DE_PROMPT.md | **Kurdemalan Germany and Sweden** |
| Kurdemalan Sweden (@kurdemalan.se) | bot/SE_PROMPT.md | **Kurdemalan Germany and Sweden** |
| AI4Kurdistan (@ai4kurdistan, t.me/AI4Kurdistan) | bot/AI4K_PROMPT.md | **AI4Kurdistan** |

**Where your section and your prompt file differ, your section wins.** Everything in the prompt file that this section
does not change still applies word for word (accuracy, the red line on Kurdistan, language checks, photos, cards,
publishing, Telegram, the log). Read only your own section; the other sections are for the other pages.

The hashtag rules are written into each section, because each page has its own languages. Common to all pages: hashtags
are for being FOUND in search, so every tag must match THIS post's subject and be a tag people really search or follow;
at most 5 on Instagram (Instagram's limit; publish.py refuses more); the page's own brand tag always last; never a
"free" tag; the same hashtag line now also goes on Telegram (see «Telegram» in each section). `bot/hashtags.py`
(run by `bot/wordcheck.py`) checks the rules; `python bot/hashtags.py tg $WORK/posts.json` prints the Telegram lines.
Before choosing tags, read the newest `reports/reach-*.md` ("Average reach by hashtag") and prefer the tags and topics
that reached most people; drop tags that keep reaching nobody.

---

## Kurdemalan Canada (@kurdemalan.ca, @kurdemalan.ca_k, t.me/kurdemalan_ca)

(@kurdemalan.ca_k stays stopped, as in PROMPT.md: its Kurmanji text lives in the two-dialect posts and on Telegram.)

### What a run posts (replaces "the owner's plan", "a balanced mix" and the per-run minimums in PROMPT.md)
Still 6 two-dialect posts per run, 4 runs a day. The run letters (a–d) keep their times, but no longer decide the
province: every run follows the mix below.
1. **Serious news first.** Choose the most important stories of the day before anything else: decisions, laws and
   budgets, the economy, prices and housing, health systems, safety and emergencies, immigration rules, court rulings,
   major social events. Services, events and soft stories only fill what is left, and only when they really help people.
2. **About 60% of every run is important British Columbia news: 4 of the 6 posts (never fewer than 3).** Metro
   Vancouver, the Fraser Valley, Victoria and Vancouver Island, the Okanagan, the North. B.C. government (news.gov.bc.ca),
   the cities, B.C. health, housing, transit, jobs, schools, weather emergencies. These 4 are B.C. news, not B.C.
   events or places. A B.C. service or opportunity counts when it is new and important (a new benefit, a deadline).
3. **Ontario, Quebec and the other provinces: only for very serious news** (a major emergency, a big strike or
   disaster, a province-wide law that changes daily life, something the whole country talks about). No more Ontario- or
   Quebec-only events, places, services or soft news, also in runs a and c.
4. **Important Canada-wide news is still covered, once:** a federal decision, budget, interest rate, immigration or
   citizenship rule, national benefit or tax, a national emergency or strike gets one post in the first run that sees it.
   Check today's and yesterday's `images/*/posts.json` so it is posted only once.
5. **Serious global news is welcome:** wars and peace talks, big world economic shocks, major disasters, world health
   news (WHO, big medical breakthroughs), when it matters to people in Canada. Kurdistan stays out, as in PROMPT.md
   (stories about the Kurdish community in Canada are still welcome).
6. **AI and work: at least 1 post EVERY run** (slug `ai-jobs-<topic>`, category `jobs`, `"region": "ca"`, or `"bc"`
   when it is a B.C. story). How AI is changing the job market and the economy in the world and in Canada, and what people
   should do to keep up. Current, concrete and practical:
   - start from something new in the last 1–3 days: a layoff or hiring change because of AI, a new study or official
     data (Statistics Canada, the Bank of Canada, OECD, IMF, World Economic Forum, ILO, a university), a company or
     government plan, a new free training programme, a new tool that changes a kind of work;
   - say what happened, which jobs and sectors it touches, and **what a reader can do now**: a skill to learn, a free
     course (with the link and the cost), a certificate, how to use the tool at work, where to get help (WorkBC,
     Employment Ontario, the federal job bank, libraries);
   - **follow the story day by day without repeating it.** Before writing, read every `ai-jobs-*` post of the last
     7 days (`grep -l '"ai-jobs-' images/*/posts.json`). Never repeat a fact, a study or an angle already posted; build
     on it ("last week we wrote … ; now …") and move to a new sector, a new skill or a new development. If the day has
     no new development, write the next practical step (a skill, a course, a tool) for a sector not yet covered;
   - report only what the source says; say clearly what is a forecast and what is measured data.
   This post counts inside the 6. When it is a B.C. story it also counts toward the B.C. 60%.
7. **Recreation and places: at most 1 post every 2 days, across ALL runs** (was "at least 1 per run"). Events to go to,
   places to visit, trails, rinks, festivals, things to do on the weekend. Before you write one, look at every Canada
   `posts.json` of the last 48 hours (`images/*/posts.json` and today's other runs): if any post there has the slug
   prefix `rec-` or the category `events`, post NO recreation this run. When you do post one, give it the slug prefix
   `rec-` and the category `events` (or `travel` for a place), and prefer B.C. and a Thursday–Saturday run.
8. **Health and AI news:** a daily health post and a daily AI post are no longer separate musts: health goes in when it
   is serious news (point 1 or 5), and the AI-and-work post (point 6) is the daily AI post. Another AI story only when it
   is really important.
9. The rest of the 6: the next most serious stories, B.C. first.

So a normal run is: 4 B.C. news posts (one of them may be the AI-and-work post when it is a B.C. story), 1 AI-and-work
post, and 1 slot for Canada-wide, serious global, or very serious Ontario/Quebec news. Never fill a slot with weak
news; use another serious B.C. story instead.

### Hashtags (Kurdish and English)
At the end of `kmr.caption`, at most 5, in this order (hashtags.py stops the run if a language is missing or the brand
is not last):
1–2. **English** tags people search, matching the story: the place (#Vancouver, #Surrey, #BritishColumbia, #BCNews,
     #Toronto) and/or the exact topic or programme (#BCHousing, #CanadaImmigration, #IRCC, #BankOfCanada, #AIJobs,
     #FutureOfWork, #CanadaJobs, #Translink). Not only #Canada: a tag that names the subject finds the right readers.
3. ONE **Sorani** tag on the subject (#هەواڵی_کەنەدا, #کار, #کۆچ, #تەندروستی, #خانوو, #ژیریی_دەستکرد), words joined
   with «_».
4. ONE **Kurmanji** tag with its own letters on the subject (#Nûçe, #Kar, #Koçber, #Tenduristî, #JîriyaÇêkirî).
5. **#کوردەماڵان**, last, as now.
Example for an AI-and-work post: `#AIJobs #FutureOfWork #کار #Kar #کوردەماڵان`.

### Telegram (t.me/kurdemalan_ca)
`bot/tg_de.py --km` now ends every text message with the post's hashtag line (the same tags as on Instagram, read from
`kmr.caption`), so the channel can be found in Telegram search. Write nothing extra; just choose good tags.

---

## Kurdemalan Germany and Sweden (@kurdemalan.de, @kurdemalan.se)

### Content
**No change for now** (the owner, 2026-12-19): keep the current content rules of bot/DE_PROMPT.md and bot/SE_PROMPT.md
(stories, pillars, slots, mix, cards, captions) exactly as they are.

### Hashtags
Better, searchable tags that match each post's subject, so people find the page. At most 5, at the end of `kmr.caption`:
- **Germany (@kurdemalan.de): a mix of Kurdish and German.** 1–2 German tags on the exact topic or place that Germans and
  Kurds in Germany search (#Kindergeld, #Einbürgerung, #Bürgergeld, #Deutschlandticket, #Ausbildung, #Köln, #NRW,
  #Berlin), then ONE Sorani tag on the subject (#کوردانی_ئاڵمان, #هەواڵی_ئاڵمان, #کار, #تەندروستی), ONE Kurmanji tag on
  the subject (#KurdênAlman, #Kar, #Tenduristî, #Nûçe), and **#KurdemalanDE** last, as now.
- **Sweden (@kurdemalan.se): a mix of Kurdish and Swedish.** 1–2 Swedish tags on the exact topic, authority or place
  (#Migrationsverket, #Försäkringskassan, #SFI, #Barnbidrag, #Stockholm, #Göteborg, #Malmö), then ONE Sorani tag
  (#کوردانی_سوید, #هەواڵی_سوید, or the subject), ONE Kurmanji tag (#KurdênSwêd, #Kar, #Nûçe, or the subject), and
  **#KurdemalanSE** last, as now.
- #Deutschland / #Sverige only when nothing more specific fits: a topic or city tag finds more of the right readers.
hashtags.py already stops the run if a language is missing or the brand tag is not last; it now also warns when the
only local tag is the general #Deutschland / #Sverige.

### Telegram (Kurdemalan DE channel, t.me/kurdemalan_se)
`bot/tg_de.py` (with `--edition se` for Sweden) now ends every text message with the post's hashtag line (the same tags
as on Instagram), so the channels are easier to find. Write nothing extra; just choose good tags.

---

## AI4Kurdistan (@ai4kurdistan, t.me/AI4Kurdistan)

### The mix (replaces the mix in AI4K_PROMPT.md §1)
Still 2 runs a day, 3 stories per run (each a Sorani post and its Kurmanji twin). The mix moves a little toward
teaching, safety and the big questions of AI, adds the job market, and makes AI news a smaller share. Over a day
(6 stories):
- **2 × learn and courses** (`"category": "learn"`): lessons in a series, free AI courses (§3a2, the `course-` series),
  and the most important aspects of AI explained simply: how it works, what it can and cannot do, why it makes mistakes,
  bias, who controls it, energy and cost, what "agents" are.
- **1–2 × safety and security** (`"category": "safety"`): scams with AI (voice clones, deepfakes, phishing), privacy,
  protecting children, how to check an AI answer or a fake photo, account security, and AI-safety research and rules
  explained for ordinary people.
- **1 × AI and the job market** (`"category": "ai-jobs"`, slug `ai-jobs-<topic>`, NEW, at least 1 every day, alternate the
  morning and evening run): how to adapt to a job market shaped by AI, and a realistic picture of jobs 5 to 10 years
  ahead. Base it only on reliable research: the World Economic Forum Future of Jobs report, the ILO, the OECD, the IMF,
  the World Bank, McKinsey Global Institute, national statistics offices, and university studies (Stanford HAI AI Index,
  MIT, Oxford). **Always say what is forecast and what is proven:** "a forecast by … (year)" for predictions, "measured
  data from …" for what has already happened; never present a forecast as fact, and give the range when sources differ.
  End with what a reader in Kurdistan or the diaspora can do now (a skill, a free course, a tool to practise with).
  Before writing, read every `ai-jobs-*` post (`grep -l '"ai-jobs-' images/ai4k/*/posts.json`) so the series moves on
  and never repeats a study or an angle.
- **1 × AI news** (`"category": "ai-news"`): only the single most important AI story of the day, the one that matters
  most to ordinary people. A second news story only on a day with truly big news, and then one less learn or safety.
- AI in Kurdistan (`"category": "ai-kurdistan"`) stays welcome when there is a real story; it takes the place of a learn
  or safety slot that day.
A run of 3 is normally: 1 learn/course, 1 safety, and 1 that alternates between AI and jobs and AI news.

### Hashtags (Kurdish and English; replaces the fixed 5-tag line of AI4K_PROMPT.md §5)
Each caption (the Sorani post and the Kurmanji twin) ends with ONE line of at most 5 tags that match the news item:
1–2. **English** tags on the exact subject, ones people search: the product, company or topic (#ChatGPT, #Claude,
     #Gemini, #OpenAI, #AISafety, #Deepfake, #Cybersecurity, #FutureOfWork, #AIJobs, #AICourse, #PromptEngineering,
     #LearnAI) or #ArtificialIntelligence / #AI when nothing narrower fits.
3. ONE **Kurdish tag on the subject in the post's dialect** (Sorani post: #ژیریی_دەستکرد, #فێربوون, #ئاسایش,
   #کار, #تەندروستی; Kurmanji post: #JîriyaÇêkirî, #Fêrbûn, #Ewlehî, #Kar).
4. ONE more **Kurdish** tag: the other dialect's AI tag (#JîriyaÇêkirî on a Sorani post, #ژیریی_دەستکرد on a
   Kurmanji post), so both dialects find the post.
5. **#AI4Kurdistan**, last: the page's brand tag. (It reached people when it was used; the reach report of 2026-12-14
   shows #AI4Kurdistan 21 and topic tags such as #ئاسایش 60, #تەندروستی 55, #فێربوون 41 well above the fixed line's
   #هوش_مصنوعی / #yapayzeka / #الذكاء_الاصطناعي at 15.)
No more Farsi, Turkish or Arabic tags. Example (a safety story, Sorani post):
`#Deepfake #AISafety #ئاسایش #JîriyaÇêkirî #AI4Kurdistan`. hashtags.py stops the run if English or Kurdish is missing,
there are more than 5, or #AI4Kurdistan is not last.

### Telegram (t.me/AI4Kurdistan)
`bot/tg_ai4k.py` now ends every text message with the story's hashtags (the Sorani and the Kurmanji post's tags
together, each once, #AI4Kurdistan last), so the channel is easier to find. Write nothing extra.
