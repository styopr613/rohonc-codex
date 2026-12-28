"""THE GLOSS, CORRECTED BY HAND WHERE KIRÁLY AND TOKAI NAME THE WORD.

Their entries cite folio and line for their examples. Where an entry cites a
line and our gloss printed something else there, the line was read by hand
against the entry and the word decided one at a time. glossfix.json holds the
decisions: "FOLIO+LINE HEX" -> the English printed for that sign on that line,
in this edition's own wording. Nothing else is in it; the reasons, which quote
their entries, stay out of the repository.

ktlinecite.py finds the candidates. It no longer decides them: run as a rule
it kept picking the wrong sense (2026-09-28) and was replaced by this table.

The rules the decisions follow:
  1. A reading goes in because it reads better on the line, not because of
     whose it is. Their word replaces ours only where theirs reads better;
     where ours does, ours prints, and a note on the folio can say what they
     read there. (Corrected 2026-12-28. This rule used to say that their
     word beats ours, which was never the owner's rule. Every row where
     theirs had replaced ours was read again on its line that day.)
  2. Where their entry names the sense for that line, that sense is the one
     to weigh, not the entry's first sense.
  3. Their "?" and "??" are not carried to the page and do not decide
     anything. Every reading here is a suggestion that fits; it stands while
     it fits.
  4. Where they list the whole sign as a spelling of one word, that word
     prints alone (then, not then-exist). Where their own analysis splits it
     (to-go, their example of the prefix "to"), the split stays.
  5. A sign inside one of their set phrases of several signs (ktexpr.json)
     is left to the phrase. A one-sign entry there does not beat a line
     decided here (2026-09-28: the one-sign entries added that day had
     silenced 21 rows, "the Baptist" at 116v-118r among them).

Every row must stand on its line. Five rows were keyed to a spelling the
transcription does not have there, and printed nothing without anyone
knowing; ktreader.py now stops the build if any row was never used
(unused()).
"""
import json
import os

FIX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "glossfix.json"), encoding="utf-8"))


USED = set()


def word(page, line, raw_hex, base_hex, occ=None):
    """The hand-decided English for this sign on this line, or None.

    Where one sign stands twice on a line and only one of the two is decided,
    the row is keyed "FOLIO+LINE HEX#N", N counting that sign's occurrences on
    the line from 1 (025v10: the second 520ae0 is the first half of "before").
    The caller passes occ; a "#N" row beats a plain one.
    """
    for h in (raw_hex, base_hex):
        k = f"{page}{line:02d} {h}"
        ks = [f"{k}#{occ}", k] if occ else [k]
        for kk in ks:
            w = FIX.get(kk)
            if w is not None:
                USED.add(kk)
                return w.replace(" ", "_")
    return None


def occurrence(bases, j):
    """Which occurrence of its sign, from 1, the j-th sign of a line is."""
    return bases[:j + 1].count(bases[j])


def unused():
    """Rows no call to word() has asked for: keyed to nothing on the line."""
    return sorted(set(FIX) - USED)
