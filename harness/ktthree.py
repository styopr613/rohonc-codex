"""ktthree.py -- the Rohonc Codex, the Voynich manuscript and the Codex Seraphinianus on the same three tests.

    ../.venv/bin/python ktthree.py        # writes ../work/three/compare.json

WHY

The Codex Seraphinianus is the one book of the three whose author is alive and
says the writing means nothing. That makes it an anchor: whatever a test says
about the Seraphinianus is what that test says about writing known to be
invented. Real prose, run through the same tests, is the anchor at the other
end. The question is where the Rohonc Codex and the Voynich manuscript fall
between the two. This cannot show that a book is language. It can show which
anchor a book stands with on each test.

THE TEXTS -- one token is one space-delimited word in all of them

    rohonc         Kiraly and Tokai's transcription (rohonc_kt.py), 441 pages
    voynich        Takahashi's EVA transliteration, running paragraph text
    seraph         Marco Ponzi's machine reading (see ktseraph.py; 18% of letters wrong)
    italian        Italian prose poured into the Seraphinianus's layout
    italian_noisy  the same with 18% of its letters replaced at random
    latin          Latin prose (Augustine) poured into the Rohonc's layout

A page is a list of lines; a line is a list of words. Paragraph and text-area
marks are ignored here so that all six are handled the same way.

THE BARS -- written on 2026-12-12 before the first run. They do not move.

  A. WORD PAIRS ACROSS THE LINE BREAK. Not run here. The figures are read from
     the saved runs (work/voynich/page.json, work/seraphinianus/page.json) so
     they agree with what is already published. The bar is ktseraph.py's:
     z >= 3 carries over, z < 2 starts fresh.

  B. THE SAME WORD TWICE IN A ROW. The share of neighbouring word pairs inside
     a line that are one word written twice, against the same words shuffled
     across the whole book into the same line lengths (30 shuffles).
     An outside study of the Seraphinianus (Jackson, 2026) found every natural
     language it sampled far BELOW chance (0.00 to 0.45 of it: grammar does
     not say "the the") and the Seraphinianus above it (2.24 times).
       USABLE          italian and latin both come out at or below 0.6.
       HELD DOWN       ratio <= 0.6, as in the languages sampled.
       PILED UP        ratio >= 1.5, as in the Seraphinianus.
       NOT CALLED      anything between. A near miss is a miss.
     Misreading can hide a repeat but cannot make one, so a noisy text's
     figure is a floor.

  C. WORD ORDER. Among neighbouring pairs of two DIFFERENT words inside a line,
     the share whose ordered pair is written at least twice in the book,
     against the same words shuffled inside each page with the line lengths
     kept (30 shuffles). Shuffling inside the page keeps each page's own
     vocabulary, so only the order of the words is destroyed. Leaving out
     same-word pairs keeps test B's habit out of this one.
       USABLE          italian_noisy still shows ORDER.
       ORDER           z >= 5 and the share is at least 1.25 times the shuffled one.
       NO ORDER        z < 2.
       NOT CALLED      otherwise.

Everything is seeded. A rerun gives the same file.
"""
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "work", "three", "compare.json")
SEED = 20261213
SHUFFLES = 30

sys.path.insert(0, HERE)
os.chdir(HERE)
import ktvoynich as KV  # noqa: E402
import ktseraph as KS   # noqa: E402


def flat(pages):
    """pages -> paragraphs -> lines  becomes  pages -> lines."""
    return [[l for para in page for l in para if l] for page in pages]


def poured(pages, stream):
    out, i = [], 0
    for page in pages:
        pg = []
        for ln in page:
            pg.append(stream[i:i + len(ln)]); i += len(ln)
        out.append(pg)
    assert i <= len(stream), "the reference text is too short for this layout"
    return out


def load():
    import crossline, rohonc_kt
    rng = random.Random(SEED)
    roh = [[l for l in pg if l] for pg in crossline.from_rohonc(rohonc_kt.load())]
    voy = flat(KV.voynich(os.path.join(KV.D, "IT2a-n.txt")))
    cs4 = KS.seraph()
    ser = flat(cs4)
    it_stream = KV._clean(open(KS.ITALIAN, encoding="utf-8").read())
    it4 = KS.poured(cs4, it_stream)
    it = flat(it4)
    itn = flat(KS.damaged(it4, rng))
    la_stream = KV._clean(open(os.path.join(KV.D, "ref", "confessions_lat.txt"), encoding="utf-8").read())
    la = poured(roh, la_stream)
    return [("rohonc", "The Rohonc Codex (Király and Tokai's words)", roh),
            ("voynich", "The Voynich manuscript (Takahashi)", voy),
            ("seraph", "The Codex Seraphinianus (Ponzi's machine reading)", ser),
            ("italian", "Italian prose", it),
            ("italian_noisy", "Italian prose, 18% of letters damaged", itn),
            ("latin", "Latin prose", la)]


def facts(pages):
    ws = [w for p in pages for l in p for w in l]
    c = Counter(ws)
    return {"pages": len(pages), "lines": sum(len(p) for p in pages), "words": len(ws), "types": len(c),
            "once_pct": round(100 * sum(1 for v in c.values() if v == 1) / len(c), 1)}


def stats(vals):
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    return m, sd


def twice(pages, rng):
    def rate(pgs):
        hit = tot = 0
        for p in pgs:
            for l in p:
                for a, b in zip(l, l[1:]):
                    tot += 1; hit += a == b
        return 100 * hit / tot
    obs = rate(pages)
    ws = [w for p in pages for l in p for w in l]
    null = []
    for _ in range(SHUFFLES):
        rng.shuffle(ws)
        null.append(rate(poured(pages, ws)))
    m, sd = stats(null)
    same = sum(a == b for p in pages for l in p for a, b in zip(l, l[1:]))
    return {"obs": round(obs, 3), "chance": round(m, 3), "ratio": round(obs / m, 2) if m else None,
            "z": round((obs - m) / sd, 1) if sd else 0.0,
            "same": same, "pairs": sum(len(l) - 1 for p in pages for l in p if len(l) > 1)}


def example(pages):
    """The first line of six to nine words with exactly one doubled word of three letters or more: something to show."""
    for pi, p in enumerate(pages):
        for l in p:
            at = [i for i, (a, b) in enumerate(zip(l, l[1:])) if a == b]
            if 6 <= len(l) <= 9 and len(at) == 1 and len(l[at[0]]) >= 3 and all(c.isalpha() for w in l for c in w):
                return {"page": pi + 1, "line": l, "at": at[0]}
    return None


def order(pages, rng):
    def rate(pgs):
        pairs = [(a, b) for p in pgs for l in p for a, b in zip(l, l[1:]) if a != b]
        c = Counter(pairs)
        return 100 * sum(1 for x in pairs if c[x] >= 2) / len(pairs)
    obs = rate(pages)
    null = []
    for _ in range(SHUFFLES):
        sh = []
        for p in pages:
            ws = [w for l in p for w in l]
            rng.shuffle(ws)
            sh.append(poured([p], ws)[0])
        null.append(rate(sh))
    m, sd = stats(null)
    return {"obs": round(obs, 2), "shuffled": round(m, 2), "ratio": round(obs / m, 2) if m else None,
            "z": round((obs - m) / sd, 1) if sd else 0.0}


def build():
    texts = load()
    rng = random.Random(SEED + 1)
    out = {"_about": {"seed": SEED, "shuffles": SHUFFLES}, "facts": {i: facts(p) for i, _, p in texts},
           "labels": {i: lab for i, lab, _ in texts}}
    out["twice"] = {i: twice(p, rng) for i, _, p in texts}
    out["order"] = {i: order(p, rng) for i, _, p in texts}
    out["examples"] = {i: example(p) for i, _, p in texts if i in ("voynich", "seraph")}

    # test A, from the saved runs
    v = json.load(open(os.path.join(ROOT, "work", "voynich", "page.json"), encoding="utf-8"))
    s = json.load(open(os.path.join(ROOT, "work", "seraphinianus", "page.json"), encoding="utf-8"))
    VX = {r["id"]: r for r in v["cross"]}
    SX = {r["id"]: r for r in s["cross"]}
    out["cross"] = {"rohonc": VX["rohonc"], "voynich": VX["voynich"], "seraph": SX["seraph"],
                    "italian": SX["prose_clean"], "italian_noisy": SX["prose_noisy"],
                    "italian_on_voynich_layout": VX["natlang_italian"], "latin_on_voynich_layout": VX["natlang_latin"]}

    T, O = out["twice"], out["order"]
    ver = {"twice_usable": T["italian"]["ratio"] <= 0.6 and T["latin"]["ratio"] <= 0.6,
           "order_usable": O["italian_noisy"]["z"] >= 5 and O["italian_noisy"]["ratio"] >= 1.25}
    for i in ("rohonc", "voynich", "seraph"):
        r = T[i]["ratio"]
        ver[f"twice_{i}"] = ("NOT USABLE" if not ver["twice_usable"] else "HELD DOWN" if r <= 0.6
                             else "PILED UP" if r >= 1.5 else "NOT CALLED")
        z, q = O[i]["z"], O[i]["ratio"]
        ver[f"order_{i}"] = ("NOT USABLE" if not ver["order_usable"] else "ORDER" if z >= 5 and q >= 1.25
                             else "NO ORDER" if z < 2 else "NOT CALLED")
        z2 = out["cross"][i]["n2"]["z"]
        ver[f"cross_{i}"] = "CARRIES OVER" if z2 >= 3 else "STARTS FRESH" if z2 < 2 else "NOT CALLED"
    out["verdict"] = ver
    return out


def show(d):
    ids = ("rohonc", "voynich", "seraph", "italian", "italian_noisy", "latin")
    print("FACTS")
    for i in ids:
        print(f"    {i:<14} {d['facts'][i]}")
    print("\nA. WORD PAIRS ACROSS THE LINE BREAK   % also written inside a line: observed / shuffled / z   (saved runs)")
    for i, r in d["cross"].items():
        print(f"    {i:<26} " + "   ".join(f"n={n}: {r[f'n{n}']['obs']} / {r[f'n{n}']['chance']} / z {r[f'n{n}']['z']}"
                                             for n in (2, 4, 6) if f"n{n}" in r))
    print("\nB. THE SAME WORD TWICE IN A ROW   % of neighbouring pairs: observed / chance / ratio / z")
    for i in ids:
        r = d["twice"][i]
        print(f"    {i:<14} {r['obs']:>7} / {r['chance']:>7} / {r['ratio']:>5} / z {r['z']}")
    print("\nC. WORD ORDER   % of different-word pairs written at least twice: observed / shuffled in page / ratio / z")
    for i in ids:
        r = d["order"][i]
        print(f"    {i:<14} {r['obs']:>6} / {r['shuffled']:>6} / {r['ratio']:>5} / z {r['z']}")
    print("\nVERDICTS")
    for k, val in d["verdict"].items():
        print(f"    {k:<16} {val}")


def main():
    d = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True))
    show(d)
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
