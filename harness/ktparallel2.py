"""ktparallel2.py -- Test 23b: are the differences between the two Emmaus texts
variations the codex itself makes?

    python3 ktparallel2.py           # writes work/rohonc/ktparallel2.txt

Torsten Timm's test 3 asks what the DIFFERENCES between the two tellings are:
"consistent substitutions of meaning or variations of sign form". Test 23
(ktparallel.py, now 23a) only showed that the two are one passage. This test
takes every sign that differs and asks the rest of the codex about it.

WHAT IS TESTED

  The same two sign streams and the same alignment as Test 23a. Every place a
  sign of the new page sits on a different codex sign is a SWAP of two signs;
  every sign with no partner, inside a word group that has words on both
  sides, is a DROP of one sign. A word found in one text only is an omission
  and is counted, not tested.

THE INSTRUMENT, which uses no dictionary and no reading

  The codex outside 059v-061r, as a string of words page by page. A word's
  FRAME is the pair (word before it, word after it).
  SWAP a/b   E = the number of different pairs of codex words that are the
             same except that one has a where the other has b, and that share
             a frame: the codex writes both in the same phrase.
  DROP a     the same, for pairs where one word is the other less one a.
  WORD x/y   for a word group with one word on each side: E = the number of
             different frames the two words share.
  CONTROL    SWAP a/b: the same count for a against the 20 signs nearest b in
             frequency, and for b against the 20 signs nearest a. DROP a: the
             40 signs nearest a. WORD x/y: x against the 20 words nearest y in
             frequency, y against the 20 nearest x.
  ATTESTED   E >= 3 and no more than 2 of the 40 controls reach E.

  KNOWN-ANSWER CHECK, per item, before its result counts. A free variation is
  planted in the codex and the instrument must find it. SWAP a/b: each of the
  20 signs nearest in frequency to a and b together has a share of its
  occurrences, equal to the rarer sign's share of the two, rewritten as a new
  sign. DROP a: each of the 20 signs nearest a is deleted at 3 occurrences in
  10. WORD x/y: as for SWAP, with words. The item is TESTABLE when the
  instrument attests at least 16 of its 20 planted variations. Otherwise it
  is blind at that frequency and the item is UNTESTABLE, whatever E says.

  A word group that differs is then
    BACKED       its two words are ATTESTED as a WORD pair, or every one of
                 its swaps and drops is ATTESTED
    NOT BACKED   not backed, and a TESTABLE swap, drop or word pair of it is
                 not attested
    UNTESTABLE   neither

THE BAR, written 2026-12-18 before any frame was counted for any sign or word.
What had been seen: Test 23a's saved run, with its 22 differing word groups
and their readings, 5 of them read as the same word by Kiraly and Tokai's
dictionary alone (3 of those 5 by their own variant lists or substitution
rule); and that the page-profile instrument of ktvariant.py failed its own
calibration, which is why frames are used here and not page profiles.

  The claim at risk: where Kiraly and Tokai's dictionary says the two texts
  write the SAME word in different signs, the codex itself, read by nobody,
  makes that same variation elsewhere.
  S = the word groups the dictionary alone reads the same on both sides.
  T = those of S that are not UNTESTABLE.
    PASS          T has at least 4 groups and at least 80% of T is BACKED
    FAIL          T has at least 4 groups and at most 50% of T is BACKED
    INCONCLUSIVE  anything else
  A near miss is a miss.

ALTERNATIVE ALIGNMENTS

  The verdict is computed again under 200 other alignments that score exactly
  as well under Test 23a's rule (ties broken at random, seed 1571), and under
  two other scoring rules (identical +2, different -1, no partner -1; and
  identical +1, different -1, no partner -2). If any of the 202 gives another
  verdict, the test is INCONCLUSIVE.

WHAT IS REPORTED WITHOUT A VERDICT

  Every differing word group with its swaps, drops and word pair, each with
  E, the controls that reach it, and the planted variations found; and the
  count of sign differences attested, not attested and untestable. An
  attested variation shows that the codex writes both forms in the same
  phrases. It cannot show that the two forms mean the same: a grammatical
  ending that changes would look the same to this instrument. A planted
  variation is total and free; a real one that holds only inside some words
  is harder to find, so TESTABLE is generous.
"""
import os
import random
import sys
from collections import Counter, defaultdict

import ktcoverage as C
import kttranslate as K
import ktvariant as V
import ktparallel as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "work", "rohonc", "ktparallel2.txt")
SEED, NALT = 1571, 200
NEAR, MIN_E, MAX_CTRL, NPLANT, MIN_FOUND, DROP_RATE = 20, 3, 2, 20, 16, 0.3
FAKE = ""           # a sign the codex does not use
FAKEW = ""    # a word the codex does not use


# ---------------------------------------------------------------- the corpus
class Corpus:
    def __init__(self, pages):
        self.pages = pages
        self.types = Counter()
        self.frames = defaultdict(set)
        for toks in pages:
            for k, w in enumerate(toks):
                self.types[w] += 1
                if 0 < k < len(toks) - 1:
                    self.frames[w].add((toks[k - 1], toks[k + 1]))
        self.sfreq = Counter()
        self.bysign = defaultdict(set)
        for w, n in self.types.items():
            for g in w:
                self.sfreq[g] += n
            for g in set(w):
                self.bysign[g].add(w)
        self._e = {}

    def near_signs(self, f, skip, n=NEAR):
        c = sorted((abs(v - f), s) for s, v in self.sfreq.items() if s not in skip)
        return [s for _, s in c[:n]]

    def near_words(self, f, skip, n=NEAR):
        c = sorted((abs(v - f), w) for w, v in self.types.items() if w not in skip)
        return [w for _, w in c[:n]]

    def e_swap(self, a, b):
        key = ("s", a, b)
        if key not in self._e:
            got = set()
            for x in self.bysign.get(a, ()):
                for k, g in enumerate(x):
                    if g != a:
                        continue
                    y = x[:k] + b + x[k + 1:]
                    if y in self.types and self.frames[x] & self.frames[y]:
                        got.add((x, y))
            self._e[key] = self._e[("s", b, a)] = len(got)
        return self._e[key]

    def e_drop(self, a):
        key = ("d", a)
        if key not in self._e:
            got = set()
            for x in self.bysign.get(a, ()):
                if len(x) < 2:
                    continue
                for k, g in enumerate(x):
                    if g != a:
                        continue
                    y = x[:k] + x[k + 1:]
                    if y in self.types and self.frames[x] & self.frames[y]:
                        got.add((x, y))
            self._e[key] = len(got)
        return self._e[key]

    def e_word(self, x, y):
        return len(self.frames.get(x, set()) & self.frames.get(y, set()))

    # E and the number of the 40 controls that reach it
    def swap(self, a, b):
        e = self.e_swap(a, b)
        ctrl = [self.e_swap(a, c) for c in self.near_signs(self.sfreq[b], {a, b})]
        ctrl += [self.e_swap(c, b) for c in self.near_signs(self.sfreq[a], {a, b})]
        return e, sum(1 for c in ctrl if c >= e)

    def drop(self, a):
        e = self.e_drop(a)
        ctrl = [self.e_drop(c) for c in self.near_signs(self.sfreq[a], {a}, 2 * NEAR)]
        return e, sum(1 for c in ctrl if c >= e)

    def word(self, x, y):
        e = self.e_word(x, y)
        ctrl = [self.e_word(x, c) for c in self.near_words(self.types[y], {x, y})]
        ctrl += [self.e_word(c, y) for c in self.near_words(self.types[x], {x, y})]
        return e, sum(1 for c in ctrl if c >= e)


def attested(e, reach):
    return e >= MIN_E and reach <= MAX_CTRL


# ------------------------------------------------ planted, known-answer checks
def item_status(e, reach, found):
    """Apply the sensitivity check before accepting either outcome."""
    if found < MIN_FOUND:
        return "UNTESTABLE"
    return "ATTESTED" if attested(e, reach) else "NOT ATTESTED"


def plant_swap(base, a, b, rng):
    fa, fb = base.sfreq[a], base.sfreq[b]
    lo, tot = min(fa, fb), fa + fb
    if lo == 0:
        return 0
    share, found = lo / tot, 0
    for s in base.near_signs(tot, {a, b}, NPLANT):
        pages = [["".join(FAKE if g == s and rng.random() < share else g for g in w) for w in toks]
                 for toks in base.pages]
        c = Corpus(pages)
        found += attested(*c.swap(s, FAKE))
    return found


def plant_drop(base, a, rng):
    if base.sfreq[a] == 0:
        return 0
    found = 0
    for s in base.near_signs(base.sfreq[a], {a}, NPLANT):
        pages = []
        for toks in base.pages:
            row = []
            for w in toks:
                if s in w and len(w) >= 2:
                    v = "".join(g for g in w if not (g == s and rng.random() < DROP_RATE))
                    row.append(v or w)
                else:
                    row.append(w)
            pages.append(row)
        c = Corpus(pages)
        found += attested(*c.drop(s))
    return found


def plant_word(base, x, y, rng):
    fx, fy = base.types[x], base.types[y]
    lo, tot = min(fx, fy), fx + fy
    if lo == 0:
        return 0
    share, found = lo / tot, 0
    for s in base.near_words(tot, {x, y}, NPLANT):
        pages = [[FAKEW if w == s and rng.random() < share else w for w in toks] for toks in base.pages]
        c = Corpus(pages)
        found += attested(*c.word(s, FAKEW))
    return found


# -------------------------------------------------------------- alignments
def align(a, b, match=1, mis=-1, gap=-1, rng=None):
    """Semi-global, as ktparallel.align. rng=None breaks ties as it does;
    with rng, ties are broken at random."""
    n, m = len(a), len(b)
    S = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = gap * i
    for j in range(1, m + 1):
        S[0][j] = gap * j
    for i in range(1, n + 1):
        ai, Si, Sp = a[i - 1], S[i], S[i - 1]
        for j in range(1, m + 1):
            Si[j] = max(Sp[j - 1] + (match if ai == b[j - 1] else mis), Sp[j] + gap, Si[j - 1] + gap)
    top = max(S[n])
    ends = [x for x in range(m + 1) if S[n][x] == top]
    j = ends[0] if rng is None else rng.choice(ends)
    i, cols = n, []
    while i > 0 or j > 0:
        moves = []
        if i > 0 and j > 0 and S[i][j] == S[i - 1][j - 1] + (match if a[i - 1] == b[j - 1] else mis):
            moves.append("d")
        if i > 0 and S[i][j] == S[i - 1][j] + gap:
            moves.append("u")
        if j > 0 and S[i][j] == S[i][j - 1] + gap:
            moves.append("l")
        mv = moves[0] if rng is None else rng.choice(moves)
        if mv == "d":
            cols.append((i - 1, j - 1)); i -= 1; j -= 1
        elif mv == "u":
            cols.append((i - 1, None)); i -= 1
        else:
            cols.append((None, j - 1)); j -= 1
    cols.reverse()
    return cols


def groups_of(cols, a, b, aw, bw, nN):
    """Word groups as ktparallel builds them, each with its swaps and drops."""
    last_j = max(j for i, j in cols if i is not None and j is not None)
    nC = bw[last_j] + 1
    parent = {("n", k): ("n", k) for k in range(nN)}
    parent.update({("c", k): ("c", k) for k in range(nC)})

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i, j in cols:
        if i is not None and j is not None and bw[j] < nC:
            parent[find(("n", aw[i]))] = find(("c", bw[j]))
    G = {}
    for k in range(nN):
        G.setdefault(find(("n", k)), dict(ns=[], cs=[], ops=[], first=None))["ns"].append(k)
    for k in range(nC):
        G.setdefault(find(("c", k)), dict(ns=[], cs=[], ops=[], first=None))["cs"].append(k)
    for ci, (i, j) in enumerate(cols):
        if j is not None and bw[j] >= nC:
            continue
        g = G[find(("n", aw[i]))] if i is not None else G[find(("c", bw[j]))]
        if g["first"] is None:
            g["first"] = ci
        if i is not None and j is not None:
            if a[i] != b[j]:
                g["ops"].append(("swap",) + tuple(sorted((a[i], b[j]))))
        elif i is not None:
            g["ops"].append(("drop", a[i]))
        else:
            g["ops"].append(("drop", b[j]))
    return sorted(G.values(), key=lambda g: g["first"] if g["first"] is not None else 10 ** 6)


def main():
    gl, doc, seg = C.build()
    K.ORDER.update(K.ordered())
    var = {v: h for v, (h, _) in V.readings()[6].items()}
    prop = K.load_proposals()

    def read(words):
        r = K.render_line([words], gl, seg, False, var, prop, own=False) if words else []
        return r[0] if r else []

    # ---- the two streams, exactly as Test 23a loads them
    import json
    our = json.load(open(os.path.join(P.REF, "ourreading.json"), encoding="utf-8"))
    nwords, nline = [], []
    for l in our:
        if l["page"] != "Page 3" or l["line"] == "caption" or l["line"] < P.FIRST_LINE:
            continue
        for w in l["words"]:
            if w.get("code"):
                nwords.append(P.ch(w["code"])); nline.append(l["line"])
    a = [g for w in nwords for g in w]
    aw = [k for k, w in enumerate(nwords) for _ in w]
    order = [p.page for p in doc]
    cwords, cref = [], []
    for p in doc[order.index("059v"):]:
        for li, ln in enumerate(p.lines, 1):
            for run in ln:
                for w in run:
                    cwords.append(w); cref.append(f"{p.page}:{li}")
        if sum(len(w) for w in cwords) >= 2 * len(a) + 40:
            break
    L = 2 * len(a)
    b = [g for w in cwords for g in w][:L]
    bw = [k for k, w in enumerate(cwords) for _ in w][:L]

    base = Corpus([[w for ln in p.lines for run in ln for w in run] for p in doc if p.page not in P.EXCLUDE])
    rng = random.Random(SEED)
    cache = {}

    def item(kind, *args):
        """(E, controls reaching E, planted found) for a swap, drop or word pair."""
        key = (kind,) + args
        if key not in cache:
            if kind == "swap":
                cache[key] = base.swap(*args) + (plant_swap(base, *args, rng),)
            elif kind == "drop":
                cache[key] = base.drop(*args) + (plant_drop(base, *args, rng),)
            else:
                cache[key] = base.word(*args) + (plant_word(base, *args, rng),)
        return cache[key]

    def status(kind, *args):
        return item_status(*item(kind, *args))

    def judge(cols):
        """The differing groups of one alignment, each with its class and status."""
        rows = []
        for g in groups_of(cols, a, b, aw, bw, len(nwords)):
            nw = [nwords[k] for k in g["ns"]]
            cw = [cwords[k] for k in g["cs"]]
            if "".join(nw) == "".join(cw):
                continue
            g = dict(g, nw=nw, cw=cw, cls=P.classify(read(nw), read(cw)))
            ops = sorted(set(g["ops"])) if nw and cw else []
            g["opst"] = [(op, status(*op)) for op in ops]
            g["wordst"] = None
            if len(nw) == 1 and len(cw) == 1:
                x, y = sorted((nw[0], cw[0]))
                g["wordst"] = (("word", x, y), status("word", x, y))
            sts = [s for _, s in g["opst"]]
            wst = g["wordst"][1] if g["wordst"] else None
            if not nw or not cw:
                g["st"] = "ONE TEXT ONLY"
            elif wst == "ATTESTED" or (sts and all(s == "ATTESTED" for s in sts)):
                g["st"] = "BACKED"
            elif wst == "NOT ATTESTED" or "NOT ATTESTED" in sts:
                g["st"] = "NOT BACKED"
            else:
                g["st"] = "UNTESTABLE"
            rows.append(g)
        return rows

    def verdict(rows):
        S = [g for g in rows if g["cls"] == "SAME READING"]
        T = [g for g in S if g["st"] in ("BACKED", "NOT BACKED")]
        k = sum(1 for g in T if g["st"] == "BACKED")
        if len(T) >= 4 and k >= 0.8 * len(T):
            v = "PASS"
        elif len(T) >= 4 and k <= 0.5 * len(T):
            v = "FAIL"
        else:
            v = "INCONCLUSIVE"
        return v, len(S), len(T), k

    cols0 = align(a, b)
    assert cols0 == P.align(a, b), "this alignment must be Test 23a's"
    rows0 = judge(cols0)
    v0 = verdict(rows0)

    alts = []
    arng = random.Random(SEED)
    for _ in range(NALT):
        alts.append(verdict(judge(align(a, b, rng=arng))))
    alt2 = verdict(judge(align(a, b, 2, -1, -1)))
    alt3 = verdict(judge(align(a, b, 1, -1, -2)))
    allv = [v[0] for v in alts] + [alt2[0], alt3[0]]
    final = v0[0] if all(v == v0[0] for v in allv) else "INCONCLUSIVE"

    hx = K.hx
    out = []
    w_ = out.append
    w_("Test 23b -- are the differences between the two Emmaus texts variations the codex itself makes?")
    w_("(Torsten Timm's test 3; the alignment is Test 23a's)")
    w_("")
    w_(f"codex outside 059v-061r: {sum(base.types.values())} words, {len(base.types)} different words, "
       f"{len(base.sfreq)} different signs")
    w_(f"word groups that differ: {len(rows0)}")
    w_("")
    w_("EVERY DIFFERING WORD GROUP. E = pairs of codex words (or shared frames) found; reach = controls of 40")
    w_(f"that reach E; planted = planted variations found of {NPLANT} (TESTABLE needs {MIN_FOUND}).")
    w_("")
    for g in rows0:
        ref = cref[g["cs"][0]] if g["cs"] else ""
        pl = f"p3:{nline[g['ns'][0]]}" if g["ns"] else ""
        w_(f"  {pl:6} {ref:8} new:   {' | '.join(hx(x) for x in g['nw']) or '-'}   [{' '.join(read(g['nw'])) or '-'}]")
        w_(f"  {'':6} {'':8} codex: {' | '.join(hx(x) for x in g['cw']) or '-'}   [{' '.join(read(g['cw'])) or '-'}]")
        w_(f"  {'':15} dictionary (K&T alone): {g['cls']}   ->  {g['st']}")
        if g["wordst"]:
            (_, x, y), st = g["wordst"]
            e, reach, found = item("word", x, y)
            w_(f"  {'':15}   word pair, {base.types[x]} and {base.types[y]} occurrences: "
               f"E {e}, reach {reach}, planted {found}  {st}")
        for op, st in g["opst"]:
            e, reach, found = item(*op)
            name = (f"swap {hx(op[1])}/{hx(op[2])}" if op[0] == "swap" else f"drop {hx(op[1])}")
            w_(f"  {'':15}   {name:16} E {e}, reach {reach}, planted {found}  {st}")
    w_("")
    tally = Counter((g["cls"], g["st"]) for g in rows0)
    w_("word groups by the dictionary's class and by what the codex shows:")
    for cls in ("SAME READING", "RELATED READING", "DIFFERENT READING", "NOT READ", "ONE TEXT ONLY"):
        n = sum(v for (c, _), v in tally.items() if c == cls)
        if not n:
            continue
        parts = ", ".join(f"{tally[(cls, s)]} {s}" for s in ("BACKED", "NOT BACKED", "UNTESTABLE", "ONE TEXT ONLY")
                          if tally.get((cls, s)))
        w_(f"  {cls:18} {n:2}   {parts}")
    w_("")
    ops = sorted({op for g in rows0 for op, _ in g["opst"]})
    oc = Counter(status(*op) for op in ops)
    w_(f"different swaps and drops among the differences: {len(ops)}")
    w_(f"  ATTESTED {oc['ATTESTED']}, NOT ATTESTED {oc['NOT ATTESTED']}, UNTESTABLE {oc['UNTESTABLE']}")
    w_("")
    v, nS, nT, k = v0
    w_(f"THE BAR. S = groups the dictionary alone reads the same: {nS}. T = those not UNTESTABLE: {nT}. BACKED: {k}.")
    w_(f"  under Test 23a's alignment                  -> {v}")
    ac = Counter(x[0] for x in alts)
    w_(f"  {NALT} other equally good alignments           -> " + ", ".join(f"{n} {x}" for x, n in sorted(ac.items())))
    sizes = sorted({(x[1], x[2], x[3]) for x in alts})
    w_(f"    (S, T, BACKED) seen among them: " + "; ".join(f"{s}, {t}, {kk}" for s, t, kk in sizes))
    w_(f"  identical +2, different -1, no partner -1   -> {alt2[0]}  (S {alt2[1]}, T {alt2[2]}, BACKED {alt2[3]})")
    w_(f"  identical +1, different -1, no partner -2   -> {alt3[0]}  (S {alt3[1]}, T {alt3[2]}, BACKED {alt3[3]})")
    w_(f"VERDICT: {final}")
    txt = "\n".join(out) + "\n"
    open(OUT, "w", encoding="utf-8").write(txt)
    print(txt)
    return 0 if final == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
