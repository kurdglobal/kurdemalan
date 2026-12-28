"""Our own music for Reels, made from sine waves and noise: nobody can claim it (2026-12-23).

    python bot/reel_music.py OUT.wav SECONDS MOOD SEED        # listen / test

MOOD (choose it by the FEELING of the story; the owner, 2026-12-28: «لە مووزیکی جیاواز بەپێی هەیەجانی هەواڵەکە کەڵک وەربگرە»):
  urgent  = something happens now: a storm, a strike, a deadline in a few days      tense = a warning, a scam, a danger
  pulse   = a serious new rule, a fine, a legal duty                                calm  = a guide, steps, how a thing works
  hope    = help, support, a way out of a problem                                   lift  = an opportunity: jobs, grants, open doors
  epic    = big nature, history, a record, a big decision                           bright = a season, a city event, winter lights
  feast   = a Kurdish occasion, Newroz, a festival (frame drum and saz)              playful = customs, curious facts, children, food
  warm    = people, neighbours, family life                                         tender = old age, illness, loneliness, remembrance
Every SEED gives another key, chord order, melody pattern and sound, so
two Reels never have the same music. make(seconds, mood, seed, cuts) returns (samples, sample rate); `cuts` = the seconds
where the picture changes (a soft whoosh is put there). beat_of(mood, seed) = seconds per beat: reel_make.py cuts on it.
"""
import sys, wave
import numpy as np

SR = 44100
# tempo range, scale chords as semitones from the key, drums, how bright the lead is, pad level
MOODS = {
    "calm":   dict(bpm=(90, 98),   prog=["m7:0 M7:-4 M7:3 M:-2", "m7:0 m7:5 M7:-4 M:-2"], drums="soft", lead=("pluck", "bell"), pad=.034),
    "bright": dict(bpm=(108, 118), prog=["M:0 M:7 m:9 M:5", "M:0 M:5 m:9 M:7"], drums="four", lead=("pluck", "marimba"), pad=.026),
    "warm":   dict(bpm=(78, 88),   prog=["M7:0 m7:9 M7:5 M:7", "M7:5 M:7 m7:4 m7:9"], drums="brush", lead=("epiano", "bell"), pad=.036),
    "pulse":  dict(bpm=(100, 108), prog=["m:0 m:0 M:-4 M:-2", "m:0 M:3 M:-2 m:5"], drums="tight", lead=("pluck", "epiano"), pad=.032),
    "lift":   dict(bpm=(116, 124), prog=["m:9 M:5 M:0 M:7", "M:5 M:7 m:9 M:0"], drums="four", lead=("marimba", "bell"), pad=.026),
    "hope":   dict(bpm=(92, 102),  prog=["M:0 m:4 M:5 M:7", "M:0 M:7 M:5 M:7"], drums="soft", lead=("epiano", "pluck"), pad=.034),
    "urgent":  dict(bpm=(126, 134), prog=["m:0 M:-4 m:5 M:-2", "m:0 m:0 m:5 M:-5"], drums="drive", lead=("pluck", "epiano"), pad=.030),
    "tense":   dict(bpm=(92, 98),   prog=["m:0 m:0 M:1 m:0", "m:0 M:-4 m:0 M:1"], drums="tick", lead=("bell", "epiano"), pad=.045),
    "epic":    dict(bpm=(80, 88),   prog=["m:0 M:-4 M:3 M:-2", "m:0 M:3 M:-4 M:-2"], drums="epic", lead=("strings", "epiano"), pad=.050),
    "feast":   dict(bpm=(104, 114), prog=["m:0 M:1 m:0 m:-2", "m:0 m:-2 M:1 m:0"], drums="daf", lead=("saz", "saz"), pad=.022),
    "playful": dict(bpm=(118, 126), prog=["M:0 m:9 m:2 M:7", "M:0 M:5 M:0 M:7"], drums="skip", lead=("marimba", "pluck"), pad=.018),
    "tender":  dict(bpm=(66, 74),   prog=["M7:0 m7:4 M7:5 M:0", "m7:9 M7:5 M:0 M:7"], drums="none", lead=("epiano", "bell"), pad=.040),
}
# drums: kick beats, kick level, snare/clap beats, snare level, hats per bar, bass beats
DRUMS = {
    "soft": ((0, 2), .46, (1, 3), .06, 8, (0, 1.5, 2.5)), "four": ((0, 1, 2, 3), .46, (1, 3), .06, 8, (.5, 1.5, 2.5, 3.5)),
    "tight": ((0, 1.5, 2), .46, (1, 3), .06, 16, (0, 1.5, 2.5)), "brush": ((0, 2), .3, (1, 3), .035, 8, (0, 1.5, 2.5)),
    "drive": ((0, 1, 2, 3), .5, (1, 3), .07, 16, (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)), "tick": ((0,), .5, (), 0, 4, (0,)),
    "epic": ((0, 1.5, 2, 3.5), .62, (2,), .05, 0, (0, 2)), "daf": ((0, 1.5, 2), .55, (1, 2.75, 3, 3.5), .07, 16, (0, 2)),
    "skip": ((0, 2.5), .4, (1, 3), .05, 8, (0, 1, 2, 3)), "none": ((), 0, (), 0, 0, (0,)),
}
CH = {"M": (0, 4, 7, 12), "m": (0, 3, 7, 12), "M7": (0, 4, 7, 11), "m7": (0, 3, 7, 10)}
ARPS = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 1, 2, 3, 1], [3, 1, 2, 0, 3, 2, 1, 2], [0, 3, 1, 3, 2, 3, 1, 3],
        [0, None, 2, 1, None, 3, 2, None], [0, 2, None, 3, 1, None, 2, 3]]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(SR * d)) / SR


def beat_of(mood, seed):
    lo, hi = MOODS[mood]["bpm"]
    return 60 / float(np.random.default_rng(1000 + seed).integers(lo, hi + 1))


def note(kind, m, d=.9):
    t = T(d); w = 2 * np.pi * hz(m) * t; a = np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02)
    if kind == "bell":
        return (np.sin(w) + .35 * np.sin(2.76 * w) * np.exp(-7 * t) + .2 * np.sin(5.4 * w) * np.exp(-12 * t)) * np.exp(-3.4 * t) * a * .8
    if kind == "marimba":
        return (np.sin(w) + .3 * np.sin(4 * w) * np.exp(-22 * t)) * np.exp(-8 * t) * a * 1.25
    if kind == "saz":                             # a long-necked lute: bright, with a quick second stroke
        x = sum(np.sin(k * w * (1 + .0004 * k * k)) * np.exp(-(3.2 + 1.5 * k) * t) / k ** 1.35 for k in range(1, 7))
        k = int(.07 * SR); x[k:] += .4 * x[:-k].copy()
        return x * a * .55
    if kind == "strings":
        return sum(np.sin(k * w + .25 * np.sin(2 * np.pi * 5.2 * t)) / k ** 1.4 for k in (1, 2, 3, 4)) * np.minimum(1, t / .16) * np.minimum(1, (d - t) / .3) * .6
    if kind == "epiano":
        return np.sin(w + 1.1 * np.sin(w) * np.exp(-5 * t)) * np.exp(-3 * t) * a * .9
    return (np.sin(w) + .5 * np.sin(2 * w) * np.exp(-6 * t) + .25 * np.sin(3 * w) * np.exp(-10 * t)) * np.exp(-5 * t) * a


def make(seconds, mood="calm", seed=1, cuts=()):
    M, rng, beat = MOODS[mood], np.random.default_rng(seed), beat_of(mood, seed)
    n = int(SR * seconds); L, R = np.zeros(n + SR * 6), np.zeros(n + SR * 6)

    def add(x, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if 0 <= i < len(L):
            k = min(len(x), len(L) - i)
            L[i:i + k] += x[:k] * g * (1 - max(0, pan)); R[i:i + k] += x[:k] * g * (1 + min(0, pan))

    def pad(ms, d):
        t = T(d); x = sum(np.sin(2 * np.pi * hz(m) * k * t + m) / (k ** 1.8) for m in ms for k in (1, 1.003, .997, 2))
        return x * np.minimum(1, t / .8) * np.minimum(1, (d - t) / .8) * (1 + .12 * np.sin(2 * np.pi * .4 * t))

    def bass(m, d):
        t = T(d); w = 2 * np.pi * hz(m) * t
        return (np.sin(w) + .3 * np.sin(2 * w)) * np.minimum(1, t / .01) * np.exp(-1.8 * t) * np.minimum(1, (d - t) / .03)

    def noise(d, k):
        t = T(d); return np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-k * t)
    t = T(.3); kick = np.sin(2 * np.pi * (46 * t + 2.2 * (1 - np.exp(-t * 32)))) * np.exp(-12 * t)
    key = 57 + int(rng.integers(-5, 6))
    progs = [[(c.split(":")[0], int(c.split(":")[1])) for c in p.split()] for p in M["prog"]]
    if rng.random() < .5:
        progs.reverse()
    arps = [ARPS[i] for i in rng.permutation(len(ARPS))[:3]]
    lead = M["lead"][int(rng.integers(0, 2))]
    bar, bars = 4 * beat, int(np.ceil(seconds / (4 * beat)))
    last = max(0, bars - 2)                       # the end card: chords only, then the last chord rings out
    for b in range(bars):
        q, root = progs[(b // 8) % 2][b % 4]; ch = [key + root + x for x in CH[q]]; t0 = b * bar
        while ch[0] < 53:
            ch = [x + 12 for x in ch]
        add(pad([m - 12 for m in ch[:3]] + [ch[0]], bar + .8), t0, M["pad"])
        if b >= last:
            for j, m in enumerate(ch):
                add(note(lead, m + 12, 3), t0 + j * .09, .16, (j - 1.5) * .2)
            add(bass(ch[0] - 24, 2), t0, .28); continue
        arp, brk = arps[(b // 4) % 3], b % 16 in (14, 15)
        for k, i in enumerate(arp):
            if i is not None:
                add(note(lead, ch[i] + 12, 1.6 if lead == "strings" else .9), t0 + k * beat / 2, .13 if k % 4 else .17, -.35 if k % 2 else .35)
                add(note(lead, ch[i] + 12), t0 + (k / 2 + .75) * beat, .035, .5 if k % 2 else -.5)
        if brk:
            continue
        kicks, kg, snares, sg, hats, basses = DRUMS[M["drums"]]
        for k in basses:
            add(bass(ch[0] - 24, beat * .9), t0 + k * beat, .28 if len(basses) < 8 else .2)
        for k in kicks:
            add(kick, t0 + k * beat, kg)
        for k in snares:
            add(noise(.16, 32), t0 + k * beat, sg)
        for k in range(hats):
            add(noise(.06, 70), t0 + k * 4 * beat / hats, .035 if k % 2 or hats == 4 else .016, .25)
    for c in cuts:                                # a soft whoosh under every picture change
        t = T(.6); x = noise(.6, 0); x = np.convolve(x, np.ones(6) / 6, "same") * np.sin(np.pi * t / .6) ** 3
        add(x, max(0, c - .25), .12)
    x = np.stack([L, R]); wet = np.zeros_like(x)
    for d, g in ((.037, .24), (.053, .2), (.083, .17), (.127, .13), (.193, .1), (.281, .07)):
        k = int(d * SR); wet[:, k:] += x[::-1, :-k] * g
    x = (x + wet)[:, :n]; f = min(n, int(1.6 * SR)); x[:, -f:] *= np.linspace(1, 0, f)
    # Phone speakers play almost nothing under 200 Hz: less bass and drum, more melody and air (2026-12-23)
    X = np.fft.rfft(x, axis=1); fr = np.fft.rfftfreq(x.shape[1], 1 / SR)
    x = np.fft.irfft(X * np.interp(fr, [0, 30, 70, 170, 330, 1500, 4000, SR / 2], [0, .2, .4, .45, 1, 1.3, 1.6, 1.4]), x.shape[1], axis=1)
    x = np.tanh(x / np.abs(x).max() * 1.4)
    return x * .8 / np.abs(x).max(), SR


def save(path, x, sr=SR):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x.T * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    save(sys.argv[1], *make(float(sys.argv[2]), sys.argv[3], int(sys.argv[4])))
    print("wrote", sys.argv[1])
