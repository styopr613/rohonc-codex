"""ktparallel.py -- Test 23a: the Emmaus story twice, aligned sign by sign.

    python3 ktparallel.py            # writes work/rohonc/ktparallel.txt

Torsten Timm's test 3 (section 12 of his 2026 study): "The Emmaus narrative
occurs both at 059v01 and on page 3 of the new pages. A published sign-by-sign
alignment would show whether the differences are consistent substitutions of
meaning or variations of sign form."

THE TWO TEXTS

  NEW    page 3 of the four 1571 pages, from the line that opens the story
         ("here begins this holy gospel", line 7) to the foot of the page.
         Its signs were recovered on 2026-12-14 from the paper's printed figure
         by matching Kiraly and Tokai's font (data/ref/rohonc1571/
         ourreading.json; that recovery agreed with their printed glosses on
         188 of 203 checkable words). The recovery prefers words that occur
         somewhere in the codex. It was never shown folio 059v in particular.
  CODEX  Kiraly and Tokai's transcription from 059v line 1 onward, the first
         2 x len(NEW) signs.

Word breaks are ignored: the two sources cut words differently, and Timm asks
for signs. Both texts are flattened to one stream of glyph codes.

THE ALIGNMENT, fixed before it was computed

  Needleman-Wunsch on the two glyph streams. Identical glyph +1, different
  glyph -1, a glyph with no partner -1. Both start at their first sign. All of
  NEW must be placed; the codex may run on past the end of NEW at no cost.
  identity = glyphs of NEW placed on an identical codex glyph / glyphs of NEW.

THE CONTROL

  The same NEW stream aligned the same way against 1,000 other stretches of the
  codex: each starts at the first sign of a line drawn by seed 1571 from any
  folio outside 059v-061r and runs 2 x len(NEW) signs. Same book, same signs,
  same vocabulary the recovery preferred, a different passage.

THE BAR, written 2026-12-16 before any alignment or control was computed and
not to be moved. What had been seen: the first eight codex lines and the new
page's word list were printed while the data were being loaded, and their
openings visibly agree. The bar was set knowing that and nothing more.

  PASS needs BOTH:  identity >= 50%
                    (identity - control mean) / control sd >= 5
  A near miss is a miss.

WHAT IS REPORTED WITHOUT A VERDICT (Timm's actual question)

  Every place the two texts differ, printed in full, each put in one class:
    SAME READING       both words are read and their readings are the same:
                       a different spelling of one word (variation of form)
    RELATED READING    the readings share a word but are not the same
    DIFFERENT READING  both are read and share nothing (substitution of meaning)
    ONE TEXT ONLY      words of one text with no partner in the other
    NOT READ           one side has no reading, so it cannot be classed
  The class is given twice: under Kiraly and Tokai's dictionary alone, and with
  this edition's readings added. A difference is flagged "recovery doubt" when
  the codex's word was among the near candidates (within 0.03) the image
  matcher weighed for that word of the new page: such a difference may be the
  matcher's, not the scribe's.
  No bar is set on these counts. With two short texts the number of differences
  is small whatever it turns out to be.

TWO REPAIRS AFTER THE FIRST RUN (2026-12-16), neither to the bar. The first run
let a control stretch begin on 059r and run on into 059v, so one "other
passage" was the Emmaus passage itself and scored what the real one did; a
control stretch may now touch no folio from 059v to 061r. And the classes
called a word made only of small words ("and", "from") unread; it is read.
The first run's verdict was the same: 77.2% against 21.0%, 12.2 sigma, PASS.
"""
import json
import os
import random
import re
import statistics
import sys

import ktcoverage as C
import kttranslate as K
import ktvariant as V

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "data", "ref", "rohonc1571")
OUT = os.path.join(HERE, "..", "work", "rohonc", "ktparallel.txt")
SEED, NCTRL = 1571, 1000
FIRST_LINE = 7                      # "here begins this holy gospel" on page 3
EXCLUDE = ("059v", "060r", "060v", "061r")
GLUE = set("a an the of to from in inside on at by with and or is be this that it".split())


def ch(code):
    return "".join(chr(0xE000 + int(h, 16)) for h in code.split())


def align(a, b):
    """Semi-global Needleman-Wunsch. All of a placed; b's tail is free.
    Returns the columns as (i or None, j or None)."""
    n, m = len(a), len(b)
    S = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = -i
    for j in range(1, m + 1):
        S[0][j] = -j
    for i in range(1, n + 1):
        ai, Si, Sp = a[i - 1], S[i], S[i - 1]
        for j in range(1, m + 1):
            d = Sp[j - 1] + (1 if ai == b[j - 1] else -1)
            u = Sp[j] - 1
            l = Si[j - 1] - 1
            Si[j] = d if d >= u and d >= l else (u if u >= l else l)
    j = max(range(m + 1), key=lambda x: (S[n][x], -x))
    i, cols = n, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and S[i][j] == S[i - 1][j - 1] + (1 if a[i - 1] == b[j - 1] else -1):
            cols.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and S[i][j] == S[i - 1][j] - 1:
            cols.append((i - 1, None)); i -= 1
        else:
            cols.append((None, j - 1)); j -= 1
    cols.reverse()
    return cols


def identity(a, b):
    cols = align(a, b)
    return sum(1 for i, j in cols if i is not None and j is not None and a[i] == b[j]) / len(a)


def content(gloss, drop_glue=True):
    g = re.sub(r"[+~°\[\]?*'’,.:;()<>]", "", gloss.lower()).replace("é", "e")
    return frozenset(t for t in re.split(r"[-_/\s]+", g) if t and not (drop_glue and t in GLUE))


def classify(ga, gb):
    """ga, gb: lists of printed readings for the words on each side."""
    if not ga or not gb:
        return "ONE TEXT ONLY"
    if any("[?]" in g for g in ga + gb):
        return "NOT READ"
    ra = frozenset().union(*[content(g, False) for g in ga])
    rb = frozenset().union(*[content(g, False) for g in gb])
    if ra == rb:
        return "SAME READING"
    ca = frozenset().union(*[content(g) for g in ga])
    cb = frozenset().union(*[content(g) for g in gb])
    return "RELATED READING" if ca & cb else "DIFFERENT READING"


def main():
    gl, doc, seg = C.build()
    K.ORDER.update(K.ordered())
    var = {v: h for v, (h, _) in V.readings()[6].items()}
    prop = K.load_proposals()

    def read(words, own):
        r = K.render_line([words], gl, seg, False, var, prop, own=own) if words else []
        return r[0] if r else []

    # ---- NEW: page 3 from the story's opening line ----
    our = json.load(open(os.path.join(REF, "ourreading.json"), encoding="utf-8"))
    fin = json.load(open(os.path.join(REF, "final.json"), encoding="utf-8"))
    nwords, nline, lost = [], [], 0
    for l in our:
        if l["page"] != "Page 3" or l["line"] == "caption" or l["line"] < FIRST_LINE:
            continue
        for w in l["words"]:
            if not w.get("code"):
                lost += 1
                continue
            nwords.append(ch(w["code"])); nline.append(l["line"])
    # the near candidates the image matcher weighed, per line of the page
    near = {}
    for t in fin:
        if t["fig"] != 0 or not t["cands"]:
            continue
        top = t["cands"][0][1]
        near.setdefault(t["line"], set()).update(ch(c[2]) for c in t["cands"] if c[1] >= top - 0.03)
    a = [g for w in nwords for g in w]
    aw = [k for k, w in enumerate(nwords) for _ in w]

    # ---- CODEX: from 059v line 1 ----
    pages = {p.page: p for p in doc}
    order = [p.page for p in doc]
    start = order.index("059v")
    cwords, cref = [], []
    for p in doc[start:]:
        for li, ln in enumerate(p.lines, 1):
            for run in ln:
                for w in run:
                    cwords.append(w); cref.append(f"{p.page}:{li}")
        if sum(len(w) for w in cwords) >= 2 * len(a) + 40:
            break
    b_all = [g for w in cwords for g in w]
    bw_all = [k for k, w in enumerate(cwords) for _ in w]
    L = 2 * len(a)
    b, bw = b_all[:L], bw_all[:L]

    cols = align(a, b)
    same = sum(1 for i, j in cols if i is not None and j is not None and a[i] == b[j])
    ident = same / len(a)
    last_j = max(j for i, j in cols if i is not None and j is not None)

    # ---- control ----
    rng = random.Random(SEED)
    starts = []
    for p in doc:
        if p.page in EXCLUDE:
            continue
        for li in range(len(p.lines)):
            starts.append((p.page, li))
    flat = {}
    for pi, p in enumerate(doc):
        flat[p.page] = pi
    ctrl = []
    for _ in range(NCTRL):
        pg, li = rng.choice(starts)
        s = []
        pi = flat[pg]
        first = True
        touched = set()
        while len(s) < L and pi < len(doc):
            lines = doc[pi].lines[li:] if first else doc[pi].lines
            first = False
            touched.add(doc[pi].page)
            for ln in lines:
                for run in ln:
                    for w in run:
                        s.extend(w)
            pi += 1
        if len(s) < L or touched & set(EXCLUDE):
            continue
        ctrl.append(identity(a, s[:L]))
    cm, cs = statistics.mean(ctrl), statistics.pstdev(ctrl)
    sigma = (ident - cm) / cs if cs else float("inf")
    ok = ident >= 0.50 and sigma >= 5

    # ---- the differences, by word ----
    # words of the two texts are linked when any of their glyphs share a column
    links = set()
    for i, j in cols:
        if i is not None and j is not None:
            links.add((aw[i], bw[j]))
    nN, nC = len(nwords), bw[last_j] + 1
    parent = {("n", k): ("n", k) for k in range(nN)}
    parent.update({("c", k): ("c", k) for k in range(nC)})

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for x, y in links:
        if y < nC:
            parent[find(("n", x))] = find(("c", y))
    groups = {}
    for k in range(nN):
        groups.setdefault(find(("n", k)), ([], []))[0].append(k)
    for k in range(nC):
        groups.setdefault(find(("c", k)), ([], []))[1].append(k)

    def pos(g):
        ns, cs_ = g
        return (min(cs_) if cs_ else -1, min(ns) if ns else -1) if cs_ else (10 ** 6, min(ns))
    # order groups along the alignment: by the first column that touches them
    firstcol = {}
    for ci, (i, j) in enumerate(cols):
        if i is not None:
            firstcol.setdefault(find(("n", aw[i])), ci)
        if j is not None and bw[j] < nC:
            firstcol.setdefault(find(("c", bw[j])), ci)
    rows = sorted(groups.items(), key=lambda kv: firstcol.get(kv[0], 10 ** 6))

    out = []
    w_ = out.append
    w_("Test 23a -- the Emmaus story twice, aligned sign by sign (Torsten Timm's test 3)")
    w_("")
    w_(f"NEW    page 3 of the 1571 pages, line {FIRST_LINE} to the foot: {len(nwords)} words, {len(a)} signs"
       + (f" ({lost} words not recovered, left out)" if lost else ""))
    w_(f"CODEX  059v line 1 onward: the first {L} signs offered; the alignment used them up to {cref[bw[last_j]]}")
    w_("")
    w_(f"identity: {same} of {len(a)} signs of the new page sit on an identical codex sign = {100 * ident:.1f}%")
    w_(f"control:  {len(ctrl)} other stretches of the codex, mean {100 * cm:.1f}%, sd {100 * cs:.1f}%, "
       f"highest {100 * max(ctrl):.1f}%")
    w_(f"sigma:    {sigma:.1f}")
    w_(f"bar:      identity >= 50% and sigma >= 5  ->  {'PASS' if ok else 'FAIL'}")
    w_("")
    w_("THE ALIGNMENT, word group by word group. Codes are Kiraly and Tokai's font codes, three hex digits a sign.")
    w_("Readings: K&T's dictionary alone / with this edition's readings added.")
    w_("")
    tally = {"kt": {}, "own": {}}
    ident_groups = diff_groups = doubt = 0
    for _, (ns, cs_) in rows:
        nw = [nwords[k] for k in ns]
        cw = [cwords[k] for k in cs_]
        nj, cj = "".join(nw), "".join(cw)
        ref = cref[cs_[0]] if cs_ else ""
        pl = f"p3:{nline[ns[0]]}" if ns else ""
        ncode = " | ".join(K.hx(x) for x in nw) or "-"
        ccode = " | ".join(K.hx(x) for x in cw) or "-"
        if nj == cj:
            ident_groups += 1
            g = " ".join(read(cw, True))
            w_(f"  =  {pl:6} {ref:8} {ccode}   [{g}]")
            continue
        diff_groups += 1
        rk = (read(nw, False), read(cw, False))
        ro = (read(nw, True), read(cw, True))
        ck, co = classify(*rk), classify(*ro)
        tally["kt"][ck] = tally["kt"].get(ck, 0) + 1
        tally["own"][co] = tally["own"].get(co, 0) + 1
        flag = ""
        if ns and cs_:
            cand = set()
            for k in ns:
                cand |= near.get(nline[k], set())
            if all(x in cand for x in cw) or cj in cand:
                flag = "  (recovery doubt)"
                doubt += 1
        w_(f"  X  {pl:6} {ref:8} new:   {ncode}")
        w_(f"     {'':6} {'':8} codex: {ccode}")
        w_(f"     {'':15} K&T alone:    new [{' '.join(rk[0]) or '-'}]  codex [{' '.join(rk[1]) or '-'}]  -> {ck}")
        w_(f"     {'':15} with edition: new [{' '.join(ro[0]) or '-'}]  codex [{' '.join(ro[1]) or '-'}]  -> {co}{flag}")
    w_("")
    w_(f"word groups identical in both texts: {ident_groups}")
    w_(f"word groups that differ:             {diff_groups}  (of these, recovery doubt: {doubt})")
    for name, key in (("K&T's dictionary alone", "kt"), ("with this edition's readings", "own")):
        w_(f"  classed under {name}:")
        for c in ("SAME READING", "RELATED READING", "DIFFERENT READING", "ONE TEXT ONLY", "NOT READ"):
            w_(f"    {c:18} {tally[key].get(c, 0)}")
    w_("")
    w_("The classes carry no verdict. Each difference is printed above so that it can be judged by eye.")
    txt = "\n".join(out) + "\n"
    open(OUT, "w", encoding="utf-8").write(txt)
    print(txt)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
