"""THE READER'S EDITION: the whole manuscript as continuous marked text.

Two documents, two jobs. The deposit -- proposals.json, ktprov.py,
ktvarcheck.py, ktnull.py, ktrederive.py -- is strict: every reading typed,
sourced and attackable. This is the other one. A book with holes in it is not
a book, and a reader needs the text, so this prints every line of all 441
folios with the standard apparatus of a fragmentary edition.

THE MARKS, and they follow the convention every damaged classical text uses.

    word      read. Király and Tokai's dictionary, a composition of their
              signs, a variant spelling their own apparatus records, or a
              reading this project checked at every occurrence.

    word*     read from one passage, with nothing in the book able to refuse
              it. Tier C and D. True more often than not; not proved.

    [word]    RESTORED. A guess, made from the folio's source passage and the
              words on either side of the hole. Tier G. Bracketed the way an
              epigrapher brackets a restored letter, and for the same reason.

    [...]     dark. No reading and no honest guess.

WHY THE DARK WORDS ARE NOT FILLED IN. It would be easy to print the best
candidate from the folio's cited passage in brackets and call the text
complete. Gate 4a in ktrederive.py measured what that candidate is worth:
against Király and Tokai's own hidden entries, the top candidate from the
passage pool was correct 0.0% of the time, and the true word was anywhere in
the pool 5.4% of the time against a 4.6% control. A bracket filled from a
generator that is at chance is not a restoration, it is a decoration. So
those places get an ellipsis, which is what an editor prints when the papyrus
is gone.

    python ktreader.py            write the reader's edition
"""
import os
import re
import sys
from collections import Counter

import corpus
import ktaffix as A
import ktcross as K
import ktcaption as CP
import kttranslate as T
import ktsensefit as SF
import ktfolio as FO
import ktglossfix as GF
import ktplace as PL

OUT = os.path.join(os.path.dirname(corpus.DATA), "work", "rohonc",
                   "translation", "rohonc_readers_edition.md")
TRANS = os.path.join(os.path.dirname(corpus.DATA), "work", "rohonc",
                     "translation", "rohonc_translation.md")

HEAD = """# The Rohonc Codex

### a reader's edition

Every line of all {folios} folios, in the order the manuscript has them.

The script is undeciphered. The dictionary that makes this possible is
**Levente Király and Gábor Tokai's**, published at rechnitzer-kodex.hu.
{ktdirect:.0f}% of the words below are theirs as their dictionary gives them, and
another {ktfollow:.0f}% follow directly from theirs: their signs read in combination,
or a spelling their own apparatus files as a variant. The rest were read here,
by their method and from their signs. Their grammar paper was published after
this edition first appeared. Where a word has several senses
the first is printed, unless `^` marks the sense chosen to fit the passage
the folio cites. This is not
their translation, which has never been published.

The English wording of the gloss is this edition's own. Which sign means which
word is Király and Tokai's finding and is credited to them; how each sense is
put in English here is ours, and their entries, with every sense in their own
words, are in their publication. Where a sign is grammatical rather than a word,
a short label stands for it: `DIV` the suffix of a divine name, `SUBJ` `OBJ`
`DAT` the markers of subject, object and dative, `AUX` `CAUS` `FUT` auxiliaries,
`PTCL` a particle, `DISTR` `PLACE` `END` the signs inside a numeral, `DATE` and
`DAY` a calendar name, and `NAME` a proper name known only by what it names
(`NAME.prophet`). `EOL` is a mark the scribe sets at the end of a line. A word
that begins with a hyphen (`-but`) is the second half of one word that the
transcription splits in two.

The words written in and around the pictures stand after the lines of their
folio, first in English and then word for word, with a `/` between the rows
of the writing. The counts below are for the main text and leave them out.

## How to read the marks

| mark | meaning |
|---|---|
| `word` | read |
| `word*` | read from one passage, with nothing in the book able to refuse it |
| `why?` | the question word: how, why, who and the like |
| `[word]` | **restored** -- a guess from the folio's source and its neighbours |
| `[...]` | dark: no reading, and no honest guess |
| `=` | this sign belongs to the word or phrase just before it: Király and Tokai read the signs together, or this edition joins a word the scribe broke across two lines |
| `word^` | one sense of several in their entry, chosen to fit the passage the folio cites |

The notes give this project's own readings a tier. Tiers A and B print as
read: A survives every place the sign stands, B survives most, with the rest
unclear rather than against. Tiers C and D print as `word*`. Tier G prints
in brackets: a guess, counted as read nowhere.

A hyphen inside a word (`cup-to`) is one sign of the manuscript
read as the smaller signs it is built from -- this script writes phrases
without spaces, which is the central fact Király and Tokai established about
it. A piece of such a word can carry a mark of its own: `+` read, `?` read
from one passage, `°` a guess. A `~` marks a spelling their own apparatus
files as a variant. A `|` before the last word of a line is the scribe's hyphen
at the line's end: the word may run on into the next line, or the hyphen may
only fill out the line. Elsewhere a `|` is an empty or unreadable glyph in the
transcription.

**What a bracket is worth.** The brackets are guesses, and they are printed
because a reader asked for the book completed rather than left in holes. Each
one was made by reading the line and the passage the folio itself cites, and
choosing the word that passage supplies for that slot. None of them is
verified, none is counted in the figures above, and the project measured what
a guess of this kind is worth before printing any: on words as rare as these,
the folio's cited passage contains the true word only 7.8% of the time, and
when it is there the best candidate is right about one time in four. Against
Király and Tokai's own hidden entries the top candidate scored 0.0%.

Three quarters of the content guesses do land on a word that actually stands
in the verse the folio cites, which is the only part of this that can be
checked from inside the book. Read a bracket as a suggestion by an editor who
knows the source and does not know the word.

**{dark} words are still dark.** Every other word of the manuscript has an
English word against it. That is not the same as every word being read: {restpc:.1f}%
of them are in brackets, and the brackets are the weakest thing in this
edition. The weakest of the weak are the last two leaves, 224r and 224v, which
are the worst-preserved in the book and cite no source; their brackets are
marked WEAK in the deposit and should be read as little more than placeholders.

Five bracketed entries give the same chapter number, eighteen, for a sign made
up of four strokes, a mark, and four more strokes, which occupies the
chapter-citation position on five folios. Király and Tokai read the sign as
eighteen. The readings following it are from Matthew 18 at 087v, 134r, and
195v, Matthew 22 after 202v, and John 16 after 071r. Their dictionary has no
entry for the sign, so the number is not counted as read and is printed in
brackets on each folio.

## What this edition is worth, in numbers

    words in the manuscript            {words}
    read                               {read} ({readpc:.1f}%)
    read from one passage, marked *    {soft} ({softpc:.1f}%)
    restored, in brackets              {rest} ({restpc:.1f}%)
    dark, printed as an ellipsis       {dark} ({darkpc:.1f}%)

    lines with every word read         {lread} of {lines} ({lreadpc:.1f}%)
    lines complete including
      restorations                     {lall} of {lines} ({lallpc:.1f}%)

The evidence for every single word is in `harness/proposals.json`, one entry
per sign, with its tier and the argument in full. `harness/ktprov.py` prints
where each reading came from and whether the manuscript itself can ever refuse
it. `harness/ktnull.py` and `harness/ktrederive.py` are the controls,
including the two that failed.

**Brackets are the measure of what is left to do.** Every time a source text
enters the corpus, or a formula turns up twice, some of them become plain
words. There are {rest} of them now.

---

"""


# Two of Király and Tokai's labels were carried into the line-by-line English
# as they stand in the gloss, and the English is printed under every folio of
# Book Two. A subject marker has no English word, so it goes; the man Seth meets
# on the road is said in this edition's words. Anything else in angle brackets
# stops the build rather than reaching the page. (2026-09-24)
PROSE_OWN = [(re.compile(r" ?<subject marker>"), ""),
             (re.compile(r"<someone Seth meets>"), "the one Seth met")]


def own_english(line, pg):
    for pat, rep in PROSE_OWN:
        line = pat.sub(rep, line)
    left = re.findall(r"<[^>]*>", line)
    if left:
        raise SystemExit(f"ktreader: {pg} English carries a label: {left}")
    return line


# A note in the working translation that says what the scribe cancelled on a
# row: "> Line 9: the first «thirty» is struck out on the page." One line each,
# written by hand against the scan. They are printed under the folio's rows,
# because the rows keep every sign on the page, cancelled or not, and a reader
# of 171r:4 otherwise sees the old nine and the new twelve as one number.
CANCEL_NOTE = re.compile(r"^> (Lines? \d[^\n]*(?:struck out|blotted out|painted over)[^\n]*)$")
# A note that says what Király and Tokai read where this edition prints its own
# word: "> Line 11: Király and Tokai read «fell among» as «meet»." Printed in
# the same place; it names no cancellation, so it is not checked against one.
# (2026-12-28)
READ_NOTE = re.compile(r"^> (Lines? \d+: [^\n]*Király and Tokai (?:read|take)[^\n]*)$")


def note_rows(note):
    """The row numbers a cancellation note names: 'Line 9: …', 'Lines 1 and 2 are …'."""
    head = re.split(r":| is | are ", note, 1)[0]
    return {int(x) for x in re.findall(r"\d+", head)}


def struck_rows(whole=True):
    """page -> the numbers of its main rows the scribe cancelled whole, or with
    whole=False every row that carries a cancellation at all.

    Király and Tokai's transcription wraps cancelled signs in U+F004 … U+F005.
    A row with no sign outside such a pair was abandoned on the page (015v:3,
    the two lines under the picture at 040v). Its signs stay in the numbered
    rows below; its English stays in the working translation with the note
    that says so, and is left out of the folio's summary paragraph, which
    otherwise reads the abandoned words back in. Rows are numbered as
    rohonc_kt.load numbers them: main rows that carry at least one sign.
    (2026-12-26)
    """
    import json
    import rohonc_kt as RK
    sign = lambda c: 0xE000 <= ord(c) <= 0xEFFF
    out = {}
    for name in sorted(os.listdir(RK.PAGES)):
        if not name.endswith(".json"):
            continue
        n = 0
        for b in json.load(open(os.path.join(RK.PAGES, name), encoding="utf-8")):
            if b.get("blocktype") != "main":
                continue
            for r in b.get("rows", []):
                t = r["text"]
                if not any(sign(c) for c in t):
                    continue
                n += 1
                rest = re.sub("\uf004.*?\uf005", "", t, flags=re.S)
                if "\uf004" in t and (not whole or not any(sign(c) for c in rest)):
                    out.setdefault(name[:-5], set()).add(n)
    return out


def main(argv):
    gl, doc, seg, var, prop, inv = K.build()
    T.prop_ref.update(prop)
    # the sense K&T give that the folio's own cited passage actually uses;
    # see ktsensefit.py for the rule, which is declared there before the run
    PICK, _ = SF.build(gl, doc)
    FOLIO = FO.load()
    prose = {}
    cnote = {}
    STRUCK = struck_rows()
    if os.path.exists(TRANS):
        txt = open(TRANS, encoding="utf-8").read()
        for m in re.finditer(r"^## (\d{3}[rv]) — ([^\n]*)\n(.*?)(?=^## |\Z)",
                             txt, re.M | re.S):
            pg, title, body = m.groups()
            gone = STRUCK.get(pg, ())
            para = [own_english(l.strip(), pg) for l in body.splitlines()
                    if l.startswith("**") and l.strip()
                    and int(re.match(r"\*\*(\d+)", l).group(1)) not in gone]
            prose[pg] = (title, para)
            cnote[pg] = [m.group(1) for m in map(CANCEL_NOTE.match, body.splitlines()) if m]
    # THE NOTES ARE CHECKED AGAINST THE TRANSCRIPTION, not trusted: every row
    # that carries a cancellation mark must be named by a note on its folio, and
    # a note may not name a row that carries none. (2026-12-26: the first pass
    # at these left three folios behind because nothing counted them.)
    marked = struck_rows(whole=False)
    for pg in sorted(set(marked) | {p for p in cnote if cnote[p]}):
        named = set().union(*map(note_rows, cnote.get(pg, []))) if cnote.get(pg) else set()
        if named != marked.get(pg, set()):
            raise SystemExit(f"ktreader: {pg} cancelled rows {sorted(marked.get(pg, ()))} "
                             f"but the notes name {sorted(named)}")

    for m in re.finditer(r"^## (\d{3}[rv]) — [^\n]*\n(.*?)(?=^## |\Z)", txt, re.M | re.S):
        for l in m.group(2).splitlines():
            if READ_NOTE.match(l) and not CANCEL_NOTE.match(l):
                cnote.setdefault(m.group(1), []).append(READ_NOTE.match(l).group(1))

    # the words in and around the pictures, which the main rows leave out
    CAPS = CP.notes(gl, seg, var, prop)

    n = Counter()
    pages = []
    for p in doc:
        lines = []
        for i, ln in enumerate(p.lines, 1):
            out = []
            inphrase = []
            cited = []
            # their word for the placeholder sign, where their dictionary
            # gives one for this line (ktplace.py); printed, never counted
            place = PL.at(p.page, i)
            if place and place[0] == 0:
                out.append(place[1])
            linebases = [K.hx(A.strip(x)[0]) for r_ in ln for x in r_]
            at = 0
            for ri, run in enumerate(ln, 1):
                plen = {}
                ps = T.phrase_slots(run, plen)
                for j, t in enumerate(run):
                    b = A.strip(t)[0]
                    occ = GF.occurrence(linebases, at)
                    at += 1
                    # a line decided by hand beats a one-sign entry of
                    # ktexpr.json (2026-09-28: the one-sign entries added
                    # that day had silenced line rows such as "the Baptist"
                    # at 116v-118r); it never splits a phrase of several
                    if j in ps and plen[j] == 1 and GF.word(p.page, i, K.hx(t), K.hx(b), occ):
                        del ps[j]
                    inphrase.append(j in ps)
                    if j in ps:
                        cited.append(False)
                        # their set phrase (ktexpr.json): a reading of theirs
                        out.append(ps[j] + A.strip(t)[1])
                        n["read"] += 1
                        continue
                    # their word where their dictionary names it for this
                    # line, decided by hand (ktglossfix.py, 2026-09-28)
                    fx = GF.word(p.page, i, K.hx(t), K.hx(b), occ)
                    cited.append(bool(fx))
                    if fx:
                        out.append(fx + A.strip(t)[1])
                        # a word joined across a line end keeps the star its
                        # whole form carries everywhere else (129v:3, 182r:8),
                        # and is counted with the starred words (2026-12-30)
                        n["soft" if fx.endswith("*") else "read"] += 1
                        continue
                    k = T.kind(t, gl, seg, var, prop)
                    w = T.render_token(t, gl, seg, False, var, prop, own=True)
                    if k == "none":
                        fk = "%s|%s" % (p.page, K.hx(b))
                        if fk in FOLIO:
                            out.append("[" + FOLIO[fk] + "]")
                            n["rest"] += 1
                        else:
                            out.append("[...]")
                            n["dark"] += 1
                    elif k == "guess":
                        out.append("[" + w.lstrip("°") + "]")
                        n["rest"] += 1
                    elif k == "prop" and prop[b][1] in ("C", "D"):
                        out.append(w.lstrip("?+") + "*")
                        n["soft"] += 1
                    else:
                        key = (p.page, K.hx(b))
                        if key in PICK:
                            out.append(T.clean(PICK[key], own=True) + "^")
                            n["fit"] += 1
                        else:
                            out.append(w.lstrip("+?"))
                        n["read"] += 1
                out.append(place[1] if place and place[0] == ri else "|")
            if out and out[-1] == "|":
                out.pop()
            s = " ".join(out)
            lines.append((i, s))
            ks = ["one" if ph or ci else T.kind(t, gl, seg, var, prop) for t, ph, ci in
                  zip([x for r in ln for x in r], inphrase, cited)]
            # a sign with no reading that a page-specific restoration fills
            # (folio_restorations.json) is printed in brackets above and is a
            # guess here too, not a dark word
            ks = ["guess" if k == "none" and "%s|%s" % (p.page, K.hx(A.strip(t)[0])) in FOLIO
                  else k for k, t in zip(ks, [x for r in ln for x in r])]
            n["lines"] += 1
            n["lread"] += all(k not in ("none", "guess") for k in ks)
            n["lall"] += all(k != "none" for k in ks)
        pages.append((p.page, lines))

    w = n["read"] + n["soft"] + n["rest"] + n["dark"]
    # The credit sentence at the head. It said "roughly three quarters" in
    # typed prose; the saved run (kttranslate.txt, rebuilt just before this by
    # ktpush.sh and ktcommit.sh) gives the shares, so they are read from it.
    kt = open(os.path.join(corpus.ROOT, "work", "rohonc", "kttranslate.txt"),
              encoding="utf-8").read()
    def _share(label):
        m = re.search(r"^\s*" + re.escape(label) + r"\s+\d+\s+([\d.]+)%", kt, re.M)
        if not m:
            raise SystemExit("ktreader: no '%s' in kttranslate.txt" % label)
        return float(m.group(1))
    ktdirect = _share("one sense") + _share("several senses")
    ktfollow = _share("by composition") + _share("their variant spelling")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(HEAD.format(
            ktdirect=ktdirect, ktfollow=ktfollow,
            folios=len(pages), words=w,
            read=n["read"], readpc=n["read"] / w * 100,
            soft=n["soft"], softpc=n["soft"] / w * 100,
            rest=n["rest"], restpc=n["rest"] / w * 100,
            dark=n["dark"], darkpc=n["dark"] / w * 100,
            lines=n["lines"], lread=n["lread"],
            lreadpc=n["lread"] / n["lines"] * 100,
            lall=n["lall"], lallpc=n["lall"] / n["lines"] * 100))
        for pg, lines in pages:
            title = prose.get(pg, ("", []))[0]
            f.write(f"\n## {pg}" + (f" — {title}" if title else "") + "\n\n")
            para = prose.get(pg, ("", []))[1]
            if para:
                f.write("> " + " ".join(
                    re.sub(r"\*\*\d+\*\*\s*", "", x) for x in para)[:1400] + "\n\n")
            for i, s in lines:
                f.write(f"{i:>3}  {s}\n")
            for note in cnote.get(pg, []):
                f.write(f"\n{note}\n")
            for note in CAPS.pop(pg, []):
                f.write(f"\n{note}\n")
        if CAPS:
            raise SystemExit("ktreader: picture words with no folio to stand under: " + ", ".join(CAPS))
    dead = GF.unused()
    if dead:
        raise SystemExit("ktreader: glossfix.json rows that stand on no line: "
                         + ", ".join(dead))
    if PL.unused():
        raise SystemExit("ktreader: ktplace.json rows that stand on no line: "
                         + ", ".join(PL.unused()))
    print(f"wrote {OUT}")
    print(f"  {len(pages)} folios, {w} words")
    print(f"  read {n['read']} ({n['read']/w*100:.1f}%), "
          f"one-passage {n['soft']} ({n['soft']/w*100:.1f}%), "
          f"restored {n['rest']}, dark {n['dark']} ({n['dark']/w*100:.1f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
