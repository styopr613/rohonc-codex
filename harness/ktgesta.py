"""TEST 20: A SOURCE FOUND FROM THE READING -- folios 154v to 158v and the
Gesta Romanorum.

What happened, in order. Kiraly and Tokai's notes cite no source for folios
154v to 158v, and this project's own source search had only weak guesses for
them (Barlaam, Josephus). On 2026-12-06 the reading of those nine folios was
released as version 1.21.0: robbers capture a son, his father the king of the
world cannot redeem him, the robber's daughter comes to him, asks how she is
to redeem him, he is to take her as his wife, they go to his father, and at
the end the daughter is the daughter of the Lord Jesus Christ whose Father
has wealth. On 2026-12-07 that outline was put to a web search and came back
with one tale: number 5 of the Gesta Romanorum, "the pirate's daughter",
whose moral says the father who would not redeem is THE WORLD and the
daughter is THE DIVINITY OF CHRIST.

That match was made by eye, and an eye that wants a match finds one. This
test asks a machine with no eye, and it asks two things that were NOT looked
at before this docstring was written:

  A  WHICH TALE.  The nine folios, 154v to 158v, pooled into one bag of
     content stems from the signs as read (Kiraly and Tokai's glosses plus
     this project's tiers A to D as tagged v1.21.0; nothing bracketed, no hand
     English), scored
     by tf-idf cosine against EVERY tale of the Gesta Romanorum in Swan's
     English as revised by Hooper (181 tales, each with its moral). Where
     does tale 5 come?

  B  WHICH PAGES.  Tale 5 scored the same way against every run of nine
     consecutive folios in the whole codex. Is 154v-158v the run that fits
     it best, among the runs that do not overlap it?

BARS, declared 2026-12-07 before either number was computed, not to be moved:

  PASS only if BOTH
    A  tale 5 ranks FIRST of the 181 tales for the nine folios, and
    B  154v-158v outscores EVERY non-overlapping run of nine folios.
  Anything else is a FAIL and is printed as one.

REPORTED beside the bars, no bar on them:
  - both ranks again from Kiraly and Tokai's glosses ALONE, nothing of this
    project's. If they pass alone, the credit for the match is theirs and
    this project's readings added nothing a machine can see.
  - the same ranking with every gloss shuffled among the signs, a hundred
    times, seed fixed: how often a wrong dictionary puts tale 5 first.
  - tale 5's rank for each of the nine folios on its own.

WHAT THIS CANNOT SHOW. That the reading is right word by word: a bag of
stems finds a story, not a sentence. That nobody knew the source before: one
web search found no one naming it, which is not proof. And the model that
helped make the readings has read the Gesta Romanorum, so the wording of the
reading may lean on a memory of it; the readings entered on 6 December are
compounds of Kiraly and Tokai's own signs (world + king, baptize + son), which
is the part a memory could not supply.

    python3 ktgesta.py
"""
import hashlib
import json
import math
import os
import random
import re
import sys
from collections import Counter

import ktaffix as A
import ktcross as K
import ktrederive as R

SEED = 20261207
NSHUF = 100
HERE = os.path.dirname(os.path.abspath(__file__))
SWAN = os.path.join(HERE, "..", "data", "ref", "rohonc", "gesta", "swan1905_djvu.txt")
SWAN_SHA = "9f04ff29a8f56e260953efd888c4d8ab61b62b0d362e9c65a952548c90a3d0b6"
# The readings as tagged v1.21.0 on 2026-12-06, the day before the source was
# found. The test is of THAT reading; readings corrected afterwards, with the
# tale in view, must not move it.
FROZEN = os.path.join(HERE, "..", "work", "rohonc", "gesta_proposals_v1.21.0.json")
FROZEN_SHA = "47562b7ef4faa4b21f21b1881088e3f6e1239f50b41dc29f79189554bd2618d9"
BLOCK = ["154v", "155r", "155v", "156r", "156v", "157r", "157v", "158r", "158v"]
TALE = 5
SKIP = {"PAGE", "VOL."}


def tales():
    raw = open(SWAN, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    if SWAN_SHA != "REPLACED_BY_FIRST_RUN" and sha != SWAN_SHA:
        raise SystemExit(f"ktgesta: {SWAN} is not the file this test was run on ({sha[:16]})")
    t = raw.decode("utf-8", errors="replace")
    heads = [m for m in re.finditer(r"\n[ \t]*TALE[ \t]+(\S+)[^\n]*\n", t) if m.group(1) not in SKIP]
    if len(heads) != 181:
        raise SystemExit(f"ktgesta: found {len(heads)} tale headings in Swan, expected 181")
    end = t.find("\nNOTES", heads[-1].end())
    cut = [m.start() for m in heads] + [end if end > 0 else len(t)]
    out = {}
    for i, m in enumerate(heads):
        out[i + 1] = t[m.end():cut[i + 1]]
    if "pirates" not in out[TALE] or "would  not  redeem" not in out[TALE]:
        raise SystemExit("ktgesta: tale 5 is not the pirate's daughter; the split is off")
    return out, sha


def cosine(a, b):
    num = sum(v * b.get(k, 0) for k, v in a.items())
    da = math.sqrt(sum(v * v for v in a.values()))
    db = math.sqrt(sum(v * v for v in b.values()))
    return num / (da * db) if da and db else 0.0


def main(argv):
    gl, doc, seg, var, prop, inv = K.build()
    raw = open(FROZEN, "rb").read()
    if hashlib.sha256(raw).hexdigest() != FROZEN_SHA:
        raise SystemExit("ktgesta: the frozen readings are not the v1.21.0 file")
    p = json.loads(raw)

    def un(h):
        return "".join(chr(0xE000 + int(h[i:i + 3], 16)) for i in range(0, len(h), 3))

    kt = {}
    for s, g in gl.items():
        st = set()
        for x in g:
            st |= R.stems(x)
        if st:
            kt[s] = st
    both = dict(kt)
    for h, v in p.items():
        if not h.startswith("_") and isinstance(v, dict) and v.get("tier") in ("A", "B", "C", "D"):
            st = R.stems(v.get("gloss", ""))
            if st and un(h) not in both:
                both[un(h)] = st

    T, sha = tales()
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

    pages = [pg.page for pg in doc]
    toks = {pg.page: [var.get(A.strip(t)[0], A.strip(t)[0]) for t in pg.tokens] for pg in doc}
    i0 = pages.index(BLOCK[0])
    if pages[i0:i0 + 9] != BLOCK:
        raise SystemExit("ktgesta: 154v-158v are not nine consecutive folios in the transcription")

    def bag(folios, words):
        c = Counter()
        for f in folios:
            for s in toks[f]:
                if s in words:
                    c.update(words[s])
        return {s: n * idf[s] for s, n in c.items() if s in idf}

    def rank_tale(folios, words):
        fv = bag(folios, words)
        sc = {k: cosine(fv, tv[k]) for k in keys}
        order = sorted(keys, key=lambda k: (-sc[k], k))
        return order.index(TALE) + 1, sc, order

    def rank_block(words):
        own = cosine(bag(BLOCK, words), tv[TALE])
        others = []
        for i in range(0, len(pages) - 8):
            if abs(i - i0) < 9:
                continue
            others.append((cosine(bag(pages[i:i + 9], words), tv[TALE]), pages[i]))
        others.sort(reverse=True)
        return 1 + sum(1 for s, _ in others if s >= own), own, others

    print("TEST 20: A SOURCE FOUND FROM THE READING -- 154v-158v AND THE GESTA ROMANORUM")
    print(f"  candidates: {N} tales, Swan's English revised by Hooper (1905), sha256 {sha[:16]}")
    print(f"  signs with a content stem: K&T {len(kt)}, K&T and this project {len(both)}\n")

    res = {}
    for label, words in (("K&T and this project (tiers A-D)", both), ("K&T's glosses alone", kt)):
        ra, sc, order = rank_tale(BLOCK, words)
        rb, own, others = rank_block(words)
        res[label] = (ra, rb)
        second = next(k for k in order if k != TALE)
        print(f"  {label}")
        print(f"    A  tale {TALE} for the nine folios      rank {ra} of {N}   cosine {sc[TALE]:.3f}"
              f"   best other tale {second} at {sc[second]:.3f}")
        print(f"    B  154v-158v among runs of nine folios   rank {rb} of {len(others) + 1}   cosine {own:.3f}"
              f"   best other run starts {others[0][1]} at {others[0][0]:.3f}")
        per = [rank_tale([f], words)[0] for f in BLOCK]
        print("       tale 5's rank folio by folio          "
              + "  ".join(f"{f} {r}" for f, r in zip(BLOCK, per)))
        print()

    rng = random.Random(SEED)
    signs = sorted(both)
    first, ranks = 0, []
    for _ in range(NSHUF):
        perm = signs[:]
        rng.shuffle(perm)
        sh = {a: both[b] for a, b in zip(signs, perm)}
        r = rank_tale(BLOCK, sh)[0]
        ranks.append(r)
        first += r == 1
    ranks.sort()
    print(f"  glosses shuffled among the signs, {NSHUF} times (seed {SEED})")
    print(f"    tale {TALE} first in {first} of {NSHUF}; median rank {ranks[len(ranks) // 2]} of {N}; best {ranks[0]}\n")

    ra, rb = res["K&T and this project (tiers A-D)"]
    ok = ra == 1 and rb == 1
    print(f"  BAR A: tale {TALE} first of {N}  ->  {'PASS' if ra == 1 else 'FAIL'}")
    print(f"  BAR B: 154v-158v the best run of nine  ->  {'PASS' if rb == 1 else 'FAIL'}")
    print(f"  BOTH  ->  {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    import ktcwd
    ktcwd.enter()
    sys.exit(main(sys.argv[1:]))
