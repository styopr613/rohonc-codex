"""Restorations that differ from folio to folio, keyed (page, sign).

proposals.json holds ONE gloss per sign and has no entry for the chapter
number written as four strokes, a mark, four strokes. It stands on five
folios. Király and Tokai read it as 18 (Cryptologia 2026, "The grammar of the
Rohonc Codex", p. 8). The passage that follows is Matthew 18 at 087v, 134r
and 195v. At 202v it is Matthew 22 and at 071r John 16: there the rubric
names the wrong chapter.

This file lets the READER'S EDITION print the number in brackets, folio by
folio. The deposit is untouched: nothing here is counted, and every entry
appears as [word] like any other guess.

    {"PAGE|HEX": ["gloss", "why"]}
"""
import json
import os

import corpus

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "folio_restorations.json")


def load():
    if not os.path.exists(TABLE):
        return {}
    raw = json.load(open(TABLE, encoding="utf-8"))
    return {k: v[0] for k, v in raw.items() if not k.startswith("_")}
