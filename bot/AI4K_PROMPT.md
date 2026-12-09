# AI4Kurdistan run: instructions for the cloud agent (DRAFT, 2026-12-09, not scheduled yet)

AI4Kurdistan (instagram.com/AI4Kurdistan, handle @AI4Kurdistan) is the owner's second page. It is made by the same bot and code as Kurdemalan.
Its aim (the owner, 2026-12-09) is to publish the latest important, valuable AI news, and to **introduce AI to the people of Kurdistan**.
The audience is people in the Kurdistan Region and Kurds everywhere, not Canada: no Canadian news, no Canada flags or provinces.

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
- `"brand": "ai4k"` at the top level.
- An optional `"look"` per post (a–e). If it is missing, render.py chooses a fitting look, and never the same look twice in a row.

The owner wants **no single fixed format** (2026-12-09): the five looks are used in turn, and the bot can choose one when it fits better.

| Look | Description | Good for |
|------|-------------|----------|
| a | night blue, neural-network mark | tech news, models, chips |
| b | Kurdistan green and sun | AI in Kurdistan, Kurdish-language AI |
| c | light white/emerald | lessons and how-tos |
| d | cream, forest green, mustard | lessons, tips, research |
| e | olive green and cream | news, safety, society |

Tags on the card:
- ai-news: «هەواڵی ژیریی دەستکرد»
- learn: «فێربوونی ژیریی دەستکرد»
- safety: «ئاسایش و ژیریی دەستکرد»
- ai-kurdistan: «ژیریی دەستکرد لە کوردستان»

## 4. Words
- Artificial intelligence = Sorani «ژیریی دەستکرد», Kurmanji **«Jîrîya Çêkirî»**, exactly as the owner wrote it (2026-12-09); in running text «jîrîya çêkirî». Never «Hişê çêkirî» or «Zîrekiya destkird».
- The AI word list: once the owner approves it, it goes to the private repo as dict/glossary_ai.json, and dict.py shows it first, like the sports list.
  - Until then, take each term from Rudaw, Kurdistan24 or ckb.wikipedia.
  - Never build a word from English.
  - If you can't find a word, keep the English term in brackets after a short Kurdish explanation.
- Company and product names stay as they are (Claude, ChatGPT, Gemini…), written in Kurdish letters in Sorani text: «کلۆد»، «چات جی پی تی»، «جێمینای».

## 5. Captions
As in PROMPT.md: the emoji and dot on their own line, the Kurdish text below, the source line and the photo line. For AI4Kurdistan:
- End **learn** posts with one practical «هەوڵ بدە:» (try it) line.
- Hashtags: #ژیریی_دەستکرد #AI4Kurdistan #کوردستان plus 2–4 relevant ones.

## 6. Publish: NOT READY YET
- **Instagram:** publish.py only knows the Kurdemalan accounts. Once the owner connects AI4Kurdistan in Meta Business Suite, its account id goes into config.json, and publish.py gets a `"brand": "ai4k"` route.
- **Telegram:** no channel yet.

Until both are ready, a run only renders the cards and commits them as a draft. It never publishes.
