"""ktseraph.py -- the Voynich page's line tests, run on the Codex Seraphinianus.

    ../.venv/bin/python ktseraph.py        # writes ../work/seraphinianus/page.json

WHAT THIS IS, AND WHAT IT IS NOT

Luigi Serafini drew the Codex Seraphinianus in the 1970s and has said more than
once that its writing means nothing. So this is not an attempt to read it. It
is the same question the Voynich page asks, put to a book whose author says it
is invented writing: does the text carry on over the end of a line the way
prose does, or does each line start fresh?

THE TEXT

    data/ref/seraphinianus/CS_OCR_TRANSLITERATION.txt
    Marco Ponzi, 2023, github.com/marcoponzi/codex_seraphinianus_ocr
    sha256 a0df6dc711b5ead2bc44c06b1ae850de65443a55248f2dbdfe08bbc6e452c5a6

It is a machine reading of the page scans, not a hand transcription. Ponzi's
own figures: 18% of letters wrong on his validation set, about one word in four
read exactly right. He left out punctuation, labels and most titles. The file
is his and carries no licence, so it stays in data/ (not in the repository) and
only numbers come out of this program.

One token is one space-delimited word. One paragraph is one of his text areas.
Lines he commented out as duplicates are skipped. '.' and '?' at the edge of a
word are stripped (his '?' is "a rare glyph"; what '.' stands for is not
documented), and a word that is nothing else is dropped.

THE BARS -- written on 2026-12-12, before the first run. They do not move.

A machine reading this noisy can hide a real effect. So every verdict needs a
control that shows the test still works at this noise level:

    PROSE, NOISY   Italian prose poured into the Codex's own layout (the same
                   number of words on every line, the same lines in every text
                   area), then 18% of its letters replaced at random with
                   letters drawn at the text's own frequencies.
    PROSE, CLEAN   the same without the damage, to show the control behaves.

  1. THE EDGE LINK (primary). The link between the last letter of one word and
     the first letter of the next, inside a line and across a line break. It
     needs only first and last letters, which are the most distinct shapes in
     the script.
       USABLE        the Codex's within-line link is at z >= 5, and the noisy
                     prose still shows across-break z >= 3 keeping >= 50%.
       CARRIES OVER  across-break z >= 3 and it keeps >= 50% of the within-line
                     link. (Prose on the Voynich page keeps 88-96%.)
       STARTS FRESH  across-break z < 2 and it keeps < 15%. (The Voynich keeps
                     2-7%; verse in the poet's own lines keeps 7-12%.)
       NOT CALLED    anything else. A near miss is a miss.

  2. THE CROSS-LINE TEST (secondary). How often a word pair that straddles a
     line break is a pair the book also writes inside a line, against the same
     lines in shuffled order. It needs whole words to match, and three words in
     four are misread, so it is expected to be weak here.
       USABLE        the noisy prose still shows z >= 3 at pairs.
       CARRIES OVER  z >= 3.   STARTS FRESH  z < 2.   NOT CALLED otherwise.

  1b. IS THE EDGE LINK ABOUT ORDER, OR ONLY ABOUT PLACE? Added on 2026-12-12
     AFTER the first run of tests 1 to 3, because they disagreed: test 1 found
     an across-break link keeping 37.8% (NOT CALLED) and test 2 found nothing
     (STARTS FRESH). The two use different chance levels. Test 1 shuffles
     letters across the whole book, so anything that differs from page to page
     -- Serafini's hand changing through the book, or the machine misreading
     one scan differently from the next -- counts as a link. Test 2 shuffles
     which line follows which inside a text area, so only the ORDER of lines
     counts. This test puts the edge link on test 2's footing: the across-break
     link as written, against the same lines in shuffled order inside each
     text area, 200 shuffles. Bar written before it ran:
       USABLE        the noisy prose shows z >= 3.
       ORDER MATTERS z >= 3: the next line follows from this one.
       PLACE ONLY    z < 2: the link is no stronger than between any two lines
                     of the same text area. Lines start fresh.
       NOT CALLED    otherwise.
     Tests 1 and 2 keep the verdicts they got. This does not replace them.

  3. EVERYTHING ELSE (the pen test, the strip test, layout, rhyme, the headline
     counts) is reported beside the Voynich's figures with no verdict. The
     vocabulary counts in particular are inflated by misreadings and say
     nothing about language.

Everything is seeded. A rerun gives the same file.
"""
import json
import os
import random
import re
import statistics as st
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "data", "ref", "seraphinianus", "CS_OCR_TRANSLITERATION.txt")
ITALIAN = os.path.join(ROOT, "data", "ref", "dante_it.txt")
OUT = os.path.join(ROOT, "work", "seraphinianus", "page.json")
VOY = os.path.join(ROOT, "work", "voynich", "page.json")
SEED = 20261212
NOISE = 0.18

sys.path.insert(0, HERE)
import ktvoynich as KV  # noqa: E402  (the page's own measurement functions)


def seraph(path=SRC):
    """pages -> text areas -> lines -> words."""
    pages, paras, cur = [], [], []
    def close_area():
        nonlocal cur
        if cur:
            paras.append(cur)
        cur = []
    def close_page():
        nonlocal paras
        close_area()
        if paras:
            pages.append(paras)
        paras = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        s = raw.rstrip("\n")
        if s.startswith("###PAGE"):
            close_page(); continue
        if re.match(r"^#\s+cs-\d+-[\d.]+\s*$", s):
            close_area(); continue
        if s.startswith("#"):
            continue                                  # a line he marked as a duplicate
        words = [w.strip(".?") for w in s.split()]
        words = [w for w in words if w]
        if words:
            cur.append(words)
    close_page()
    return pages


def poured(pages, stream):
    """The word stream laid into the same pages, areas and line lengths."""
    out, i = [], 0
    for page in pages:
        pg = []
        for para in page:
            pa = []
            for ln in para:
                pa.append(stream[i:i + len(ln)]); i += len(ln)
            pg.append(pa)
        out.append(pg)
    assert i <= len(stream), "the reference text is too short for this layout"
    return out


def damaged(pages, rng, rate=NOISE):
    freq = Counter(c for p in pages for pa in p for l in pa for w in l for c in w)
    letters, weights = zip(*sorted(freq.items()))
    def hit(w):
        return "".join(rng.choices(letters, weights)[0] if rng.random() < rate else c for c in w)
    return [[[[hit(w) for w in l] for l in pa] for pa in p] for p in pages]


def as_doc(pages):
    import corpus
    return [corpus.Para(folio=f"f{i + 1}", lines=[list(l) for l in pa])
            for i, p in enumerate(pages) for pa in p]


def facts(pages):
    ws = [w for p in pages for pa in p for l in pa for w in l]
    return {"pages": len(pages), "areas": sum(len(p) for p in pages),
            "lines": sum(len(pa) for p in pages for pa in p), "words": len(ws), "types": len(set(ws)),
            "letters": len({c for w in ws for c in w}), "mean_word_len": round(sum(map(len, ws)) / len(ws), 2),
            "words_per_line_median": st.median(len(l) for p in pages for pa in p for l in pa)}


def edge(pages, rng):
    r = KV.edge_row(pages, rng)
    w, _ = KV.char_pairs(pages)
    cw, sdw = KV.corrected(w, rng, 40)
    r["within_z"] = round(cw / sdw, 1) if sdw else 0.0
    return r


def edge_local(pages, rng, shuffles=200):
    """The across-break edge link against the same lines in shuffled order inside each text area."""
    bad = set("?*#")
    def across(order=None):
        ps = []
        for page in pages:
            for para in page:
                idx = order(para) if order else range(len(para))
                ls = [para[i] for i in idx]
                ps += [(a[-1][-1], b[0][0]) for a, b in zip(ls, ls[1:])]
        return [(a, b) for a, b in ps if a not in bad and b not in bad]
    def shuf(para):
        idx = list(range(len(para))); rng.shuffle(idx); return idx
    obs = KV.mi(across())
    null = [KV.mi(across(shuf)) for _ in range(shuffles)]
    m = sum(null) / len(null)
    sd = (sum((v - m) ** 2 for v in null) / (len(null) - 1)) ** 0.5
    return {"obs": round(obs, 4), "shuffled": round(m, 4), "sd": round(sd, 4),
            "z": round((obs - m) / sd, 1) if sd else 0.0, "n": len(across())}


def build():
    rng = random.Random(SEED)
    cs = seraph()
    italian = KV._clean(open(ITALIAN, encoding="utf-8").read())
    clean = poured(cs, italian)
    noisy = damaged(clean, rng)
    texts = [("seraph", "The Codex Seraphinianus (Ponzi's machine reading)", cs),
             ("prose_clean", "Italian prose on the Codex's layout", clean),
             ("prose_noisy", "The same prose with 18% of its letters damaged", noisy)]
    out = {"_about": {"source": "Marco Ponzi, CS_OCR_TRANSLITERATION.txt, 2023", "seed": SEED, "noise": NOISE},
           "facts": {i: facts(p) for i, _, p in texts}}

    out["edge"] = []
    for i, lab, p in texts:
        r = edge(p, rng); r.update(id=i, label=lab); out["edge"].append(r)

    lv = KV.last_line_ratios(cs)
    cv, nr = KV.length_shape(cs)
    out["layout"] = {"last_line_median": round(st.median(lv), 2),
                     "last_line_short_pct": round(100 * sum(x < .7 for x in lv) / len(lv)), "last_line_n": len(lv),
                     "cv": cv, "neighbour_r": nr}
    out["rhyme"] = {"end": KV.rhyme(cs, rng), "start": KV.rhyme(cs, rng, end=False)}

    # ---- the harness's own functions, as the Voynich page calls them
    os.chdir(HERE)
    import corpus, crossline, listtest, reach, similarity
    import profile as prof
    docs = {i: as_doc(p) for i, _, p in texts}

    out["pen"] = []
    for i, lab, _ in texts:
        t = reach.pen_test(docs[i])
        a, sd = t["across"][0], t["across"][1]
        w, wsd = t["within"][0], t["within"][1]
        out["pen"].append({"id": i, "label": lab, "within": round(w, 4), "within_z": round(w / wsd, 1) if wsd else 0.0,
                           "across": round(a, 4), "sd": round(sd, 4), "z": round(a / sd, 1) if sd else 0.0,
                           "keeps": round(100 * a / w, 1) if w else None, "n_across": t["across"][2]})

    crng = random.Random(crossline.SEED)
    cross = {}
    for n in (2, 4, 6):
        for i, lab, _ in texts:
            obs, m, sd, sig, nn = crossline.assess(crossline.from_voynich(docs[i]), n, crng)
            cross.setdefault(i, {"id": i, "label": lab})[f"n{n}"] = {
                "obs": round(obs, 2), "chance": round(m, 2), "z": round(sig, 1), "n": nn}
    out["cross"] = list(cross.values())

    r = random.Random(listtest.SEED)
    rows = []
    for k in (0, 1, 2, 3):
        v, sd, _ = listtest._edge_strip(docs["seraph"], k, r)
        rows.append({"drop": k, "value": round(v, 4), "z": round(v / sd, 1) if sd else 0.0})
    out["strip"] = rows
    (_, _, zw, _), (_, _, za, _) = similarity.measure(docs["seraph"], random.Random(408))
    out["alike"] = {"within_z": round(zw, 1), "across_z": round(za, 1)}

    tb = prof.text_block(corpus.words(docs["seraph"]))
    out["headline"] = {"h1": round(tb["h1 (char)"], 2), "h2": round(tb["h2 (char)"], 2), "ttr": round(tb["TTR"], 3),
                       "wordlen": round(tb["mean word len"], 2), "mi": round(tb["cross-word MI"], 3)}

    # ---- the verdicts, by the bars in the docstring
    E = {r["id"]: r for r in out["edge"]}
    X = {r["id"]: r for r in out["cross"]}
    usable = E["seraph"]["within_z"] >= 5 and E["prose_noisy"]["z"] >= 3 and E["prose_noisy"]["keeps"] >= 50
    s = E["seraph"]
    if not usable:
        v1 = "NOT USABLE"
    elif s["z"] >= 3 and s["keeps"] >= 50:
        v1 = "CARRIES OVER"
    elif s["z"] < 2 and s["keeps"] < 15:
        v1 = "STARTS FRESH"
    else:
        v1 = "NOT CALLED"
    usable2 = X["prose_noisy"]["n2"]["z"] >= 3
    z2 = X["seraph"]["n2"]["z"]
    v2 = "NOT USABLE" if not usable2 else "CARRIES OVER" if z2 >= 3 else "STARTS FRESH" if z2 < 2 else "NOT CALLED"
    out["verdict"] = {"edge": v1, "edge_usable": usable, "cross": v2, "cross_usable": usable2}

    # ---- test 1b, added after the first run; its own generator, so nothing above moves
    lrng = random.Random(SEED + 1)
    rows = []
    for i, lab, p in texts + [("voynich", "The Voynich manuscript (Takahashi)", KV.voynich(os.path.join(KV.D, "IT2a-n.txt")))]:
        r = edge_local(p, lrng); r.update(id=i, label=lab); rows.append(r)
    out["edge_local"] = rows
    L = {r["id"]: r for r in rows}
    usable3 = L["prose_noisy"]["z"] >= 3
    z3 = L["seraph"]["z"]
    out["verdict"]["edge_local"] = ("NOT USABLE" if not usable3 else "ORDER MATTERS" if z3 >= 3
                                    else "PLACE ONLY" if z3 < 2 else "NOT CALLED")
    out["verdict"]["edge_local_usable"] = usable3
    return out


def show(d):
    v = json.load(open(VOY, encoding="utf-8")) if os.path.exists(VOY) else None
    print("FACTS")
    for k, f in d["facts"].items():
        print(f"    {k:<12} {f}")
    print("\nEDGE LINK   within-line, across the break, z across, % kept, pairs")
    for r in d["edge"]:
        print(f"    {r['id']:<12} within {r['within']:.4f} (z {r['within_z']})   across {r['across']:.4f}   "
              f"z {r['z']}   keeps {r['keeps']}%   n {r['n_across']}")
    if v:
        for r in v["second_opinion"]["edge"]:
            if r["id"] in ("IT2a-n", "ZL3b-n", "it-prose", "verse-cut"):
                print(f"    [{r['id']:<10}] within {r['within']:.4f}              across {r['across']:.4f}   "
                      f"z {r['z']}   keeps {r['keeps']}%   n {r['n_across']}")
    print("\nPEN TEST")
    for r in d["pen"]:
        print(f"    {r['id']:<12} within {r['within']:.4f} (z {r['within_z']})   across {r['across']:.4f}   z {r['z']}   "
              f"keeps {r['keeps']}%   n {r['n_across']}")
    if v:
        for r in v["pen"][:4]:
            print(f"    [{r['id']:<10}] within {r['within']:.4f}              across {r['across']:.4f}   z {r['z']}")
    print("\nCROSS-LINE   % of straddling sequences also written inside a line (observed / chance / z)")
    for r in d["cross"]:
        print(f"    {r['id']:<12} " + "   ".join(f"n={n}: {r[f'n{n}']['obs']} / {r[f'n{n}']['chance']} / z {r[f'n{n}']['z']}"
                                                  for n in (2, 4, 6)))
    if v:
        for r in v["cross"]:
            if r["id"] in ("voynich", "rohonc", "natlang_italian", "verse"):
                print(f"    [{r['id']:<10}] " + "   ".join(
                    f"n={n}: {r[f'n{n}']['obs']} / {r[f'n{n}']['chance']} / z {r[f'n{n}']['z']}"
                    for n in (2, 4, 6) if f"n{n}" in r))
    print("\nLAYOUT     ", d["layout"])
    if v:
        L = v["second_opinion"]["layout"]
        print("    [voynich]  last line median", L["last_line"]["voynich_median"], "cv", L["cv"]["voynich"],
              "neighbour r", L["neighbour_r"]["voynich"], "| verse", L["last_line"]["verse_median"],
              L["cv"]["verse"], L["neighbour_r"]["verse"])
    print("RHYME end  ", d["rhyme"]["end"])
    print("RHYME start", d["rhyme"]["start"])
    print("STRIP      ", d["strip"])
    print("ALIKE      ", d["alike"], "  [voynich]", v["alike"]["voynich"] if v else "")
    print("HEADLINE   ", d["headline"], "  [voynich]", v["manuscript"] if v else "")
    print("\nEDGE LINK AGAINST SHUFFLED LINE ORDER (test 1b)")
    for r in d["edge_local"]:
        print(f"    {r['id']:<12} as written {r['obs']:.4f}   shuffled {r['shuffled']:.4f}   z {r['z']}   n {r['n']}")
    print("\nVERDICTS   ", d["verdict"])


def main():
    d = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    new = json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True)
    open(OUT, "w", encoding="utf-8").write(new)
    show(d)
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
