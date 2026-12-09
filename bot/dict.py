"""The owner's Kurdish dictionary as a writing guide (the data lives in the PRIVATE repo kurdglobal/kurdemalan-private).

Usage:
  python bot/dict.py en "sumac"            # Kurdish words whose English meaning contains "sumac"  -> pick the Kurdish word from here
                                           # (the owner's own word lists, e.g. sports, are shown FIRST and are the rule)
  python bot/dict.py ku "سماق"             # entries for a Kurdish word (exact, then words starting with it)
  python bot/dict.py check FILE_OR_TEXT    # Kurdish words in a text/posts.json that are NOT in the dictionary, with close suggestions

`check` strips common Sorani suffixes (ەکە، ەکان، ی، یش، ەوە ...) before looking a word up, so «سماقی» counts as «سماق».
A word reported by `check` is not always wrong (names, new words, verb forms), but every one must be looked at again.
"""
import difflib, json, os, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
CANDIDATES = [os.environ.get("KM_DICT", ""),
              HERE.parent.parent / "kurdemalan-private/dict/kurdish_dictionary.json",
              HERE.parent / "kurdemalan-private/dict/kurdish_dictionary.json",
              pathlib.Path("/home/user/kurdemalan-private/dict/kurdish_dictionary.json")]


def load():
    for c in CANDIDATES:
        if c and pathlib.Path(c).is_file():
            return json.loads(pathlib.Path(c).read_text(encoding="utf-8"))
    raise SystemExit("Dictionary not found (needs the private repo kurdglobal/kurdemalan-private checked out next to this one, "
                     "or KM_DICT=path). Without it, be extra careful with word choice.")


SUFFIXES = sorted("""ەکانیشمان ەکانیان ەکانمان ەکانتان ەکانی ەکانە ەکان ەکەیان ەکەمان ەکەی ەکەش ەکە ێکی ێک یەکی یەک
یان یانە ییەکان ییەکە ییە یی یش ەش ەوە وە دا کانی کان کەی کە انی انە ان ەی یە ی ە م ت ن مان تان""".split(), key=len, reverse=True)
VERB = re.compile(r"^(دە|نە|نا|مە|ب)\S{1,}(ێت|ات|ن|ێن|ین|یت|م|ە|ەوە|ێتەوە|اتەوە|نەوە|رێت|رێن|را|ران|راوە|وە|وو)$")
WORD = re.compile(r"[ؠ-ۿ‌]+")


def stems(w):
    w = w.replace("‌", "")
    out = [w]
    for _ in range(3):
        for s in SUFFIXES:
            for x in list(out):
                if x.endswith(s) and len(x) - len(s) >= 2 and x[: -len(s)] not in out:
                    out.append(x[: -len(s)])
    return out


def glossaries():
    """The owner's own word lists (private repo dict/glossary_*.json): [category, English, Sorani, Kurmanji] rows."""
    for c in CANDIDATES:
        if c and pathlib.Path(c).is_file():
            out = []
            for g in sorted(pathlib.Path(c).parent.glob("glossary_*.json")):
                out += json.loads(g.read_text(encoding="utf-8"))["terms"]
            return out
    return []


def main():
    if len(sys.argv) < 3:
        print(__doc__); return
    cmd, arg = sys.argv[1], " ".join(sys.argv[2:])
    d = load()
    if cmd == "en":
        q = arg.lower()
        own = [t for t in glossaries() if re.search(r"\b" + re.escape(q), t[1].lower())]
        for t in own:
            print(f"OWNER'S LIST (use this): {t[1]}  =  {t[2]}  |  Kurmanji: {t[3]}")
        hits = [x for x in d if re.search(r"\b" + re.escape(q) + r"\b", x["En"].lower())]
        hits.sort(key=lambda x: (len(x["En"]), len(x["Ku"])))
        for x in hits[:25]:
            print(f'{x["Ku"]}  =  {x["En"][:160]}')
        if not hits:
            print("no entry")
    elif cmd == "ku":
        ex = [x for x in d if x["Ku"] == arg]
        st = [x for x in d if x["Ku"].startswith(arg) and x["Ku"] != arg][:15]
        for x in ex + st:
            print(f'{x["Ku"]}  =  {x["En"][:160]}')
        if not ex:
            print("(no exact entry) close:", "، ".join(difflib.get_close_matches(arg, [x["Ku"] for x in d], 8, 0.75)))
    elif cmd == "check":
        p = pathlib.Path(arg)
        text = p.read_text(encoding="utf-8") if p.is_file() else arg
        if p.suffix == ".json":
            j = json.loads(text)
            text = "\n".join(" ".join([q.get("title", ""), " ".join(q.get("points") or []), q.get("caption", ""), q.get("sub", "")])
                             for q in j.get("posts", []))
        known = {x["Ku"].replace("‌", "") for x in d}
        for x in d:  # also index each word of multi-word entries, and the joined form (ڕادەست کردن -> ڕادەستکردن)
            for w in x["Ku"].split():
                known.add(w.replace("‌", ""))
            known.add(x["Ku"].replace(" ", "").replace("‌", ""))
        seen, unknown = set(), []
        for w in WORD.findall(text):
            if w in seen or len(w) < 2:
                continue
            seen.add(w)
            if VERB.match(w):  # conjugated verbs (دەکرێت، نەکراوە، بکات ...) are not checked
                continue
            if not any(s in known for s in stems(w)):
                unknown.append(w)
        allk = list(known)
        for w in unknown:
            sug = difflib.get_close_matches(stems(w)[-1], allk, 4, 0.8)
            print(f"? {w}" + (f"   ~ {'، '.join(sug)}" if sug else ""))
        print(f"{len(unknown)} of {len(seen)} words not found in the dictionary.")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
