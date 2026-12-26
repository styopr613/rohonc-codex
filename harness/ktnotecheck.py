"""Endnotes for Book One, and the rules they are refused by.

Book Two needs no notes. It is the evidence, every word marked, and it stands
on its own. Book One is the retelling, and a retelling is for people — so it
carries the notes, and the notes exist to let a reader check it rather than
trust it.

The house rules are Plaintext Classics', set for the Gospels by the owner and
copied here with one change for a manuscript rather than a Bible.

  1. FACTS ONLY, AND EVERY NOTE CITES.  A note states something checkable and
     names where to check it, on a `source:` line. For this book the citable
     things are:

         a folio and line of the manuscript        029r:7
         a Kiraly & Tokai dictionary entry         K&T <code>, gloss "..."
         a chapter and verse                       Douay-Rheims Luke 16:24
         a named outside text                      Golden Legend; Josephus,
                                                   Antiquities 6.201
         what THIS edition does                    proposals.json, tier B

     No interpretation. No "this is often read as". No reception history
     without a citation. No calling anything the best or the cleverest thing
     in the book. We are reading the codex, not the annotator.

  2. ONE PARAGRAPH.  A few sentences. Say the fact once and stop. No second
     paragraph — the EPUB build puts each note in one footnote aside, and a
     continuation paragraph falls outside it and renders at body size.

  3. START WITH THE FACT.  No scene-setting opener. The first sentence is the
     first fact. "The manuscript never says..." is not a fact about the text,
     it is a complaint that the text should have said it.

  4. SMALL WORDS.  No big word where a small one does the same work. This is
     the house voice and it applies to the notes as much as the prose.

  5. WHAT IS OURS IS SAID TO BE OURS.  Where a note rests on a reading this
     project made rather than on Kiraly & Tokai's dictionary, the note says
     so and gives the tier.

The bar, declared here before the first note was written, is ZERO failures on
all five checks that can be tested mechanically. Rule 1's "no interpretation"
cannot be tested by a machine; rules 1 (has a source line), 2 (one paragraph),
3 (no opener from the list), 4 (no word from the list) and 5 can.

    python3 ktnotecheck.py
    python3 ktnotecheck.py --words     what the plain-word sweep would flag
"""
import os
import re
import sys
import unicodedata

import corpus
import ktrefs

# The note's ADDRESS used to be a phrase quoted out of retelling.md, and this
# checked that the phrase stood there exactly once. retelling.md stopped being
# Book One when it was rewritten: all 50 anchors live in that draft and NONE of
# them is in the printed text, so ktbook has always placed these notes by folio
# instead -- it says so at annotate(). The check therefore proved a property of
# a file nobody prints. What decides where a note lands is the folio on its
# source line, so that is what is checked now, against the book as printed.
RT = os.path.join(corpus.ROOT, "work", "rohonc", "translation", "reading.md")
SRC_FOLIO = re.compile(r"^\s*source:\s*(.+)$", re.I | re.M)
NOTES = os.path.join(corpus.ROOT, "work", "rohonc", "translation", "notes.md")

# Openers that set a scene instead of stating a fact. Owner's rule, Luke 3:19.
OPENER = re.compile(
    r"^(the (manuscript|codex|compiler) (never|does not)|nobody |it is (often|worth|"
    r"tempting)|one might|readers? (would|will|may)|this is the (kind|sort))",
    re.I)

# Big words where small ones do. Each maps to what the house would write.
# Kept short on purpose: a long list becomes a style police and stops being read.
BIG = {
    "utilise": "use", "utilize": "use", "commence": "begin", "terminate": "end",
    "subsequently": "later", "previously": "before", "additionally": "also",
    "furthermore": "and", "moreover": "and", "however": "but",
    "numerous": "many", "sufficient": "enough", "requires": "needs",
    "demonstrates": "shows", "indicates": "shows", "illustrates": "shows",
    "constitutes": "is", "comprises": "is", "represents": "is",
    "approximately": "about", "concerning": "about", "regarding": "about",
    "obtain": "get", "purchase": "buy", "reside": "live", "depart": "leave",
    "attempt": "try", "assist": "help", "inquire": "ask", "respond": "answer",
    "initial": "first", "final": "last", "prior": "earlier",
    "facilitate": "help", "implement": "do", "methodology": "method",
    "aforementioned": "this", "hitherto": "until now", "thereupon": "then",
    "notwithstanding": "even so", "encompasses": "covers",
    "elucidate": "explain", "delineate": "set out", "posit": "suggest",
    "ascertain": "find out", "endeavour": "try", "endeavor": "try",
    "cognisant": "aware", "cognizant": "aware", "proximate": "near",
    "erroneous": "wrong", "veracity": "truth", "efficacious": "works",
    "predicated": "based", "problematic": "a problem", "myriad": "many",
    "plethora": "too many", "paradigm": "pattern", "leverage": "use",
}

# Words a note may not use about the text, because they are the annotator's
# judgment and not a fact. Rule 1.
OPINION = {
    "best", "finest", "cleverest", "greatest", "worst", "beautiful",
    "remarkable", "striking", "astonishing", "extraordinary", "brilliant",
    "masterly", "clumsy", "crude", "charming", "delightful", "moving",
    "powerful", "memorable", "enjoys", "enjoyed", "relished", "loves",
    "wonderful", "superb", "magnificent", "poignant",
}

SRC = re.compile(r"^\s*source:\s*\S", re.I | re.M)


def split_note(body):
    """(prose, source) — everything from the `source:` line on is the source.

    The first version matched only `source:` plus one character, so stripping
    it left the rest of the line behind in the prose and the rendered note
    printed a mangled half-citation followed by the whole one again. A source
    line may wrap onto the next line, so the split is positional, not a
    line match.
    """
    m = SRC.search(body)
    if not m:
        return body.strip(), ""
    return body[:m.start()].strip(), " ".join(body[m.start():].split())


# Where a note stands in Book One, when its folio does not say. Second line of
# the note, straight under the anchor:   at: «a phrase out of Book One»
AT = re.compile(r"\Aat:[ \t]*«(.+?)»[ \t]*(?:\n|\Z)")


def _parse():
    """(anchor, place, body) for every note, in file order."""
    if not os.path.exists(NOTES):
        return []
    txt = open(NOTES, encoding="utf-8").read()
    out = []
    for m in re.finditer(r"^## anchor: (.+?)\n(.*?)(?=^## anchor: |\Z)",
                         txt, re.M | re.S):
        body, place = m.group(2).strip(), None
        a = AT.match(body)
        if a:
            place, body = " ".join(a.group(1).split()), body[a.end():].strip()
        out.append((m.group(1).strip(), place, body))
    return out


def notes():
    """(anchor, body) for every note, in file order. The `at:` line is not body."""
    return [(anchor, body) for anchor, _, body in _parse()]


def places():
    """anchor -> the phrase of Book One whose paragraph the note stands on.

    A note is placed by the folio it cites, at the end of the paragraph that
    renders that folio. Since 1.40.0 the paragraphs follow the sense and a
    folio is often shared by two or three of them, so the folio alone no
    longer names one. The phrase does, and it is chosen by hand.
    """
    return {anchor: place for anchor, place, _ in _parse() if place}


def count(rt, anchor):
    """How many times the anchor stands in the retelling, ignoring wrapping.

    The retelling is hard-wrapped at 78 columns, so an anchor of more than a
    few words almost always straddles a line break in the file and a plain
    substring test finds nothing. Fourteen of the first forty notes failed
    that way and every one of them was really there.
    """
    pat = re.compile(r"\s+".join(re.escape(t) for t in anchor.split()))
    return len(pat.findall(rt))


def _plain(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return " " + " ".join(re.findall(r"[a-z0-9]+", t)) + " "


def misquotes(prose, hay):
    """Quotes in «» that stand neither in a printed row of Book Two nor in Book One."""
    return [q for q in re.findall("«(.+?)»", prose, re.S)
            if any(_plain(p).strip() and _plain(p) not in hay
                   for p in re.split(r"\[?(?:…|\.\.\.)\]?", q))]


def main(argv):
    rt = open(RT, encoding="utf-8").read() if os.path.exists(RT) else ""
    import ktbook
    CITED = ktbook.cited_folios(rt)
    PARAS = ktbook.para_cover(rt)
    PLACE = places()
    ns = notes()
    b2 = open(os.path.join(os.path.dirname(RT), "rohonc_readers_edition.md"), encoding="utf-8").read()
    hay = _plain("\n".join(re.findall(r"^ +\d+  (.*)$", b2, re.M))) + "|" + _plain(rt)
    bad = 0
    if "--words" in argv:
        for w in sorted(set(re.findall(r"[a-z]+", rt.lower())) & set(BIG)):
            print(f"   {w} -> {BIG[w]}")
        return 0
    print(f"{len(ns)} notes")
    seen = set()
    for anchor, body in ns:
        why = []
        # 1. the note has somewhere to land: a folio on its source line that
        #    the printed Book One actually credits.
        m = SRC_FOLIO.search(body)
        fol = ktrefs.evidence_folios(m.group(1)) if m else set()
        if not fol:
            why.append("source line names no folio, so the note cannot be placed")
        elif not (fol & CITED):
            why.append("no paragraph of Book One cites " + " or ".join(sorted(fol)))
        # 1b. and exactly one paragraph to land on. The folio names it unless
        #     two paragraphs cite that folio; then the note must say which,
        #     with a phrase that stands in Book One once, in one of them.
        if count(rt, anchor) == 0:
            _, src = split_note(body)
            home = ktbook.note_home(anchor, src)
            share = [k for k, (_, _, cov) in enumerate(PARAS) if home in cov]
            at = PLACE.get(anchor)
            if at:
                hits = [m.start() for m in re.finditer(
                    r"\s+".join(re.escape(t) for t in at.split()), rt)]
                if len(hits) != 1:
                    why.append(f"at: phrase stands {len(hits)} times in Book One, "
                               f"must be once: «{at}»")
                elif not any(s <= hits[0] < e for k, (s, e, _) in enumerate(PARAS)
                             if k in share):
                    why.append(f"at: phrase is not in a paragraph that cites {home}: «{at}»")
            elif len(share) > 1:
                why.append(f"{len(share)} paragraphs cite {home} and the note has "
                           "no at: line to say which one it stands on")
        if anchor in seen:
            why.append("duplicate anchor")
        seen.add(anchor)
        # 1. a source line
        if not SRC.search(body):
            why.append("no source: line")
        # 2. one paragraph
        prose, _ = split_note(body)
        if re.search(r"\n\s*\n", prose):
            why.append("more than one paragraph")
        # 2b. what it quotes is what the book prints
        for q in misquotes(prose, hay):
            why.append(f"quotes words the book does not print: «{q}»")
        # 3. no scene-setting opener
        if OPENER.match(prose):
            why.append("scene-setting opener; start with the fact")
        # 4/1. no big words, no opinion words
        words = set(re.findall(r"[a-z]+", prose.lower()))
        for w in sorted(words & set(BIG)):
            why.append(f"big word '{w}' -> '{BIG[w]}'")
        for w in sorted(words & OPINION):
            why.append(f"opinion word '{w}'")
        if why:
            bad += len(why)
            print(f"  FAIL  «{anchor[:46]}»")
            for x in why:
                print(f"        {x}")
    print(f"\n{'PASS' if bad == 0 else 'FAIL'}: {bad} problems, bar was 0")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
