"""ktvoynich.py -- every number on oona13.com/rohonc/voynich.html, from the files.

    ../.venv/bin/python ktvoynich.py            # writes ../work/voynich/page.json
    ../.venv/bin/python ktvoynich.py --check    # recompute, fail if the saved file differs

The page draws its charts from page.json and nothing else, and its prose is
written from the same file (ktvoynichcopy.py), so no figure on it is typed.

Two kinds of number are in it, and they are kept apart on purpose.

  FROM THE HARNESS   the ranking, the headline metrics, the cross-line test, the
                     pen test, the edge-strip test: the harness's own functions
                     and saved runs, so the page agrees with RESULTS.md and
                     ROHONC.md to the digit.

  SECOND OPINION     a parser and statistics written separately on 2026-12-09
                     that import nothing from the harness: the same line-break
                     measurement on all six transliteration files, the verse
                     control (Dante in his own lines), the page-layout
                     measurements and the rhyme test. These are what was added
                     when the first write-up's control turned out to be prose
                     poured over a margin, which is not what a poem is.

Everything is seeded. A rerun gives the same file.
"""
import argparse
import json
import math
import os
import random
import re
import statistics as st
import sys
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "work", "voynich", "page.json")
SEED = 20261209

FILES = [("IT2a-n.txt", "Takahashi", "EVA"), ("ZL3b-n.txt", "Zandbergen and Landini", "EVA"),
         ("GC2a-n.txt", "Claston", "v101"), ("FG2a-n.txt", "First Study Group", "FSG"),
         ("RF1b-e.txt", "Zandbergen (reference)", "EVA"), ("VT0e-n.txt", "Voynich Transcription 0", "EVA")]

SECTIONS = {"H": "Herbal", "A": "Astronomical", "Z": "Zodiac", "B": "Balneological", "C": "Cosmological",
            "P": "Pharmaceutical", "S": "Stars (recipes)", "T": "Text only"}

FAMILY = {"noise_floor": "book", "fivecomp": "generator", "fivecomp_scribe": "generator",
          "fivecomp_lines": "generator", "manual": "generator", "linereset": "generator",
          "selfcite": "generator", "grille": "generator", "grille_bigtable": "generator",
          "llull": "generator", "gibberish": "human",
          "naibbe_latin": "cipher", "naibbe_italian": "cipher", "naibbe_wb": "cipher",
          "naibbe_wb_italian": "cipher", "naibbe_word": "cipher", "verbose_det": "cipher",
          "verbose_det_italian": "cipher", "abbrev": "cipher", "subst": "cipher",
          "subst_homophonic": "cipher",
          "natlang_italian": "language", "natlang_latin": "language", "natlang_hebrew": "language"}


# ============================================================ SECOND OPINION
def voynich(path):
    """pages -> paragraphs -> lines -> words. Running paragraph text only."""
    pages, page_id, paras, cur = [], None, [], []
    for raw in open(path, encoding="latin-1"):
        m = re.match(r"<(f\w+)\.\d+\w*,(.)(\w)(\w)?>\s*(.*)", raw.rstrip("\n"))
        if not m or m.group(3) != "P":
            continue
        pg, txt = m.group(1), m.group(5)
        if pg != page_id:
            if cur: paras.append(cur); cur = []
            if paras: pages.append(paras)
            paras, page_id = [], pg
        starts, ends = "<%>" in txt, "<$>" in txt
        txt = re.sub(r"<![^>]*>", "", txt).replace("<->", ".")
        txt = re.sub(r"<[^>]*>", "", txt)
        txt = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", txt)
        txt = re.sub(r"@\d+;", "#", txt).replace("{", "").replace("}", "").replace("'", "").replace(",", ".")
        words = [w for w in re.split(r"[.\s]+", txt) if w]
        if starts and cur:
            paras.append(cur); cur = []
        if words:
            cur.append(words)
        if ends and cur:
            paras.append(cur); cur = []
    if cur: paras.append(cur)
    if paras: pages.append(paras)
    return pages


def interrupted(path):
    n = tot = 0
    for raw in open(path, encoding="latin-1"):
        if re.match(r"<f\w+\.\d+\w*,.P.?>", raw):
            tot += 1
            n += "<->" in raw
    return n, tot


def _clean(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("’", "").replace("'", "")
    return re.sub(r"[^a-zà-ÿ\s]", " ", s).split()


def verse_lines(path):
    """A poem in the poet's own lines."""
    out = []
    for raw in open(path, encoding="utf-8"):
        s = raw.strip()
        if s and s.upper() != s:
            w = _clean(s)
            if w: out.append(w)
    return out


def prose_wrapped(path, rng, per_line=9, limit=40000):
    """Prose poured over an arbitrary margin: the breaks fall anywhere."""
    w = _clean(open(path, encoding="utf-8").read())[:limit]
    lines, i = [], 0
    while i < len(w):
        k = max(3, per_line + rng.choice([-2, -1, 0, 0, 1, 2]))
        lines.append(w[i:i + k]); i += k
    return [[lines[i:i + 30]] for i in range(0, len(lines), 30)]


def mi(pairs):
    n = len(pairs)
    a, b, j = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in j.items())


def corrected(pairs, rng, perms):
    raw = mi(pairs)
    xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
    null = []
    for _ in range(perms):
        rng.shuffle(ys)
        null.append(mi(list(zip(xs, ys))))
    m = sum(null) / perms
    sd = (sum((v - m) ** 2 for v in null) / (perms - 1)) ** 0.5
    return raw - m, sd


def char_pairs(pages):
    within, across = [], []
    for page in pages:
        for para in page:
            for i, ln in enumerate(para):
                within += [(a[-1], b[0]) for a, b in zip(ln, ln[1:])]
                if i + 1 < len(para):
                    across.append((ln[-1][-1], para[i + 1][0][0]))
    bad = set("?*#")
    f = lambda ps: [(a, b) for a, b in ps if a not in bad and b not in bad]
    return f(within), f(across)


def edge_row(pages, rng):
    w, a = char_pairs(pages)
    cw, _ = corrected(w, rng, 40)
    ca, sd = corrected(a, rng, 300)
    return {"within": round(cw, 4), "across": round(ca, 4), "sd": round(sd, 4),
            "z": round(ca / sd, 1) if sd else 0.0, "keeps": round(100 * ca / cw, 1),
            "n_within": len(w), "n_across": len(a)}


def chars(ln):
    return sum(len(w) for w in ln) + len(ln) - 1


def last_line_ratios(pages):
    return [chars(para[-1]) / st.median(chars(l) for l in para[1:-1])
            for page in pages for para in page if len(para) >= 4]


def hist(vals, lo=0.0, hi=1.6, bins=16):
    h = [0] * bins
    for v in vals:
        h[min(bins - 1, max(0, int((v - lo) / (hi - lo) * bins)))] += 1
    return [round(100 * x / len(vals), 1) for x in h]


def length_shape(pages):
    cv, pr = [], []
    for page in pages:
        for para in page:
            body = [chars(l) for l in para[1:-1]] if len(para) >= 5 else []
            if len(body) >= 3:
                m = st.mean(body)
                cv.append(st.pstdev(body) / m)
                pr += [(a - m, b - m) for a, b in zip(body, body[1:])]
    num = sum(a * b for a, b in pr)
    den = (sum(a * a for a, _ in pr) * sum(b * b for _, b in pr)) ** 0.5
    return round(100 * st.median(cv), 1), round(num / den, 2)


def rhyme(pages, rng, end=True, k=2, lags=(1, 2, 3, 4)):
    def rate(pgs, lag):
        hit = tot = 0
        for page in pgs:
            lines = [l for para in page for l in para]
            for a, b in zip(lines, lines[lag:]):
                x, y = (a[-1], b[-1]) if end else (a[0], b[0])
                if len(x) >= k and len(y) >= k:
                    tot += 1
                    hit += (x[-k:] == y[-k:]) if end else (x[:k] == y[:k])
        return hit / tot if tot else 0.0
    out = []
    for lag in lags:
        obs = rate(pages, lag)
        null = []
        for _ in range(60):
            sh = []
            for page in pages:
                lines = [l for para in page for l in para]
                rng.shuffle(lines)
                sh.append([lines])
            null.append(rate(sh, lag))
        m = sum(null) / len(null)
        sd = (sum((v - m) ** 2 for v in null) / (len(null) - 1)) ** 0.5
        out.append({"lag": lag, "obs": round(100 * obs, 1), "chance": round(100 * m, 1),
                    "z": round((obs - m) / sd, 1) if sd else 0.0})
    return out


def second_opinion():
    rng = random.Random(SEED)
    out = {}
    V = {f: voynich(os.path.join(D, f)) for f, _, _ in FILES}
    it = V["IT2a-n.txt"]
    out["facts"] = {"pages": len(it), "paragraphs": sum(len(p) for p in it),
                    "lines": sum(len(pa) for p in it for pa in p),
                    "words": sum(len(l) for p in it for pa in p for l in pa),
                    "types": len({w for p in it for pa in p for l in pa for w in l})}

    # the same measurement on every transliteration file
    rows = []
    for f, who, alpha in FILES:
        r = edge_row(V[f], rng)
        marked = sum(len(p) for p in V[f]) > len(V[f]) * 1.5   # does the file mark paragraphs?
        r.update(id=f.split(".")[0], label=f"{who} ({alpha})", kind="voynich", paragraphs_marked=marked)
        rows.append(r)
    # Takahashi with paragraphs merged, to show what an unmarked file does to the figure
    merged = [[[ln for para in page for ln in para]] for page in it]
    r = edge_row(merged, rng); r.update(id="IT-merged", label="Takahashi, paragraph marks ignored", kind="check")
    rows.append(r)

    dante = verse_lines(os.path.join(D, "ref", "dante_it.txt"))
    for path, lab, idn in ((os.path.join(D, "ref", "dante_it.txt"), "Italian, poured over a margin", "it-prose"),
                           (os.path.join(D, "ref", "confessions_lat.txt"), "Latin, poured over a margin", "la-prose")):
        r = edge_row(prose_wrapped(path, rng), rng); r.update(id=idn, label=lab, kind="prose"); rows.append(r)
    r = edge_row([[dante[i:i + 150]] for i in range(0, len(dante), 150)], rng)
    r.update(id="verse-all", label="Italian verse, the poet's own lines (whole poem)", kind="verse"); rows.append(r)
    # the poem cut to the manuscript's size, thirty times
    size = rows[0]["n_across"]
    draws = []
    for _ in range(30):
        s = rng.randrange(0, len(dante) - size - 2)
        w, a = char_pairs([[dante[s:s + size + 1]]])
        cw, _ = corrected(w, rng, 30)
        ca, sd = corrected(a, rng, 100)
        draws.append((ca, ca / sd if sd else 0.0, 100 * ca / cw, cw))
    rows.append({"id": "verse-cut", "label": "Italian verse, cut to the manuscript's size", "kind": "verse",
                 "within": round(st.median(d[3] for d in draws), 4),
                 "across": round(st.median(d[0] for d in draws), 4),
                 "across_lo": round(min(d[0] for d in draws), 4), "across_hi": round(max(d[0] for d in draws), 4),
                 "z": round(st.median(d[1] for d in draws), 1),
                 "keeps": round(st.median(d[2] for d in draws), 1),
                 "keeps_lo": round(min(d[2] for d in draws), 1), "keeps_hi": round(max(d[2] for d in draws), 1),
                 "draws": 30, "draws_z_under_2": sum(d[1] < 2 for d in draws), "n_across": size})
    out["edge"] = rows

    # layout: is a line as long as the metre says, or as long as the page allows?
    dante_t = [[dante[i:i + 6] for i in range(s, min(s + 150, len(dante)), 6)] for s in range(0, len(dante), 150)]
    lv, ld = last_line_ratios(it), last_line_ratios(dante_t)
    cvv, rv = length_shape(it)
    cvd, rd = length_shape(dante_t)
    n_int, n_tot = interrupted(os.path.join(D, "IT2a-n.txt"))
    out["layout"] = {
        "last_line": {"bins_from": 0.0, "bins_to": 1.6, "voynich": hist(lv), "verse": hist(ld),
                      "voynich_median": round(st.median(lv), 2), "verse_median": round(st.median(ld), 2),
                      "voynich_short": round(100 * sum(x < .7 for x in lv) / len(lv)),
                      "verse_short": round(100 * sum(x < .7 for x in ld) / len(ld)),
                      "voynich_n": len(lv)},
        "cv": {"voynich": cvv, "verse": cvd}, "neighbour_r": {"voynich": rv, "verse": rd},
        "interrupted": {"n": n_int, "of": n_tot, "pct": round(100 * n_int / n_tot)},
        "verse_line_chars": {"p5": sorted(chars(l) for l in dante)[len(dante) // 20],
                             "p95": sorted(chars(l) for l in dante)[-len(dante) // 20],
                             "median": st.median(chars(l) for l in dante)}}

    out["rhyme"] = {"voynich_end": rhyme(it, rng), "verse_end": rhyme([[dante[i:i + 150]] for i in range(0, len(dante), 150)], rng),
                    "voynich_start": rhyme(it, rng, end=False),
                    "verse_start": rhyme([[dante[i:i + 150]] for i in range(0, len(dante), 150)], rng, end=False)}
    return out, dante


# ============================================================ FROM THE HARNESS
def from_harness(dante):
    sys.path.insert(0, HERE)
    os.chdir(HERE)
    import corpus, crossline, generators, layout, listtest, reach, similarity
    import profile as prof
    import rohonc_kt
    from tier2_metrics import onset
    generators.load_all()
    out = {}
    doc = corpus.load()
    train, test = corpus.split(doc)
    spec = layout.build(train, len(corpus.words(test)))
    v101 = corpus.load(os.path.join(corpus.DATA, "GC2a-n.txt"))

    # a poem cut to the manuscript's paragraphs, for the harness's own line tests
    poem, i = [], 0
    for p in doc:
        s = len(p.lines)
        if s and i + s <= len(dante):
            poem.append(corpus.Para(folio="verse", lines=dante[i:i + s])); i += s

    # ---- the ranking and the headline metrics, from the saved runs
    main = json.load(open(os.path.join(ROOT, "work", "results_main.json"), encoding="utf-8"))
    rev = json.load(open(os.path.join(ROOT, "work", "results_reverse.json"), encoding="utf-8"))
    ref = main["reference"]
    def head(v):
        return {"h2": round(v["text"]["h2 (char)"], 2), "h1": round(v["text"]["h1 (char)"], 2),
                "ttr": round(v["text"]["TTR"], 3), "wordlen": round(v["text"]["mean word len"], 2),
                "zipf": round(v["struct"]["zipf slope (top500)"], 3), "mi": round(v["text"]["cross-word MI"], 3)}
    out["manuscript"] = head(ref)
    rank = []
    for name, p in main["processes"].items():
        if not p.get("values"):
            continue
        r = {"id": name, "label": p["label"], "family": FAMILY.get(name, "other"), "note": p.get("note", ""),
             "ape": round(p["means"]["fingerprint44"], 1), "fp42": round(p["floor_means"]["fingerprint44"], 2),
             "line": round(p["floor_means"]["line"], 2), "median": round(p["floor_medians"]["overall"], 2)}
        q = rev["processes"].get(name)
        if q and q.get("floor_medians"):
            r["median_rev"] = round(q["floor_medians"]["overall"], 2)
            r["fp42_rev"] = round(q["floor_means"]["fingerprint44"], 2)
        r.update(head(p["values"]))
        rank.append(r)
    out["ranking"] = rank

    # ---- the pen test: the word-edge link inside a line and across a break
    def pen(d):
        t = reach.pen_test(d)
        a, sd = t["across"][0], t["across"][1]
        return {"within": round(t["within"][0], 4), "across": round(a, 4), "sd": round(sd, 4),
                "z": round(a / sd, 1) if sd else 0.0, "n_across": t["across"][2]}
    gen = {}
    for name in ("natlang_italian", "fivecomp", "selfcite", "naibbe_latin", "linereset"):
        gen[name] = generators.get(name)["fn"](spec, train, seed=7)[0]
    out["pen"] = [dict(pen(doc), id="voynich", label="The Voynich manuscript"),
                  dict(pen(v101), id="v101", label="The Voynich, second transliteration (v101)"),
                  dict(pen(gen["natlang_italian"]), id="italian", label="Italian prose on the manuscript's layout"),
                  dict(pen(poem), id="verse", label="Italian verse, the poet's own lines"),
                  dict(pen(gen["fivecomp"]), id="fivecomp", label="Five-component generator"),
                  dict(pen(gen["selfcite"]), id="selfcite", label="Self-citation generator"),
                  dict(pen(gen["naibbe_latin"]), id="naibbe", label="Naibbe cipher over Latin")]

    # ---- the cross-line test, in the order crossline.py runs it, so the figures match ROHONC.md
    import rohonc
    rng = random.Random(crossline.SEED)
    targets = [("rohonc", "The Rohonc Codex (Király and Tokai's words)", crossline.from_rohonc(rohonc_kt.load())),
               ("rohonc2014", "Rohonc, 2014 transcription (glyphs)", crossline.from_rohonc(rohonc.load())),
               ("voynich", "The Voynich manuscript (EVA)", crossline.from_voynich(doc)),
               ("v101", "The Voynich manuscript (v101)", crossline.from_voynich(v101))]
    for name, lab in (("natlang_italian", "Italian prose"), ("natlang_latin", "Latin prose"),
                      ("natlang_hebrew", "Hebrew prose"), ("fivecomp", "Five-component generator"),
                      ("selfcite", "Self-citation generator"), ("linereset", "Line-reset generator")):
        d = generators.get(name)["fn"](spec, train, seed=7)[0]
        targets.append((name, lab, crossline.from_voynich(d)))
    cross = {}
    for n in (2, 4, 6):
        for idn, lab, g in targets:
            obs, m, sd, sig, nn = crossline.assess(g, n, rng)
            cross.setdefault(idn, {"id": idn, "label": lab})[f"n{n}"] = {
                "obs": round(obs, 2), "chance": round(m, 2), "z": round(sig, 1),
                "headroom": round((obs - m) / (100 - m) * 100, 1) if m < 100 else None, "n": nn}
    rng2 = random.Random(crossline.SEED + 1)
    vg = crossline.from_voynich(poem)
    cross["verse"] = {"id": "verse", "label": "Italian verse, the poet's own lines"}
    for n in (2, 6):
        obs, m, sd, sig, nn = crossline.assess(vg, n, rng2)
        cross["verse"][f"n{n}"] = {"obs": round(obs, 2), "chance": round(m, 2), "z": round(sig, 1),
                                   "headroom": round((obs - m) / (100 - m) * 100, 1), "n": nn}
    out["cross"] = list(cross.values())

    # ---- where the structure sits in a line
    def strip(d):
        r = random.Random(listtest.SEED)
        rows = []
        for k in (0, 1, 2, 3):
            v, sd, _ = listtest._edge_strip(d, k, r)
            rows.append({"drop": k, "value": round(v, 4), "z": round(v / sd, 1) if sd else 0.0})
        return rows
    out["strip"] = {"voynich": strip(doc), "v101": strip(v101), "verse": strip(poem)}
    def alike(d):
        (ew, _, zw, _), (ea, _, za, _) = similarity.measure(d, random.Random(408))
        return {"within_z": round(zw, 1), "across_z": round(za, 1)}
    out["alike"] = {"voynich": alike(doc), "verse": alike(poem), "italian": alike(gen["natlang_italian"])}
    r = random.Random(listtest.SEED)
    o, osd = listtest.opening_by_length(doc, r)
    o2, osd2 = listtest.opening_by_length(poem, r)
    out["opening"] = {"voynich": round(o, 4), "verse": round(o2, 4)}

    # ---- which glyphs open a line, and which sit in the middle
    start, mid, starts, mids, finals, m_tot, m_end = Counter(), Counter(), Counter(), Counter(), Counter(), 0, 0
    for p in doc:
        for li, ln in enumerate(p.lines):
            for wi, w in enumerate(ln):
                if "m" in w:
                    m_tot += w.count("m")
                    if wi == len(ln) - 1 and w.endswith("m"):
                        m_end += 1
            if li == 0 or len(ln) < 3:
                continue
            start[onset(ln[0])] += 1; starts[ln[0]] += 1
            finals[ln[-1][-1]] += 1
            for w in ln[1:-1]:
                mid[onset(w)] += 1; mids[w] += 1
    ns, nm = sum(start.values()), sum(mid.values())
    keys = [k for k, _ in (start + mid).most_common(40) if (start[k] + mid[k]) >= 150][:12]
    out["openers"] = {"onsets": [{"g": k, "start": round(100 * start[k] / ns, 1), "mid": round(100 * mid[k] / nm, 1)} for k in keys],
                      "top_start": [w for w, _ in starts.most_common(6)], "top_mid": [w for w, _ in mids.most_common(6)],
                      "m_line_final_pct": round(ref["line"]["m line-final %"], 1),
                      "gallows_para_lift": round(ref["line"]["gallows para-start lift"], 1), "n_lines": ns}

    # ---- the grid: which word-ending is followed by which word-opening
    def grid(pairs, lasts, firsts):
        n = len(pairs)
        a, b, j = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
        return [[[j[(x, y)], round(a[x] * b[y] / n, 1)] for y in firsts] for x in lasts]
    win, acr = [], []
    for p in doc:
        for li, ln in enumerate(p.lines):
            win += [(a[-1], onset(b)) for a, b in zip(ln, ln[1:]) if a and b]
            if li + 1 < len(p.lines) and ln and p.lines[li + 1]:
                acr.append((ln[-1][-1], onset(p.lines[li + 1][0])))
    lasts = [k for k, _ in Counter(x for x, _ in win).most_common(7)]
    firsts = [k for k, _ in Counter(y for _, y in win).most_common(11)]
    out["grid"] = {"last": lasts, "first": firsts, "within": grid(win, lasts, firsts),
                   "across": grid(acr, lasts, firsts), "n_within": len(win), "n_across": len(acr)}

    # ---- line length, page by page
    by = {}
    for p in doc:
        if len(p.lines) >= 5:
            by.setdefault((p.folio, p.section), []).extend(chars(l) for l in p.lines[1:-1])
    pages = [{"f": f, "s": SECTIONS.get(s, s), "mean": round(st.mean(v), 1), "n": len(v)}
             for (f, s), v in by.items() if len(v) >= 5]
    pm = sorted(x["mean"] for x in pages)
    out["page_lengths"] = {"pages": pages, "p5": pm[len(pm) // 20], "p95": pm[-len(pm) // 20],
                           "ratio": round(pm[-len(pm) // 20] / pm[len(pm) // 20], 1)}

    # ---- the copying sweep: the line-reset scribe with the copy rate turned down
    def state(d):
        pr = prof.profile(d)
        t = reach.pen_test(d)
        (ew, _, zw, _), _ = similarity.measure(d, random.Random(408))
        return {"h2": round(pr["text"]["h2 (char)"], 2), "ttr": round(pr["text"]["TTR"], 3),
                "mi": round(t["within"][0], 3), "alike_z": round(zw, 1)}
    sweep = []
    for rate in (0.72, 0.45, 0.25, 0.10, 0.0):
        d = generators.get("linereset")["fn"](spec, train, seed=7, cfg={"p_copy": rate})[0]
        sweep.append(dict(state(d), rate=rate))
    out["copy"] = {"rows": sweep, "manuscript": state(doc)}

    # ---- the grille: a bigger table buys vocabulary and loses the link
    gs = []
    tuned = json.load(open(os.path.join(ROOT, "work", "tuned_main.json"), encoding="utf-8"))["grille"]["cfg"]
    for rows_ in (172, 600, 1200, 3000, 8000):
        d = generators.get("grille")["fn"](spec, train, seed=7, cfg={**tuned, "rows": rows_})[0]
        pr = prof.profile(d)
        gs.append({"rows": rows_, "types": len(set(corpus.words(d))), "ttr": round(pr["text"]["TTR"], 3),
                   "h2": round(pr["text"]["h2 (char)"], 2), "mi": round(pr["text"]["cross-word MI"], 3)})
    out["grille"] = {"rows": gs, "manuscript": {"types": len(set(corpus.words(test))), "ttr": out["manuscript"]["ttr"],
                                                "h2": out["manuscript"]["h2"], "mi": out["manuscript"]["mi"]}}

    # ---- the game: real lines and lines written by the simplest rule, same lengths
    rg = random.Random(SEED)
    real = [ln for p in test for ln in p.lines[1:] if 6 <= len(ln) <= 10 and all("?" not in w and "*" not in w for w in ln)]
    fake = [ln for p in gen["linereset"] for ln in p.lines[1:] if 6 <= len(ln) <= 10]
    rg.shuffle(real); rg.shuffle(fake)
    by_len = {}
    for ln in fake:
        by_len.setdefault(len(ln), []).append(ln)
    pairs = []
    for ln in real:
        if by_len.get(len(ln)):
            pairs.append({"real": " ".join(ln), "made": " ".join(by_len[len(ln)].pop())})
        if len(pairs) == 120:
            break
    out["game"] = pairs

    # ---- the rule itself, cut down to its forty commonest choices at each step, so the page can run it
    from generators import linereset
    sc = linereset.Scribe(train)
    top = lambda words, wts, n=40: [[w, c] for c, w in sorted(zip(wts, words), key=lambda t: (-t[0], t[1]))[:n]]
    out["rule"] = {"openers": top(sc.openers, sc.opener_wts),
                   "next": {k: top(v[0], v[1]) for k, v in sorted(sc.byprev_lists.items()) if len(v[0]) > 30},
                   "any": top(sc.words, sc.wts), "flourish": linereset.DEFAULTS["p_flourish"],
                   "budget": round(ref["struct"]["line chars mean"])}

    # ---- one paragraph, for the drawing of a line's anatomy
    cands = [p for p in doc if p.section == "S" and 6 <= len(p.lines) <= 8
             and all(7 <= len(l) <= 12 for l in p.lines[:-1]) and all("?" not in w and "*" not in w for l in p.lines for w in l)]
    cands.sort(key=lambda p: p.folio)
    p = cands[len(cands) // 2]
    out["anatomy"] = {"folio": p.folio, "lines": p.lines}
    return out


def build():
    so, dante = second_opinion()
    out = {"_about": "Every number on oona13.com/rohonc/voynich.html. Written by harness/ktvoynich.py; do not edit.",
           "second_opinion": so}
    out.update(from_harness(dante))
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    new = json.dumps(build(), ensure_ascii=False, indent=1, sort_keys=True)
    if a.check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != new:
            print("ktvoynich: page.json is out of date or does not reproduce -- rerun ktvoynich.py and look at the diff")
            return 1
        print("ktvoynich: page.json reproduces")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(new)
    print("wrote", OUT, f"({len(new)//1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
