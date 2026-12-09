"""Words the owner has banned, with the word to use instead (the owner, 2026-12-07). Run before rendering:

    python bot/wordcheck.py $WORK/posts.json        # Sorani
    python bot/wordcheck.py $WORK-kmr/posts.json    # Kurmanji

Checks every text field of every post (title, points, sub, highlight, caption ...).
Exit 0 = clean (WARN lines do not fail, but read each one and fix it if it is wrong). Exit 1 = a banned word was found: fix it (the message says what to write instead) and run again.
A card image cannot be fixed after publishing, so never publish with exit 1.
"""
import json, re, sys

L = r"(?<![ؠ-ۿ‌])"   # no Arabic-script letter before
R = r"(?![ؠ-ۿ‌])"    # no Arabic-script letter after
CKB = [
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
    (L + r"سەهۆڵباز[ؠ-ۿ]*", "skating = «سکەیت» (the owner's sports list, 2026-12-09): figure skating «سکەیتی هونەری», "
     "speed skating «سکەیتی خێرایی». «سەهۆڵبازی» is an invented word: never. Other sports: python bot/dict.py en \"<sport>\""),
    (r"زیرەکیی?[ _‌]?دەستکرد", "intelligence in AI = «ژیری»: «ژیریی دەستکرد» (#ژیریی_دەستکرد), never «زیرەکیی دەستکرد»"),
]
W = r"\b"
KMR = [
    (r"(?i)" + W + r"pat[îi]n\w*", "skating = «skeyt» (the owner's sports list, 2026-12-09): figure skating «skeyta hunerî», "
     "speed skating «skeyta lezgînî»; not «patînaj». Other sports: python bot/dict.py en \"<sport>\""),
    (r"(?i)" + W + r"kal[eê]?m[eê]r\w*", "«kalemêr» is only an old man: write «kal û pîr», «kesên pîr», «jin û mêrên pîr» or «kal û pîran»"),
    (r"(?i)" + W + r"p[iî]rem[eê]r\w*", "«pîremêr» is only an old man: write «kal û pîr» / «kesên pîr»"),
    (r"(?i)" + W + r"pas(?:ê|a|ên|an|ek|eke|ekê|ekî)?" + W, "bus = «otobus», ticket/pass = «bilêt» or «kart»; never «pas»"),
    (r"(?i)" + W + r"t[iî]k[eê]t\w*", "ticket = «bilêt» or «kart»"),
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
    (r"چارەسەری\s+سروشتی", "physiotherapy = «فیزیۆتراپی», NOT «چارەسەری سروشتی»; keep it only if the source really means natural remedies"),
    (L + r"تایبەتمەند(?:ێتی|یی|ی)", "privacy = «نهێنی پاراستن» or «پرایڤەسی», NOT «تایبەتمەندی»; keep it only if you mean a feature/characteristic"),
    (L + r"بێئاگا[ؠ-ۿ]*", "unconscious (medical) = «ناخودئاگا»; «بێئاگا» = unaware. Is that what you mean?"),
]
KMR_WARN = []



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
    data = json.loads(open(sys.argv[1], encoding="utf-8").read())
    rules = KMR if data.get("lang") == "kmr" else CKB
    bad = 0
    for p in data.get("posts", []):
        for where, t in texts(p):
            if data.get("lang") == "kmr":
                t = re.sub(r"\([^)]*\)", "", re.sub(r"https?://\S+", "", t))   # official names in brackets, links
            else:
                t = re.sub(r"https?://\S+", "", t)
            for rx, msg in rules:
                for m in re.finditer(rx, t):
                    bad += 1
                    print(f'{p.get("slug")} {where}: «{m.group(0)}» -> {msg}')
            for rx, msg in (KMR_WARN if data.get("lang") == "kmr" else CKB_WARN):
                for m in re.finditer(rx, t):
                    print(f'WARN {p.get("slug")} {where}: «{m.group(0)}» -> {msg}')
    print("OK: no banned words" if not bad else f"{bad} banned word(s): fix them and run again")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
