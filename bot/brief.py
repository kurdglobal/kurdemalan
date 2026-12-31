"""Everything a maker run needs besides DAILY9.md, in ONE command (2026-12-31, the owner: use less of the Claude plan, but keep 9 good stories).

    python bot/brief.py ca | de

Prints today's state (today.py) and only those parts of the rule files that a maker run needs. The rest of PROMPT.md / DE_PROMPT.md is old or about
other jobs: do not open those files. Nothing is shortened: the parts are printed as they stand in the files.
"""
import datetime, pathlib, re, subprocess, sys

BOT = pathlib.Path(__file__).parent
PAUSE_UNTIL = "2027-01-02T09:00:00+00:00"     # the weekly limit is full until then: a maker run would break off in the middle
PARTS = {      # file -> the beginnings of the headings to print
    "ca": [("DAILY3.md", ["## 3. The Kurdish", "## 3a.", "## 4."]),
           ("PROMPT.md", ["## BRITISH COLUMBIA FIRST", "## RED LINE", "## Not so much", "#   export KM_DICT", "## 2. Accuracy", "## 3. Write posts.json",
                          "### 3b. Photos", "### 3b-2.", "### Hashtags", "### 3d.", "## 4. Render"])],
    "de": [("DAILY3.md", ["## 3. The Kurdish", "## 3a.", "## 4."]),
           ("DE_PROMPT.md", None),
           ("PROMPT.md", ["## RED LINE", "## Not so much", "### Hashtags", "### 3d."])],
}


def parts(name, want):
    s = re.split(r"(?m)^(?=#{1,3} )", (BOT / name).read_text(encoding="utf-8"))
    if want is None:
        return "".join(s)
    lost = [w for w in want if not any(p.startswith(w) for p in s)]
    if lost:
        raise SystemExit(f"brief.py: these headings are not in {name} any more: {lost}. Read the file itself and say so in the report.")
    return "".join(p for p in s if any(p.startswith(w) for w in want))


def main():
    page = sys.argv[1] if len(sys.argv) > 1 else ""
    if page not in PARTS:
        raise SystemExit("use: python bot/brief.py ca | de")
    if "--force" not in sys.argv and datetime.datetime.now(datetime.timezone.utc) < datetime.datetime.fromisoformat(PAUSE_UNTIL):
        print(f"PAUSED until {PAUSE_UNTIL} (the owner's weekly Claude limit). Make nothing, read nothing more, say so in one line and stop."); return
    for name, want in PARTS[page]:
        print(f"\n######## bot/{name}{'' if want is None else ' (the parts for this run)'}\n" + parts(name, want))
    print("\n######## the state now\n", flush=True)
    subprocess.run([sys.executable, str(BOT / "today.py"), page])


if __name__ == "__main__":
    main()
