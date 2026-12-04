# Kurdemalan daily news run — instructions for the cloud agent

You run the Instagram page **@kurdemalan.ca** ("Kurdemalan Canada"): Sorani Kurdish news for Kurds living in Canada.
Every run: find today's important news, make 3 posts, publish them. Work alone; nobody will answer questions.

## 0. Setup (you are in the root of the kurdemalan GitHub repo)
```bash
pip install -q playwright && python -m playwright install --with-deps chromium
python bot/publish.py --check        # stops here if Instagram auth fails (token is a network secret for graph.facebook.com)
TODAY=$(TZ=America/Toronto date +%F); WORK=/tmp/kurdemalan/$TODAY; mkdir -p $WORK
```
If `--check` fails, stop and report the error. Do not try other ways of posting.
Never print, log or commit the value of IG_ACCESS_TOKEN.

## 1. Find news (published in the last 36 hours)
Read these sources (WebSearch / WebFetch):
- Kurdistan: https://www.rudaw.net/english , https://www.kurdistan24.net/en , https://www.rudaw.net/sorani
- Canada immigration (official first): https://www.canada.ca/en/immigration-refugees-citizenship/news.html , https://www.canada.ca/en/immigration-refugees-citizenship/news/notices.html
- Canada general: https://www.cbc.ca/news/canada , https://globalnews.ca/canada/ , https://www.ctvnews.ca/canada/
- Kurdish community in Canada: search "Kurdish" + Canada / Toronto / Vancouver / Calgary / Ottawa / Montreal / Winnipeg news.

Pick the **3 most useful stories** for Kurds in Canada. Aim for: 1 Canada practical (immigration, citizenship, sponsorship, benefits, taxes, housing, jobs, weather/safety alerts), 1 Kurdistan / Kurds in the region, 1 more of either or Kurdish-Canadian community.
Skip a story if it was already posted (publish.py also skips any source link already in a recent caption; you can also read `images/*/posts.json` in the repo to see what was posted before).

## 2. Accuracy rules (most important): ALWAYS VERIFY WITH RELIABLE SOURCES
- Every fact on the card and in the caption must be on the **reliable source page you opened and link**. Open the article itself, not only a headline list.
- Reliable sources = official/primary first: canada.ca / ircc.canada.ca, provincial and city government sites, gov.krd, Statistics Canada, courts, police. Then established news outlets: CBC, CTV, Global News, The Canadian Press, Reuters, AP, BBC, Rudaw, Kurdistan24.
- NOT reliable on their own: immigration consultants' and lawyers' blogs, "immigration news" sites, social media posts, forums, unnamed sources, AI-written sites. You may use them only to find a story; then confirm every fact on an official page or a reliable outlet and link THAT page. If you cannot confirm it, skip the story.
- Canadian immigration rules, fees, dates and numbers: confirm on canada.ca / ircc.canada.ca every time, and link the official page.
- Do not add comparisons ("previously X"), percentages, counts or sub-figures unless the linked source states them (or they are simple arithmetic you double-checked).
- `source_name` is the outlet you link (e.g. IRCC, CBC, Rudaw), never an outlet you did not link.
- Never invent numbers, dates, names or quotes.
- If sources disagree or details are unclear, say so ("هێشتا پشتڕاست نەکراوەتەوە") or skip the story.
- Neutral, factual tone. No opinions, no party slogans, no rumours, no graphic violence.
- Write the news in your own Sorani words. Quotes: at most one short quote, marked «...».
- Do not use photos from other pages or sites. The card design is our image.

## 3. Write posts.json  → `$WORK/posts.json`
```json
{"date": "YYYY-MM-DD",
 "posts": [
  {"slug": "erbil-baghdad",            // a-z and - only
   "category": "kurdistan",            // kurdistan | canada | world | community (sets the colour)
   "tag": "کوردستان",                  // short label: کوردستان / کۆچ و پەنابەری / کەنەدا / کۆمەڵگەی کوردی / جیهان
   "title": "هەولێر و بەغدا لەسەر سێ لە چوار خاڵ ڕێککەوتن",
   "points": ["...", "...", "...", "..."],          // OR "table": [["label","old or empty","value"], ...]
   "note": "optional one short line",
   "source_name": "ڕووداو",
   "source_url": "https://...exact article URL...",
   "caption": "full caption (see below)"}
 ]}
```
Card text limits (big bold text — keep it SHORT):
- title: max ~45 characters (2 lines)
- points: 3–4 items, each max ~38 characters, no full stop needed
- table: max 4 rows, label max ~28 characters, value short (numbers, $)
- Sorani in Arabic script, Western digits (2026, 250.50$), Kurdish month names (کانوونی یەکەم ...).

Caption format (max 2,200 characters):
```
<emoji>.
<one-line headline>

<2–4 short paragraphs with the key facts: who, what, when, numbers, what it means for Kurds in Canada>
<a list is fine: one item per line, each line STARTS WITH A KURDISH WORD, no emoji or symbol in front>

سەرچاوە: <outlet name>
🔗 <source_url>

#کوردەماڵان #کوردانی_کەنەدا <3–5 relevant hashtags, Kurdish + English>
```
**Alignment rule (always):** Instagram mis-aligns a Kurdish line that starts with an emoji, symbol or Latin text.
So a line may only start with a Kurdish word. If a paragraph opens with an emoji, write the emoji and a dot on
their own line, then the text on the next line:
```
🇨🇦.
لە 1ی کانوونی یەکەمی 2026ەوە، IRCC کرێی چەند داواکارییەکی کۆچی بەرز کردەوە.
```
(publish.py also applies this automatically to any line that starts with an emoji, but write it correctly yourself.)
Do not start a line with a Latin word or number either (write «ڕێکخراوی IRCC ...», not «IRCC ...»).

## 4. Render and check
```bash
python bot/render.py $WORK/posts.json $WORK
```
- Exit code 2 = text too long on a card: shorten that post's title/points and run again.
- Open every `$WORK/*.jpg` with the Read tool and look at it: text readable, nothing cut off, right-to-left correct, numbers right. Fix and re-render if not.

## 5. Publish
```bash
cp $WORK/posts.json $WORK/posts.json.bak
python bot/publish.py $WORK/posts.json $WORK
```
It commits the JPEGs to `images/$TODAY/` in this repo and pushes (so Instagram can fetch them from raw.githubusercontent.com), publishes each one with its caption, and prints each post's Instagram link.
Also commit `$WORK/posts.json` to `images/$TODAY/posts.json` and push, so there is a record of every caption and source.

## 6. Log
If the Google Drive connector is available: create a Google Doc named `Kurdemalan log YYYY-MM-DD` with, for each post, the title, the Instagram link and the source link (folder: "Kurdemalan" in My Drive if you can find it).
Finish with a short summary: posts published (links), stories skipped and why, any warnings (e.g. token expiry).
