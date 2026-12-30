# The Rohonc Codex, read

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22902166.svg)](https://doi.org/10.5281/zenodo.22902166)

The Rohonc Codex is a paper book of the sixteenth century, 224 leaves, held at
the Library of the Hungarian Academy of Sciences in Budapest, written in a script known from only one other place, four loose pages sent with a letter in 1571. In 2018 Levente Zoltán Király and Gábor Tokai published the decipherment that
opened it, and their dictionary of its signs is on their website. This repository is a reading of the rest of it, and everything needed to check that reading.

**It is published so that it can be examined.**

## Frontier models used

* **Claude Opus** (Anthropic) — coding, proposed readings, language assembly
* **Claude Fable** (Anthropic) — planning and research
* **ChatGPT** (OpenAI) — coding, testing
* **Gemini 2.5 Pro** (Google) — testing readings; reply in `work/rohonc/outside/`
* **Grok 4.7** (xAI) — testing readings; reply in `work/rohonc/outside/`
* **DeepSeek V4 Pro** (DeepSeek) — English translation, testing readings
* **Seedream 5.0 Pro** (ByteDance) — illustration

## Start here

* **[`TESTS.md`](TESTS.md)** — every test, its bar declared before the run, and
  the ones that failed. Start here if you want to know whether to believe any
  of it.
* **[`CONCLUSION.md`](CONCLUSION.md)** — the plain-English account, including
  what is still guessed at.
* **[`ROHONC.md`](ROHONC.md)** — the long technical record.
* **[`METHOD.md`](METHOD.md)** — the rules the work was done under, written
  before the results.
* **[`DATA_PROVENANCE.md`](DATA_PROVENANCE.md)** — every source, the terms it
  carries, and what may be done with it.

## What it claims, and what it does not

Every word of the reading carries its evidence. A plain word is read. A word
marked `*` is read from one passage with nothing in the book able to refuse it.
A word in `[brackets]` is a restoration, a guess, and is counted as a reading
nowhere. `[...]` is a word nobody can read.

Of the manuscript's 29,997 words this edition has a reading for 95.5%. Of its
4,372 lines, 83.2% have every word read; 99.7% are complete once the bracketed
guesses are counted. The gap between those two numbers is how much is being
guessed at, and it is meant to be visible. The 95.5% leaves out the words read
from one passage and marked `*`; the two line figures count them as read.

We found one external test to validate the signal. Everything here reads Király and Tokai's
transcription, so no test of this project's could catch an error in it. An
anonymous transcription published in 2014 — a different person, a different
glyph alphabet, no word division, four years earlier — agrees with it on 91.1%
of the glyphs that can be compared, against 12.9% for the same rows paired at
random.

**Király and Tokai's dictionary is their published work and is not in this
repository.** Neither are the manuscript scans. `DATA_PROVENANCE.md` says where
everything came from and what may be done with it.

## Reproducing the tests

After placing the source inputs named in [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md),
run this from the repository root:

```sh
python3 harness/reproduce_tests.py
```

The checker verifies the exact source-file hashes, runs every published saved
result under two Python hash seeds, and requires byte-for-byte agreement with
the archived output. Tests 3, 12b, 14, and 15 score their committed blind or
outside-reader replies without contacting a model API. Test 4 is blocked and
is not replayed: its saved run needs the scan of the codex, which is not an input here.

## What is in this repository

| path | what it is |
|---|---|
| the five documents above | the account, the record, the tests, the rules and the provenance |
| [`book/`](book) | the edition itself as an EPUB, free, with its cover |
| [`harness/`](harness) | the programs: the reading, the tests and the checkers. [`harness/README.md`](harness/README.md) describes them |
| `work/rohonc/` | the saved run behind every published figure, one file per test, each stating its bar at the top |
| [`notes/`](notes) | the working documents the stages were done from, published as they were written |
| [`archive/`](archive) | files no longer part of the edition, kept because the record of how a reading changed is itself evidence |
| [`RESULTS.md`](RESULTS.md) | the Voynich harness this project began as. See the last section |
| `work/voynich/page.json` | every figure on the site's Voynich page, written by `harness/ktvoynich.py`: the line-break result on six transliteration files, the verse control, the page-layout measurements |

Three things are named in the documents and are deliberately not here. `data/`
holds the sources — Király and Tokai's dictionary and transcription, the
manuscript scans, the reference corpora — which are other people's and are not
redistributed. `refs/` holds ten cloned prior-work repositories, read-only.
`DATA_PROVENANCE.md` gives the address and the terms for every one of them.

And the public site's builder and artwork are not here: the five atlas plates, the book
rendered in 3D, the textures behind the page. They are pictures of a website,
not evidence for a reading, and this repository is the second kind of thing.
The atlas plates redraw from `harness/atlas.json` through `harness/ktatlas.py`,
both tracked, along with `harness/ktatlascheck.py`, which refuses any fact on a
plate that does not name its source.

## Reading it

The whole edition is free to read at https://rohonc.org/ and as an EPUB
in [`book/`](book). No edition is on sale. What the licence does and does not
restrict is the next section.

## Licence

Three parts, three licences, set out in full in [`LICENSE`](LICENSE).

| what | licence | what you may do |
|---|---|---|
| the programs, `harness/` | MIT | anything, including sell what you build |
| the data and saved runs | CC BY 4.0 | build on it, with credit |
| the translation and the prose | CC BY-NC-ND 4.0 | read, quote, teach, check, republish whole non-commercially, with credit |

**The commercial rights to the English text are reserved.** Everything you need in order to
*check* the work — the data and the programs — is under the permissive licences,
which is the point: the restriction is on reselling the translation, not on
examining it.

Király and Tokai's dictionary, grammar and transcription are their published
work, are not redistributed here, and no licence over them is claimed or
implied. The manuscript images belong to the Library of the Hungarian Academy of
Sciences; the manuscript itself is out of copyright. `DATA_PROVENANCE.md` states
the position on every file.

## Citing this

Cite the concept DOI, which always resolves to the latest version:

> Taylor, Stephen. *The Rohonc Codex, read, and everything needed to check it.* https://doi.org/10.5281/zenodo.22902166

Each release is archived on Zenodo as a version under that DOI. The work it
builds on is Király, L. Z. and Tokai, G. (2018), "Cracking the code of the
Rohonc Codex", *Cryptologia* 42(4):285-315, doi:10.1080/01611194.2018.1449147.

## Credit

The dictionary, the grammar and the transcription this edition stands on are
**Levente Zoltán Király's and Gábor Tokai's**, and the reading would not exist
without them. Their grammar paper was published after this edition first
appeared. What is theirs and what was added here is separated in writing in
[`ROHONC.md`](ROHONC.md), under "what is new here and what is not". The
manuscript scans are the Library of the Hungarian Academy of Sciences'. Every
other source, down to the individual public-domain text a folio was read
against, is named in [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md), along with one
courtesy failure of ours recorded so it is not repeated.

## Where this came from: the Voynich harness

This project began as something else, and that work is still here and still
stands on its own: a hypothesis-ranking harness for the Voynich manuscript. One
metric vector, one held-out protocol, fourteen candidate processes and five
controls, and a row that says how much of the difference is sampling noise.
**[`RESULTS.md`](RESULTS.md)** is that deliverable. It opens by naming the
prior work it extends — chiefly Sachak's `voynich-fingerprint`, whose protocol
this follows and whose own code computes two of the three metric blocks — and
§9 sets out what is whose.

Its finding, in one line: the manuscript's word-to-word structure stops dead at
the right-hand margin, where running prose's does not, so whatever made this
text worked one line at a time — and on the letter statistics everyone argues
about, a meaning-free generator and a verbose cipher over real Latin both
already match it. A poem in its own lines stops at the margin too, so this is
evidence of composition by the line and not of an empty text (`RESULTS.md`
§4.2.5, added 2026-12-09, which also names the people who measured much of it
first). Six of the project's own conclusions were overturned by its own
follow-up tests; all six are recorded in `RESULTS.md` §6 and none was quietly
amended.

The Rohonc work started as this harness's positive control: a book whose script
was genuinely solved, to check that the instruments could tell a solved book
from an unsolved one. It then became the larger piece of work, which is why it
is what this repository is named for.

Every Voynich process ranked here is somebody else's work, most of it run from
their own code: Sachak's `voynich-fingerprint`, Timm & Schinner's self-citation
jar, Greshko's Naibbe cipher, Gaskell & Bowern's gibberish samples, and the
grille and Llull implementations in Antenore's `voynich-toolkit`. Full
attribution and licences are in `RESULTS.md` §9. Transliterations are
Zandbergen's, CC0. How to run the harness is in
[`harness/README.md`](harness/README.md).
