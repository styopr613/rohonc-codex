"""TEST 20b: the same question as Test 20, asked of the English that was
actually released.

Test 20 (ktgesta.py) FAILED both its bars on 2026-12-07: tale 5 came 8th of
181 and the nine folios came 2nd of 417 runs. That FAIL stands and is kept.

Looking at why showed the instrument was not scoring the reading. It pooled
every dictionary sense of every sign as it stands alone -- the sign for "and"
went in as "eleven, also, thus", the sign for "believe" as "heretic, apostate,
faithless, cloth" -- and it looked up whole signs only, so the compounds were
never cut: "father", the commonest word of tale 5 and of the reading of
these folios, was not in the bag at all. What found the source on the web was
not that bag. It was the close English of version 1.21.0, the text a person
reads.

So this asks the SAME two questions, with the SAME scoring (content stems,
tf-idf over the 181 tales, cosine) and the SAME two bars, of that English:
work/rohonc/gesta_english_v1.21.0.json, which is english.json exactly as
tagged v1.21.0 on 2026-12-06, the day before the search (sha256 pinned
below). Words in [brackets] are guesses and are left out, as everywhere.

DECLARED 2026-12-07, after Test 20's result and its diagnosis were seen and
BEFORE this was run. Neither number below had been computed. Not to be moved:

  PASS only if BOTH
    A  tale 5 ranks FIRST of the 181 tales for folios 154v-158v, and
    B  154v-158v outscores EVERY non-overlapping run of nine folios.
  Anything else is a FAIL.

This is a second test designed after the first one failed, and it should be
read as that: one fork in the path was taken with the first result in view.
Whatever it prints is kept beside Test 20's FAIL, not in place of it.

One thing it cannot separate that Test 20 could: the English was written by
hand from the gloss with a model's help, and that model has read the Gesta
Romanorum. Bar B is the control for vocabulary; nothing here controls for
memory.

    python3 ktgesta2.py
"""
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter

import ktcross as K
import ktrederive as R
import ktgesta as G

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = os.path.join(HERE, "..", "work", "rohonc", "gesta_english_v1.21.0.json")
FROZEN_SHA = "57f37b78c1cd4bb7a91fb956347426792c907aea9b5ff313a270cf3e24e6a375"


def main(argv):
    raw = open(FROZEN, "rb").read()
    if hashlib.sha256(raw).hexdigest() != FROZEN_SHA:
        raise SystemExit("ktgesta2: the frozen English is not the v1.21.0 file")
    eng = json.loads(raw)
    gl, doc, seg, var, prop, inv = K.build()
    pages = [pg.page for pg in doc if pg.page in eng]
    T, sha = G.tales()
    keys = sorted(T)
    N = len(keys)
    tc = {k: Counter() for k in keys}
    for k in keys:
        for w in re.findall(r"[a-zA-Z]+", T[k].translate(K.ACCENT)):
            if w.lower() in K.STOP or len(w) < 3:
                continue
            tc[k][K.stem(w)] += 1
    df = Counter()
    for k in keys:
        df.update(set(tc[k]))
    idf = {s: math.log(N / d) for s, d in df.items()}
    tv = {k: {s: n * idf[s] for s, n in tc[k].items()} for k in keys}

    def count(text):
        g = re.sub(r"[<\[(][^>\])]*[>\])]", " ", text).translate(K.ACCENT)
        c = Counter()
        for w in re.findall(r"[a-zA-Z]+", g):
            if w.lower() in K.STOP or len(w) < 3:
                continue
            c[K.stem(w)] += 1
        return c
    fc = {f: count(eng[f]["english"]) for f in pages}

    def bag(folios):
        c = Counter()
        for f in folios:
            c.update(fc[f])
        return {s: n * idf[s] for s, n in c.items() if s in idf}

    i0 = pages.index(G.BLOCK[0])
    if pages[i0:i0 + 9] != G.BLOCK:
        raise SystemExit("ktgesta2: 154v-158v are not nine consecutive folios")
    fv = bag(G.BLOCK)
    sc = {k: G.cosine(fv, tv[k]) for k in keys}
    order = sorted(keys, key=lambda k: (-sc[k], k))
    ra = order.index(G.TALE) + 1
    second = next(k for k in order if k != G.TALE)
    own = sc[G.TALE]
    others = sorted(((G.cosine(bag(pages[i:i + 9]), tv[G.TALE]), pages[i])
                     for i in range(0, len(pages) - 8) if abs(i - i0) >= 9), reverse=True)
    rb = 1 + sum(1 for s, _ in others if s >= own)
    per = []
    for f in G.BLOCK:
        v = bag([f])
        s1 = {k: G.cosine(v, tv[k]) for k in keys}
        per.append(sorted(keys, key=lambda k: (-s1[k], k)).index(G.TALE) + 1)
    # the reverse question, reported: for every run of nine, which tale is first, and how often is it tale 5
    first5 = sum(1 for i in range(0, len(pages) - 8) if abs(i - i0) >= 9 and
                 max(keys, key=lambda k: (G.cosine(bag(pages[i:i + 9]), tv[k]), -k)) == G.TALE)

    print("TEST 20b: THE RELEASED ENGLISH OF 154v-158v AND THE GESTA ROMANORUM")
    print(f"  candidates: {N} tales, Swan revised by Hooper (1905), sha256 {sha[:16]}")
    print(f"  the reading: english.json as tagged v1.21.0, sha256 {FROZEN_SHA[:16]}, {len(pages)} folios\n")
    print(f"  A  tale {G.TALE} for the nine folios            rank {ra} of {N}   cosine {own:.3f}"
          f"   best other tale {second} at {sc[second]:.3f}")
    print(f"  B  154v-158v among runs of nine folios   rank {rb} of {len(others) + 1}   cosine {own:.3f}"
          f"   best other run starts {others[0][1]} at {others[0][0]:.3f}")
    print("     tale 5's rank folio by folio          " + "  ".join(f"{f} {r}" for f, r in zip(G.BLOCK, per)))
    print(f"     other runs of nine for which tale {G.TALE} is the best tale: {first5} of {len(others)}   (reported)\n")
    ok = ra == 1 and rb == 1
    print(f"  BAR A: tale {G.TALE} first of {N}  ->  {'PASS' if ra == 1 else 'FAIL'}")
    print(f"  BAR B: 154v-158v the best run of nine  ->  {'PASS' if rb == 1 else 'FAIL'}")
    print(f"  BOTH  ->  {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    import ktcwd
    ktcwd.enter()
    sys.exit(main(sys.argv[1:]))
