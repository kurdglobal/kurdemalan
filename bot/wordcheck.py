"""Words the owner has banned, with the word to use instead (the owner, 2026-12-07). Run before rendering:

    python bot/wordcheck.py $WORK/posts.json        # Sorani
    python bot/wordcheck.py $WORK-kmr/posts.json    # Kurmanji

Checks every text field of every post (title, points, sub, highlight, caption ...).
Also enforces the owner's Kurdistan RED LINE (see below).
Exit 0 = clean (WARN lines do not fail, but read each one and fix it if it is wrong). Exit 1 = a banned word was found: fix it (the message says what to write instead) and run again.
A card image cannot be fixed after publishing, so never publish with exit 1.
"""
import json, os, re, sys

L = r"(?<![ؠ-ۿ‌])"   # no Arabic-script letter before
R = r"(?![ؠ-ۿ‌])"    # no Arabic-script letter after
# Latin letter names in Sorani (A, B, C ... Z), used to spot acronyms written with normal spaces («جی پی تی»).
_LETTERS = ["ئەی", "بی", "سی", "دی", "ئی", "ئێف", "جی", "ئێچ", "ئەیچ", "ئای", "جەی", "کەی", "ئێڵ", "ئێل", "ئێم", "ئێن",
            "ئۆ", "پی", "کیو", "ئاڕ", "ئار", "ئێس", "تی", "یو", "ڤی", "دەبڵیو", "ئێکس", "وای", "زێد"]
_ACR = "(?:" + "|".join(sorted(_LETTERS, key=len, reverse=True)) + ")"
_ACR_RUN = re.compile(r"(?<![ؠ-ۿ‌])" + _ACR + r"(?:[ \u00a0]+" + _ACR + r")+" + r"(?![ؠ-ۿ‌])")


def fix_acronyms(t):
    """«جی پی تی» -> «جی‌پی‌تی»: join the letters of an acronym with a ZWNJ (the owner, 2026-12-13)."""
    return _ACR_RUN.sub(lambda m: re.sub(r"[ \u00a0]+", "\u200c", m.group(0)), t)


CKB = [
    # The owner, 2026-12-23: «مووچەی زیاترت پێ دەدرێت», not «مووچەی زیاترت دەدرێتێ».
    (L + r"(?:دە|نا|ب|نە)?در(?:ێتێ|ێنێ|ایێ|انێ|اوەتێ|اونەتێ)" + R,
     "to be given to someone = «پێ دەدرێت» (the owner, 2026-12-23), never «دەدرێتێ»: «مووچەی زیاترت پێ دەدرێت»، «مۆڵەتیان پێ دەدرێت»، «پێت نادرێت»"),
    (L + r"بەم کات(?:ە|انە)" + R, "opening hours, times: «لەم کاتانەدا» (the owner, 2026-12-22), never «بەم کاتە»: «مۆڵەکە لەم کاتانەدا کراوەیە»"),
    (L + r"پاس(?:ەکە|ەکان|ەکانی|ەکەی|ێک|ێکی|ی|یش|ە|ەوە|دا)?" + R,
     "«پاس» never: a bus is «ئۆتۆبوس»; a pass/ticket is «بلیت» or «کارت»"),
    (r"خزمەتگوزار", "«خزمەتگوزاری» never: always «خزمەت» (e.g. «خزمەتی نیشتەجێبوون»)"),
    (L + r"(?:تیکێت|تیکەت|تیکت|تکێت)", "ticket = «بلیت» or «کارت»"),
    (L + r"پیرەمێرد", "«پیرەمێرد» is only men: for older people in general write «پیران» / «کەسانی بەتەمەن» / «ژن و پیاوی پیر»"),
    (L + r"(?:دە|نا|ب|نە)?گێڕ(?:ێتەوە|ێنەوە|ایەوە|اوەتەوە|دراوەتەوە)",
     "«گێڕانەوە» means to retell a story. Something coming back by itself = «گەڕانەوە»; making something come back "
     "(a recall, a refund) = «گەڕاندنەوە», e.g. «فۆرد داوای گەڕاندنەوەی 83,000 ئۆتۆمبیل دەکات». Check this verb."),
    (L + r"سانتا[ؠ-ۿ]*", "Santa Claus = «بابە نوئێل» (hashtag #بابەنوئێل)"),
    (L + r"(?:(?:بابا|باوکە|باوکی|بابە)[ ‌]?(?:نوێل|نۆئێل|نۆێل|نوئیل|نۆئیل|نوێڵ)|بابانوئێل|(?<!#)بابەنوئێل)" + R,
     "Santa Claus = «بابە نوئێل», two words, exactly this spelling"),
    (L + r"(?:سەهۆڵباز[ؠ-ۿ]*|سکەیت(?!بۆرد)[ؠ-ۿ]*)", "skating = «خلیسکێن» (the owner's sports list, 2026-12-09): figure skating "
     "«خلیسکێنی هونەری», speed skating «خلیسکێنی خێرایی». Never «سەهۆڵبازی» or «سکەیت». Other sports: python bot/dict.py en \"<sport>\""),
    (L + r"بێ[ ‌]?بەرامبەر[ؠ-ۿ]*", "free = «بەخۆڕایی» or «بەلاش» (the owner, 2026-12-09): «بێبەرامبەر» is a meaningless calque, never use it. "
     "e.g. «پلانێکی بەخۆڕایی هەیە», «بلیتی بەلاش»"),
    (r"(?i)\bbê[ ‌]?beramber\w*", "free = «bexořayî» or «belaş» (Sorani Latin; the owner, 2026-12-09): never «bêberamber»"),
    (L + r"خول(?:ەکان|ەکە|ێک)?(?:ی|یان|یش|دا|ەوە|ە)?" + R, "course = «کۆرس» (the owner, 2026-12-12), never «خول»: «کۆرسی زمانی ئاڵمانی»، «کۆرسێکی ئۆنلاین»"),
    (L + r"(?:کیلۆ|سانتی|میلی|ملی)?[ ‌]?مەتر(?!س)[ؠ-ۿ]*",
     "metre = «میتر», kilometre = «کیلۆمیتر», centimetre = «سانتیمیتر» (the owner, 2026-12-14), never «مەتر» / «کیلۆمەتر»"),
    (L + r"هەوڵ\s*بدە\s*:", "the try-it line starts «تاقی بکەوە:» (the owner, 2026-12-12), never «هەوڵ بدە:»"),
    # The owner, 2026-12-13: paid = «پارەیی» or «بەپارە», never «پارەدار» (that means wealthy).
    (L + r"پارەدار[ؠ-ۿ]*", "paid = «پارەیی» or «بەپارە» (the owner, 2026-12-13), never «پارەدار»: «پلانی پارەیی» / «پلانی بەپارە», "
     "«پارکینگی بەپارە», «پلانە پارەییەکانی کلۆد»"),
    # The owner, 2026-12-21: «فێربوونی ماشین» (machine learning), «نەرمامراز» (software), «سەختامراز» (hardware).
    (L + r"فێربوونی[ ‌]+(?:ئامێر|مەکینە)[ؠ-ۿ]*", "machine learning = «فێربوونی ماشین» (the owner, 2026-12-21), never «فێربوونی ئامێر» / «فێربوونی مەکینە»"),
    (L + r"(?:نەرمەکاڵا|نەرمامێر|نەرمەواڵە|سۆفتوێر|سۆفتوەیر)[ؠ-ۿ]*", "software = «نەرمامراز» (the owner, 2026-12-21), never «نەرمەکاڵا» / «نەرمامێر» / «سۆفتوێر»"),
    (L + r"(?:ڕەقەکاڵا|هاردوێر|هاردوەیر|ڕەقامێر)[ؠ-ۿ]*", "hardware = «سەختامراز» (the owner, 2026-12-21), never «هاردوێر» / «ڕەقەکاڵا»"),
    # The owner, 2026-12-21: «توانا» is an adjective; the noun (skill, ability) is «توانایی»: «گرنگترین توانایی»، «تواناییەکانی کارمەندان».
    (L + r"توانا(?:کان|کە|یەک|ێک)[ؠ-ۿ]*", "skill/ability (noun) = «توانایی» (the owner, 2026-12-21): «تواناییەکان»، «تواناییەک»; «توانا» is an adjective"),
    (L + r"توانای(?![ؠ-ۿ])", "skill/ability (noun) = «توانایی» (the owner, 2026-12-21): «توانایی کارمەندان», never «توانای کارمەندان»"),
    # The owner, 2026-12-21: café = «کافە», never «کافێ».
    (L + r"کافێ[ؠ-ۿ]*", "café = «کافە» (the owner, 2026-12-21): «کافەکان»، «چێشتخانە و کافە», never «کافێ»"),
    # The owner, 2026-12-13: "chat" = «چەت», never «چات» («چەت جی‌پی‌تی»، «چەتبۆت»).
    (L + r"چات", "chat = «چەت», never «چات» (the owner, 2026-12-13): «چەت جی‌پی‌تی (ChatGPT)»، «چەتبۆت»"),
    # The owner, 2026-12-13: the letters of an acronym in Kurdish letters are joined by a short space (ZWNJ, U+200C),
    # not a normal space: «جی‌پی‌تی»، «ئای‌بی‌ئێم»، «ئێف‌بی‌ئای»، «ئۆپن ئەی‌ئای». Normal spaces stay between real words.
    (L + _ACR + r"(?:[ \u00a0]+" + _ACR + r")+" + R,
     "acronym letters are joined by a short space (ZWNJ, U+200C, «نیوە بۆشایی»), not a normal space (the owner, "
     "2026-12-13): «چەت جی‌پی‌تی»، «ئای‌بی‌ئێم»، «ئێف‌بی‌ئای»، «ئۆپن ئەی‌ئای». Fix: python bot/wordcheck.py --fix-acronyms FILE"),
    (r"زیرەکیی?[ _‌]?دەستکرد", "intelligence in AI = «ژیری»: «ژیریی دەستکرد» (#ژیریی_دەستکرد), never «زیرەکیی دەستکرد»"),
]
W = r"\b"
KMR = [
    (r"(?i)" + W + r"kal[eê]?m[eê]r\w*", "«kalemêr» is only an old man: write «kal û pîr», «kesên pîr», «jin û mêrên pîr» or «kal û pîran»"),
    (r"(?i)" + W + r"p[iî]rem[eê]r\w*", "«pîremêr» is only an old man: write «kal û pîr» / «kesên pîr»"),
    (r"(?i)" + W + r"pas(?:ê|a|ên|an|ek|eke|ekê|ekî)?" + W, "bus = «otobus», ticket/pass = «bilêt» or «kart»; never «pas»"),
    (r"(?i)" + W + r"t[iî]k[eê]t\w*", "ticket = «bilêt» or «kart»"),
    (W + r"(?:Kanûna? (?:Pêşîn|Paşîn|Yekem|Duyem)|(?:\d+(?:ê|yê|î)? |[Mm]eha )(?:Çile|Sibat|Reşemî|Adar|Avdar|Nîsan|Avrêl|Gulan|Hezîran|Pûşper|"
     r"Tîrmeh|Tebax|Gelawêj|Îlon|Rezber|Cotmeh|Mijdar|Sermawez|Berfanbar)\w*)",
     "months in Kurmanji = the owner's list (2026-12-21): Cenyûwerî Febrûwerî Març Eypril Mey Cûn Cûlay Ogist Sêptêmbir Oktobir Novêmbir Dîsêmbir («25ê Dîsêmbir»)"),
    (W + r"(?:(?:\d+(?:ê|yê|î)? |[Mm]eha )(?:January|February|March|April|May|June|July|August|September|October|November|December))",
     "months in Kurmanji are spelled the owner's way (2026-12-21): Cenyûwerî Febrûwerî Març Eypril Mey Cûn Cûlay Ogist Sêptêmbir Oktobir Novêmbir Dîsêmbir («25ê Dîsêmbir»)"),
    (r"(?i)" + W + r"qurs\w*", "course = «Kurs» (the owner, 2026-12-12), never «Qurs»: «Kursa almanî», «kursek online»"),
    (r"(?i)xizmetguzar\w*", "use «xizmet», not «xizmetguzarî»"),
    (W + r"Santa" + W, "Santa Claus = «Baba Noel» (an official English event name may stay only in brackets after the Kurmanji words)"),
    (r"(?i)bav[êe]\s?noel\w*", "Santa Claus = «Baba Noel» (hashtag #BabaNoel)"),
    (r"(?i)z[iî]rek[iî]\w*\s*(?:ya\s+)?çêkir\w*|z[iî]rekiya\s+destçêkir\w*|zekaya\s+(?:sûnî|çêkirî)",
     "AI = «jîriya çêkirî» (intelligence = «jîrî»), never «zîrekiya çêkirî»"),
]
# Words that are sometimes right: printed as WARN (no failure), but every one must be looked at.
CKB += [
    (L + r"پاسکیل[ؠ-ۿ]*", "bicycle = «بایسیکڵ» or «دووچەرخە», never «پاسکیل»"),
    (L + r"فلیم[ؠ-ۿ]*", "film = «فیلم», never «فلیم»"),
]
CKB_WARN = [
    (L + r"(?:بی|دە|نا|ب|نە|ئە)?گۆڕ(?:ینەوە|ەوە|ێتەوە|ێنەوە|درێتەوە|درێنەوە|دراوەتەوە|ایەوە|اوەتەوە)", "«گۆڕینەوە» = exchange "
     "(one thing for another, e.g. money). To change or renew a document or card = «گۆڕین»: «مۆڵەتەکەت بگۆڕە»، «کارتەکە دەگۆڕدرێت» (the owner, 2026-12-12)"),
    (r"چارەسەری\s+سروشتی", "physiotherapy = «فیزیۆتراپی», NOT «چارەسەری سروشتی»; keep it only if the source really means natural remedies"),
    (L + r"تایبەتمەند(?:ێتی|یی|ی)", "privacy = «نهێنی پاراستن» or «پرایڤەسی», NOT «تایبەتمەندی»; keep it only if you mean a feature/characteristic"),
    (L + r"بێئاگا[ؠ-ۿ]*", "unconscious (medical) = «ناخودئاگا»; «بێئاگا» = unaware. Is that what you mean?"),
]
KMR_WARN = []

# RED LINE (the owner, 2026-12-09): Kurds are never Iraqi, Iranian, Turkish or Syrian; Kurdistan is all four parts.
# Availability, location and identity are given by part of Kurdistan: باشوور/باکوور/ڕۆژهەڵات/ڕۆژاوا, Başûr/Bakur/Rojhelat/Rojava.
# A state may be named only as an ACTOR (its government, army, ministry, parliament, law), as the source reports it.
_RED = ("RED LINE (Kurdistan, not the four states): never tie Kurds, the Kurdish language or Kurdish places to "
        "Iraq/Iran/Turkey/Syria. Write the part of Kurdistan instead (باشوور/باکوور/ڕۆژهەڵات/ڕۆژاوا; Başûr/Bakur/Rojhelat/Rojava), "
        "e.g. «لە باشوور و باکووری کوردستان بەردەستە؛ لە ڕۆژهەڵات و ڕۆژاوا بەردەست نییە». See PROMPT.md, the red line section.")
_ST = r"(?:عێراق|ئێران|تورکیا|سووریا|سوریا)"
CKB += [
    (L + r"کورد(?:ی|ە|ان|انی|ەکان|ەکانی)?[ ‌]+" + _ST, _RED),
    (L + r"کورد(?:ی|ە|ان|انی|ەکان|ەکانی)?[ ‌]+(?:عێراقی|ئێرانی|تورکیایی|سووریایی|تورکی|سووری)" + R, _RED),
    (L + r"(?:عێراقی|ئێرانی|تورکیایی|سووریایی)[ ‌]+(?:کورد|کوردەکان)", _RED),
    (L + r"لە[ ‌]+" + _ST + r"(?:یش|دا|یشدا)?[ ‌]+(?:بەردەست|کار[ ‌]دەکات|هەیە|نییە)", _RED),
    (r"(?i)\bkurd\w*\s+(?:î\s+)?(?:'?[êe]raq|[êe]ran|tirkya|turkya|sûrya|iraq|iran|turkey|syria)\w*", _RED),
    (r"(?i)\ble\s+'?(?:[êe]raq|[êe]ran|tirkya|turkya|sûrya)\w*\s+(?:berdest|kar\s+dekat|heye|nîye)", _RED),
    (r"(?i)\b(?:iraqi|iranian|turkish|syrian)\s+kurds?\b|\bkurds?\s+(?:of|in|from)\s+(?:iraq|iran|turkey|t[üu]rkiye|syria)\b", _RED),
]
KMR += [
    (r"(?i)\bkurd(?:ên|an|ê|î|ekî)?\s+(?:ên\s+|yên\s+|li\s+|ji\s+|a\s+)?(?:iraq|îraq|iraqê|îraqê|îran|îranê|iran|tirkiy[eê]|turkiy[eê]|sûriy[eê]|suriy[eê])\w*", _RED),
    (r"(?i)\bli\s+(?:iraq|îraq)\w*\s+(?:heye|tê\s+bikaranîn|berdest)|\bli\s+(?:îran|tirkiy|sûriy)\w*\s+(?:heye|berdest)", _RED),
    (r"(?i)\b(?:iraqi|iranian|turkish|syrian)\s+kurds?\b|\bkurds?\s+(?:of|in|from)\s+(?:iraq|iran|turkey|t[üu]rkiye|syria)\b", _RED),
]
_WARN_ST = ("a state is named: OK only as an ACTOR (government, army, ministry, parliament, law). Never as the place, "
            "homeland or identity of Kurds, and never for availability: then write the part of Kurdistan. " + _RED)
CKB_WARN += [
    (L + _ST + r"[ؠ-ۿ]*", _WARN_ST),
    (r"(?i)(?<!\w)'?(?:[êe]raq|[êe]ran|tirkya|turkya|sûrya)\w*", _WARN_ST),
]
KMR_WARN += [
    (r"(?i)\b(?:iraq|îraq|îran|iran|tirkiy[eê]|turkiy[eê]|türkiye|sûriy[eê]|suriy[eê]|syria|turkey)\w*", _WARN_ST),
]



FREE_RX = r"(?i)(?:بە[ ‌]?)?خۆڕایی[ؠ-ۿ]*|بەلاش[ؠ-ۿ]*|بێ[ ‌]?پارە[ؠ-ۿ]*|\bbelaş\w*|\bbê[ ‌]?pere\w*|\bfree\b"
FREE_MSG = ("not so much «free» (owner, 2026-12-09: it makes the community look like beggars). Never in the headline; "
            "say it another way: «بۆ هەمووان کراوەیە», «پارەی لێ وەرناگیرێت» / «ji bo hemûyan vekirî ye», "
            "never an order such as «لەدەست مەدە». One mention lower down («چوونە ژوورەوە بەخۆڕاییە») is fine.")


# A headline tells the news; it never gives the reader an order (the owner, 2026-12-24, about «... پاشەکەوت بکە» and «... مەلە بکە»:
# «سەردێڕی هەواڵەکان وەکو دەستوردان مەینووسە … سەردێڕەکان ڕسمی و ڕێکۆپێک بنووسە، یان سەرنجڕاکێش بێ ئەوەی کە سووک بێت»).
_IMP_CKB = set("""بکە مەکە نەکە بکەرەوە مەکەرەوە بیکە ببە مەبە بدە مەدە بنووسە ببینە بزانە بناسە بگرە وەربگرە وەرگرە ڕابگرە هەڵبگرە
داگرە دابگرە بگۆڕە بگۆڕەوە بیگۆڕە بنێرە بپشکنە بپارێزە بپرسە بخوێنە بخوێنەوە بدۆزەوە بهێنە مەهێنە بەکاربهێنە بخە مەخە بیخە دابنێ
دامەنێ بگەڕێ بڕۆ مەڕۆ بچۆ مەچۆ وەرە بکڕە مەکڕە بفرۆشە بخۆ مەخۆ هەڵبژێرە هەڵمەبژێرە دابەزێنە داببەزێنە بپێوە بسڕەوە لێبدە""".split())
_IMP_KMR = set("""bike neke meke bibe nebe bide nede bibîne binivîse bixwîne bistîne bigire negire biparêze biguherîne biguhere bixwaze
bipirse bişîne biaxive bifikire bizane hilbijêre biceribîne bikire nekire bigere bîne bîne neyne bihêle here neçe were bikişîne veke
veneke deyne rake daxe bişo bixwe nexwe""".split())
# after these words the same Kurmanji form is a subjunctive («dixwaze ... zêde bike»), not an order
_KMR_SUBJ = r"(?i)\b(?:di?xwaz\w*|naxwaz\w*|dikar\w*|nikar\w*|divê|dibe|dê|wê|ku|bila|gelo|kî|mecbûr|neçar\w*|amade|soz|maf\w*|hewl\w*|payîn)\b"
ORDER_MSG = ("the headline is an ORDER to the reader (the owner, 2026-12-24: never). Tell the news in the third person: who or what "
             "does what, where, how much. Not «... مەلە بکە» but «هەزاران کەس ... خۆیان لە ئاوی ساردی ڤانکووڤەر دەدەن»; see DAILY3.md §3a")


# A headline does not speak to one person either (the owner, 2026-12-28: «سەردێڕەکانیش با فەرمی بن و بەشێوەی ئەمری و تاکەکەسی نەبن»)
_YOU_CKB = r"(?<!\w)(?:تۆ|ئێوە|خۆت|خۆتان|دەتوانیت)(?!\w)|\w+(?:ەکەت|ەکانت|ەکەتان|ەکانتان)(?!\w)"
_YOU_KMR = r"(?i)\b(?:tu|te|hûn|we|dikarî)\b"
YOU_MSG = ("the headline speaks to one person («you, your»); the owner, 2026-12-28: formal, not personal. Say who it is about: not "
           "«پارەی بانکەکەت ...» but «پارەی ناو بانک ...» / «خاوەن هەژمار ...»; see DAILY9.md §4")


def order_in_title(t, kmr=False):
    """The command word if a headline gives an order, else None."""
    words = re.findall(r"[^\s:؛،,.!؟?«»()\[\]…]+", t or "")
    if not words:
        return None
    if not kmr:
        hit = next((w for w in words if w in _IMP_CKB), None)
        return hit or ("بە" if words[-1] == "بە" and len(words) > 1 else None)     # «ئاگادار بە»، «فێر بە»
    for part in re.split(r"[:؛;?!.](?:\s|$)", t):
        if re.search(_KMR_SUBJ, re.sub(r"(?i)\bberî ku\b", "", part)):
            continue
        for clause in re.split(r",| û ", part):
            w = re.findall(r"[^\W\d_]+", clause.lower())
            if len(w) > 1 and w[-1] in _IMP_KMR:
                return w[-1]
    return None


# The suffix after a number follows how the number is SAID (the owner, 2026-12-12): 2004 = «دوو هەزار و چوار», ends in
# a consonant -> «2004ە» / «2027ە»; 2003 = «... سێ», ends in a vowel -> «2003یە». Checked for the copula «ە / یە».
_UNITS_VOWEL = {2, 3, 9}          # دوو، سێ، نۆ (یەک، چوار، پێنج، شەش، حەوت، هەشت end in a consonant)
_TENS_VOWEL = {1, 3, 5, 7, 8}     # دە، سی، پەنجا، حەفتا، هەشتا (بیست، چل، شەست، نەوەد end in a consonant)


def said_ends_in_vowel(num):
    """True if the Sorani number word ends in a vowel. Decimals are read by their last part (14.60 = ... شەست)."""
    num = num.replace(",", "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
    if "." in num:
        num = num.split(".")[-1].lstrip("0") or "0"
    n = int(num)
    if n == 0:
        return False                      # سفر
    if 11 <= n % 100 <= 19:
        return True                       # یازدە ... نۆزدە
    if n % 10:
        return n % 10 in _UNITS_VOWEL
    if n % 100:
        return (n % 100) // 10 in _TENS_VOWEL
    return False                          # سەد، هەزار، ملیۆن


NUM_SUFFIX_RX = r"(?<![\d.,٠-٩۰-۹])([\d٠-٩۰-۹][\d,٠-٩۰-۹]*(?:\.[\d٠-٩۰-۹]+)?)[ـ‌]?(یە|ە)(?![ؠ-ۿ])"


def number_suffix_errors(t):
    for m in re.finditer(NUM_SUFFIX_RX, t):
        num, suf = m.group(1), m.group(2)
        want = "یە" if said_ends_in_vowel(num) else "ە"
        if suf != want:
            yield m.group(0), (f"after {num} write «{num}{want}», not «{num}{suf}»: the suffix follows how the number is "
                               f"said (the owner, 2026-12-12: «2004ە», «2027ە» end in a consonant; «2003یە» ends in a vowel)")


def texts(x, path=""):
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("slug", "source_url", "photo", "photo_url", "category", "region", "layout", "lang", "date"):
                yield from texts(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from texts(v, f"{path}[{i}]")


def main():
    if sys.argv[1] == "--fix-acronyms":   # rewrite FILE: Sorani acronyms joined with ZWNJ, «چات» -> «چەت»
        path = sys.argv[2]
        d = json.loads(open(path, encoding="utf-8").read())
        for p in d.get("posts", []):
            if (p.get("lang") or d.get("lang")) == "kmr":
                continue
            for k in ("title", "caption", "source_name", "sub", "highlight", "note", "tag"):
                if isinstance(p.get(k), str):
                    p[k] = re.sub(L + "چات", "چەت", fix_acronyms(p[k]))
            if isinstance(p.get("points"), list):
                p["points"] = [re.sub(L + "چات", "چەت", fix_acronyms(x)) if isinstance(x, str) else x for x in p["points"]]
        open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        print("fixed", path)
        return
    data = json.loads(open(sys.argv[1], encoding="utf-8").read())
    bad = 0
    # Dengikurd duo posts (owner, 2026-12-14): the Sorani fields and a "kmr" object with the Kurmanji ones, in ONE post.
    # Check each half with its own dialect's rules.
    halves = []
    # The words on the screen of a Reel (bot/reel_make.py's reel.json): the scenes, each half with its own dialect's rules
    for i, s in enumerate(data.get("scenes", []), 1):
        keep = {k: s[k] for k in ("t", "b", "l", "p", "bars") if k in s}
        halves.append(({"slug": f"scene {i}", "title": s.get("t", ""), **keep}, "kmr" if data.get("lang") == "kmr" else "ckb"))
        if isinstance(s.get("kmr"), dict):
            halves.append(({"slug": f"scene {i} (kmr)", "title": s["kmr"].get("t", ""), **s["kmr"]}, "kmr"))
    for p in data.get("posts", []):
        if isinstance(p.get("kmr"), dict):
            sl = p.get("slides") or []  # carousel slides (Kurdemalan SE): each half goes to its own dialect's rules
            halves.append(({**{k: v for k, v in p.items() if k != "kmr"},
                            "slides": [{k: v for k, v in x.items() if k != "kmr"} for x in sl]}, "ckb"))
            halves.append(({"slug": p.get("slug", "") + " (kmr)", **p["kmr"], "slides": [x.get("kmr", {}) for x in sl]}, "kmr"))
        else:
            halves.append((p, p.get("lang") or data.get("lang")))
    for p, plang in halves:
        rules = KMR if plang == "kmr" else CKB
        for where, t in texts(p):
            if plang == "kmr":
                t = re.sub(r"\([^)]*\)", "", re.sub(r"https?://\S+", "", t))   # official names in brackets, links
            else:
                t = re.sub(r"https?://\S+", "", t)
            unq = re.sub(r"«[^»]*»|\"[^\"]*\"|“[^”]*”", lambda m: " " * len(m.group(0)), t)   # quotes: someone else's words
            for rx, msg in rules:
                for m in re.finditer(rx, unq if msg is _RED else t):
                    bad += 1
                    print(f'{p.get("slug")} {where}: «{m.group(0)}» -> {msg}')
            if plang != "kmr":
                for got, msg in number_suffix_errors(t):
                    bad += 1
                    print(f'{p.get("slug")} {where}: «{got}» -> {msg}')
            for rx, msg in (KMR_WARN if plang == "kmr" else CKB_WARN):
                for m in re.finditer(rx, unq if msg is _WARN_ST else t):
                    print(f'WARN {p.get("slug")} {where}: «{m.group(0)}» -> {msg}')
        # No orders in a headline, on any page (the owner, 2026-12-24). A Reel's hook = scene 1; its later scenes and the
        # steps inside a guide may tell the reader what to do.
        w = order_in_title(p.get("title", ""), plang == "kmr")
        if w and not re.match(r"scene (?!1\b)", p.get("slug") or ""):
            bad += 1
            print(f'{p.get("slug")} title: «{w}» in «{p["title"]}» -> {ORDER_MSG}')
        if "ai4k" not in (data.get("brand"), data.get("account")) and not re.match(r"scene (?!1\b)", p.get("slug") or ""):
            y = re.search(_YOU_KMR if plang == "kmr" else _YOU_CKB, p.get("title", ""))
            if y:
                bad += 1
                print(f'{p.get("slug")} title: «{y.group(0)}» in «{p["title"]}» -> {YOU_MSG}')
        # Kurdemalan (owner, 2026-12-09): do not fill the page with "free". Never in the headline (title / caption's
        # first line): «ئاهەنگی سەری ساڵ ... بۆ هەمووان کراوەیە», «چێژی خلیسکێن لە ... لەدەست مەدە». Once lower down is fine.
        if data.get("brand") != "ai4k" and p.get("account") != "ai4k":
            heads = [("title", p.get("title", "")), ("highlight", p.get("highlight") or ""),
                     ("caption first line", next((l for l in p.get("caption", "").split("\n")
                                                   if any(c.isalpha() for c in l)), ""))]
            for where, t in heads:
                m = re.search(FREE_RX, t)
                if m:
                    bad += 1
                    print(f'{p.get("slug")} {where}: «{m.group(0)}» -> {FREE_MSG}')
            n = len(re.findall(FREE_RX, " ".join(t for _, t in texts(p))))
            if n > 2:
                print(f'WARN {p.get("slug")}: "free" {n} times -> {FREE_MSG}')
    # Hashtags (the owner, 2026-12-11): at most 5, no brand tag, no "free" tag; see bot/hashtags.py
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import hashtags
    if data.get("posts"):
        bad += hashtags.check_file(sys.argv[1])
    print("OK: no banned words" if not bad else f"{bad} banned word(s): fix them and run again")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
