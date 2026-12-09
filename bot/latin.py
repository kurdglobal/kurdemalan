"""Sorani in two alphabets (AI4Kurdistan, owner 2026-12-09): every post is written in Kurdish letters AND in Latin letters.

The agent writes the Latin text itself (post["latin"]: title, points, tag, sub, source_name, caption), because Kurdish letters
do not show the short «i» (bizroke): «کرد» = «kird». This script checks that the Latin text says exactly the same as the
Kurdish text, letter by letter, and suggests a starting point.

Usage:
  python latin.py check posts.json     # every post with "latin": compare each field; exit 1 on a mismatch
  python latin.py guess "کوردی"        # a rough Latin starting point (add the unwritten i yourself, then run check)

Letters (house style, like «KURDEMAŁAN»):
  ا a  ب b  پ p  ت t  ج c  چ ç  ح ḧ  خ x  د d  ر r  ڕ ř  ز z  ژ j  س s  ش ş  ع '  غ ẍ  ف f  ڤ v  ق q  ک k  گ g
  ل l  ڵ ł  م m  ن n  ه h  ە e  ێ ê  ۆ o  وو û  و w/u/û  ی y/î  ئ (not written)  و alone (and) = û
Names of companies, products, people and places that have a Latin form are written as the original (MIT, OpenAI, Claude):
list them per post in "latin": {"names": {"ئێم ئای تی": "MIT"}} so the check accepts them.
"""
import difflib, json, re, sys, unicodedata

AR = {"ا": "a", "آ": "a", "ب": "b", "پ": "p", "ت": "t", "ج": "c", "چ": "ç", "ح": "ḧ", "خ": "x", "د": "d", "ر": "r",
      "ڕ": "ř", "ز": "z", "ژ": "j", "س": "s", "ش": "ş", "ع": "'", "غ": "ẍ", "ف": "f", "ڤ": "v", "ق": "q", "ک": "k",
      "ك": "k", "گ": "g", "ل": "l", "ڵ": "ł", "م": "m", "ن": "n", "ه": "h", "ھ": "h", "ە": "e", "ێ": "ê", "ۆ": "o",
      "و": "U", "ی": "Y", "ي": "Y", "ى": "Y", "ئ": "", "ء": ""}
KU_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
LAT = {"û": "U", "u": "U", "w": "U", "î": "Y", "y": "Y", "i": "", "ı": ""}
FIELDS = ("title", "tag", "sub", "source_name", "points", "caption", "telegram")  # telegram: the fuller Telegram text (AI4K)


def skeleton(text):
    """Letters only, so both alphabets meet: و/w/u/û -> U, ی/y/î -> Y, the unwritten i and ئ dropped, وو = û."""
    out = []
    for ch in unicodedata.normalize("NFC", text.translate(KU_DIGITS)):
        if ch in AR:
            out.append(AR[ch])
        elif ch.isalpha() or ch.isdigit() or ch == "'":
            c = ch.lower()
            out.append(LAT.get(c, c))
    return re.sub("U+", "U", "".join(out))


def words(text):
    return [skeleton(w) for w in text.split() if skeleton(w)]


def compare(ku, la, names):
    for a, b in names.items():
        ku = ku.replace(a, b)
    if skeleton(ku) == skeleton(la):
        return None
    kw, lw = ku.split(), la.split()
    sm = difflib.SequenceMatcher(a=[skeleton(w) for w in kw], b=[skeleton(w) for w in lw], autojunk=False)
    diff = [f"  «{' '.join(kw[i1:i2])}»  vs  «{' '.join(lw[j1:j2])}»"
            for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    return "\n".join(diff) or "  (letters differ)"


def check(path):
    data = json.loads(open(path, encoding="utf-8").read())
    bad = 0
    for i, p in enumerate(data["posts"], 1):
        la = p.get("latin")
        if not la:
            if data.get("brand") == "ai4k":
                print(f"{i:02d}-{p['slug']}: MISSING \"latin\" (every AI4Kurdistan post needs the Latin version)"); bad += 1
            continue
        names = la.get("names", {})
        for f in FIELDS:
            if f not in p:
                continue
            if f not in la:
                print(f"{i:02d}-{p['slug']}: latin.{f} missing"); bad += 1; continue
            a, b = p[f], la[f]
            pairs = list(zip(a, b)) if f == "points" else [(a, b)]
            if f == "points" and len(a) != len(b):
                print(f"{i:02d}-{p['slug']}: {len(a)} points but {len(b)} Latin points"); bad += 1
            if f in ("caption", "telegram"):  # the caption may differ in emoji, links and hashtags: compare the text lines only
                keep = lambda t: "\n".join(l for l in t.split("\n") if not re.search(r"https?://|#", l))
                pairs = [(keep(a), keep(b))]
            for x, y in pairs:
                d = compare(x, y, names)
                if d:
                    print(f"{i:02d}-{p['slug']}: latin.{f} does not match the Kurdish text:\n{d}"); bad += 1
    print("Latin check:", "OK" if not bad else f"{bad} problem(s)")
    return bad


def guess(text):
    """A rough starting point only: y/î and w/u/û are guessed, the unwritten i is NOT added."""
    out, prev = [], ""
    t = text.translate(KU_DIGITS).replace("وو", "û")
    for k, ch in enumerate(t):
        nxt = t[k + 1] if k + 1 < len(t) else ""
        if ch == "ی":
            c = "y" if (nxt in "اەێۆوû" or not prev or prev in " ی") else "î"
        elif ch == "و":
            c = "û" if (not prev or prev == " ") and (not nxt or nxt == " ") else ("w" if nxt in "اەێیۆ" or prev in " " else "u")
        else:
            c = AR.get(ch, ch)
        out.append(c)
        prev = ch
    return "".join(out)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(1 if check(sys.argv[2]) else 0)
    if len(sys.argv) >= 3 and sys.argv[1] == "guess":
        print(guess(" ".join(sys.argv[2:])))
    else:
        print(__doc__)
