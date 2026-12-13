"""THE PLACEHOLDER SIGN, WHERE KIRÁLY AND TOKAI SAY WHAT IT STANDS FOR.

Their font has no shape for a sign the scribe drew once. Their transcription
puts one placeholder (F016) wherever such a sign stands, and their dictionary
lists the placeholder by place: at four lines they read it, and at the rest
they print "unknown".

rohonc_kt.load() treats F000-F0FF as editorial markup and drops it, so a
placeholder standing alone vanished and the line broke in two around it. That
was right for the tests, which measure the signs the font has, and it stays.
It was wrong for the printed gloss: at four lines their dictionary names the
word, and this edition printed a break there from its first build until
2026-12-13 ("within | a man" at 161r:5, where theirs is a stretcher).

ktplace.json holds the four: "FOLIO+LINE" -> the word, in this edition's own
wording. The writers of the published gloss (ktreader, ktsite) print it where
the placeholder stands. It is printed as a reading of theirs. It is NOT added
to any count: the word totals, the share read and every test still run on
the corpus as rohonc_kt loads it, so no saved figure moves.

The places where they print "unknown" stay a break, as before.
"""
import json
import os

import rohonc_kt as K

HERE = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = ""
TABLE = {k: v for k, v in json.load(open(os.path.join(HERE, "ktplace.json"), encoding="utf-8")).items()
         if not k.startswith("_")}
_POS = None
USED = set()


def _positions():
    """{(page, line): [run index the placeholder stands after, ...]}, with the
    lines numbered exactly as rohonc_kt.load() numbers them. 0 = before the
    first run."""
    order = json.load(open(os.path.join(K.KT, "pagelist.json"), encoding="utf-8"))
    pos = {}
    for name in order:
        p = os.path.join(K.PAGES, f"{name}.json")
        if not os.path.exists(p):
            continue
        try:
            blocks = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        n = 0
        for b in blocks:
            if b.get("blocktype") != "main":
                continue
            for r in b.get("rows", []):
                runs, run, here = [], [], []
                for w in r["text"].split():
                    had = PLACEHOLDER in w
                    if K.GAP in w:
                        if run:
                            runs.append(run)
                        run = []
                        w = w.replace(K.GAP, "")
                    c = K._clean(w)
                    if c:
                        run.append(c)
                    elif run:
                        runs.append(run)
                        run = []
                    if had and not c:
                        here.append(len(runs))
                if run:
                    runs.append(run)
                if runs:
                    n += 1
                    if here:
                        pos[(name, n)] = here
    return pos


def at(page, line):
    """(run index it stands after, word) for a line whose placeholder they
    read, else None."""
    global _POS
    w = TABLE.get(f"{page}{line:02d}")
    if w is None:
        return None
    if _POS is None:
        _POS = _positions()
    here = _POS.get((page, line))
    if not here or len(here) != 1:
        raise SystemExit(f"ktplace: {page}:{line} is in ktplace.json but the line has "
                         f"{len(here or [])} placeholders, not one")
    USED.add(f"{page}{line:02d}")
    return here[0], w.replace(" ", "_")


def unused():
    return sorted(set(TABLE) - USED)
