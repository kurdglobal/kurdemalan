# AI4Kurdistan run: instructions for the cloud agent (DRAFT, 2026-12-09, not scheduled yet)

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

## 0. Setup
As in PROMPT.md §0. Then use `WORK=images/ai4k/$(date -u +%F)-<a|b>`, where a = the morning run and b = the evening run.

## 1. Schedule and mix: 2 runs a day, 3 posts per run
- Runs at 09:00 and 19:00 Erbil time (UTC+3), that is 06:00 and 16:00 UTC.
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
  - Keep each part under about 900 characters (Instagram's limit is 2200 for both together).
- Sample: G:/My Drive/Kurdemalan/AI4Kurdistan (sample-two-alphabets.jpg, sample-caption-two-alphabets.txt).

## 6. Publish: NOT READY YET
- **Instagram:** publish.py already supports this account: `"account": "ai4k"` looks for the username ai4kurdistan on the token, and posts with a `-latin.jpg` slide go out as a 2-slide carousel. Connected on 2026-12-09: the account is in the business portfolio and assigned to Kurdemalan Bot (Content + Insights). The check `python bot/publish.py --check --lang ai4k` gives «Publishing as: ai4kurdistan 17841413209655159».
- **Telegram:** no channel yet.

Until both are ready, a run only renders the cards and commits them as a draft. It never publishes.
