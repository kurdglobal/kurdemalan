**@kurdemalan.ca and @kurdemalan.de: since 2026-12-28 these two pages have 9 stories a day (Reels and carousels only). Read bot/DAILY9.md: it
wins over §1 and the number and form lines of §2 here. The rest of this file (§2 subjects, §3, §3a, §4) still holds for them.
AI4Kurdistan stays exactly as written here: 3 a day.**

# Three a day, on every page (the owner, 2026-12-23): this file wins over every older line in PROMPT.md, DE_PROMPT.md and AI4K_PROMPT.md about how many posts, when, and in which form

The owner's words: «لەمەبەدوا لە هەریەکەیان ڕۆژانە سێ پۆست دابنێ … دانێکیان پۆست، دانێکیان کارۆسێڵ و دانێکیان ڕیڵز. بۆ ڕیڵزەکەیش وێنە و
مووسیقای جیاواز بە کار بهێنە و لە هەر تاکتیکێکی گونجاو و ڕێکوپێک بۆ سەرنجڕاکێش کردنی کەڵک وەربگرە. سێ دانەکەش لە کاتی جیاجیادا دابنێ …
کوردنی نووسینیشت با ڕەوان و ڕوون و سادە و نەچراڵ بێت.» and «بۆ پەیجی کوردەماڵانی کەنەدا و ئاڵمانیش هەمان ڕێسا پەیڕەو بکە.»

## 1. The rule
- **Each page gets exactly 3 stories a day, at 3 different times: one run = one story.** One is a single **post**, one a **carousel**,
  one a **Reel**. Never two of the same form on one day, never more than 3.
- Start every run with `python bot/today.py ai4k` (or `ca`, `de`): it shows what is live today, which forms and subjects are still
  missing, and what the page had in the last 7 days. Make ONE of the missing ones. If it says the day is complete, publish nothing.
- Choose the form that suits the story, from the forms still missing:
  - **post** (one card): one fact or one news item that a headline tells;
  - **carousel**: steps, a list of documents, a comparison, «who, what, how»;
  - **reel**: something people feel or can picture: a warning, a surprise, a place, a custom, «5 things to know».
- No good story for the last form? Take the next-best checked story. Only when nothing can be verified, publish nothing. Never weak filler.

| Page | Runs (UTC) | Local time | The 3 stories of the day |
|---|---|---|---|
| @ai4kurdistan + @ai4kurdistan_k | 09, 14, 18 | Erbil 12:00, 17:00, 21:00 | (1) the most important news of the latest AI progress, (2) a course, (3) a safety/protection story |
| @kurdemalan.ca | 15, 19, 02 | Vancouver 8:00, 12:00, 19:00 | see §2, British Columbia |
| @kurdemalan.de | 07:15, 11:15, 17:15 | Germany 8:15, 12:15, 18:15 (winter) | see §2, Germany |

- **This plan is a fixed rule** (the owner, 2026-12-23: «زۆر باشە ئەمە بکە بە ڕێسا»): these times, these forms and Reels made by the run itself.
- **Every AI4Kurdistan story is on both pages** (the owner, 2026-12-23, found two that the Kurmanji page did not have). After publishing, run
  `python bot/today.py ai4k` again: if it prints `MISSING …`, publish that Kurmanji twin in the same run (the same form, the same photos),
  or say in the report why not. A twin made up for later gets `"extra": true`. Never repost an older story that the owner took down.
- **AI4Kurdistan:** the usual order is news, course, safety, but today.py decides: do a subject that is still missing. Every story is
  made in both dialects, Sorani for @ai4kurdistan and Kurmanji for @ai4kurdistan_k, the same form, the same photos. **The course is a
  post or a carousel, never the Reel** (people must be able to read the sign-up steps, and it also goes to Telegram).
  In posts.json write `"subject": "news" | "course" | "safety"` in every post.

## 2. What the two Kurdemalan pages are for (the owner, 2026-12-23)
«زوومت لەسەر خزمەتەکان، دەرفەتەکان، پێویستیە یاساییەکان، بۆنە وەرزییەکان و ئەو شتانە بێت کە ژیانی مرۆڤی کورد لە بیسی ئاسان دەکەنەوە و
ئینتگراسیۆن و تێگەیشتنیان لە ژیانی کەنەدی باشتر دەکات.» The same for Germany and German life. Three different kinds every day:
1. **Services and opportunities:** a service many do not know, jobs, training, language, benefits, grants, open registrations.
2. **Legal needs:** what the law asks of you or gives you: work, rent, driving, taxes, papers, deadlines, consumer rights; a rule that
   changes, with its date.
3. **The season and life here:** holidays, customs, manners, seasonal events and safety, how people here do things and why.
- **News** takes one of the three places only when it changes something in the reader's life (a new law, a price, a strike, a warning)
  or when it is so big that everybody talks about it. General AI news belongs to AI4Kurdistan, not here.
- Every story answers: who is it for, what do I get or must I do, how, until when, what does it cost, where. With the official link.
- **Integration is meant for everyone,** also for a person who has lived here for 10 years. Friendly, equal, never from above.
- @kurdemalan.ca = British Columbia first; @kurdemalan.de = all of Germany, then the states with many Kurds.
- Both dialects are always in the same post, on the card, on every slide and in every scene of the Reel.
- In posts.json write `"subject": "service" | "law" | "season" | "news"`.

## 2b. Use little of the plan (the owner, 2026-12-31: «دەستی پێوە بگرە»)
All pages share one small weekly limit, and every tool call re-reads the whole conversation. **The number of calls is the cost. Aim at 30 calls for one story with its twin.**
- Several things in one Bash call, several tool calls in one message. Never one call per word, per photo or per check.
- Ideas: at most 4 searches. An official page you know is better than a search. An idea already posted: take the next one, do not search on.
- Photos: collect the links first, then ONE `python bot/pics.py a1=<page or picture link> a2=... ` for all stories, and look at ONE sheet. A second round only for what is missing.
- Words: all the words to look up in one loop. Write all the files of the run in one or two calls, then run all the checks in one call.
- Look once at each finished picture sheet; repair everything together; look again only at what changed. A long command: wait for it in one call.
- Never save on: opening the official source, reading both dialects word by word, looking at the finished pictures. Report: at most 12 lines.

## 3. The Kurdish (the owner reads every word)
Fluent, clear, simple, natural: «ڕەوان، ڕوون، سادە، نەچراڵ».
- Write each dialect as if the story had happened in that dialect. Think of how one would tell it to a neighbour, then write that.
  Never translate a sentence from English or German, and never Kurmanji from the Sorani text.
- One idea in one sentence, the verb at the end, everyday words. Cut every word that adds nothing.
- Read it aloud in your head. If a sentence sounds like an office letter or a machine, write it again.
- Then the checks as before: PROMPT.md §3d, `bot/wordcheck.py`, `bot/dict.py`. For a Reel also `python bot/wordcheck.py $WORK/reel.json`
  (it checks the words on the screen).

## 3a. The headline is NEWS, never an order (the owner, 2026-12-24: every page, both dialects)
The owner took down a post for its headline «لە 2027دا 7,500 دۆلاری تر بێ باج پاشەکەوت بکە» and wrote: «سەردێڕی هەواڵەکان وەکو دەستوردان
مەینووسە: پاشەکەوت بکە، مەلە بکە … سەردێڕی هەواڵە، گاڵتەجاڕ نییە … سەردێڕەکان ڕسمی و ڕێکۆپێک بنووسە، یان سەرنجڕاکێش بنووسە بێ ئەوەی کە
سووک و تڕۆ بێت.» As the model the owner sent the headline of a Persian page about the New Year's swim: "Thousands in Vancouver plunge
into the cold ocean". Ours about the same event was «یەکەم ڕۆژی 2027 لە ئاوی ساردی ڤانکووڤەر مەلە بکە».
- **Third person, a full news sentence:** who or what + does what + where / when / how much. The verb is «دەبێت، دەگات، دەکرێتەوە، دەدات،
  کۆتایی دێت …» (Kurmanji «dibe, digihîje, vedibe, dide, bi dawî dibe …»), never «بکە، ببینە، بنووسە، لەدەست مەدە، ئاگادار بە» («bike, bibîne,
  ji dest nede»). Also when the story is a service, a deadline, a place, a course or a safety tip.
- **Formal or attractive, never cheap.** What attracts is the fact itself: people, a number, a place, a vivid verb. No street talk, no
  jokes, no slogans, no advertising («!» is not needed), no «بەفر باری؟ …» chatting with the reader.
- What the reader should do goes in the caption and in the later slides or scenes, politely.

| never | write |
|---|---|
| یەکەم ڕۆژی 2027 لە ئاوی ساردی ڤانکووڤەر مەلە بکە | هەزاران کەس لە یەکەم ڕۆژی 2027دا خۆیان لە ئاوی ساردی ڤانکووڤەر دەدەن |
| لە 2027دا 7,500 دۆلاری تر بێ باج پاشەکەوت بکە | سنووری ساڵانەی پاشەکەوتی بێ باج دەگاتە 7,500 دۆلار |
| تا 31ی دیسەمبەر داوای گەڕاندنەوەی باجی 2022 بکە | ماوەی داواکردنی گەڕاندنەوەی باجی 2022 لە 31ی دیسەمبەردا کۆتایی دێت |
| لە ڕۆبسن سکوێری ڤانکووڤەر خلیسکێن بکە | گۆڕەپانی خلیسکێنی ڕۆبسن سکوێر لە ناوەڕاستی ڤانکووڤەر کراوەیە |
| Di 2027an de 7,500 dolar zêdetir bê bac berhev bike | Sînorê salane yê berhevkirina bê bac digihîje 7,500 dolarî |
| CV-ya xwe bi Gemini baştir bike | Gemini di amadekirina CVyê de alîkariya karxwazan dike |

`bot/wordcheck.py` FAILS on an order in a title or in a Reel's first scene. The patterns are only a net: read every headline once more
and ask «would a serious newspaper print this?».

## 4. How to make the Reel
No voice: our own music and text that moves. `bot/reel_make.py` makes the whole video; its first lines explain every field.
1. **Plan 6 to 8 scenes, 35 to 70 seconds.** (Kurdemalan with both dialects: 5 to 7 scenes, very short texts.)
   - Scene 1, `"k": "cv"`, is the hook: in 2 seconds the reader must want to know the rest. A surprising number, a strong fact, a serious question, a mistake
     many make, «N شت کە …». Never the title of a report. It must be true: no clickbait that the Reel does not answer.
   - Then one idea per scene: a title of 2 to 6 words, and one short sentence or up to 3 short points. Not a caption cut in pieces.
   - The strongest thing comes in scene 2 or 3, not at the end.
   - Last scene, `"k": "end"`: a warm question about the viewer's OWN experience, then «ئەزموونی خۆت لە کۆمێنتدا بنووسە» / «Ezmûna xwe
     di şîroveyan de binivîse» in fitting words. (The owner, 2026-12-23, did not want a quiz question like «how much memory do you have?».)
2. **Use what fits, not everything:** `num` (a number that counts up), `n` (numbered steps), `l` with `"mark": "ok"` or `"no"` (do / do not),
   `bars` (compare two or three amounts), `p` (a pill with an example or a date), `*word*` (coloured words).
3. **Photos:** a different one in every scene, clear, specific, beautiful, of the real thing (PROMPT.md §3b), at least 1000 px, never one
   the page has used. The subject must be visible under the badge at the top right: move it with `pos` / `size`.
4. **Every Reel looks and sounds different:** choose `look`, `theme`, `move` and `music.mood` for the story (a warning = "pulse", a feast =
   "bright" or "warm", a guide = "calm" or "hope", good news = "lift") and a new `seed`. reel_make.py refuses music that was used before
   and the same look and theme as the page's last Reel.
5. Make it. Tools: `python -m pip install -q playwright numpy pillow imageio-ffmpeg`.
   ```bash
   python bot/wordcheck.py $WORK/reel.json && python bot/reel_make.py $WORK/reel.json --check    # then LOOK at $WORK/check-reel.jpg
   nohup python bot/reel_make.py $WORK/reel.json > $WORK/reel.log 2>&1 &                          # the video: 3 to 10 minutes in the cloud
   for i in $(seq 1 28); do grep -q "DONE\|STOP\|Error" $WORK/reel.log && break; sleep 20; done; tail -4 $WORK/reel.log
   ```
   Look at `check-reel.jpg` again after the video is made (it is cut from the finished video): text complete, nothing cut off,
   no face or subject under the badge or the number, the right photo in the right scene. Then remove the log: `rm $WORK/reel.log`.
   **AI4Kurdistan:** two files, `reel-ckb.json` (`"lang": "ckb"`) and `reel-kmr.json` (`"lang": "kmr"`), same photos, look, theme, move and music,
   two videos. **Kurdemalan and Kurdemalan DE:** one `reel.json` with `"lang": "duo"`, every scene with its `"kmr"` object.
6. Write `$WORK/posts.json` (the caption as for every post, with all the details, the source line written by you at the end of the text
   «سەرچاوە: …» / «Çavkanî: …», then the hashtags; both dialects in one caption on the Kurdemalan pages through `"kmr": {"caption": …}`):
   ```json
   {"date": "2026-12-24", "account": "ai4k", "brand": "ai4k", "type": "reels", "posts": [
     {"slug": "…", "lang": "ckb", "subject": "safety", "title": "the hook", "video": "01-….mp4", "thumb_offset": 3000,
      "source_url": "https://…", "source_name": "…", "caption": "…"},
     {"slug": "…-kmr", "lang": "kmr", "subject": "safety", "title": "…", "video": "02-….mp4", "thumb_offset": 3000, "source_url": "…", "source_name": "…", "caption": "…"}]}
   ```
   `"account"`: "ai4k", "ckb" (= @kurdemalan.ca) or "de". `thumb_offset` = the number that reel_make.py prints.
7. Publish: `python bot/wordcheck.py $WORK/posts.json`, `python bot/reel.py $WORK --dry-run` (read the captions), `python bot/reel.py $WORK`.
   It posts each video once, the Kurmanji AI4K Reel on @ai4kurdistan_k, and saves publish-log.json. On @kurdemalan.ca then also
   `python bot/tg_reel.py $WORK` (Telegram). If it fails after a PUBLISHED line, never post that one again; report the error.
8. Commit the folder (videos are git-ignored, that is right): `git add $WORK && git commit …` as in the page's own file.
