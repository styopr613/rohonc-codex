"""Turn the reader's edition into a book for OONA Book Maker.

Writes the engine's own structure -- title, meta, front, chapters, back -- to
a book.json on a shelf. Updating the canonical Rohonc shelf also builds and
deploys the public reader EPUB, the downloadable EPUB, and the print PDF after
validation. The saved studio design and cover remain the owner's decisions.

    python3 ktbook.py --out /tmp/book.json
    python3 ktbook.py --shelf /opt/publish-app/data/u1/books/<bid>

Shape: two books between one pair of covers, and the split is the whole point.

  BOOK ONE is the reading edition (ktreading.py). Each folio's gloss was put
  beside the passages that folio is working from -- the verses it cites, and
  the medieval books the codex compiles -- and the English was written from
  both. It is an interpretation and says so. Every paragraph names the folios
  it renders. Every content word was then counted against that folio's own
  gloss by ktverify.py, and front_matter() prints that accounting from
  ktverify.accounting() rather than repeating it here. The share is not
  written down twice on purpose: this line said 97.9% for a day after Book
  One was rewritten and the true figure had become 71.1%.

  BOOK TWO is the evidence. All 441 written pages in manuscript order, six to a
  chapter: the marked line-by-line text, and nothing between the reader and
  it. The marks are the point: a reader has to be able to see which words are
  read and which are guesses.

  There is a per-folio English paragraph for 433 of the 441 (english(), gate
  checked word by word against each folio's own gloss), and Book Two does not
  print it. An earlier plan put a paragraph at the head of every folio here;
  it was dropped, because Book One already renders these folios into English
  and a second English beside the marked lines invites the reader to read the
  paraphrase instead of the evidence. english() is kept for the checkers that
  score those paragraphs.

The front never claims to be translation at a resolution the back cannot
support. Where the two disagree, the back is right, and every part of the
front says so in its own last paragraph.
"""
import argparse
import hashlib
import datetime
import json
import os
import re

import ktrefs
import subprocess
import sys

import corpus

PUBLIC_SHELF = "/opt/publish-app/data/u1/books/20260921-052535-r0hc"
PUBLISHER = os.path.join(os.path.dirname(__file__), "ktreaderpublish.py")
PUBLISH_PYTHON = "/opt/publish-app/venv/bin/python"

PLATES = os.path.join(corpus.ROOT, "work", "rohonc", "plates.json")

ED = os.path.join(corpus.ROOT, "work", "rohonc", "translation",
                  "rohonc_readers_edition.md")
RT = os.path.join(corpus.ROOT, "work", "rohonc", "translation",
                  "retelling.md")
# Book One is the READING EDITION. translation.md, the plain word-order
# rendering it was built from, is kept beside it as a stage, not printed.
TR = os.path.join(corpus.ROOT, "work", "rohonc", "translation",
                  "reading.md")
EN = os.path.join(corpus.ROOT, "work", "rohonc", "translation",
                  "english.json")

# Part boundaries, by the folio each part opens on, in manuscript order.
# The folio each part STARTS at. These are the book's own divisions and they
# must agree with where reading.md actually breaks: on 2026-09-22 this said IX
# began at 215r and X at 221r, while the prose divided at 215v and 223v, so
# three paragraphs of Acts were printed under The Last Things and a Gospel
# dispute about Abraham closed the chapter on the Cross. ktretellcheck.py
# compares the two on every run.
PARTS = [
    ("004v", "I. The Fall of Lucifer, and the Life of Adam and Eve",
     "The book does not open with a gospel. It opens with the apocryphal "
     "Life of Adam and Eve. It begins with the fall of Lucifer: the mother of "
     "the Lord God is announced, the angels bow, and Lucifer is sent from the "
     "throne."),
    ("008r", "II. From the Flood to the House of David",
     "Noah, Abraham and Isaac, and the count of the years down to David."),
    ("016r", "III. Joachim and Anne, and the Birth of Christ",
     "The Protevangelium and the Golden Legend: the offering refused, the "
     "angel in the wilderness, the golden gate, the Annunciation, the manger."),
    ("022v", "IV. The Signs of Christ and the Five Witnesses",
     "A numbered list of the signs Jesus worked, his healings and the "
     "devils he cast out, broken by the five witnesses that he is the Son "
     "of God, and told twice."),
    ("029r", "V. The Passion",
     "The section whose sources the codex names: "
     "Matthew and John, with the supper, the garden, Pilate, Herod, the "
     "crown of thorns, the cross, and Longinus."),
    ("053r", "VI. The Burial, the Resurrection, and the Forty Days",
     "The three Marys, the empty tomb, the road to Emmaus, and Thomas."),
    ("064r", "VII. The Preaching: the Sermons and the Parables",
     "The largest part of the manuscript by far. Sermons on the gospels of "
     "the year, with the parables told at length: the good Samaritan, the "
     "prodigal son, the rich man and Lazarus, the unjust steward, the "
     "talents, the lost sheep and the lost coin."),
    ("183r", "VIII. The Exaltation of the Cross",
     "The legend as the Golden Legend tells it: Chosroes on his tower of "
     "gold, and Heraclius turned back at the gate of Jerusalem until he "
     "puts off his purple and his shoes and carries the Cross barefoot."),
    ("014r", "IX. The Acts of the Apostles",
     "Stephen's testimony and his stoning, Gamaliel and Nicodemus, and the "
     "road to Damascus."),
    ("221v", "X. The Last Things, and the Writer's Own Days",
     "A table of portents by weekday; two dates, one of them the age of the "
     "world at the Nativity as the older Roman Martyrology gives it; and on 222v "
     "a calendar in which the sign Király and Tokai gloss as 'the name of "
     "the author' stands seven times. The same sign stands in the prayers "
     "to the Virgin at 137v and 138r."),
]
PER_CHAPTER = 6


# One parser for a numbered gloss line, and only one.
#
# This was two, and they disagreed for as long as the book existed. ktbook
# matched r"^\s{2,}\d+\s", which wants two spaces before the number; the
# reader's edition right-aligns its numbers in a width-3 field, so line 9 is
# "  9  word" and line 10 is " 10  word" with ONE space. Every line numbered
# ten or higher therefore fell out of Book Two and out of the retelling gate
# that reads it -- 527 lines, 12.1% of the manuscript, silently missing.
# ktenglish matched r"^\s*\d+\s+\S" and had them all, which is why the
# English paragraphs quote words the line-by-line text did not show.
#
# It is the same fault as the folio count that stopped counting at 200r: a
# pattern correct for one-digit numbers, wrong from ten on, agreeing with
# itself for months. The rule from that one applies here too -- if a thing is
# parsed in two places it will eventually disagree in one of them, so parse it
# once and call it twice. ktenglish owns the pattern now and this asks it.
GLOSSLINE = re.compile(r"^\s*\d+\s+\S")


def folios():
    text = open(ED, encoding="utf-8").read()
    out = []
    for m in re.finditer(r"^## (\d{3}[rv])( — ([^\n]*))?\n(.*?)(?=^## |\Z)",
                         text, re.M | re.S):
        pg, title, body = m.group(1), (m.group(3) or "").strip(), m.group(4)
        prose = [l[2:].strip() for l in body.splitlines() if l.startswith("> ")]
        lines = [l.rstrip() for l in body.splitlines() if GLOSSLINE.match(l)]
        out.append((pg, title, " ".join(prose), lines))
    return out


CANCELNOTE = re.compile(r"^(?:Lines? \d|Words |Folio \d{3}[rv] is a picture page)")


def cancel_notes():
    """page -> the lines under its rows that say what the scribe cancelled there,
    as ktreader.py wrote them into the edition (and checked them against the
    transcription's cancellation marks)."""
    text = open(ED, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"^## (\d{3}[rv])[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        notes = [l.strip() for l in m.group(2).splitlines() if CANCELNOTE.match(l)]
        if notes:
            out[m.group(1)] = notes
    return out


# The shelf book's own print rules, appended by Book Maker to its stylesheet
# (gen.extra_css). A folio heading stays with the first lines of its gloss and
# a note number stays with its note; before these, 38 headings and 18 note
# numbers sat alone at the foot of a page. (2026-12-26)
EXTRA_CSS = """/* written by voynich/harness/ktbook.py; edit it there */
pre{break-before:avoid;orphans:2;widows:2}
.endnote{break-inside:avoid}
.titlepage h1,.titlepage p,h1.parttitle{hyphens:none}
.pg.copyw .copyright{margin-top:4.9in}
"""


def english():
    """The gate-checked English paragraph for each folio, where one survives.

    Written from the gloss alone -- no source passage, no chapter title, no
    page image -- and then checked word by word against that folio's own
    gloss. Eight folios have no entry here because their English failed the
    check twice and was dropped; those folios print their marked lines and
    nothing else, which is the honest outcome.
    """
    if not os.path.exists(EN):
        return {}
    return {k: v["english"] for k, v in
            json.load(open(EN, encoding="utf-8")).items()}


def retelling(path=None):
    """Book One, one entry per part, keyed by the part name in PARTS.

    The translation (TR) and the older retelling (RT) share one file shape, so
    one parser reads either. build() takes the translation when it exists."""
    path = path or RT
    if not os.path.exists(path):
        return {}
    out = {}
    for m in re.finditer(r"^## ([^\n]+)\n\n### folios (\d{3}[rv])–(\d{3}[rv])\n"
                         r"(.*?)(?=^## |\Z)", open(path, encoding="utf-8").read(),
                         re.M | re.S):
        name, lo, hi, body = m.groups()
        out[name.strip()] = (lo, hi, body.strip())
    return out


def translation():
    return retelling(TR)


DOI = "10.5281/zenodo.22902166"   # the concept DOI: every version, newest first


def edition_line():
    """The copyright page's edition line: version and date from VERSION, and
    the DOI a citation of this printing resolves through."""
    num, date = corpus.version()
    d = datetime.date.fromisoformat(date)
    return (f"First edition · version {num} · {d.day} {d:%B %Y} · "
            f"doi.org/{DOI}")


def figures():
    """The counts, read out of the edition's own header. Never retyped.

    These were hardcoded here in prose, and they went stale: the front matter
    claimed 93.3% read and "dark: there are none left" while the live run said
    93.4% and 47 dark words. Nothing checked them, because nothing generated
    them. ktreader.py computes them once and writes them into the edition's
    header; this reads that header back. Same rule as kttranslate.txt and
    ktbump -- if a figure is written in two places it will go wrong in one.
    """
    txt = open(ED, encoding="utf-8").read()
    g = {}
    for key, pat in (
            ("words", r"words in the manuscript\s+([\d,]+)"),
            ("read", r"\n    read\s+([\d,]+) \(([\d.]+)%\)"),
            ("soft", r"read from one passage, marked \*\s+([\d,]+) \(([\d.]+)%\)"),
            ("rest", r"restored, in brackets\s+([\d,]+) \(([\d.]+)%\)"),
            ("dark", r"dark, printed as an ellipsis\s+([\d,]+) \(([\d.]+)%\)"),
            ("lread", r"lines with every word read\s+([\d,]+) of ([\d,]+) \(([\d.]+)%\)"),
            ("lall", r"restorations\s+([\d,]+) of ([\d,]+) \(([\d.]+)%\)")):
        m = re.search(pat, txt)
        if not m:
            raise SystemExit(f"ktbook.figures: no {key} in the edition header")
        g[key] = m.groups()
    return g


def _pct(*figs):
    """The prose round of one or more of figures()' percentages, summed."""
    return str(round(sum(float(f[1]) for f in figs)))


def _per_thousand(part, whole):
    n = round(int(part[0].replace(",", "")) * 1000 / int(whole[0].replace(",", "")))
    return {1: "about one", 2: "about two", 3: "about three"}.get(n, f"about {n}")


def _tiny(part, whole):
    """A share too small for one decimal: 12 of 29,997 printed as 0.0%."""
    f = lambda x: int(str(x).replace(",", ""))
    return "%.2f" % (100 * f(part) / f(whole))


def _n(s, w=0):
    """A count with its thousands separator.

    It used to be right-aligned into a six-character field, because the figures stood in
    a space-aligned block. They stand in a table now and the column does the aligning, so
    the padding only put leading spaces inside a cell. (2026-09-22)"""
    out = f"{int(s.replace(',', '')):,}"
    return out.rjust(w) if w else out


def para_cover(body):
    """(start, cite_at, folios) for every paragraph of Book One's prose.

    ONE reader for "which paragraph renders which folio", used by annotate()
    to place a note and by ktnotecheck to refuse a note it cannot place.
    cite_at is where the paragraph's closing citation begins, which is where a
    note marker goes; a range covers every folio between its ends in the
    edition's reading order.
    """
    cite = re.compile(r"\((\d{3}[rv](?:\s*[-–,]\s*\d{3}[rv])*)\)\s*$")
    order = [pg for pg, _, _, _ in folios()]
    paras, pos = [], 0
    for chunk in re.split(r"(\n\s*\n)", body):
        if chunk.strip():
            m = cite.search(chunk)
            covered = set()
            if m:
                for bit in re.split(r"\s*,\s*", m.group(1)):
                    ends = re.split(r"\s*[-–]\s*", bit)
                    if len(ends) == 2 and ends[0] in order and ends[1] in order:
                        a, b = order.index(ends[0]), order.index(ends[1])
                        covered.update(order[min(a, b):max(a, b) + 1])
                    else:
                        covered.update(e for e in ends if e in order)
            paras.append((pos, pos + (m.start() if m else len(chunk)), covered))
        pos += len(chunk)
    return paras


def note_home(anchor, src):
    """The one folio a note belongs to: the anchor's, else the source line's first."""
    home = ktrefs.FOLIO_REF.search(anchor) or ktrefs.FOLIO_REF.search(src)
    if not home:
        return None
    return home.group(0) if not home.groups() else home.group(1)


def annotate(body, part="p"):
    """Put [1], [2] ... into a part's prose and return its notes in order.

    House format, copied from the Plaintext Classics gospels: a bracketed
    number in the text, and the notes gathered at the end of the chapter under
    a NOTES rule, numbered per chapter. The anchors live in notes.md and are
    checked by ktnotecheck.py, which refuses a note with no source line, more
    than one paragraph, a scene-setting opener, a big word where a small one
    does, or an anchor that is not in the retelling exactly once.

    The anchor is matched with whitespace collapsed, because the retelling is
    hard-wrapped and almost every anchor of more than a few words straddles a
    line break in the file.
    """
    import ktnotecheck as N
    hits = []
    # The translation does not carry the retelling's phrases, so an anchor
    # that is not found is placed by FOLIO instead: the note's own source line
    # names one, and every paragraph of the translation closes with the folios
    # it renders. The marker goes at the end of that paragraph.
    paras = para_cover(body)
    place = N.places()
    for anchor, note in N.notes():
        pat = re.compile(r"\s+".join(re.escape(t) for t in anchor.split()))
        m = pat.search(body)
        if m:
            hits.append((m.end(), anchor, note))
            continue
        _, src = N.split_note(note)
        # ONE HOME FOLIO, so a note prints once. This used every folio the
        # source line cites, and annotate() runs once per part, so a note
        # whose sources reach into other parts printed again in each of them:
        # eleven notes stood twice or three times on 2026-12-06 (the Carmel
        # note in Parts IV, VII and VIII). The home is the folio the anchor
        # names, else the first one the source line cites.
        home = note_home(anchor, src)
        if not home:
            continue
        # ONE HOME PARAGRAPH. A folio named one paragraph while every
        # paragraph was a folio. Since the paragraphs follow the sense
        # (1.40.0) a folio is often shared by two or three of them, and "the
        # first paragraph that cites it" put 35 of 97 notes one paragraph
        # early on 2026-12-15, with every gate green. A note whose folio is
        # shared now carries an `at:` phrase out of Book One that names its
        # paragraph, chosen by hand in notes.md; ktnotecheck refuses a shared
        # folio without one, and a phrase that is not there exactly once. The
        # marker still goes at the end of the paragraph, as it always has.
        # A note with a phrase is placed by the phrase alone: this runs once
        # per part, and falling back to the folio here would print the note
        # again in any other part that cites it.
        at = place.get(anchor)
        spot = None
        if at:
            am = re.search(r"\s+".join(re.escape(t) for t in at.split()), body)
            if am:
                spot = next((end for start, end, covered in paras
                             if start <= am.start() < end), None)
        elif spot is None:
            spot = next((end for start, end, covered in paras
                         if home in covered), None)
        if spot is not None:
            hits.append((spot, anchor, note))
    hits.sort()
    out, notes, last = [], [], 0
    for i, (end, _, note) in enumerate(hits, 1):
        out.append(body[last:end])
        # gen's footnote syntax: the marker is a real noteref in the EPUB, so it
        # pops up in Apple Books, Kobo and the house reader, and the note itself
        # is gathered on a Notes page at the back with a link back to the marker
        out.append(f"[^{part}n{i}]")
        last = end
        prose, src = N.split_note(note)
        notes.append(f"[^{part}n{i}]: " + " ".join(prose.split()) + ("  " + src if src else ""))
    out.append(body[last:])
    rendered = "".join(out)
    # A note placed by folio lands immediately before that paragraph's terminal
    # citation.  Without a separating space, Markdown reads `[^x](002r)` as a link
    # to a nonexistent file named 002r.  Keep the folio label as ordinary text.
    rendered = re.sub(
        r"(\[\^[^\]]+\])(\(\d{3}[rv](?:\s*[-–,]\s*\d{3}[rv])*\))",
        r"\1 \2",
        rendered,
    )
    return rendered, notes


# Where the front matter stops and the appendix begins. Everything from this heading
# to the end of the introduction is how the work was done and what it cost -- true,
# and too much to put between a reader and the first page of the book. The owner,
# 2026-09-22: "tmi up front". It moves to the back whole, in its own words, with
# nothing cut. (2026-09-22)
_APPENDIX_FROM = "## How it was checked"


# THE FIGURES ARE NOT A TABLE. They were one -- it is what they are -- and the owner
# sent a screenshot of them on a Kindle: a rule above and below, and a small dark tile
# at the left margin under each one. That tile is Kindle's own expand-this-table
# control, which it hangs under every table it draws, and on a page of quiet prose it
# reads as damage rather than as a button. Seven short rows gain nothing from being a
# table, so they are paragraphs in a .figs block and Kindle has nothing to decorate.
# Do not put them back in a <table>. (2026-09-23)
# ONE sentence about whose the gloss's wording is, printed in the introduction
# and again where the marks are explained, and the two must never drift apart.
# 2026-09-24: the gloss was reworded (kttranslate.ours); the old line said
# "their dictionary is not reproduced", which was no longer the whole account.
from ktrights import WORDING, ENDORSE


def _intro_all():
    g = figures()
    # ktverify imports this module, so it is imported here and not at the top.
    import ktverify
    v = ktverify.accounting()
    return """The Rohonc Codex is a sixteenth-century manuscript written in an obscure script that has baffled scholars for centuries. The book is 224 leaves, or about 450 pages long, and came to the Library of the Hungarian Academy of Sciences in Budapest in 1838. It was donated along with the library of Count Gusztáv Batthyány, from his estate at Rohonc -- now Rechnitz, Austria. The estate gave the book its name though it did not give anyone the means to read it.

The pictures offered a way in. There were crucifixions and gospel scenes. But the script ran from right to left, and its several hundred signs did not behave like the letters of a familiar alphabet. Most stood for whole words.

For 180 years nobody could read the book. There was no shortage of attempts. One reader found Sumerian in it. Another took it for a chronicle of the Vlachs. Another read it as Sanskrit in a Brahmi alphabet.

There was also a simpler way to account for the failure. In 1866, the scholar Károly Szabó called the codex a forgery. The suspicion lingered for a century and a half. A book that could not be read might be a book that had never said anything at all.

But two Hungarian researchers, **Gábor Tokai**, an art historian, and **Levente Zoltán Király**, a theologian and software developer, had been working independently before joining forces to decipher the manuscript. In 2018, Király and Tokai published their findings in the journal *Cryptologia*. Their online dictionary gives meanings for 841 of its 885 distinct codes. In a later study of the grammar, they argued that the codex was written in a specially devised language.

What emerged was a Catholic devotional book: stories, prayers, and sermons, some familiar, some traditional, and some found nowhere else. It opens as a revelation. An angel of God speaks, and the prophet Elijah listens. It ends, after all its sacred material, with a few pages of one man's diary.

Near the end was an apparent answer to another problem. One of the last leaves counts 1,560 years from the Ascension. That calculation gives 1593. The book also says judgment comes after "two thousand" years. Counting two thousand years from the Ascension gives 2033. In 2018, Király and Tokai proposed 1593 as the date of the book. That date held for only a few years. Then a letter brought the history of the script back more than two decades, into a household dispute involving a lord, his steward, and a scribe who was afraid to come when summoned.

The letter had survived in the Batthyány family archive. Before the war, an archivist had described the pages enclosed in it as "Glagolitic," an old Slavic script. Under that description, they had remained unnoticed. The Hungarian researcher Béla Hanák recognized their importance. In 2026, Benedek Láng, Dóra Bobory, Király and Tokai published the letter and its enclosure.

It was written on 28 June 1571 by Farkas Porhócs, steward at Torony, a Batthyány estate near Rohonc. Porhócs was writing to his lord, Boldizsár Batthyány. Batthyány wanted a certain scribe sent to him. The scribe refused.

His objections survive through the steward's report. He feared that Batthyány would make him write a letter he would not know how to write. He said that the other scribes there would not leave him in peace. He also said that he was ill. One half of his body was hot as fire, the other cold as ice. He did offer terms. He would come, and he would bring "the books," if Batthyány came down to Torony himself. He also required the preacher's word that Batthyány would not have him harmed.

Folded inside the letter were two small leaves, four pages in all. They were a sample of the scribe's hand, written in the script of the Rohonc Codex. They were the wrong size to have been torn from the codex. This was a separate piece of writing by the same scribe, and it remains the only other place where the script has ever been found. The book in Budapest was no longer alone.

The four pages also supplied a test that had not been available in 2018. Király and Tokai's dictionary could be applied to writing outside the codex. It read the enclosure as four passages from the Gospel of Luke.

The letter showed that the script was in use by 1571. That ruled out a nineteenth-century forgery. But when was the codex itself written? Comparing the four enclosed pages with the manuscript, the four scholars concluded that by 1571 the codex had already been written at least as far as folio 65, and probably as far as folio 161. The calculation that gave 1593 could no longer date the whole book.

Two possibilities remained. The scribe may have worked on it slowly, over more than twenty years. Or he may have added the last leaves later. In either case, 1593 can date only those last leaves. The scribe's name is still not known.

This edition is the first complete reading of the Rohonc Codex in a modern language. It presents the whole book in plain English, including passages whose readings remain uncertain. It is built on Király and Tokai's dictionary and grammar and uses frontier models to build and extend their published work. Their full translation remains unpublished.

Király and Tokai's dictionary left roughly four words in ten without a meaning. Those words were read here with AI. Anthropic's Claude proposed the readings, and other models assembled the word-for-word version and wrote the translation.

This edition was built to be validated, tested, and -- if possible -- broken. Every figure comes from a program that anyone can run again. The tests that failed are printed beside the tests that passed. One check comes from an outside source. An anonymous transcription published in 2014, four years before Király and Tokai's paper, agrees with their transcription on 91.1% of the signs that can be compared. When the same lines are paired at random, the agreement is 12.9%. This is evidence about the transcription of the signs, not proof of every meaning assigned to them. It also has a condition: the agreement counts as independent support only if the two transcriptions were made independently. That independence cannot be proven.

The edition has two parts. Book One is the translation in continuous English, made against the books the codex draws on. Each paragraph names the folios from which it comes, so that its English can be traced back to a specific place in the manuscript. Book Two is the evidence. It proceeds folio by folio, line by line, and sign by sign. Where the two differ, Book Two takes precedence.

The book, tests and related materials are available at [rohonc.org](https://rohonc.org/). The Sources page links to the library's scan of the manuscript. The code and tests are available at [github.com/styopr613/rohonc-codex](https://github.com/styopr613/rohonc-codex).

## How to read the marks

In Book Two, the marks show how certain each reading is. An unmarked word counts as read. For this project's additions, that includes tiers A and B.

**word** — read. Király and Tokai's own dictionary, or this project's
additions in tiers A and B.

**word\\*** — one passage. Read from a single passage, with nothing in the
manuscript able to refuse it. Not proved.

**word^** — a sense chosen. Their entry gives several senses for this sign,
and this is the one the passage the folio itself cites actually uses.

**[word]** — restored. A guess, made from the folio's source passage and the
words on either side of the hole. Counted as read nowhere.

**[…]** — dark: no reading and no honest guess.

**why?** — the question word: how, why, who and the like.

The notes give this project's own readings a tier. Tiers A and B print as
read: A survives every place the sign stands, B survives most, with the rest
unclear rather than against. Tiers C and D print as *word\\** — one passage.
Tier G prints in brackets — a guess, counted as read nowhere.

**=** — this sign belongs to the word or phrase printed just before it. Király and
Tokai read some runs of signs together, as one meaning: *be_healed =* is two
signs that they read as "be healed". At the start of a line, it can also be the
second half of a word the scribe broke across two lines, joined by them or by
this edition.

The words written in and around the pictures are printed after the lines of
their folio, first in English and then word for word, with a slash between the
rows of the writing. They are not part of the main transcription and are left
out of the counts below.

A hyphen inside a word (*cup-to*) is one sign of the manuscript
read as the smaller signs it is built from. A piece of such a word can carry
a mark of its own: *+* read, *?* read from one passage, *°* a guess. A *[?]* in
such a word is a piece with no reading. This script writes phrases without
spaces, which is the central fact Király and Tokai established about it. A `~`
marks a spelling their own apparatus files as a variant. A vertical bar before
the last word of a line is the scribe's hyphen at the line's end: the word may
run on into the next line, or the hyphen may only fill out the line. Elsewhere
a vertical bar is an empty or unreadable glyph in the transcription.

""" + WORDING + """ A sign that is
grammatical rather than a word is printed as a short label: *DIV* the suffix of
a divine name, *SUBJ*, *OBJ* and *DAT* the markers of subject, object and
dative, *AUX*, *CAUS* and *FUT* auxiliaries, *PTCL* a particle, *DISTR*,
*PLACE* and *END* signs inside a numeral, *DATE* and *DAY* calendar names, and
*NAME* a proper name known only by what it names (*NAME.prophet*). *EOL* is a
mark the scribe sets at the end of a line. A word that begins with a hyphen
(*-but*) is the second half of one word that the transcription splits in two.

## What this book is worth, in numbers

<div class="figs">
<p><strong>words in the main transcription — """ + _n(g["words"][0]) + """</strong></p>
<p>read — """ + _n(g["read"][0]) + ", " + g["read"][1] + """%</p>
<p>read from one passage — """ + _n(g["soft"][0]) + ", " + g["soft"][1] + """%</p>
<p>restored, in brackets — """ + _n(g["rest"][0]) + ", " + g["rest"][1] + """%</p>
<p>dark — """ + _n(g["dark"][0]) + ", " + _tiny(g["dark"][0], g["words"][0]) + """%</p>
<p class="gap">lines with every word read, one-passage and partly read words included — """ + g["lread"][2] + """%</p>
<p>lines complete once brackets are counted — """ + g["lall"][2] + """%</p>
</div>

Of the """ + _n(g["words"][0]) + """ words, """ + g["read"][1] + """% are counted as read. Another """ + g["soft"][1] + """% have readings based on a single passage, """ + g["rest"][1] + """% are bracketed restorations, and """ + _tiny(g["dark"][0], g["words"][0]) + """% remain unread.

## How it was checked

This is a book made from somebody else's dictionary, so the first question is
whether the dictionary is right. That was tested four ways, and not one of the
four needs you to trust anyone.

**The common signs behave like common words.** In any language the words that
come up most are the small ones — and, this, in, one, say, go. Sort the codex
by how often each sign occurs and that is what the top of the list looks like,
with gospel words underneath. How often a sign appears is fixed by the
manuscript. Nobody chose it. A wrong set of meanings would not land the
conjunctions and pronouns at the top.

**Pages with names in them point at the same place in the gospels.** The
dictionary reads 101 signs as names. Take every page that carries two or more
of them and ask how far apart those names sit in the gospel text. The middle
answer is 60 words. Shuffle the names and the middle answer is 3,007. Of 247
pages, 214 — 87% — beat the shuffled middle, where chance would give half.
Pages land on passages.

**The text runs across the ends of lines.** Take a run of words that straddles
a line break and ask whether the same manuscript writes that run inside a line
somewhere else. In real prose it does, because the words were written first
and broken into lines after. In the Rohonc that happens 2.04 times more often
than chance, at 39 standard deviations, which puts it beside Italian and
Hebrew and above Latin. The same test on the Voynich manuscript gives 1.10
times chance and 2.1 — down with the machine-made controls. One test, two
unread manuscripts, opposite answers.

**A second person transcribed the book, and the two agree.** Everything above
reads Király and Tokai's transcription; if that were wrong, none of it would
notice. But an anonymous author published an open transcription in 2014, glyph
by glyph, in an alphabet of their own, years before Király and Tokai published:
different person, different alphabet, different page numbering, same book.
Where the two can be compared glyph for glyph -- a quarter of the manuscript's
lines; elsewhere they split lines differently -- one alphabet maps onto the
other 91.1% of the time, against 12.9% for the same rows paired at random, and
83.8% of the 7,356 words compared are identical in both. That the two were made
independently is inferred, not established. The pages line up
without being told how, and say on their own that the left page of a spread is
a recto and the right a verso, which is how a right-to-left book falls open.

## What was added here, and what it cost

Roughly four words in ten had no meaning in the dictionary. Working those out is the
part nobody had done, and it was tried seventeen ways. **Fourteen of the
seventeen failed.** All fourteen are written up, with their numbers, beside
the ones that worked, because that is the only thing that makes the ones that worked worth
anything.

Every attempt had its pass mark written down before it ran, and no mark was
ever moved afterwards. One attempt scored five times its control at 4.7
standard deviations against a bar of 5. It is filed as a failure. A near miss
is a miss.

Three things worked, and the first two were the same discovery. **Many signs are not
words but short phrases written without a space**, and both halves were often
in the dictionary already. Cutting them apart recovered 43.9% of a test set
against 6.3% for a matched control — 12.4 standard deviations — and a second
form of the same idea scored 77.5% against 47.4%, 9.8 standard deviations.
Eleven earlier attempts had failed because they kept asking what a sign meant
instead of what it was made of.

**The third thing that worked was reading the dictionary properly.** Király
and Tokai cite a folio and a line in their entries, and for variant spellings
as well. Nobody had followed those citations back into the manuscript. Where a
line had exactly one hole and their entry named a word not already standing in
that line, their entry names the hole. That gave 44 readings in one afternoon.
None of them is a guess; each is their own reading of that line, in a spelling
the open transcription writes differently.

## The test that decides

A reading is kept only if it holds at **every** place the sign occurs. One
clear counterexample is enough to withdraw a reading. That test threw out readings this project had already published to
itself, and the coverage figure fell when they went. It fell and the book got
truer.

The strongest form of that check is the manuscript arguing with the editor.
Five signs had been read as *child*, from a page about Saint Augustine and a
boy on a beach. A mechanical sweep for signs one or two glyphs away from a sign the
dictionary already reads found that all five are Király and Tokai's own sign
for *a little while; little* — and that their spelling of it stands at
084r:10 and 084r:11, just before this edition's at 084v:1. All five were wrong and all five were
changed. A
story that fits is not evidence, and when the story and the dictionary
disagree, the dictionary wins.

## One thing this book can no longer prove

Many signs have several meanings in the dictionary, and the renderer used to
print the first one always. It now prints the meaning that the passage each
folio itself names actually uses. That makes the pages read far better, and it
costs something that has to be said out loud: **the fit between a page and the
passage it cites can never again be used as evidence**, because the fit is now
built in. The test that measured exactly that was run before this change and
its result stands. Running it again would be circular, and it must not be
done.

## What a bracket is worth

Four numbers were measured before a single bracket was printed, and they pull
in different directions on purpose. Taken one at a time:

**The passage a folio cites contains the true word 7.8% of the time.** That is
the ceiling on this method. For more than nine words in ten that are still
unread, the source the folio points at simply does not contain the answer, so
no amount of care in choosing from it would help.

**When the word is in the passage, the best candidate is right about one time
in four.** So the guesses that can be right are right often enough to be worth
printing, which is why they are here rather than left as holes.

**Against Király and Tokai's own hidden entries, the top candidate scored
0.0%.** That is the mechanical generator scoring nothing at all on the hardest
population there is -- see the appendix for what was masked and why it is the
hardest. It is the reason a bracket is never counted as a reading anywhere in
this book.

**Three quarters of the bracketed content words do land on a word that
actually stands in the verse the folio cites.** That is the only part of this
that can be checked from inside the book, and it is the reason the brackets are
better than nothing.

Put together: read a bracket as a suggestion from an editor who knows the
source and does not know the word.

The weakest pages in the book are the two sides of the last leaf, 224r and 224v, the
worst-preserved in the manuscript, which cite no source. Their brackets are
little more than placeholders and are marked as such in the project's record.

## A known crux, named rather than tidied away

One formula runs through the whole manuscript: *every man is saved; and one
man is damned*. In the gloss it comes out reversed from folio to folio:
sometimes every man is saved, sometimes every man is damned. Király and
Tokai's grammar of the codex, published after this edition first appeared,
explains it. The script often leaves the negative unwritten. In a negative
clause the sign for "one" means "none". So at 072v:5, of those who believe and
are baptized, none is damned, everyone is saved. And at 129r:9–129v:2, of those who
are not baptized, everyone is damned, none is saved. Book Two prints the signs
as they stand, with "one"; Book One gives the sense. These examples do not
settle every occurrence. Each one is read from its own sentence.

## A note on the English

Book One is a reading edition, and it is an interpretation rather than a
word-for-word rendering. The codex is elliptical: its script writes whole
phrases as single signs, it drops verbs and articles, it repeats formulas, and
many of its leaves are damaged. Set down word for word it does not read, and
that rendering exists already -- it is Book Two.

So each folio was read against the books it is compiled from: the chapter and
verse it cites, in the Vulgate its compiler had (quoted here in the
Douay-Rheims English), and the medieval texts
behind it, the Life of Adam and Eve, the Golden Legend, the apocryphal
gospels, Barlaam and Ioasaph, the Roman Missal, the Office of Holy Week, the
four English mystery cycles, Josephus. The rule throughout is that the
manuscript leads and the source only ever says what one of its phrases means.
Where the codex departs from its source -- another name, another number, an
episode the source has not got -- the codex is followed, because those
departures are the most interesting thing in it.

Of the distinct content stems counted in each paragraph, """ + f"{v['ms_pct']:.1f}" + """% occur in the gloss, another """ + f"{v['src_pct']:.1f}" + """% occur only in the
comparison texts, and """ + f"{v['no_pct']:.1f}" + """% occur in neither. Every paragraph names the folios it renders.

Nothing in Book Two is smoothed. Where the manuscript writes a phrase as one
sign, the English prints it as one hyphenated word. The result reads like a
gloss because it is one.

"""


def front_matter():
    """The introduction, down to where the method starts."""
    head, sep, _ = _intro_all().partition("\n" + _APPENDIX_FROM + "\n")
    if not sep:
        raise SystemExit("front_matter: '%s' is no longer in the introduction; the "
                         "split that moves it to the back cannot be made blind."
                         % _APPENDIX_FROM)
    return head.rstrip() + "\n"


def method_appendix():
    """The same text, in the back, where somebody who wants it will look for it."""
    _, sep, tail = _intro_all().partition("\n" + _APPENDIX_FROM + "\n")
    if not sep:
        raise SystemExit("method_appendix: the introduction no longer contains "
                         + _APPENDIX_FROM)
    return (_APPENDIX_FROM + "\n" + tail).rstrip() + "\n"


def corpus_appendix():
    """The shelf the codex was read against, from the provenance file, so the
    printed book carries it and it cannot drift from the record."""
    import ktcorpus
    out = ["The codex is a compilation, and most of what its compiler wrote fits inside a small shelf "
           "of books. Every folio of Book One was read against the passage it retells; the manuscript "
           "leads, and the source only ever says what one of its phrases means. Every book here is "
           "public domain. Where a Project Gutenberg number is given, the text is at "
           "gutenberg.org/ebooks/ followed by the number.", ""]
    for e in ktcorpus.entries():
        out.append(f"**{e['name']}.** {e['text']}")
        out.append("")
    return "\n".join(out).strip()


def note_references():
    """The texts the endnotes cite that are not on the shelf: read online once,
    nothing reproduced. From the provenance file through ktcorpus, the same
    reader the site uses, so the two lists cannot drift."""
    import ktcorpus
    out = ["Some endnotes name texts that are not among the books the codex is compiled from: "
           "later witnesses to the same stories, or the tradition a page draws on. None was "
           "added to the corpus. These entries identify the editions consulted and indicate "
           "where a source was available only through a summary or a later quotation. "
           "What each supplied to the note, and its copyright position, is stated with it.", ""]
    for e in ktcorpus.note_sources():
        out.append(f"**{e['name']}.** " + re.sub(r"`(https?://[^`]+)`", r"\1", e["text"]))
        out.append("")
    return "\n".join(out).strip()


def back_matter():
    g = figures()
    return [
        {"type": "appendix", "pos": 0, "title": "How this was checked",
         "text": """Every figure in this book comes from a program that can be
rerun, and every claim that failed a test is written down with the number it
failed by.

**The method, in one paragraph.** Guess a sign from one passage where the
story is known, then look at every other place in the manuscript it occurs and
keep the guess only if none of them refuses it. That is Király and Tokai's own
method, and it is the only thing here that produces a reading rather than an
opinion. A sign that occurs once gets a guess and no test; a sign that occurs
often gets a guess and a real test. The rule written over the whole of it is:
**a story that fits is not evidence.**

**The control, because a method that cannot fail proves nothing.** Three
gates, each with its bar written down before it ran. The first two passed. The
third failed at 2.3 sigma against a declared bar of 5, and the bar was not
moved: the weaker claim it would have supported, that the rendering "reads
like the Bible", was withdrawn. A frequency-matched shuffle of this dictionary
already scores 70.6% on that test, so reading like the Bible is nearly free.

**What survives.** That the rendering reads like *the particular passage each
folio cites* — not the Bible in general — at 18.6 sigma against a control
where the folios are shuffled against their passages, measured before the
renderer began choosing senses from the cited passage. That is the result the
whole book stands on.

**The transcription itself, checked from outside.** The one thing no other test
here could reach: every one of them reads the same transcription. The 2014 open transcription, made in its own alphabet and taken to be
independent of theirs, agrees with it on
91.1% of the glyphs that can be compared, against a 12.9% control, and on 83.8%
of the words. A quarter of the lines can be compared; the rest are where the
two split lines or read damage differently, and they are counted rather than
guessed at.

**A held-out test, and a contaminated one.** A seeded random tenth of Király
and Tokai's own dictionary entries were hidden from the tools, exactly as a
genuinely unread sign is hidden, and the pipeline was run blind on them. One
thing must be said about that sample before its number is quoted, and it was
said in the script before the test ran: **masked entries are not a fair
sample of the signs still dark.** Király and Tokai glossed the words they
could, which are disproportionately the ones with relatives elsewhere in their
own dictionary; the signs still unread occur once and have no such relatives.
So the headline figure was declared in advance to be the one restricted to
masked signs with no surviving structural neighbour -- the hardest population
in the book, and the one that actually resembles what is left. On it, the best
passage candidate recovered their gloss 0.0% of the time. That number
calibrates the brackets, and it is why no bracket is ever counted as a reading.
It does not bear on the """ + g["read"][1] + """% that are read, which rest on the dictionary and
on the check at every occurrence, not on any generator. A second form
of the test had to be thrown away: the reader running it had spent the day
reading the dictionary, and flagged twelve of twenty-five sampled signs as
already seen. Those twelve scored 75%; the thirteen genuinely unseen scored
23.1%. A blind test run by someone who has read the dictionary is not blind.
The declared consequence was applied anyway, and sixty-nine readings were
downgraded a tier. The test was then run clean. A fresh session with no prior
exposure to the dictionary attempted 25 hidden entries. It supplied 24 answers.
Four shared a content stem with the hidden gloss, a strict score of 16.7%.

**Four of this project's own readings were overturned by its own tools**, and
each is corrected in place with the mistake named rather than quietly amended.
Forty more restorations were corrected by a sweep that looks for a guessed
word repeating a word already standing beside it in the line."""},
        # Moved out of the introduction on 2026-09-22: true, and too much to put
        # between a reader and the first page. Its own words, nothing cut.
        {"type": "appendix", "pos": 1, "title": "The work behind the reading",
         "text": method_appendix()},
        {"type": "appendix", "pos": 2, "title": "What would prove this wrong",
         "text": """Three things could falsify large parts of this book, and
none of them is in the project's own hands.

**The source texts.** Much of the manuscript is close paraphrase
of a passage that exists in print. Anyone with the Douay-Rheims, the Golden
Legend, the Roman Missal and the mystery plays can take a folio, read the
passage it cites, and say whether the rendering is that passage or not. Where
it is not, and the signs do not account for the difference, the reading is wrong.

**Király and Tokai's grammar and translation.** Their grammar paper was
published after this edition first appeared, and it translates one passage word
for word, the rich man and Lazarus (088v–090v). That passage has been compared
with this edition and five readings corrected from it, and the lines their
dictionary and paper cite for a negative have been read against it and
corrected. The rest of the book has not been read against the grammar.
Their full translation remains unpublished.
Either would settle a large number of the choices made here, and would very
likely overturn some of them.

**A blind rederivation.** A fresh session with no prior exposure to the
dictionary attempted 25 hidden entries. It supplied 24 answers. Four shared a
content stem with the hidden gloss, a strict score of 16.7%. An independent
replication would show how well that result holds up."""},
        {"type": "appendix", "pos": 3, "title": "What this edition transmits",
         "text": """This is a sixteenth-century Catholic devotional book and it
carries its genre's material, which this edition does not soften.

Two things a modern reader meets in the sermons are worth naming.
The siege in which the starving eat their own sons, at 111v–112r, is not
an invention of this book: a mother who eats her child in a siege is scripture, at 4 Kings 6:28–29 (2 Kings 6:28–29
in modern numbering) and Lamentations 4:10, under the curse of Deuteronomy
28:53–57, and it reached the medieval
Passion sermon through Josephus' account of Jerusalem. The arithmetic on the
same leaves -- thirty heads sold for one denarius, with Judas named beside the
sale -- is not scripture. It is a medieval addition out of the Vindicta
Salvatoris tradition, and it is anti-Jewish polemic of a kind that ran through
Passion preaching all over Europe.

Both are printed as the manuscript has them. An edition that cut them would be
a worse witness to what a Catholic in Hungary in the later sixteenth century was
actually reading."""},
        {"type": "appendix", "pos": 4, "title": "The corpus",
         "text": corpus_appendix()},
        {"type": "appendix", "pos": 5, "title": "What the sources turned up",
         "text": """Checking the endnotes against their sources turned up six things worth
saying on their own. Each is a reading of the facts, not a fact about the
manuscript, and each says what is not known. The sources are in the endnotes.

**Lucifer on God's throne has neighbours.** Other stories describe Lucifer's lost seat, Satanael's own throne, and Judas taking a throne from paradise.

On folio 004r, an angel goes back and forth between God the Father and Lucifer, who will not leave God's throne. This is Király and Tokai's reading in their 2026 grammar paper. No sign of negation marks the refusal; it comes from the story. At 002r, Lucifer sets himself on the Lord's throne. Earlier versions of this edition read a hidden, stolen cup on 004r. That misreading is withdrawn.

The Hungarian Virginia codex, copied in 1515, describes a seat in heaven: “This seat was the sublime angel Lucifer's, which he lost through his pride.” Blessed Francis now sits in it.

In a Bulgarian tale of Michael and Satanael from the eleventh or twelfth century, Satanael sets up his own throne. God sends Gabriel, who is afraid and will not go. Michael then goes down and wins back what was taken.

In Romanian carols recorded in the nineteenth and twentieth centuries, Judas takes the throne of the kingdom from paradise, with the little jug of wine. A servant runs to tell God. Whether the codex's author knew any of these stories is not known.

**Adam healed by the branch has a Hungarian relative.** In the Golden Legend,
Seth comes back with the branch and finds Adam dead.

In the Teleki codex, Hungarian, 1525 to 1531, Adam is still
alive. On 006r he is alive and more: his eyes are opened.

None of the accounts compared here has the healing.

**Elijah at the fall of the angels.** An angel tells Elijah of Lucifer's fall
(004v to 008v). The book keeps Elijah and a companion alive to come back and
bear the sword (101r, 133v).

The companion is Noah, where tradition has Enoch.

In the 1890s, villages near Szeged told of Elijah throwing down the fallen
angels with lightning. Whether the book is an early witness to that belief,
or one of its sources, is not known.

**The author cites what he was taught.** At 107v he names Augustine beside the
Samaritan's two pence. The words that make the coins the two Testaments are
restored; Augustine's own reading is the two commandments of love, or this life
and the next.

At 084r he tells of Augustine and the child emptying the sea into a hole, a
story Caxton added to the Golden Legend in 1483.

Both are what a preacher picks up from sermon books and church pictures. That
fits a man writing from memory.

**The infancy story follows the Latin books.** The infancy story runs from folio 016v to 022r.
It was compared with the Protevangelium of James, the Greek text behind
all later tellings, and with the two Latin books that carried it west:
the Gospel of Pseudo-Matthew and the Golden Legend. Where they differ,
the codex agrees with the Latin books in four details. Joachim and Anne
divide their goods in three parts. A priest turns Joachim away. The angel
names the Golden Gate. The idols fall
in Egypt. In two more it follows the Golden Legend alone: an ox goes to
Bethlehem with the ass, and Christ is born in a
barn with a manger. Pseudo-Matthew, like the Greek, has him born in a cave. The
codex gives Mary's age as twelve at the feast and fifteen just before Gabriel
comes (018r). She is sixteen on the road to Bethlehem (019v). The Protevangelium
of James also mentions twelve and sixteen, but places the first age at the
priests' deliberation about Mary's future. The two Latin accounts give fourteen
and specify no age at the birth.

**The end of the world.** On 223v the writer counts 5,199 years from
creation to Christ's birth and 1,560 years from the Ascension. With
Christ's thirty-three years, that gives 1593.

On 222r the text gives two thousand years. Counted from the Ascension, as the
book counts on 223v, that is 2033.

The idea of the world's last two thousand years is old: Melanchthon printed
it in 1532.

Finds after this printing are added to the same page on the book's site,
[rohonc.org/finds.html](https://rohonc.org/finds.html). The folios
themselves can be read sign by sign in Book Two."""},
        {"type": "appendix", "pos": 6, "title": "References for the endnotes",
         "text": note_references()},
        {"type": "appendix", "pos": 7, "title": "Acknowledgment",
         "text": """The dictionary of the Rohonc Codex, with the grammar its entries carry, is the
work of **Levente Zoltán Király** and **Gábor Tokai**. Their decipherment was
published as "Cracking the code of the Rohonc Codex", *Cryptologia* 42:4
(2018), 285–315, with Király's later paper on the book's theological character
(2023); the dictionary itself is published on their website, and their grammar,
"The grammar of the Rohonc Codex", *Cryptologia* (2026), was published after
this edition first appeared. The
observation that the manuscript's repeated sequences break at the line, on
which the whole reading rests, is **Ottó Gyürk's**: "Megfejthető-e a
Rohonci-kódex?", *Élet és Tudomány* 25 (1970), 1923–1928. **Benedek
Láng's** *The Rohonc Code: Tracing a Historical Riddle* (Penn State Press,
2021) is the history of the problem.

The transcription read throughout is Király and Tokai's own, published with
their dictionary at rechnitzer-kodex.hu. The anonymous open transcription of 2014 is used for one test only, as an
outside check on theirs; that the two were made independently is inferred, not
established. The
manuscript is in the Library of the Hungarian Academy of Sciences. The plates
in this book are redrawn from the manuscript's own drawings; they are not
reproductions of it.

Thanks to **Aleksandr Kudryavtsev** for corrections to the Saul folios and
the ark.

""" + ENDORSE + """ None of these people are responsible for anything in this
edition."""},
    ]


def _cite_span(first, rest, order):
    """Every folio a citation covers, ranges filled in, in manuscript order.

    "(055r-056v)" covers four folios, not two. Taking the endpoints alone left
    the ones between them with no paragraph anchor and no back-link.
    """
    idx = {pg: i for i, pg in enumerate(order)}
    out, seen = [], set()
    for part in re.split(r"\s*,\s*", (first + rest)):
        ends = re.findall(r"\d{3}[rv]", part)
        span = ends
        if len(ends) == 2 and re.search(r"[-\u2013]", part):
            a, b = idx.get(ends[0]), idx.get(ends[1])
            if a is not None and b is not None:
                span = order[min(a, b):max(a, b) + 1]
        for f in span:
            if f not in seen:
                seen.add(f); out.append(f)
    return out


CITE = re.compile(r"\((\d{3}[rv])((?:\s*[-–,]\s*\d{3}[rv])*)\)\s*$")


def link_gloss(chapters):
    """Every paragraph of Book One ends with the folios it renders. Make that
    citation a link to the folio in Book Two, and make the folio's heading in
    Book Two a link back to the paragraph. gen names chapter files by their
    position, ch-001.xhtml onward, so the file a folio lands in is known once
    the chapter list is complete, which is why this runs last."""
    def fname(i):
        return f"ch-{i + 1:03d}.xhtml"
    heading = re.compile(r"^\*\*(\d{3}[rv])\*\*", re.M)
    in_two = {}
    for i, ch in enumerate(chapters):
        for m in heading.finditer(ch["text"]):
            in_two.setdefault(m.group(1), i)
    order = [pg for pg, _, _, _ in folios()]
    in_one, seen = {}, set()
    for i, ch in enumerate(chapters):
        if "**" in ch["text"] and heading.search(ch["text"]):
            continue                                   # Book Two
        paras = ch["text"].split("\n\n")
        for k, p in enumerate(paras):
            m = CITE.search(p)
            if not m or m.group(1) not in in_two:
                continue
            first = m.group(1)
            # EXPAND THE RANGE. This took the citation's endpoints only, so a
            # paragraph citing (055r-056v) anchored 055r and 056v and skipped
            # 055v and 056r -- and those folios' headings in Book Two came out
            # as plain text with no way back to the paragraph that renders
            # them. Eleven folios were stranded that way. A range means every
            # folio in it, which is what cited_folios() already assumes.
            ids = _cite_span(first, m.group(2), order)
            spans = ""
            for f in ids:
                if f not in seen:
                    seen.add(f); in_one[f] = i
                    spans += f'<span id="p{f}"></span>'
            cite = p[m.start():m.end()].strip()
            # The target stands at the START of the paragraph. At the end, where
            # the citation is, a reader coming back from Book Two landed on the
            # last words with the passage itself above the screen. (2026-12-28)
            # A chapter's opening paragraph keeps its own first letters, or the
            # engine draws no drop capital: there it stands after one sentence.
            cut = 0
            if k == 0:
                e = re.search(r"[.?!][”’]? ", p[:m.start()])
                cut = e.end() if e else m.start()
            paras[k] = (p[:cut] + spans + p[cut:m.start()]
                        + f'<a class="gloss" href="{fname(in_two[first])}#f{first}">{cite}</a>')
        ch["text"] = "\n\n".join(paras)
    for i, ch in enumerate(chapters):
        def back(m):
            f = m.group(1)
            if f in in_one:
                return f'<a id="f{f}" href="{fname(in_one[f])}#p{f}"><b>{f}</b></a>'
            return f'<a id="f{f}"><b>{f}</b></a>'
        ch["text"] = heading.sub(back, ch["text"])


def build():
    fol = folios()
    rt = translation()
    if not rt:
        # NO SILENT FALLBACK. This was `translation() or retelling()`, so a
        # missing reading.md would have printed the superseded draft as Book
        # One without a word. retelling.md is archived; a Book One that cannot
        # be found is a failure, not something to substitute for.
        raise SystemExit(f"ktbook: Book One is missing -- no {os.path.basename(TR)}")
    idx = {pg: i for i, (pg, _, _, _) in enumerate(fol)}
    # A part boundary that names a folio the manuscript has not got is a
    # mistake in PARTS, not a part that starts at the beginning. This was
    # idx.get(pg, 0), so a renamed or dropped folio silently moved that part
    # to index 0, where it would overlap or reorder every part before it and
    # the book would still build. Two boundaries were wrong by a folio as
    # recently as 2026-09-22; this is the failure that would have hidden the
    # next one.
    for pg, name, _ in PARTS:
        if pg not in idx:
            raise SystemExit(
                f"ktbook: part {name.split('.')[0]} starts at {pg}, "
                f"which is not a folio of this manuscript")
    bounds = [(idx[pg], name, blurb) for pg, name, blurb in PARTS]
    bounds.sort()
    chapters = []

    # ---- BOOK ONE: the retelling, one chapter per part ------------------
    first = True
    for bi, (start, pname, pblurb) in enumerate(bounds):
        end = bounds[bi + 1][0] if bi + 1 < len(bounds) else len(fol)
        lo, hi = fol[start][0], fol[end - 1][0]
        got = rt.get(pname)
        if not got:
            continue
        body, notes = annotate(got[2], part=f"p{bi + 1}")
        body = body.replace("«", "*").replace("»", "*")
        if notes:
            body += "\n\n" + "\n".join(notes)
        ch = {"title": pname.split(".", 1)[-1].strip(),
              "subtitle": "folios %s–%s" % (lo, hi),
              "text": body}
        if first:
            ch["part"] = "Book One — The Book as\u00a0it\u00a0Reads"
            ch["part_sub"] = (
                "The manuscript in English, part by part. This is a reading: "
                "each folio was read against the books the codex is compiled "
                "from, because an elliptical text does not become English on "
                "its own. Every paragraph names the folios it renders, and the "
                "gloss of every one of them is printed in Book Two, line for "
                "line. The paragraphs are the editor's: they follow the sense, not "
                "the manuscript's pages. The book returns to the same events in "
                "different sermons. A preacher may pause a story to explain what a "
                "person or object stands for, then pick up the story again. Some "
                "tellings differ in their details. The books it was read against -- the Vulgate, in the Douay-Rheims English, the Life "
                "of Adam and Eve, the Golden Legend, the apocryphal gospels, "
                "Barlaam and Ioasaph, the Roman Missal and the Office of Holy "
                "Week, Josephus, the English play cycles -- are described at the "
                "back, under The corpus; most of what the compiler wrote fits "
                "inside them. It is a free translation: it says what the folios mean, and leaves out "
                "what cannot be read. Book Two marks every restoration in brackets. Where Book One "
                "departs from Book Two, the notes give the reason for the larger choices.")
            first = False
        chapters.append(ch)

    # ---- BOOK TWO: the folios themselves --------------------------------
    # Where each plate goes. Three of the illustrated leaves carry a drawing and
    # no text at all, so the rendering has no page for them and Book Two never
    # prints them. They are still leaves of the book: each is placed after the
    # last leaf before it that the edition does print, and its caption says the
    # leaf has no text on it.
    def leaf(pg):
        return (int(pg[:3]), 0 if pg[3] == "r" else 1)

    have = {pg for pg, _, _, _ in fol}
    plate = {}
    if os.path.isfile(PLATES):
        for x in json.load(open(PLATES, encoding="utf-8")):
            pg = x["folio"]
            if pg in have:
                plate.setdefault(pg, []).append(x)
                continue
            before = [q for q in have if leaf(q) < leaf(pg)]
            if not before:
                continue
            x = dict(x, textless=True)
            plate.setdefault(max(before, key=leaf), []).append(x)
    cnotes = cancel_notes()
    for bi, (start, pname, pblurb) in enumerate(bounds):
        end = bounds[bi + 1][0] if bi + 1 < len(bounds) else len(fol)
        run = fol[start:end]
        for ci in range(0, len(run), PER_CHAPTER):
            grp = run[ci:ci + PER_CHAPTER]
            body = []
            for pg, title, _prose, lines in grp:
                # A PLATE IS A WHOLE PAGE in print. Set between the heading and
                # the gloss it parted them: the heading sat alone at the foot of
                # one page, the gloss began two pages on. The folio's own plate
                # now stands before its heading, and the plate of a later page
                # that has no main text follows the gloss. (2026-12-26)
                own = [x for x in plate.get(pg, []) if not x.get("textless")]
                late = [x for x in plate.get(pg, []) if x.get("textless")]
                for x in own:
                    body.append("[img:%s|%s Redrawn from the manuscript's own "
                                "drawing; not a reproduction.]"
                                % (x["file"], x["caption"]))
                    body.append("")
                body.append("**%s**%s" % (pg, (" — " + title) if title else ""))
                body.append("")
                # The manuscript draws its scenes, and the drawing is evidence
                # nobody used while reading. No print-quality scan of this book
                # exists, so a plate here is a REDRAWING made from the library's
                # low-resolution scan, and its caption says so every time.
                if lines:
                    body.append("<pre>")
                    body.extend(l.replace("&", "&amp;").replace("<", "&lt;")
                                for l in lines)
                    body.append("</pre>")
                    body.append("")
                for note in cnotes.get(pg, []):
                    body.append(note)
                    body.append("")
                for x in late:
                    # the NAME CARRIES ITS EXTENSION: gen.img_src looks up
                    # img/<name> on disk and silently embeds nothing when the
                    # name does not resolve to a file.
                    body.append("[img:%s|%s This page contains a drawing with "
                                "inscriptions and no separate block of main text. "
                                "Redrawn from the manuscript's own "
                                "drawing; not a reproduction.]"
                                % (x["file"], x["caption"]))
                    body.append("")
            ch = {"title": (grp[0][0] if grp[0][0] == grp[-1][0]
                            else "%s–%s" % (grp[0][0], grp[-1][0])),
                  "subtitle": grp[0][1] or "",
                  "text": "\n".join(body).strip()}
            if ci == 0:
                # THE FIRST GROUP OPENS TWO DIVIDERS, not one. Book Two begins here and
                # so does Book Two's first section, on the same folio -- and only the
                # book divider used to be written, so section I lost its page and its
                # blurb and Book Two read from II to X with no I in front of it. A list
                # is two divider pages, in this order. (2026-09-22)
                ch["part"] = (["Book Two — The Manuscript, Folio by Folio", pname]
                              if bi == 0 else pname)
                ch["part_sub"] = (
                    ["All 441 pages of main text in Király and Tokai's reading order, which is not "
                     "always the order of the library's folio numbers (004v comes before "
                     "004r, and 053r–062r before 009v), up to six pages "
                     "per chapter: the manuscript itself, line for line. A line "
                     "under a page says which of its words the scribe struck "
                     "out. This is the evidence the translation "
                     "in Book One was made from.", pblurb]
                    if bi == 0 else pblurb)
            chapters.append(ch)
    link_gloss(chapters)
    return {
        "title": "The Rohonc Codex",

        "subtitle": "The whole manuscript in English, folio by folio",
        "author": "an unknown hand, Hungary, sixteenth century",
        "design": {"theme": "classic", "dingus": "· · ·",
                   "note_marker": "bracket", "indent_first": False},
        "meta": {
            # the cover's own credit, on the title page and in the EPUB's metadata
            "editor": "Stephen Taylor",
            # Size, spacing, margins and text colour belong to the reading app (Amazon's
            # rule). Our readers put the look back: /var/www/oona13/read/rohonc-type.php
            "reader_controls": True,
            "notes_placement": "back", "notes_numbering": "book",
            # the back matter is not part of Part X: list it at the top level
            "back_toc_top": True,
            "description": ("The Rohonc Codex rendered into English, all 441 pages of "
                            "main text, " + "on the dictionary of Levente Zoltán Király and Gábor Tokai, whose decipherment was published in 2018. "
                            "Every word carries a mark saying how well it is "
                            "known: " + figures()["read"][1] + "% read, "
                            + figures()["rest"][1] + "% restored in brackets."),
            "rights": ("The manuscript is of the sixteenth century and is not "
                       "in copyright. " + "The dictionary on which this rendering depends, with the grammar its entries carry, is the work of Levente Zoltán Király and Gábor Tokai and is theirs; the meanings "
                       "of the signs are used here as facts, and the English "
                       "wording of the gloss is this edition's own. Their full "
                       "translation remains unpublished, and this is "
                       "not it. " + ENDORSE + " The editorial matter and the English are this "
                       "edition's own, under Creative Commons "
                       "Attribution-NonCommercial-NoDerivatives 4.0. They "
                       "may be read, quoted, taught from and republished "
                       "whole for non-commercial purposes with credit, and "
                       "not sold. The commercial rights to the English are "
                       "reserved. The programs and the data behind them are "
                       "MIT and CC BY 4.0 in the repository, so that nobody "
                       "who wants to check this work is restricted at all."),
            "edition": edition_line(),
        },
        "front": [{"type": "introduction", "pos": 0,
                   "title": "What this book is", "text": front_matter()}],
        "chapters": chapters,
        "back": back_matter(),
    }


CITE_RE = re.compile(r"\(((?:\d{3}[rv])(?:\s*[-\u2013,]\s*\d{3}[rv])*)\)\s*$", re.M)


def cited_folios(text=None):
    """Every folio the printed Book One credits, ranges expanded.

    ONE reader for this, because two hand-rolled ones disagree. A checker
    written on 2026-09-22 took only the endpoints of "(055r-056v)" and
    reported eleven folios as never cited; all 441 are. The paragraphs cite
    ranges, and a range means every folio in it.
    """
    if text is None:
        text = open(TR, encoding="utf-8").read()
    order = [pg for pg, _, _, _ in folios()]
    idx = {pg: i for i, pg in enumerate(order)}
    out = set()
    for m in CITE_RE.finditer(text):
        for part in re.split(r"\s*,\s*", m.group(1)):
            ends = re.findall(r"\d{3}[rv]", part)
            if len(ends) == 2 and re.search(r"[-\u2013]", part):
                a, b = idx.get(ends[0]), idx.get(ends[1])
                if a is not None and b is not None:
                    out.update(order[min(a, b):max(a, b) + 1])
            else:
                out.update(ends)
    return out


def _chap_hashes(chapters):
    """title -> hash of that chapter's text, for the shelf stamp."""
    out = {}
    for c in chapters:
        h = hashlib.sha1(c.get("text", "").encode("utf-8")).hexdigest()[:16]
        out[c.get("title", "")] = h
    return out


def shelf_edits(shelf_book, stamp_path):
    """Chapters whose text on the shelf differs from what this build last left.

    Returns [] when there is no stamp, which is the first build after this
    was added: nothing is known about the shelf yet, so nothing is claimed.
    """
    if not os.path.isfile(stamp_path):
        return []
    try:
        prev = json.load(open(stamp_path, encoding="utf-8")).get("chapters", {})
    except (ValueError, OSError):
        return []
    now = _chap_hashes(shelf_book.get("chapters", []))
    return sorted(t for t, h in now.items() if t in prev and prev[t] != h)



def _partlist(ch):
    """The divider titles a chapter opens. `part` is a list where a chapter opens more
    than one -- see the note where Book Two is written."""
    p = ch.get("part")
    return [x for x in (p if isinstance(p, list) else [p]) if x]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--shelf")
    ap.add_argument("--no-publish-reader", action="store_true",
                    help="update the canonical shelf without deploying its web-reader EPUB")
    ap.add_argument("--overwrite-shelf-edits", action="store_true",
                    help="discard edits made to the book in Book Maker and overwrite them")
    a = ap.parse_args(argv)
    bk = build()
    nw = sum(len(c["text"].split()) for c in bk["chapters"])
    print(f"chapters {len(bk['chapters'])}   words {nw}   "
          f"parts {len({t for c in bk['chapters'] for t in _partlist(c)})}")
    for c in bk["chapters"][:3]:
        print("  ", c["title"], "|", c["subtitle"][:48], "|", c.get("part", ""))
    if a.out:
        json.dump(bk, open(a.out, "w"), ensure_ascii=False)
        print("wrote", a.out)
    if a.shelf:
        os.makedirs(os.path.join(a.shelf, "img"), exist_ok=True)
        # The studio's Design panel and the cover are the OWNER's decisions, made
        # on the shelf with the preview in front of him. A rebuild carries the
        # text; it must not undo them. Everything else is regenerated.
        shelf_json = os.path.join(a.shelf, "book.json")
        stamp_path = os.path.join(a.shelf, ".kt_stamp.json")
        if os.path.isfile(shelf_json):
            old = json.load(open(shelf_json, encoding="utf-8"))
            for k in ("design", "cover", "cover_gid", "cover_trim"):
                if k in old:
                    bk[k] = old[k]
            # THE REVIEW GATE. The text can be edited in two places -- here,
            # from the readings, and by hand in Book Maker -- and this build
            # overwrites every chapter. An edit made in the studio therefore
            # vanished without a word. So the build records what it left on
            # the shelf, and if the shelf no longer matches, it stops and
            # names the chapters that differ rather than destroying them.
            edited = shelf_edits(old, stamp_path)
            if edited and not a.overwrite_shelf_edits:
                print(f"STOP: {len(edited)} chapter(s) were edited in Book Maker "
                      f"since the last build:")
                for t in edited[:20]:
                    print("   ", t)
                print("\nThese edits are NOT in the manuscript this build was made "
                      "from, and\nwriting now would destroy them. Either fold them "
                      "back into the source\nunder work/rohonc/translation/, or "
                      "rerun with --overwrite-shelf-edits to\ndiscard them.")
                return 3
        json.dump(bk, open(shelf_json, "w"), ensure_ascii=False)
        with open(os.path.join(a.shelf, "extra.css"), "w", encoding="utf-8") as f:
            f.write(EXTRA_CSS)
        json.dump({"chapters": _chap_hashes(bk["chapters"]),
                   "written": datetime.datetime.now().isoformat(timespec="seconds")},
                  open(stamp_path, "w"))
        print("shelved", a.shelf)
        if (os.path.realpath(a.shelf) == os.path.realpath(PUBLIC_SHELF)
                and not a.no_publish_reader):
            subprocess.run(
                [PUBLISH_PYTHON, PUBLISHER, "--shelf", a.shelf],
                check=True,
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
