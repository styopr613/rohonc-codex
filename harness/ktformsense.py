"""ktformsense.py -- Test 21: does the sign itself, or the signs beside it, say which
meaning a line uses?

Torsten Timm, "A Scribe Who Would Not Write on Request" (2026), section 12, test 2:
for signs whose senses differ in category, person, direction or polarity, "it
should be determined whether the variant shapes listed in the glossary, or the
neighbouring signs, predict the sense before the translation is consulted." His
charge is that the Bible parallel picks the sense and the sign only narrows it to
a field. This test asks the manuscript, not the parallel.

DATA. Király and Tokai's dictionary (data/rohonc/kt/dict_en.json). An entry
whose senses are marked I./II. or a)/b) and cite folio-lines gives labelled
occurrences: at each cited line, the sign stands with the sense under which that
line is cited. An ITEM is one occurrence of the entry's sign (its headword or a
listed variant, matched on the base after affixes are stripped, ktaffix.strip)
on a line cited under exactly one sense of that entry. Lines cited under two
senses of the same entry are dropped. Only entries with at least two senses that
each keep at least one item are used.

FEATURES, read from the transcription only (rohonc_kt.load), never from any
gloss: the token's exact written form (with its affixes and variant spelling),
the token before it and the token after it on the same line.

PREDICTOR, leave-one-line-out within each entry: the item is set aside with every
other item of the same entry on the same cited line (they carry the same label, so
they may not vote for each other); every remaining item of the same entry that
shares its exact form, OR its left neighbour, OR its right neighbour, casts one
vote per shared feature for its own sense. The sense
with most votes is the prediction; a tie goes to the sense listed first. An item
that shares nothing with any other item is an abstention and is not scored.

CONTROL. The sense labels are shuffled among the cited lines of each entry (every
item on a line keeps the line's one label), keeping each entry's line counts, 1,000 times (seed 2113), and the same predictor is
run. Sigma = (observed - control mean) / control sd. The baseline is the
leave-one-line-out majority sense of the entry, scored on the same items.

THE BAR, declared before the first run (2026-12-13) and not to be moved:
  PASS if, on the scored items, the predictor's accuracy is at least 5 sigma
  above the shuffled control AND at least 10 percentage points above the
  majority baseline, AND at least 30% of all items are scored.
  FAIL otherwise. A near miss is a miss.
Reported but not a verdict: each feature alone, and the result restricted to
entries whose senses differ in direction or polarity (marked by hand below as
POLAR, chosen from the headwords' English before any run).

WHAT A PASS WOULD MEAN: within these entries the written form or its company
carries information about the sense, so the sense is not supplied by the parallel
alone. WHAT A FAIL WOULD MEAN: on this evidence, sense within an entry is not
recoverable from the signs, which is Timm's claim. Either way it bears on Király
and Tokai's dictionary, and so on this edition, which is built on it.

    python3 ktformsense.py > ../work/rohonc/ktformsense.txt
    python3 ktformsense.py --timm > ../work/rohonc/ktformsense_b.txt     # Test 21b

TEST 21b, Timm's set exactly. Timm's test 2 names a narrower set than Test 21
uses: "signs with senses differing in category, person, direction or polarity".
Test 21b runs the same predictor, control and bar on that set only. Each of the
113 entries was marked (by Claude, the coding assistant) from the English of its scored senses alone, on
2026-12-13, before any 21b score existed (TIMM_SET below, by entry index in
build() order): IN if two scored senses differ in part of speech or grammatical
function (gate/open), in grammatical person (somebody/we/man), in direction or
causation (go/come/send/lead, die/kill, learn/teach), or are opposites
(height/depth); OUT if they differ only in shade, referent or register (son/boy,
moon/month, temple/church), or a sense is marked unknown. The cruder POLAR word
list above had already been reported under Test 21; it is not reused.

"""
import collections
import json
import os
import random
import re
import statistics
import sys

import corpus
import ktaffix as A
import rohonc_kt as K

SEED = 2113
SHUFFLES = 1000
DICT = os.path.join(corpus.DATA, "rohonc", "kt", "dict_en.json")
# Entries whose senses differ in direction or polarity, by their English, fixed before the first run.
POLAR_WORDS = ("go", "come", "send", "carry", "lead", "open", "close", "give", "take", "receive", "bind", "loose",
               "up", "down", "in", "out", "from", "to", "not", "no ")

# Test 21b: entries (index in build() order) whose scored senses differ in category, person,
# direction or polarity, marked by Claude from their English before any 21b run. 78 of 113.
TIMM_OUT = {3, 4, 9, 11, 12, 16, 18, 24, 27, 28, 30, 31, 32, 41, 42, 45, 46, 52, 58, 59, 63, 65, 66, 68,
            75, 83, 85, 86, 87, 88, 90, 95, 102, 104, 107}
TIMM = "--timm" in sys.argv

CITE = re.compile(r"\b(\d{3}[rv])(\d{2})(?:\s*[–-]\s*(?:(\d{3}[rv]))?(\d{2}))?")
MARK = re.compile(r"(?:(?<=\s)|^)((?:[IVX]+\.)|(?:[a-h]\)))\s")


def hx(s):
    return "".join("%03x" % (ord(c) - 0xE000) for c in s if 0xE000 <= ord(c) <= 0xEFFF)


def entry_text(v):
    return "".join(("<" + hx(x["text"]) + ">") if x.get("style") == "rohonc" else x.get("text", "") for x in v["entry"])


def senses(txt):
    """[(label, text)] in order; label like 'I.a' -- the finest sense a citation sits under."""
    out, major = [], ""
    pos = [(m.start(1), m.group(1)) for m in MARK.finditer(txt)]
    for k, (i, lab) in enumerate(pos):
        end = pos[k + 1][0] if k + 1 < len(pos) else len(txt)
        if lab.endswith("."):
            major = lab[:-1]
            out.append((major, txt[i + len(lab):end]))
        else:
            out.append(((major + "." if major else "") + lab[0], txt[i + len(lab):end]))
    return out


def cited_lines(s):
    got = set()
    for m in CITE.finditer(s):
        pg, ln = m.group(1), int(m.group(2))
        got.add((pg, ln))
        if m.group(4):
            pg2 = m.group(3) or pg
            if pg2 == pg:
                for x in range(ln, int(m.group(4)) + 1):
                    got.add((pg, x))
            else:   # a range across a page break: the rest of the first page, the start of the next
                for x in range(ln, 40):
                    got.add((pg, x))
                for x in range(1, int(m.group(4)) + 1):
                    got.add((pg2, x))
    return got


def build():
    d = json.load(open(DICT, encoding="utf-8"))
    doc = {p.page: p for p in K.load()}
    entries = []
    for v in d:
        head = hx(v.get("code", ""))
        txt = entry_text(v)
        if not head:
            continue
        forms = {head} | set(re.findall(r"<([0-9a-f]+)>", " ".join(re.findall(r"\[var\.[^\]]*\]", txt))))
        ss = senses(txt)
        if len(ss) < 2:
            continue
        lab_lines = collections.defaultdict(set)
        for lab, s in ss:
            for c in cited_lines(s):
                lab_lines[c].add(lab)
        items = []
        for (pg, ln), labs in sorted(lab_lines.items()):   # sorted: set order varies run to run, and the shuffles must not
            if len(labs) != 1 or pg not in doc or ln < 1 or ln > len(doc[pg].lines):
                continue
            flat = [t for run in doc[pg].lines[ln - 1] for t in run]
            for i, t in enumerate(flat):
                if hx(A.strip(t)[0]) in forms:
                    items.append({"sense": next(iter(labs)), "form": hx(t),
                                  "left": hx(flat[i - 1]) if i else "^", "right": hx(flat[i + 1]) if i + 1 < len(flat) else "$",
                                  "at": f"{pg}:{ln}"})
        order = [lab for lab, _ in ss]
        by = collections.Counter(x["sense"] for x in items)
        if sum(1 for lab in by if by[lab] > 0) < 2:
            continue
        eng = re.sub(r"<[0-9a-f]+>", " ", txt).lower()
        entries.append({"head": head, "items": items, "order": order,
                        "polar": any((" " + w) in (" " + eng) for w in POLAR_WORDS)})
    return entries


def predict(items, order, feats=("form", "left", "right")):
    """Leave-one-out predictions; None where the item shares no feature with any other item."""
    out = []
    for i, x in enumerate(items):
        votes = collections.Counter()
        for j, y in enumerate(items):
            if i != j and y["at"] != x["at"]:
                for f in feats:
                    if x[f] == y[f]:
                        votes[y["sense"]] += 1
        if not votes:
            out.append(None)
            continue
        top = max(votes.values())
        out.append(min((s for s in votes if votes[s] == top), key=lambda s: order.index(s) if s in order else 99))
    return out


def majority(items, order):
    out = []
    for i, x in enumerate(items):
        c = collections.Counter(y["sense"] for y in items if y["at"] != x["at"])
        top = max(c.values()) if c else 0
        out.append(min((s for s in c if c[s] == top), key=lambda s: order.index(s) if s in order else 99) if c else None)
    return out


def score(entries, feats=("form", "left", "right"), labels=None):
    hit = n = base = allitems = 0
    for k, e in enumerate(entries):
        items = e["items"] if labels is None else [dict(x, sense=s) for x, s in zip(e["items"], labels[k])]
        p = predict(items, e["order"], feats)
        m = majority(items, e["order"])
        for x, pi, mi in zip(items, p, m):
            allitems += 1
            if pi is None:
                continue
            n += 1
            hit += pi == x["sense"]
            base += mi == x["sense"]
    return hit, base, n, allitems


def main():
    entries = build()
    assert len(entries) == 113, "the entry list moved; TIMM_OUT indexes are no longer valid"
    if TIMM:
        entries = [e for k, e in enumerate(entries) if k not in TIMM_OUT]
    hit, base, n, tot = score(entries)
    acc, bacc, cov = hit / n * 100, base / n * 100, n / tot * 100
    rng = random.Random(SEED)
    ctl = []
    for _ in range(SHUFFLES):
        labs = []
        for e in entries:
            lines = sorted({x["at"] for x in e["items"]})
            lab = {x["at"]: x["sense"] for x in e["items"]}
            s = [lab[ln] for ln in lines]
            rng.shuffle(s)
            m = dict(zip(lines, s))
            labs.append([m[x["at"]] for x in e["items"]])
        h, _, nn, _ = score(entries, labels=labs)
        ctl.append(h / nn * 100)
    mu, sd = statistics.mean(ctl), statistics.pstdev(ctl)
    sig = (acc - mu) / sd if sd else float("inf")
    print("Test 21b -- Timm's set only: senses differing in category, person, direction or polarity (Timm 2026, test 2)"
          if TIMM else "Test 21 -- does the sign, or the signs beside it, say which meaning a line uses? (Timm 2026, test 2)")
    print(f"entries used                 {len(entries)}")
    print(f"items (labelled occurrences) {tot}")
    print(f"items scored                 {n}   coverage {cov:.1f}%   (bar: 30%)")
    print(f"predictor accuracy           {acc:.1f}%")
    print(f"majority baseline, same items {bacc:.1f}%   margin {acc - bacc:+.1f} points   (bar: +10)")
    print(f"shuffled control             {mu:.1f}% +/- {sd:.2f}   ({SHUFFLES} shuffles, seed {SEED})")
    print(f"sigma over control           {sig:.1f}   (bar: 5)")
    ok = sig >= 5 and acc - bacc >= 10 and cov >= 30
    print(f"VERDICT                      {'PASS' if ok else 'FAIL'}")
    solo = sum(1 for e in entries for x in e["items"]
               if not any(y["sense"] == x["sense"] and y["at"] != x["at"] for y in e["items"]))
    print(f"ceiling: {solo} of {tot} items are the only cited line for their sense, so no leave-one-line-out guess")
    print(f"         can get them; the best possible accuracy on all items is {(tot - solo) / tot * 100:.1f}%, for predictor and baseline alike")
    print("\nReported, not verdicts:")
    for feats in (("form",), ("left",), ("right",)):
        h, b, nn, t = score(entries, feats)
        if nn:
            print(f"  {feats[0]:6s} alone   scored {nn:4d} of {t}   accuracy {h / nn * 100:5.1f}%   majority {b / nn * 100:5.1f}%")
    pe = [e for e in entries if e["polar"]]
    h, b, nn, t = score(pe)
    if nn:
        print(f"  direction/polarity entries ({len(pe)})   scored {nn} of {t}   accuracy {h / nn * 100:.1f}%   majority {b / nn * 100:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
