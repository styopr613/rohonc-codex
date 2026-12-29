"""The words in and around the pictures (2026-12-29).

Király and Tokai's transcription keeps these apart from the main text, in
blocks it calls header, picture, block and multicolumn. This edition read only
the main blocks until 1.65.0. Every such row is read here: the word-for-word
line comes from the same dictionary and readings as the main text, with the
words decided by hand in ktcaptions.json, and the English is written by hand
there. A row of theirs with no English in the file stops the build, and so
does an entry of the file that stands on no row. None of these words is
counted in the edition's figures, which are for the main text.
"""
import json
import os
import re

import kttranslate as T
import rohonc_kt as RK

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ktcaptions.json")
MARK = re.compile("[\uf000-\uf0ff]")


def hx(s):
    return "".join("%03x" % (ord(c) - 0xE000) for c in s)


def blocks():
    """[(folio, kind, number, [row tokens])] of everything that is not main text."""
    out = []
    for name in sorted(os.listdir(RK.PAGES)):
        if not name.endswith(".json"):
            continue
        pg, n = name[:-5], {}
        for b in json.load(open(os.path.join(RK.PAGES, name), encoding="utf-8")):
            for c in b.get("children", [b]):
                kind = "column" if "children" in b else b.get("blocktype")
                if kind == "main":
                    continue
                n[kind] = n.get(kind, 0) + 1
                rows = [[w for w in (MARK.sub("", k) for k in r["text"].split()) if w]
                        for r in c["rows"]]
                out.append((pg, kind, n[kind], [r for r in rows if r]))
    return out


def notes(gl, seg, var, prop):
    """folio the note prints under -> [note, ...]"""
    src = json.load(open(SRC, encoding="utf-8"))
    words, texts, under = src["words"], src["english"], src["under"]
    used, seen = set(), set()
    heads = [b for b in blocks() if b[1] == "header"]
    out, by = {}, {}
    for pg, kind, no, rows in blocks():
        if kind == "header":
            continue
        for ri, r in enumerate(rows, 1):
            line = []
            for t in r:
                h = hx(t)
                k = next((k for k in ("%s %s%d.%d %s" % (pg, kind, no, ri, h), "%s %s" % (pg, h))
                          if k in words), None)
                if k:
                    used.add(k)
                    line.append(words[k])
                    continue
                w = T.render_token(t, gl, seg, False, var, prop, own=True)
                line.append("[...]" if "[?]" in w else
                            "[" + w.lstrip("°+?") + "]" if w.startswith("°") else w.lstrip("+?"))
            by.setdefault(pg, []).append(" ".join(line))
    for pg, lines in by.items():
        if pg not in texts:
            raise SystemExit("ktcaption: %s has words in its picture and no English" % pg)
        seen.add(pg)
        gloss = " / ".join(lines)
        home = under.get(pg, pg)
        lead = ("Folio %s is a picture page. Its words" % pg) if home != pg else "Words " + src["where"].get(pg, "in the picture")
        out.setdefault(home, []).append("%s: %s Word for word: %s." % (lead, texts[pg], gloss))
    first, last = heads[0][0], heads[-1][0]
    out.setdefault(first, []).insert(0,
        "Words across the top of the page: “Lord Christ.” The same heading stands over %d pages, "
        "from %s to %s. On 044v it reads “Lord, holy Christ.”" % (len(heads), first, last))
    dead = sorted((set(words) - used) | (set(texts) - seen))
    if dead:
        raise SystemExit("ktcaption: entries that stand on no row: " + ", ".join(dead))
    return out
