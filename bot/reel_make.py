"""Make a Reel (1080x1920, 30 fps, our own music, no voice) from a small scene file (2026-12-23).

    python bot/reel_make.py $WORK/reel.json --check     # ~10 s: only check-reel.jpg, one picture per scene: LOOK at it first
    python bot/reel_make.py $WORK/reel.json             # the finished video + check-reel.jpg cut from the video

Needs: pip install playwright numpy pillow imageio-ffmpeg (ffmpeg itself comes with imageio-ffmpeg).
reel.json:
{"video": "01-slug.mp4",
 "brand": "ai4k" | "ca" | "de",
 "lang": "ckb" | "kmr" | "duo",            # duo = both dialects on every scene (Kurdemalan, Kurdemalan DE)
 "look": "panel" | "full" | "frame",       # photo above a panel | photo on the whole screen | photo in a tilted frame
 "theme": one of THEMES[brand],            # colours
 "move": "slide" | "zoom" | "rise" | "wipe",   # how a scene comes in
 "music": {"mood": one of MOODS in reel_music.py (chosen by the FEELING of the story), "seed": 1},
 "source": "ZDNET",                        # written on the last scene
 "scenes": [
  {"k": "cv", "photo": "photos/a.jpg", "pos": "50% 40%", "credit": "cbc.ca", "t": "the hook", "b": "one short line",
   "kmr": {"t": "...", "b": "..."}},                                     # "kmr" only when lang = duo
  {"photo": …, "credit": …, "n": 1, "t": "title", "b": "text" or ["text", "text"], "l": ["point", "point"], "mark": "ok|no|num",
   "num": {"v": 81, "pre": "", "suf": "%"}, "p": "a pill", "bars": [["label", "value", 0.0-1.0]], "size": "130%", "d": seconds},
  {"k": "end", "photo": …, "t": "a question to the viewer", "b": "write it in the comments"}]}
"*word word*" = coloured words. "{Google Colab}" = Latin words that must stay together inside Sorani text.
"d" is not needed: every scene stays long enough to read (READ below) and changes on the beat of the music.
Exit 2 = a text is too long, a photo is missing or a scene is empty: the message says which one.
"""
import json, multiprocessing as mp, os, pathlib, shutil, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FPS, MIN_Z = 30, .7
READ = {"ckb": 2.2, "kmr": 2.8}      # words a second a reader needs (Kurmanji has more short words)
F, C, G = "#2e4a2b", "#f6ead3", "#c9a227"
# bg/tx/hi/sf = background, text, coloured words, soft surface; acc/on = circles and pills and the text on them; alt = every 2nd scene
THEMES = {
    "ai4k": {
        "forest": dict(bg=F, tx=C, hi="#e8c752", sf="#3f5f3a", acc=G, on=F, alt=dict(bg=C, tx=F, hi="#8a5a00", sf="#e6d7b4")),
        "olive": dict(bg="#4a5a2a", tx="#fbf3df", hi="#ffd98a", sf="#5f7038", acc="#e0a43a", on="#2f3a1a", alt=dict(bg="#fbf3df", tx="#3a4722", hi="#a24a12", sf="#e9dfc2")),
        "night": dict(bg="#0f2a2a", tx="#eaf6ee", hi="#7be0b5", sf="#1d4240", acc="#7be0b5", on="#0f2a2a", alt=dict(bg="#e6f3ec", tx="#0f2a2a", hi="#0b7a5b", sf="#cfe5da")),
        "sun": dict(bg="#7a3b12", tx="#fff3df", hi="#ffd166", sf="#94501f", acc="#ffd166", on="#5a2a0b", alt=dict(bg="#fff3df", tx="#5a2a0b", hi="#b4430c", sf="#f1dfbf")),
    },
    "ca": {
        "maple": dict(bg="#8f1d1d", tx="#fff6ee", hi="#ffd24a", sf="#a83333", acc="#ffd24a", on="#5c0f0f", alt=dict(bg="#fff6ee", tx="#4a1212", hi="#c02626", sf="#f0ddd0")),
        "pacific": dict(bg="#0d3b56", tx="#f1f8fb", hi="#ffd24a", sf="#1c5474", acc="#ffd24a", on="#0d3b56", alt=dict(bg="#eef6f9", tx="#0d3b56", hi="#c2351f", sf="#d3e5ec")),
        "cedar": dict(bg="#14463c", tx="#f3f8f1", hi="#ffb86b", sf="#23604f", acc="#ffb86b", on="#14463c", alt=dict(bg="#f3f1e4", tx="#14463c", hi="#b3471b", sf="#dfe0cb")),
        "snow": dict(bg="#1c2a4a", tx="#f4f7ff", hi="#8fd3ff", sf="#2f416b", acc="#8fd3ff", on="#1c2a4a", alt=dict(bg="#f4f7ff", tx="#1c2a4a", hi="#c02626", sf="#dbe4f7")),
    },
    "de": {
        "gold": dict(bg="#1a1b1f", tx="#f7f5ee", hi="#ffce00", sf="#33353c", acc="#ffce00", on="#1a1b1f", alt=dict(bg="#f7f3e3", tx="#1a1b1f", hi="#c40000", sf="#e6dfc6")),
        "brick": dict(bg="#6e1212", tx="#fff5ea", hi="#ffce00", sf="#872424", acc="#ffce00", on="#4d0a0a", alt=dict(bg="#fff5ea", tx="#3b0c0c", hi="#c40000", sf="#efdccb")),
        "steel": dict(bg="#22343f", tx="#f2f7f8", hi="#ffce00", sf="#38505e", acc="#ffce00", on="#22343f", alt=dict(bg="#eef3f4", tx="#22343f", hi="#b3260e", sf="#d5e0e4")),
        "forest": dict(bg="#1d3b2c", tx="#f5f6ec", hi="#ffd84d", sf="#2f5541", acc="#ffd84d", on="#1d3b2c", alt=dict(bg="#f5f3e2", tx="#1d3b2c", hi="#b03a10", sf="#dfe0c8")),
    },
}
NAMES = {  # badge: big name, small line, handle
    ("ai4k", "ckb"): ("AI4Kurdistan", "ژیریی دەستکرد بۆ کوردستان", "@AI4Kurdistan"),
    ("ai4k", "kmr"): ("AI4Kurdistan", "Jîriya Çêkirî ji bo Kurdistanê", "@ai4kurdistan_k"),
    ("ca", "duo"): ("کوردەماڵان", "KURDEMALAN CANADA", "@kurdemalan.ca"),
    ("de", "duo"): ("کوردەماڵان", "KURDEMALAN DE", "@kurdemalan.de"),
}
SRC = {"ckb": "سەرچاوە", "kmr": "Çavkanî", "duo": "سەرچاوە / Çavkanî"}
MOVES = ("slide", "zoom", "rise", "wipe")


def stop(msg):
    print("STOP:", msg); sys.exit(2)


def words(x):
    b = x.get("b") or []
    s = [x.get("t", "")] + ([b] if isinstance(b, str) else list(b)) + list(x.get("l") or []) + [x.get("p") or ""]
    s += [f"{a} {v}" for a, v, _ in x.get("bars") or []]
    return sum(len(w.split()) for w in s) + (1 if x.get("num") else 0)


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def prepare(path, tmp):
    from PIL import Image
    d = json.loads(path.read_text(encoding="utf-8")); W = path.parent
    brand, lang = d.get("brand"), d.get("lang")
    if (brand, lang) not in NAMES:
        stop(f"brand {brand!r} with lang {lang!r}: use one of {sorted(NAMES)}")
    if d.get("theme") not in THEMES[brand]:
        stop(f"theme must be one of {list(THEMES[brand])}")
    if d.get("look") not in ("panel", "full", "frame") or d.get("move") not in MOVES:
        stop("look must be panel, full or frame, and move one of " + ", ".join(MOVES))
    from reel_music import MOODS, beat_of
    mu = d.get("music") or {}
    if mu.get("mood") not in MOODS or not isinstance(mu.get("seed"), int):
        stop(f'music must be {{"mood": one of {list(MOODS)}, "seed": a whole number}}')
    from today import reels
    others = [r for f, r in reels() if f.resolve() != W.resolve()]
    if any((r.get("music") or {}) == mu for r in others):
        stop(f"the music {mu['mood']} #{mu['seed']} was already in another Reel: take a new seed")
    mine = [r for r in others if r.get("brand") == brand]
    if mine and (mine[-1].get("look"), mine[-1].get("theme")) == (d["look"], d["theme"]):
        stop(f"the page's last Reel had the same look and theme ({d['look']}, {d['theme']}): change one of them")
    if brand != "ai4k" and mine and (mine[-1].get("music") or {}).get("mood") == mu["mood"]:   # the owner, 2026-12-28
        stop(f"the page's last Reel also had «{mu['mood']}» music: take the next mood that fits this story's feeling (reel_music.py)")
    S = d["scenes"]
    if S[0].get("k") != "cv" or S[-1].get("k") != "end":
        stop('the first scene must be {"k": "cv"} and the last one {"k": "end"}')
    half = 2 * beat_of(mu["mood"], mu["seed"]); t = 0; seen = set()
    for i, s in enumerate(S):
        f = W / s.get("photo", "")
        if not s.get("photo") or not f.is_file():
            stop(f"scene {i + 1}: the photo {s.get('photo')!r} is missing")
        if s["photo"] in seen and s.get("k") != "end":
            stop(f"scene {i + 1}: {s['photo']} is already in another scene; every scene needs its own photo")
        seen.add(s["photo"])
        if not s.get("credit") and s.get("k") != "end":
            stop(f"scene {i + 1}: write the photo's «credit» (the site it came from)")
        if lang == "duo" and not (s.get("kmr") or {}).get("t"):
            stop(f"scene {i + 1}: lang is duo, so it needs a «kmr» object with the Kurmanji text")
        im = Image.open(f).convert("RGB")
        if min(im.size) < 600:
            print(f"WARN scene {i + 1}: {s['photo']} is only {im.size[0]}x{im.size[1]} px and may look blurred: look for a bigger one")
        im.thumbnail((2200, 2600)); im.save(tmp / f"p{i}.jpg", quality=90); s["img"] = f"p{i}.jpg"
        n = max(words(s) / READ["kmr" if lang == "kmr" else "ckb"], words(s.get("kmr") or {}) / READ["kmr"])
        need = s.get("d") or max(3.0, n + (1.4 if s.get("k") != "end" else 2.5))
        s["d"] = round(max(1, round(need / half + .15)) * half, 4); s["a"] = round(t, 4); t += s["d"]
        s["b"] = [s["b"]] if isinstance(s.get("b"), str) else (s.get("b") or [])
        if s.get("kmr"):
            s["kmr"]["b"] = [s["kmr"]["b"]] if isinstance(s["kmr"].get("b"), str) else (s["kmr"].get("b") or [])
    d["total"] = round(t, 3)
    return d


def mark():
    L = [[(18, 28), (18, 72)], [(50, 16), (50, 50), (50, 84)], [(82, 34), (82, 66)]]
    return ('<svg viewBox="0 0 100 100"><g stroke="var(--btx)" stroke-width="3" opacity=".75">'
            + "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>' for i in range(2) for a in L[i] for b in L[i + 1]) + "</g>"
            + "".join(f'<circle cx="{x}" cy="{y}" r="8.5" fill="{"var(--acc)" if k == 1 else "var(--btx)"}"/>' for k, l in enumerate(L) for x, y in l) + "</svg>")


def page(d):
    th, (nm, sub, handle) = THEMES[d["brand"]][d["theme"]], NAMES[d["brand"], d["lang"]]
    v = lambda t: ";".join(f"--{k}:{x}" for k, x in t.items() if k != "alt")
    import fontcheck; fontcheck.check()
    html = (HERE / "reel_page.tpl").read_text(encoding="utf-8")
    cfg = {"scenes": d["scenes"], "look": d["look"], "move": d["move"], "lang": d["lang"], "T": d["total"], "name": nm, "sub": sub,
           "handle": handle, "source": f"{SRC[d['lang']]}: ", "src": d.get("source", ""), "mark": mark() if d["brand"] == "ai4k" else ""}
    rep = {"/*ROOT*/": v(th) + f";--btx:{th['tx']};--bbg:{th['bg']};--bhi:{th['hi']}", "/*ALT*/": v({**th, **th["alt"]}),
           "FONTS/": (HERE / "fonts").as_uri() + "/", "/*CFG*/": json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")}
    for a, b in rep.items():
        html = html.replace(a, b)
    return html


def shoot(job):
    """One browser: draw the frames of this job. Returns the fit report [scene, scale]."""
    tmp, frames, scale, out = job
    from playwright.sync_api import sync_playwright
    from render import launch_chromium
    with sync_playwright() as pw:
        exe = os.environ.get("REEL_CHROMIUM")          # only for a computer whose browser Playwright does not know
        b = pw.chromium.launch(executable_path=exe) if exe else launch_chromium(pw)
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto((pathlib.Path(tmp) / "r.html").as_uri())
        fit = pg.evaluate("ready()")
        for n, name in frames:
            pg.evaluate(f"seek({n / FPS})")
            pg.screenshot(path=str(pathlib.Path(tmp) / out / name), type="jpeg", quality=92)
        b.close()
    return fit


def run(tmp, frames, out, workers):
    (tmp / out).mkdir(exist_ok=True)
    k = max(1, min(workers, len(frames)))
    with mp.Pool(k) as po:
        return po.map(shoot, [(str(tmp), frames[i::k], 1, out) for i in range(k)])[0]


def sheet(files, dst, cols):
    from PIL import Image
    ims = [Image.open(f).convert("RGB").resize((360, 640)) for f in files]
    W = Image.new("RGB", (cols * 368, -(-len(ims) // cols) * 648), "#888")
    for i, im in enumerate(ims):
        W.paste(im, (i % cols * 368 + 4, i // cols * 648 + 4))
    W.save(dst, quality=88)


def main():
    path = pathlib.Path([a for a in sys.argv[1:] if not a.startswith("--")][0]).resolve()
    t0, cpu = time.time(), max(2, min(12, os.cpu_count() or 2))
    chk = path.with_name(f"check-{path.stem}.jpg")
    with tempfile.TemporaryDirectory(prefix="reel-") as td:
        tmp = pathlib.Path(td); d = prepare(path, tmp); S = d["scenes"]
        (tmp / "r.html").write_text(page(d), encoding="utf-8")
        times = [0.0] + [s["a"] + s["d"] - .35 for s in S] + [S[1]["a"] + .25]
        fit = run(tmp, [(int(t * FPS), f"{i:03d}.jpg") for i, t in enumerate(times)], "c", min(4, cpu))
        sheet([tmp / "c" / f"{i:03d}.jpg" for i in range(len(times))], chk, 5)
        print(f"{len(S)} scenes, {d['total']:.1f} s, music {d['music']['mood']} #{d['music']['seed']}")
        for i, s in enumerate(S):
            print(f"  scene {i + 1}: {s['a']:.1f}-{s['a'] + s['d']:.1f} s, text size {fit[i]:.0%}" + ("   <- TOO LONG" if fit[i] < MIN_Z else ""))
        if min(fit) < MIN_Z:
            stop("shorten the text of the scenes marked TOO LONG and run again")
        if not 20 <= d["total"] <= 120:
            print(f"WARN: {d['total']:.0f} s. A Reel here is 30 to 90 s: use fewer scenes or shorter texts." if d["total"] > 120 else "WARN: very short")
        if "--check" in sys.argv:
            print("LOOK at", chk, "(first and last picture: second 0 and a scene change). Then run without --check."); return
        n = int(round(d["total"] * FPS)); print("drawing", n, "frames with", cpu, "browsers ..."); sys.stdout.flush()
        run(tmp, [(i, f"{i:05d}.jpg") for i in range(n)], "f", cpu)
        if len(list((tmp / "f").glob("*.jpg"))) != n:
            stop("some frames are missing: run it again")
        from reel_music import make, save
        save(tmp / "m.wav", *make(d["total"], d["music"]["mood"], d["music"]["seed"], [s["a"] for s in S[1:]]))
        out = path.with_name(d["video"])
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "f/%05d.jpg"), "-i", str(tmp / "m.wav"),
                        "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                        "-maxrate", "6M", "-bufsize", "12M", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "160k",
                        "-t", f"{d['total']}", "-movflags", "+faststart", str(out)], check=True)
        # look at the finished file, not at our own drawings: the end of every scene, and every change
        (tmp / "v").mkdir(); fs = []
        for i, t in enumerate(sorted([s["a"] + s["d"] - .4 for s in S] + [s["a"] + .3 for s in S[1:]])):
            f = tmp / "v" / f"{i:03d}.jpg"; fs.append(f)
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1", str(f)], check=True)
        sheet(fs, chk, 8)
        cover = int(min(S[0]["d"] - .4, 3.0) * 1000)
        print(f"DONE {out.name}: {d['total']:.1f} s, {out.stat().st_size / 1e6:.1f} MB, made in {time.time() - t0:.0f} s. "
              f"\"thumb_offset\": {cover}. LOOK at {chk} before publishing.")


if __name__ == "__main__":
    main()
