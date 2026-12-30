# TESTS — whether this project's additions to the dictionary are true

Written 2026-09-21. Every bar below was declared in the test's own docstring
before it ran, and none was moved. Saved runs are in `work/rohonc/`.
Replay every saved result, twice under different Python hash seeds, from the
repository root with `python3 harness/reproduce_tests.py`. The checker first
verifies the exact source inputs and never contacts an outside model API.

The question: Király and Tokai’s online dictionary gives meanings for 841 of its 885 distinct codes. This
project added 927 readings on top (tiers A–D) and 844 bracketed
restorations (tier G), which are counted as readings nowhere. Of these, 69
readings and 30 restorations have since been replaced on the page by Király
and Tokai's own reading of the sign; they stay in the file, marked, and the
tests below are run on the readings as they were made, those included. Are
the additions true?

Every earlier check was run by the process that made the readings. These
were designed to break that. Test 16 comes first: it checks the transcription
they are all read from.

## Test 16 — a second transcription, from 2014

`harness/ktopen.py` · `work/rohonc/ktopen.txt`

**This one comes first because it is not a test of the readings. It is a test
of the page they are read from.** Every other test in this document reads
Király and Tokai's transcription. If that transcription were wrong, nothing
below would notice: they would all be wrong together and agree with each other
about it.

There is one outside witness. An anonymous author published an open
transcription of the codex in 2014, glyph by glyph, in an alphabet of their
own, with no word division, four years before Király and Tokai published.
Apparently a different person; a different alphabet, a different page numbering, the same book. No
dictionary and no reading are involved: if both are honestly recording the
same physical marks, some bijection carries one alphabet onto the other, and
it has to hold across the whole manuscript.

**The pages line up on their own, and say the book reads right to left.** The
open transcription numbers SPREADS of the library scan and labels each row L
or R. Matching row-length profiles alone — no glyphs, no readings — puts the
left page of spread k at folio k recto and the right page at folio k-1 verso.
That is the order a right-to-left book falls open in, neither transcription
states it, and it drops out of nothing but arithmetic on how many marks are in
each row. Király and Tokai's finding that the script runs right to left is
corroborated here by two transcriptions that never mention it.

    the open transcription covers       417 of 441 sides
    rows comparable glyph for glyph     1131 of 4372   25.9%
    glyphs compared                     17454

    GATE A, the two alphabets
      best map, as transcribed          91.1%
      the same rows, open row reversed  14.3%
      control, rows paired at random    12.9%   (sd 0.17, 20 shuffles)
                                        458.5 sigma
      BAR: observed >= 60%, control <= 30%, >= 5 sigma   PASS

    GATE B, the words this edition reads
      words compared                    7356
      identical in both transcriptions  83.8%
      BAR: >= 80%                       PASS

**Which rows are compared, and why only a quarter.** The rule is mechanical,
is in `aligned()` in the script, and is applied to every row in the book: a row
is comparable when the two transcriptions put it on the same side of the same
leaf, agree on how many rows that side has, and agree on how many marks are in
that row. Nothing is chosen by hand and nothing is dropped for scoring badly —
the criterion never looks at a glyph. The three quarters that fail it are where
the two split a line differently, or where one reads damage the other does not,
and a row that fails is counted in the denominator and never guessed at.

**What the 83.8% is a fraction of.** 7,356 words: every word lying wholly
inside a comparable row, cut at Király and Tokai's own word boundaries, since
the open transcription has none. A word counts as identical only if every one
of its glyphs maps through.

**A mistake worth recording, because it is the same one twice.** The first pass
at this found 2,114 rows and a flat contradiction with the provenance file's
4,250. The open transcription labels rows `L` and `R` for the two pages of a
spread, and the parser matched only `R` — half the book, thrown away silently,
and the comparison it produced was noise. This is the glyph-versus-word unit
error of the early Rohonc figures wearing different clothes: **confirm what one
row of a file IS before measuring anything with it.** Learned twice now.

**What was already seen when the bars were written**: an
exploratory pass had reported the 91.1% and the reversed 14.3%, so the headline
is not a prediction. The bars were declared for the part that had not been run
— the matched control, each open row paired with a random row of the same
length from elsewhere in the book, a map learned the same way, twenty times —
and it came in at 12.9%, which is what picking each symbol's commonest partner
gets you when the pairing means nothing.

Within what can be compared, the text this edition reads is not one person's
reading of the page.

## Test 1 — source agreement after excluding named evidence folios

`harness/ktheldout.py` · `work/rohonc/ktheldout.txt`

Every reading has a free-form evidence note. Folios named in that note are
excluded. On every other folio where the sign stands and a chapter and verse
is cited, the diagnostic asks whether a word of the gloss is in that passage.
Control: the same signs on the same folios with the glosses shuffled among
readings of the same tier, twenty times. Ceiling: K&T's own glosses measured
the same way — true words that still miss, because a folio cites one passage
and carries a dozen lines.

This was originally called held out. It is not. The method required every
proposed fill to be checked at every occurrence before admission, and tiers
A/B were selected for surviving those checks. Folios not named in the prose
therefore still influenced selection. The shuffle does not replay that
selection process, so its sigma is a descriptive comparison, not an
independent generalisation test.

    K&T's own words                          1717 / 6602     26.0%

    tier   signs  excluded   rate   shuffle   sigma   vs K&T
    A+B      100       367  24.8%     7.6%     9.4      95%    reported
    C+D       26       117  35.9%    12.8%     6.3     138%    reported

The figures also correct a parser that recognized `033v` but not compact
references such as `033v05`, and therefore treated many named evidence folios
as if they were excluded. With the citations parsed correctly, the A/B rate
remains close to K&T's, but neither the old nor corrected result says what
happens where nobody looked.

## Test 5 — external truth: sentences K&T translated whole

`harness/ktsentence.py` · `work/rohonc/ktsentence.txt`

K&T's dictionary quotes 172 example sentences from the codex with their own
English and a folio cite. Those sentences contain signs they never glossed
on their own, so their translation says what each such sign means there, in
their words, before this project existed. Every reading whose evidence so
much as mentions them is excluded as circular — 653 of them. Control:
glosses shuffled among the tested signs, twenty times. Ceiling: K&T's own
headwords standing in the same sentences.

    K&T's own words echoed in their sentences    223 / 419    53.2%

    tier   signs  pairs   rate   shuffle   sigma   vs K&T
    A+B       22     33  84.8%     5.9%    13.9    159%    PASS
    C+D        0      0     —        —       —       —     none left to test

The confirmed readings are echoed in their translations more often than
their own headwords are: ours are content words, theirs include prefixes
and particles a free translation swallows. The five misses — five, three,
pierce, redeem, ghost — are numerals and words a paraphrase drops. On the
readings of 28 September there is no C+D pair left to score: the two that
were scored, both hits with no sigma, are now read as Király and Tokai's own
words or fall out as circular, and the C+D bar has nothing to rule on.

Revised later the same day, after the outside review (Test 12 below). The
margin over K&T's own headwords is not a comfort. Under a strict rule it is
still 26 points, and two outside readers given only K&T's words and their
translations reach our gloss seven times in ten. This test shows the
readings agree with K&T's translations. It cannot show they were not taken
from them.

## Test 6 — word order after excluding named evidence folios

`harness/ktorder.py` · `work/rohonc/ktorder.txt` · `work/rohonc/ktseedspread.txt`

Test 1 asks whether a word is in the passage; a right word on the wrong
sign passes that. This asks whether it lands in the right place: the
longest common subsequence of content words, in order, between each cited
folio and its passage — K&T alone, K&T plus our A/B readings, and K&T plus
the same glosses shuffled among the signs. A reading is used on a folio only
if that folio is not named in its evidence. As in Test 1, these folios were
checked while choosing readings, so this is selection-conditioned and is
reported as a diagnostic rather than an independent test.

    cited folios 299      K&T-only match total 1356

    A+B, evidence-excluded   678 signs   gain +26    shuffled -37.8 (sd 5.6)   11.3 sigma   reported

That is one deal of the shuffle. On twenty other seeds with a hundred
shuffles each (`harness/ktseedspread.py`) the figure runs from 4.8 sigma to
11.0 sigma, median 6.6 sigma, and is above the old bar on 19 of the 20.

## Test 2 and 2b — part of speech from context: the instrument is no good

`harness/ktpos.py`, `harness/ktpos2.py` · `work/rohonc/ktpos.txt`, `ktpos2.txt`

Never looks at any passage. Trains a classifier on how K&T's own signs sit
among other signs and asks whether a sign glossed as a noun keeps noun
company. Stage 1 calibrates on K&T's words, which nobody doubts; only if it
passes are our readings scored.

    2   lexicon labels, all signs       n=505   68.3%   needed 70%          FAIL
    2b  hand labels, 5+ occurrences     n=197   85.3%   4.7 sigma, needed 5  FAIL

Both fail on K&T's own words. That is an instrument that cannot reach its
bar on the sample available, not a verdict on anything here. The readings
were never scored by it. Verdict: NO VERDICT, not FAIL -- a test that cannot
score the known-good entries cannot condemn anything.

## Test 3 — the blindfold, run clean

`harness/ktblind.py` · `work/rohonc/blindfold_1790006519.txt` and `_score.txt` · `notes/BLINDFOLD.md`

Twenty-five of K&T's own entries hidden. A fresh session that had never
seen this project, the dictionary, or the conversation that built it read
them from the evidence the pipeline gives — the rendered lines, the folio's
chapter and verse, the passage's free words, the structural neighbours —
committed all 25 before anything was revealed, and did not score itself.
The context showed K&T's dictionary only; the leak that used to let this
project's own readings into it had been fixed that morning. Seed
1790006519.

    committed 24, blank 1
    strict hits (a content stem shared with K&T's gloss)   4 of 24   16.7%

    hits: sin, eye, fish, James
    near-misses by my own judgment, not counted: rod for their stick,
    husbandmen for their vineyard worker, sorrow for their painful,
    witness for their Stephen — about 7 of 24, 29%, on the lenient count

The declared bands, written before any run, put 15–30% at "the judgment
step adds little; passage-read tier C readings become tier D". That
consequence had already been applied once, on the 23.1% estimate from the
invalid run; the clean run lands in the same band and reaffirms it. The one
passage-read tier C reading entered since, 072, is now tier D.

What the number means: this is the accuracy of the procedure that produces
a bracketed guess from a single line and its passage, measured on words
whose answers are known — about one in six strict, one in three lenient.
It is the number to hold against every `°` on the page.

What the blind reader reported as giveaways, for tightening the test: a
structural neighbour glossed as a compound containing the hidden sign
('ill; sinful' for a sign containing sin) hands over the morpheme; the
masked hex codes of signs outside the sample still show and can be
triangulated; and the free-word list, cut at forty words alphabetically,
leaks by what it omits. None of these changed the strict score much — the
four hits were fish, James, sin and eye, three of them handed over by the
rendered neighbours — but they are on the record.

## Test 4 — the illustrations: blocked

`harness/ktscanmap.py` · `harness/ktscanmap_v2.py` · `work/rohonc/ktscanmap_v2.txt`

The page images are the only evidence that played no part in any reading,
and the codex draws its scenes. Tying image to folio failed its declared
bar three ways (43.8% by line counts, correlation +0.20 by word counts):
line counts barely vary and the scan is 100 ppi. Until the images can be
mapped another way, the pictures cannot be used.

A second run, with a script written by Aleksandr Kudryavtsev, against the same bar:

    pages within one line, best offset    95.2%   420 of 441   (bar 70%)
    the next offset                       81.1%
    lead over the next offset             14.1 points          (bar 15)
    exact line count                      80.7%   356 of 441
    pages shuffled, 200 times             52.7% within one line; 23.2 sigma

The first script had set 441 transcribed folios against 448 scanned sides; with
that put right the lead is still 0.9 of a point short, so the test stays blocked.

## Test 7 — take K&T's words away

`harness/ktrecover.py` · `work/rohonc/ktrecover.txt` · `work/rohonc/ktseedspread.txt`

Two questions. First: hide every one of K&T's 841 glosses and render the
book from this project's readings alone. Does it still read?

    words read           3539 / 29997    11.8%
    lines touched        2455 /  4372    56.2%
    lines fully read        3 /  4372     0.1%

No. Our readings are an extension of their dictionary and read nothing
without it. That is what they were built to be, so the 11.8% is a fact
about the design and not a verdict. The verdict below is on the recovery
bar, which was declared at 5 sigma.

Second: can ours give K&T's words back? Hide one of their signs, render its
line with our readings only, align the line to the cited passage in order,
and take as candidates the passage words that fall between the nearest
matched word before the hidden sign and the nearest after. Then reveal
their gloss. Control: our glosses shuffled among the signs. Ceiling: the
same method with the whole dictionary as anchors.

    617 K&T signs, 1395 occurrences, capped at three per sign

    anchors        presence   top-1   no anchor
    ours A+B          2.7%     0.4%      89.0%
    ours A-D          3.9%     0.5%      84.3%
    K&T + ours       10.8%     1.8%      39.5%
    shuffled          0.6%     0.0%   (sd 0.32, 100 shuffles)

    ours A-D vs shuffled   10.3 sigma   needed 5   PASS

On twenty other seeds, a hundred shuffles each (`harness/ktseedspread.py`):
7.3 sigma to 14.3 sigma, median 10.1 sigma, the bar cleared on all 20.

The bar is met, and the history of this line has to be told, because the
verdict on it changed. The first run, on the readings as they stood before
the variant-loader fix of 21 September, gave 4.4 sigma against ten shuffles:
FAIL, and it was reported as one. Rerun on the final readings with the same
ten shuffles it gave 8.4. The presence figure had barely moved, 3.7% to
3.6%; what moved was the standard deviation of ten shuffles, 0.67 to 0.36.
Ten was too few to hold a control still, so the shuffle count was raised to
a hundred, declared in the script before it ran, with the bar left at 5. The
hundred-shuffle control gave 10.3 sigma, 10.9 on the readings of 28
September, 10.8 on those of 29 September, 8.2 on those of 6 December, 9.1 on those of 7 December, 9.4 on those of 10 December, 12.1 on those of 27 December, and 10.3 on those of 28 December.
All three runs are kept
(`ktrecover_v2_prevariantfix.txt`, `ktrecover_v3_tenshuffles.txt`,
`ktrecover.txt`). What the table also says: with our readings alone, nine
lines in ten have nothing that matches the passage, so there is nothing to
bracket the slot, and even with the whole dictionary as anchors the method
finds the word only one time in nine. The instrument is weak; ours alone
reach about a third of what the whole dictionary reaches by it, and beat a
shuffle of themselves by ten sigma.

## Test 8 — from a random 30% of the words, can the rest be got back?

`harness/ktbootstrap.py` · `work/rohonc/ktbootstrap.txt` · `work/rohonc/ktseedspread.txt`

A random 30% of every readable sign, K&T's and ours together, kept; the
other 70% hidden. Two stages, both bars declared first.

    readable signs 1579   seed 473   hidden 867 on cited folios
    the seed covers 14.3% of the tokens on those folios

Stage 1, which passage is this folio: render each cited folio with the seed
words only and pick, from the 288 passages any folio note cites, the one
that contains most of what is rendered.

    seed words          6.0% of folios right
    seed shuffled       0.4%  (chance 0.3%)      12.9 sigma     PASS

Stage 2, fill the holes: bracket each hidden sign's slot in the passage
between the nearest seed word before and after it, fill the narrowest
windows first with the rarest candidate, make the fills anchors, go round
again.

    true passages        filled 24.1%   recovered  0.6%
    predicted passages   filled 43.1%   recovered  0.1%
    seed shuffled                       recovered  0.0%   10.7 sigma    one deal; see below

Stage 1 clears its bar on the seed the test was declared with. Stage 2
clears it on the readings of 28 December, at 10.7 sigma. On the readings
of 27 December it did not, at 2.9; on those of 10 December it did, at 8.4;
on those of 7 December it did not, at 4.2; and on those of the day before
it did, at 13.9.
Nothing about the readings explains those swings: each time the list of signs
was a few longer or shorter, and the same seed dealt a different 30%. That
seed is one deal of the cards, and its control is five shuffles. The same program on twenty other seeds, a hundred
shuffles each (`harness/ktseedspread.py`, its rule declared before it ran):

    stage 1, which passage     7.6 sigma to 29.1 sigma, median 16.9 sigma   cleared on 20 of 20   HOLDS
    stage 2, signs recovered   -0.1 sigma to 10.4 sigma, median 3.7 sigma   cleared on 6 of 20    SEED-DEPENDENT

Stage 1 holds on every deal. Stage 2 does not: fourteen deals in twenty fall
short of 5 sigma, so the PASS printed for it from 21 September to 6 December
2026 is withdrawn, and the 10.7 sigma of the present deal does not bring it
back: it is one more deal of the same spread. The seed finds the right passage far above chance; that
the hidden signs can then be filled in by this machine is not shown. The
machine that does the filling is the weak part, as it was in Test 7: it
knows only "between these two words", and with the seed covering one token
in seven, most lines give it nothing to stand between. The step that actually
grew the reading was a person reading the line against the passage, and no
machine here stands in for that person. What this test shows is that the
seed points the right way; how far it can be grown is Test 3's question.

## Test 9 — the hidden 70% validated against the random 30% seed

`harness/ktseedcheck.py` · `work/rohonc/ktseedcheck.txt` · `work/rohonc/ktseedspread.txt`

The owner's correction to Test 8: we already hold readings for the hidden
70%; the seed should validate them. Keep a random 30% of every readable
sign, K&T's and ours together. For each hidden sign, on its lines, bracket
its slot in the cited passage between the nearest seed word before it and
the nearest after, and ask whether the gloss we already hold fits that
window. The seed never saw the hidden gloss and the hidden gloss never used
the seed. Five random splits so every sign is hidden in some; the hidden
glosses shuffled among the hidden signs as control, five times per split.
K&T's own hidden signs, scored against the same seed, are the ceiling.

    source    bracketed   fit    shuffle   sigma
    K&T's         1293   17.9%     3.3%    12.4
    ours A+B       645   22.6%     5.3%     7.2    PASS   126% of K&T's rate
    ours C+D       296   26.4%     3.6%     9.5

On twenty other seeds, a hundred shuffles each (`harness/ktseedspread.py`),
the A+B row runs from 7.6 sigma to 13.4 sigma, median 10.8 sigma, and clears
both parts of its bar on all 20.

This is the two codes proving each other. A random third of the dictionary
— theirs and ours mixed — places the other two thirds, theirs and ours
alike, about five times better than chance, and our readings fit the
slots the seed brackets at least as well as theirs do. Occurrences where the
line held no seed word at all are set aside, not counted either way.

## The outside review — 2026-09-21

Two models were asked, with the tests above in front of them, what a
sceptic would still demand (`work/rohonc/outside/gemini_tests.md`,
`grok_tests.md`). Both said the same thing: the passage each folio retells
was identified while translating with the full reading, so Tests 1, 6 and
9 score against a target we made; Test 5 is the only external anchor, and
beating K&T's own headwords on their own sentences is a warning, not a
comfort. Grok wrote ten tests with bars; the four that need no new data
were built and run that day, each bar copied verbatim into the script's
docstring before it ran. Two more instruments were declared along the way
when the first had no power. None of the bars was moved. The first run of
Tests 10, 10b and 13 had inflected auxiliaries (hath, goeth, wilt) in
every pool through a gap in the stop list; those runs are kept as
`*_v1_stopleak.txt` and the figures below are from the corrected rerun.

## Test 11 — can the passage map be recovered from K&T's words alone?

`harness/ktpassid.py` · `work/rohonc/ktpassid.txt`

Grok's second test, run first because the others hang on it. Every cited
folio is rendered with K&T's 841 glosses and listed variants only, nothing
of ours, and the bag of stems is scored by tf-idf cosine against every
chapter of the Douay Bible. Decoys fixed before scoring: for each folio,
the chapter not cited whose profile on the fifty commonest stems is closest
to the cited one, and a chunk of the Golden Legend of the same length.
Control: K&T's glosses shuffled among their signs once.

    candidates                              1334 chapters
    folios with a cited chapter              300

                                        K&T as published    shuffled
    cited chapter is top-1 of 1334          38   12.7%        4    1.3%
    cited chapter in the top 5%            213   71.0%       35   11.7%
    median rank of the cited chapter        25               415
    beats the frequency-matched decoy      243/300           167/300
                                          p = 8e-29          p = 0.03
    beats the other-genre decoy            285/300           187/300

    BAR: median rank in the top 5% and p < 0.01 against the matched decoy   PASS

The map stands without our readings: from K&T's words alone the cited
chapter is the single best of 1334 one folio in eight and in the top 67 for
seven folios in ten, against one in eighty and one in nine from the
same words on the wrong signs. Tests 1, 6 and 9 have a target that does
not depend on the readings they test.

## Test 10, 10b, 10c — the search replayed on null books

`harness/ktnullreplay.py`, `ktnullreplay2.py`, `ktnullreplay3.py` ·
`work/rohonc/ktnullreplay.txt`, `ktnullreplay2.txt`, `ktnullreplay3.txt`

Grok's first test. Shuffling glosses after the readings were chosen does
not model the search that chose them. Write the keep-rule as an algorithm,
run it on the real book and on two null books — tokens permuted across the
whole book, and every cited folio handed the passage of the folio
seventeen places on — and see whether the nulls yield readings too. Fail if
a null keeps half as many as the real book, or if a null's readings beat
their own shuffle by 5 sigma held-out.

The search was human and unlogged, so Grok's mechanical proxy stood in:
keep a sign if some free stem is in the cited passage at every one of its
occurrences. It was run at three scales.

    scale                          real kept   global   rotated   held-out sigma, real / nulls
    10   the verse the note cites      7          1        4        9.3 / -0.9, -0.6     FAIL
    10b  the whole cited chapter     217        345      296       -2.1 / -2.3, -3.9      FAIL
    10c  the line and the verse
         its K&T words point to        2          0        0        8.7 /  0.0, -0.4      PASS

At verse scale the rule keeps 7 signs of 317; at chapter scale it keeps
everything on every book and never once picks the stem this project
picked (0 of 73 shared signs); at line scale, the closest to what the loop
actually did, it keeps 2. Seven against four and two against nought cannot
tell a search from a decipherment either way. What the held-out column does
say is consistent: on the real book the rule's readings land where they
were not derived from, 8 to 9 sigma over shuffle, and on the null books they do
not. The count criterion has no power at any scale, because "in the
passage at every occurrence" is not the rule that produced the 675
readings — a word is checked for sense at every occurrence, not for
presence in a verse. The test that would settle Grok's point is the human
loop run on a rotated book by a reader who does not know it is rotated.
That has not been done.

## Test 12 and 12b — Test 5 rescored under a strict rule, then two outside re-glossers

`harness/ktstrict.py` · `work/rohonc/ktstrict.txt`,
`ktstrict_reglosser_gemini.txt`, `ktstrict_reglosser_grok.txt`,
`work/rohonc/outside/reglosser_*.json`

Grok's fourth test. First sense only, every content word of it present in
K&T's English as the lemma itself — irregular forms mapped, one regular
inflection allowed, no synonyms, no stemmer. K&T's own headwords scored the
same way, restricted like ours to first senses with a content word.

    K&T's own headwords, strict             167 / 329    50.8%

    tier   signs  pairs  strict   shuffle   sigma   loose (Test 5's rule)
    A+B       22     33   78.8%     4.8%    13.4    84.8%

    strict >= 40%                                  ok
    >= 3 sigma                                     ok
    ours minus K&T's headwords  +28.0 points       FAIL   (bar: at most +10)

    matched on gloss length and sign frequency: K&T 54.2%, ours +24.6 points

Then the independent re-glosser. The 38 sentences were sent to two outside
models with each sentence in K&T's words only, the sign in question
blanked, and K&T's English — our glosses not in the file — and each was
asked what the blank must mean. Their answers are scored against that sheet
of 38, kept as `work/rohonc/outside/reglosser_key.json`, not against the
pairs today's readings give (the strict table above now has 33).

    reader             agree with ours   undetermined   agree among the determined
    Gemini 2.5 Pro        26 / 38  68.4%      7             83.9%
    Grok 4.7              27 / 38  71.1%      3             77.1%

    BAR: agreement >= 30%   PASS

Leakage check, same signs on cited folios that are neither in their
evidence nor the folio of a K&T sentence, Test 1's measure:

    7 signs   52 occurrences   17.3%   shuffle 14.0%   0.5 sigma   no verdict

Read together: the glosses are the words K&T's translations imply, an
outside reader recovers them from the sentence seven times in ten, and on
other folios they cannot be told from shuffled glosses. Test 5 is
consistent with the readings being true and equally consistent with their
having been read off the sentences. It stays in the table as agreement
with K&T, not as independent confirmation.

## Test 13 — the underdetermination census

`harness/ktcensus.py` · `work/rohonc/ktcensus.txt`

Grok's sixth test. For every tier A/B reading whose sign stands on folios
citing three or more distinct chapters: list every free stem present in
all of those chapters. A rival is one that is not a form of the chosen
gloss. Fail if more than 40% of the signs have a rival that also satisfies
the keep-rule.

    A/B signs counted                     95
    chosen gloss in every chapter          0     0.0%
    a rival in every chapter              62    65.3%     FAIL   (bar: 40%)
    a matched-frequency random stem
      in every chapter                           0.3%

    at the verse the note cites (reported): 71 signs, chosen survives 1, rivals 3

The bar fails as declared. In plain terms: the 95 are this project's tier
A/B readings whose signs stand on folios citing three or more chapters; the
rule asks whether some other word appears in every one of those chapters;
for 62 of the 95 a common verb does. The 65.3% measures how often a common
verb turns up in three chapters, not how often a reading is arbitrary. The
rivals exist; the method did not choose them -- not one of the 95 glosses is
the product of that rule -- so the FAIL is a measure of the rival space and
not of what the method did, and it stands as declared. What the count shows
is that the rule being censused is not the rule that made the readings: not one of the 95 glosses
is present in every chapter its sign's folios cite, so the rivals — answer,
tell, ruler, cast, enter, depart — are words that satisfy a rule the
readings themselves do not. The rivals are the commonest free verbs of the
corpus; a random stem as rare as the chosen gloss survives every chapter
three times in a thousand. The census does not reach the question of
whether a second word fits each reading's own lines. That needs a
line-level count, which is the Mad-Libs companion Grok also asked for:
83 of the 678 A/B signs are the only K&T-unread sign on some line of their
evidence folio, 12.2%; the rest were read in company. The earlier 50 (7.5%)
was another consequence of the compact-reference parser bug corrected in
Tests 1 and 6.

## Test 14 — the blind rotated run, with an outside reader

`harness/ktblindfill.py` · `work/rohonc/ktblindfill.txt` ·
`work/rohonc/outside/blindfill/` (every prompt and reply, raw)

The test every reviewer asked for and Test 10 could not deliver by
machine: run the gap-filling loop on pages that have been handed the wrong
passage. Forty cited folios drawn by seed. Twenty got their own passage,
twenty got the passage of the cited folio seventeen places on, never one
sharing a chapter. Each page rendered in K&T's words only, gaps numbered,
nothing of ours. The reader, DeepSeek V4 Pro through OpenRouter at
temperature zero, was told nothing about arms and asked two things: does
this page retell this passage, and for each gap, one word if the passage
and the words around it determine it, else none. Two real-arm pages got
no answer, one after the model spent its whole thinking budget and one
when the key's monthly cap was reached; both are named in the run and
not scored.

    arm       pages   gaps   says it matches   fills   fills per page
    REAL        18     362        13                69        3.8
    ROTATED     20     374         0                 0        0.0

    MANUFACTURE  rotated fills must be under half of real   0% of real     PASS
    DETECTION    real must beat rotated, Fisher p < 0.01     p = 1.6e-06    PASS

Handed the wrong passage the reader filled nothing and said so every time.
Handed the right one it filled and said the page retold it on thirteen of
eighteen. The loop, run by a reader who does not know which is which, does
not produce readings from a passage that is not the page's. This is the
answer to Grok's first objection, on the actual procedure rather than a
proxy.

What the fills say about our readings is less than it looks. Of the 69
gaps the reader filled, 12 carry a tier A or B reading of ours, and the
reader agreed with 2 — shepherd and bread — which is the blindfold band,
one in six. Most of the rest are gaps we read as K&T's function words
written together (a genitive marker with "Lord", a conjunction with an
auxiliary) where the reader put the next content word of the verse. On
200v it filled all twenty-five gaps straight down the parable of the
vineyard, and where that runs into a reading of ours that K&T's own system
fixes, three tally strokes for "three", it is the reader that is wrong.
The reader's fills are a second single-line guess, not a standard, and the
agreement figure is reported as that.

## Test 15 — passage identification by an outside reader

`harness/ktpassid2.py` · `work/rohonc/ktpassid2.txt` ·
`work/rohonc/outside/passid/` (every prompt and reply, raw)

Gemini's first ask: someone independent identifies what each folio
retells, from the dictionary alone. The first twenty folios of Test 14's
sample, in K&T's words only, gaps as numbered blanks, and the reader asked
which chapter of the Bible the page retells. Control: the same twenty
pages with K&T's glosses shuffled among their signs. Halved from forty
before the run for cost. The reader was changed before any scoring:
Test 14's model took six minutes and twenty cents a page here and reached
four of forty before the key's cap; those replies are set aside unused
and the reader is DeepSeek V3.2 with thinking off, which is a weaker
reader and so a harder test.

    condition    chapter named is a cited chapter    book is a cited book
    real                  9 / 20   45%                   13 / 20   65%
    shuffled              0 / 20    0%                    3 / 20   15%

    discordant folios: real-only 9, shuffled-only 0, sign test p = 0.002
    Test 11's bag of stems over all 298 folios: top-1 12.4%
    cost $0.007

    BAR: p < 0.01 and real chapter hits >= 25%    PASS

From K&T's words alone a reader who knows the Bible names the cited
chapter on nine pages of twenty and the cited book on thirteen; from the
same words on the wrong signs, never the chapter. Of the misses, four
name the parallel telling of the same event, John 18 for Matthew 27,
Mark 5 for Matthew 9, Acts 7 for Acts 6, and are counted as misses.

## Test 17 — does Test 15's reader already know the answer?

`harness/ktmemory.py` · `work/rohonc/ktmemory.txt` ·
`work/rohonc/outside/memory/` (every prompt and reply, raw)

Added 2026-09-29. Test 15's shuffle rules out a reader who finds the Bible
in anything. It does not rule out memory. Király and Tokai published which
passage many folios retell, and a model trained on that could recognise a
page and recall the chapter; a remembered page is recognised only in its
real order, so memory would also beat the shuffle. This asks the same
model, same settings, the same twenty folios by number only, no page shown,
which chapter each retells. Control: each answer scored against the other
folios' cited chapters over 10,000 derangements.

    answered (not null)          1 / 20
    recall chapter hits          0 / 20
    of Test 15's 9 hits, recalled by number  0

    BAR: hits >= 3 and p < 0.01              NO MEMORY SHOWN

    Test 15 rescored on the 20 folios not recalled:
    real 9/20 45.0%   shuffled 0/20   Test 15's bar   PASS

The model declined nineteen folios and gave 1 Corinthians 13 for the
twentieth, which is wrong. It does not know which chapter goes with which
folio, so Test 15's nine were not recalled by label, and Test 15 stands
unchanged. What this cannot show is that the model knows nothing of K&T:
it could fail to recall by number and still recognise a page's wording.
Recall by label is the cheap and likely route, and it is closed. Cost
$0.0013.

## Test 18 — two blind models: read from some folios, judged on another chapter

`harness/kttwomodel.py` · `work/rohonc/kttwomodel.txt` ·
`work/rohonc/outside/twomodel/` (design, every prompt and reply, raw)

Every reading was checked at every place its sign stands before it was
kept, so no line is held out for the project's own readings. This asks what
can be asked instead. A reader model sees a sign on up to three folios, in
K&T's words only, and gives one gloss. A second model, from another
company, sees one line of a folio the reader never saw, citing a chapter
none of the reader's folios cite, and picks which of three glosses fills the
blank: the reader's gloss for that sign or the reader's glosses for two
other signs. Neither model sees this project's glosses or knows where a
candidate came from. K&T's own words go through the same steps as known
answers, matched to ours on how many folios they stand on. Design and bars
declared in the program before any call.

    reader DeepSeek V3.2, judge Gemini 2.5 Flash, both thinking off

    arm              judged   picked   chance      p     agree with the arm's word
    K&T known words      71    46.5%    33.3%  0.015           14.1%
    project A/B          63    36.5%    33.3%   0.34           12.7%

    CALIBRATION  K&T's words must transfer at p < 0.01     FAILED
    TRANSFER     ours, the same rule                       NO VERDICT
    AGREEMENT    ours at least half of K&T's rate          NO VERDICT

K&T's known words lean toward transferring and miss the declared bar, so
the instrument is not shown to have the power to judge ours, and by the
rule declared first nothing is concluded about them. Reported as it stands:
reading blind from a few folios, the reader lands on the project's word
about as often as on K&T's, 12.7% against 14.1%. Cost $0.04.

## Test 19 — the readings Király and Tokai turned out to have read themselves

`harness/ktsuperseded.py` · `work/rohonc/ktsuperseded.txt`

Added 2026-11-13. On 28 September every sign this project read was put back
to Király and Tokai's dictionary by hand, and for 51 of them the exact
spelling turned out to stand in one of their entries, a variant or a worked
example that the parse of the dictionary had missed. Each of the 51 had been
read the way every other reading here was read, checked at every occurrence,
and given a tier. Then the key was found. This is the one place where an
outside answer arrived after the reading was committed, and until now nobody
had scored it. It is a census: all 51 are scored, agreeing or not. Strict
rule: this project's gloss and theirs share a content stem. Control: their
glosses shuffled among the signs, 2,000 times. Four more were added on
21 December, when their 2018 and 2026 translations were read against ours,
one on 22 December, one on 27 December, and 23 on 28 December, when every
line their entries cite was checked against the page: most of the 23 were
bracketed guesses, many of them one half of a word cut by a line's end and
guessed as a word on its own. Nineteen more records marked that day are
not scored, because their own evidence already named the dictionary:
the word had been taken from an entry of theirs or built on a piece of one.
The program lists them apart. The 57 marked before that day were not traced
one by one.

    80 signs, 987 words of the manuscript

    group                     signs with the same stem
    all                          16 / 80    20.0%
    tier A                        4 / 13    30.8%
    tier B                        2 / 15    13.3%
    tier C                        5 / 21    23.8%
    tier D                        4 / 14    28.6%
    A+B, printed as read          6 / 28    21.4%
    C+D, printed word*            9 / 35    25.7%
    theirs a function word        0 / 16     0.0%
    theirs a content word        16 / 64    25.0%

    shuffled   mean 0.52 of 80 (sd 0.70)    22.0 sigma

Four of the sixteen share a stem with the sense reversed: this project read
*take*, *know* and *be damned* where they read *not take*, *not know* and
*not damned*. With those taken out, 12 of 80 agree. Their reading begins
with *not* on ten of the signs, and this project's carried the negative on
one. The largest single miss is *and then* for their *and said*, 337 places.

There is no bar, and there could not honestly be one: the pairs were looked
at before the program was written, so nothing set here would be a
prediction. It is reported as a measurement.

What it says. Where the answer later turned up, this project's own reading
agreed with it about one time in five, far above a shuffle and far below
what "survives every occurrence" suggests, and tier A did no better than
tier D. What it does not say. None of the 80 is printed: every one was
replaced by their reading the day it was found, so the book is not wrong at
these places. And the 80 are not a fair sample of what remains. They are
signs Király and Tokai could read, a fifth of them function words, where
this project scored nothing; the readings that remain are mostly nouns and
names that stand once or twice, and on content words the rate here is one
in four. It is the only measured rate there is for a reading of this
project's against a key it had not seen, and it is the number to hold
against the readings that remain.

## Test 20 — a source identified from the reading, evaluated blind

`harness/ktsourcejudge.py` · `work/rohonc/ktsourcejudge.txt`

The first edition, version 1.0.0 of 22 September 2026, gave a narrative on
folios 154v to 158v for which no source was known. Király and Tokai's notes
list none, and this project's own source search produced only weak
candidates. Book One stated: a robber seizes a son; there is a king of the
world; the robber's daughter is kept in a house; she asks how a ransom may
be obtained; she is to become the son's wife; there is a night flight, a
father, and a marriage at the close.

On 7 December 2026 that outline was submitted to a web search, and one
candidate emerged: tale 5 of the *Gesta Romanorum*, a Latin collection of
moral tales compiled around 1300 and printed many times before 1500. In it
a young man, a subject of a king, is captured by pirates and writes to his
father, who refuses ransom; the pirate's daughter visits him in prison and
releases him on his promise to marry her; they travel to his father, who
objects and then consents. The tale's moral states that the young man's
father is the world and the pirate's daughter is the divinity of Christ. On the page the father is *the king of
the world*, and from 157v the daughter is *the daughter of the Lord Jesus
Christ*.

The person who locates a match cannot assess it. Two models from other labs
assessed it blind: Grok 4.7 and Gemini 3.1 Pro. Neither was informed of a
codex, a project or a claim. Each received a text and twenty tales of the
*Gesta Romanorum* in Swan's English, complete with their morals, titles and
numbers removed, in a new order each trial, and was asked whether the text
retells one of them or none. The twenty were tale 5, the two tales a plain
word count had ranked above it, and seventeen drawn with a fixed seed. Five
trials per judge on each of four texts. The threshold was set in the script
before any reply was requested: both judges name tale 5 in at least 4 of 5
trials on the September text, and in at most 1 of 5 on the control.

                                                  Grok 4.7     Gemini 3.1 Pro
    A  Book One as published 22 September         5 of 5       5 of 5         BAR
    B  the close English released 6 December      5 of 5       5 of 5
    C  text A with its sentences shuffled         2 of 5       1 of 5
    D  control: Book One for folios 099v-103v     0 of 5       0 of 5         BAR

PASS. Chance is one in twenty. On the control pages, which retell the
Gospels, both judges answered *none* every time, so they are not detecting
this tale everywhere. With the sentences of the same text shuffled the
answer mostly becomes *none*: what the judges recognise is the sequence of
the story and not only its words.

Read by hand against Swan's English, twelve of the tale's nineteen steps
appear on the page plainly, five in part and two not, in the tale's order.
The page also contains elements the tale lacks: it credits the story to
Elijah and Luke, and it has the daughter *in one house many years*. That
count was made by the reader who found the tale and is reported, not a
verdict; the steps are in `harness/gesta_steps.json`.

One reading emerged from the comparison, and it is Király and Tokai's own.
Their entry for *wife* cites three lines, 156r06, 156v01 and 158v02, and
gives the phrase on them as *take wife, marry*. The word before *wife*
there had printed as an unread piece and *son*; it is their marker 521
before *the baptized son*, entered on 7 December as the 924th reading.

**Confirms:** Readers with no stake find the same tale in a text published
eleven weeks before anyone looked for it.

**Does not confirm:** It does not show the reading is right word by word,
and the twenty tales are not every story in the world. Most of the words
that carry the plot (robber, daughter, bondage, redeem, wife) are Király
and Tokai's, so the find speaks first for their dictionary and for reading
it line by line. In September Book One had the ransom the wrong way round,
the daughter ransomed and not the son, and the judges found the tale all
the same.

## Test 21 — does the sign, or the signs beside it, say which meaning a line uses? (proposed by Torsten Timm)

`harness/ktformsense.py` · `work/rohonc/ktformsense.txt`

Test 21 asks whether a sign's written form or its neighbours predict which sense it has in a line, before any translation is consulted. It is Torsten Timm's test 2, proposed in section 12 of A Scribe Who Would Not Write on Request: The Porhócs Letter of 1571 and the Testability of the Proposed Rohonc Codex Grammar (2026, self-published) as a test of Király and Tokai's decipherment.

The test used 113 dictionary entries with line citations for their senses, giving 686 labelled occurrences. For each occurrence, the others sharing its exact form, preceding sign or following sign voted on its sense; occurrences from the same cited line were held out together, because they carry the same label. The control shuffled senses among each entry's cited lines 1,000 times. Before the first run, this edition set three requirements: 5 sigma above the shuffles, 10 percentage points above the commonest-sense guess, and 30% coverage. Timm did not set these thresholds or see the runs.

    entries used                 113
    items (labelled occurrences) 686
    items scored                 628   coverage 91.5%   (bar: 30%)
    predictor accuracy           44.4%
    majority baseline, same items 39.3%   margin +5.1 points   (bar: +10)
    shuffled control             37.9% +/- 1.65   (1000 shuffles, seed 2113)
    sigma over control           4.0   (bar: 5)
    VERDICT                      FAIL
    ceiling: 180 of 686 items are the only cited line for their sense, so no leave-one-line-out guess
             can get them; the best possible accuracy on all items is 73.8%, for predictor and baseline alike
    

Test 21 failed both the required margin and the required sigma. Accuracy was 44.4%, against 39.3% for always choosing the commonest sense: a gain of 5.1 percentage points, at 4.0 sigma above the shuffles. Form alone scored 38.4%, below the commonest-sense guess. The written variants did not predict sense in this test, supporting Timm's point. Neighbours alone scored about 65-67% on about 190 occurrences each, against baselines of 47-52%, so context carried some information.

The test also has a ceiling: 180 of the 686 occurrences sit on the only cited line for their sense. No vote from other lines can recover those senses, limiting the best possible score to 73.8%.

## Test 21b — Timm's test 2 on the signs his criteria select (proposed by Torsten Timm)

`harness/ktformsense.py --timm` · `work/rohonc/ktformsense_b.txt`

Test 21b runs Torsten Timm's test 2 on the signs his criteria select. Timm names a narrower set than Test 21: signs whose senses differ in category, person, direction or polarity. His examples are somebody/we/man, go/come/send/lead and gate/open/close. Of Test 21's 113 entries, 78 fit. They were marked from the English of each entry's senses, by the AI coding assistant (Claude) that wrote the code, before any 21b score existed. The list is fixed in the code. The predictor, control and bar are the same as in Test 21. Timm did not set the bar or see the run.

    entries used                 78
    items (labelled occurrences) 546
    items scored                 500   coverage 91.6%   (bar: 30%)
    predictor accuracy           43.4%
    majority baseline, same items 38.2%   margin +5.2 points   (bar: +10)
    shuffled control             37.4% +/- 1.95   (1000 shuffles, seed 2113)
    sigma over control           3.1   (bar: 5)
    VERDICT                      FAIL
    ceiling: 127 of 546 items are the only cited line for their sense, so no leave-one-line-out guess
             can get them; the best possible accuracy on all items is 76.7%, for predictor and baseline alike

Test 21b failed on margin and sigma. It scored 43.4%, against 38.2% for the commonest-sense guess. The margin was +5.2 points, below the +10-point bar. It reached 3.1 sigma, below the bar of 5. Form alone scored 35.9%, below the guess. Neighbours alone scored about 66%, against 46–48%. On the signs Timm named, form did not predict sense. Neighbours carried some information. This is the same finding as Test 21.

The 78 entries were selected using Timm's criteria. They are not his exact set. His three named examples have too little evidence to judge alone. For somebody/we/man, Király and Tokai cite five lines under somebody or we, but on each the sign is joined inside a longer word, and the citation "074v (8×)" gives no line numbers, so the test kept none of them; it scored only the senses that person/he and man. That contrast was not tested. For go/come/send/lead, there are 12 cited uses. The predictor got 4 of 11 right, against 3 for guessing. For gate/open/close, only five uses get a prediction, all meaning gate. The overall 21b result stands. Nothing can be concluded about these three contrasts on their own.

## Test 22 — the reverse blind test (proposed by Torsten Timm)

`harness/ktreverseblind.py` · `work/rohonc/ktreverseblind.txt`

Test 22 asks whether the dictionary can carry a message nobody has seen. It is Torsten Timm's test 1, the reverse blind test, proposed in section 12 of his 2026 self-published study as a test of Király and Tokai's decipherment.

Three outside models had separate roles. GPT wrote 20 everyday, non-biblical sentences using 5-9 dictionary headwords each. A program converted them into signs. Gemini read them using only the signs and dictionary entries, and Grok scored the recovered meaning from 0 to 3. For the control, each reading was judged against a different sentence.

Before the first run, this edition required at least 12 of 20 scores of 2 or 3, a real mean at least 1.0 above the control, and no more than two control pairs scoring 2 or above. Timm did not set these thresholds or see the runs.

    sentences                       20
    real pairs scoring 2 or 3       20 of 20   (bar: at least 12)
    mean score, real pairs          2.70
    mean score, control pairs       0.20   margin +2.50   (bar: at least +1.00)
    control pairs scoring 2 or 3    0 of 20   (bar: at most 2)
    VERDICT                         PASS

The test passed. All 20 readings scored 2 or 3. The real mean was 2.70 against 0.20 for the control, with no control pair scoring 2 or above.

The writer could use only dictionary words, so every word was findable by construction. The test shows that the dictionary can carry simple new sentences. It does not show that the codex is read correctly.

## Test 22b — the reverse blind test, harder: no word breaks, the whole dictionary

`harness/ktreverseblind.py` · `work/rohonc/ktreverseblind_b.txt`

Test 22b makes Timm's reverse blind test harder. Each sentence appears as one unbroken glyph stream, without word breaks, and the reader receives the whole dictionary of 884 signs rather than selected entries.

This edition declared the harder test before it ran, at the referee's suggestion.

    sentences                       20
    real pairs scoring 2 or 3       19 of 20   (bar: at least 12)
    mean score, real pairs          2.30
    mean score, control pairs       0.40   margin +1.90   (bar: at least +1.00)
    control pairs scoring 2 or 3    0 of 20   (bar: at most 2)
    VERDICT                         PASS

Test 22b passed. Nineteen of 20 readings scored 2 or 3. The real mean was 2.30 against 0.40 for the control, with no control pair scoring 2 or above.

The result shows that the dictionary can carry simple new sentences even without word breaks and with the full dictionary supplied. Every word remained findable by construction. Misses fell on signs with two senses, including "will"/"want" and "son"/"boy". The result does not show that the codex is read correctly.

## Test 22c — the reverse blind test with the published grammar (proposed by Torsten Timm)

`harness/ktreverseblind_c.py` · `work/rohonc/ktreverseblind_c.txt`

Test 22c follows Timm's test 1 as he worded it: sentences composed “using only the published glossary and grammar”. Tests 22 and 22b used only the glossary: one sign per English word, in English order, without grammar. Test 22c adds Király and Tokai's published grammar (Cryptologia 2026) for both writer and reader. The writer, GPT, received the grammar text, Test 22's headword list and the dictionary's grammar-marking entries. It composed 20 everyday, non-biblical sentences directly in the system and named the rules used. Words could join several signs, such as a verb with a personal suffix. The program rejected any sentence without grammar carried in its signs. The reader, Gemini, received only the coded sentences, their dictionary entries and the same grammar. Grok judged the readings. The judge, control and pass bar were unchanged from Test 22. Neither writer nor reader had the grammar's sign pictures as text. Timm did not set the bar or see the run.

    sentences                       20
    real pairs scoring 2 or 3       19 of 20   (bar: at least 12)
    mean score, real pairs          2.65
    mean score, control pairs       0.35   margin +2.30   (bar: at least +1.00)
    control pairs scoring 2 or 3    0 of 20   (bar: at most 2)
    VERDICT                         PASS

PASS. Nineteen of 20 readings scored 2 or 3. The real mean was 2.65, against 0.35 for the control. No control pair scored 2 or above. Every sentence used subject-verb-object order and repeated the subject as a personal suffix on the verb. Of 89 words, 25 joined more than one sign. The sentences were simpler than Test 22's: mostly four to six words in one pattern. Errors included son read as boy, daughter as girl, and “will buy” read as “buys”. One sentence lost its destination: “to the village” became “from the house”. The result shows that the published grammar and glossary together can carry simple new sentences to a blind reader. It does not show that the codex is read correctly.

## Test 23a — parallel passage identification: the Emmaus story twice, aligned sign by sign (proposed by Torsten Timm)

`harness/ktparallel.py` · `work/rohonc/ktparallel.txt`

Test 23a is the first of two tests based on Torsten Timm's test 3, parallel alignment, proposed in section 12 of his 2026 self-published study. He wrote: "A published sign-by-sign alignment would show whether the differences are consistent substitutions of meaning or variations of sign form." The two tests have separate verdicts. Test 23a asks only whether the two tellings are the same passage, sign for sign. Timm takes this as given. Test 23b addresses his question about the differences. The texts are the Emmaus story in the codex, beginning at folio 059v line 1, and the same story on page 3 of the four 1571 pages published by Láng et al. in 2026.

The new passage runs from line 7, where the story begins, to the foot of the page. It has 52 words and 127 signs. A program recovered the signs from the paper's printed figure by matching them against Király and Tokai's font. Across 203 checkable words, this recovery agreed with their printed glosses on 188. Both passages were reduced to sign streams, without word breaks, because the sources divide words differently. A standard sequence alignment measured the share of the new page's signs aligned with identical codex signs. For the control, the same signs were aligned in the same way against 988 other codex stretches of the same length, none touching 059v-061r.

Before any alignment was computed, this edition required at least 50% identical signs and a result 5 sigma above the control. The openings had already been seen to agree while the data were being loaded, so the threshold was set with that agreement known. Timm did not set the threshold or see the run.

    signs of the new page, line 7 to the foot      127  (52 words)
    on an identical codex sign                     98 = 77.2%   (bar: at least 50%)
    988 other stretches of the codex               mean 20.9%, sd 3.8%, highest 35.4%
    sigma over the control                         14.6   (bar: at least 5)
    word groups identical / differing              30 / 22
    VERDICT                                        PASS

The test passed. The alignment matched 98 of 127 signs, or 77.2%, and ran from 059v line 1 to 060r line 1. The other stretches had a mean of 20.9% and a highest score of 35.4%. The result was 14.6 sigma above the control mean. Of the 52 word groups, 30 were identical and 22 differed.

Timm's question concerns those differences. Under Király and Tokai's dictionary alone, 5 have the same reading with different spellings. These include different spellings of "and" at two places, and forms of "preach", "do", and "head" that each differ by one sign. Another 2 have related readings, with a longer joined word in one text, and 2 have different readings. In 6 cases, a word occurs in only one text, 5 only in the codex and 1 only on the new page. In 7 cases, one side has no reading and cannot be classified. Of the 22 differences, 2 are flagged because the codex word was among the close candidates considered by the image matcher. Those differences may come from the recovery rather than the scribe. These classes carry no verdict. Every difference is printed in the saved run at work/rohonc/ktparallel.txt.

The result shows that the passages are the same text in the same signs, not independent tellings of the story. Most of the new passage repeats the codex sign for sign. But this was not in dispute. Láng and colleagues point to the codex parallel in their paper, and Timm takes it as given. The pass clears a low bar set by this edition, not by Timm. Identical signs agree whatever they mean, so the 77.2% says nothing about whether the reading is right. Only the differences bear on meaning. The 5 same-reading cases fit the dictionary, but that is the dictionary's own statement, not an independent check. The forms of "preach", "do", and "head" count as variants of one word only because Király and Tokai list them that way or give a substitution rule that makes them so. The ways of writing "and" are also dictionary entries. Timm objects to exactly this kind of support, so the alignment cannot answer his objection. The 5 cases are also too few to carry much weight.

Both sign streams come from Király and Tokai. The codex side is their transcription. The new-page side is their transliteration, printed in their font in the paper's figure. The program read those signs back from the figure, not from the leaf. The same authors supplied both streams, and their paper notes the parallel, so the agreement is not independent of their work.

Test 23b checks the differences against the rest of the codex.

## Test 23b — the differences between the two Emmaus texts, checked against the rest of the codex (proposed by Torsten Timm)

`harness/ktparallel2.py` · `work/rohonc/ktparallel2.txt`

Test 23b addresses Timm's question about the differences. It uses the same two sign streams and the same alignment as Test 23a, in which 22 word groups differ. Test 23a classified those differences using Király and Tokai's dictionary, but those classes state only what the dictionary says. The dictionary selects the groups for the verdict. The program then measures how often variations recur elsewhere in the codex without consulting any readings. Each sign difference is treated as a swap or a drop. A swap puts one sign where the other text has another. A drop leaves a sign present in only one text, within a word group that has words on both sides. A word found in only one text is counted as an omission but is not tested.

The instrument uses the codex outside 059v-061r, which contains 29735 words, 4972 different words, and 1587 different signs. A word's frame consists of the word before it and the word after it. For a swap a/b, the instrument counts pairs of codex words that differ only by a/b and share a frame. Such pairs show that the codex writes both forms in the same phrase. Drops are counted in the same way. For a group with one word on each side, the instrument also counts the frames shared by those words. Each count is compared with the same count for 40 other signs or words nearest in frequency. For an item that passes the known-answer check, the variation is attested if its count is at least 3 and no more than 2 of the 40 controls reach that count. Each item also has a known-answer check. A free variation is planted in the codex at a matching frequency, 20 times. The instrument must find it in 16 of 20 checks. Otherwise the item is untestable because the instrument cannot detect variation at that frequency. A group is backed if its word pair is attested or every swap and drop in it is attested. It is not backed if a testable item in it is not attested. Otherwise it is untestable.

The claim at risk is that, where the dictionary alone says the two texts write the same word in different signs, the codex uses that variation elsewhere. There are 5 such groups. Before any frames were counted, this edition required at least 4 testable groups and at least 80% backed for PASS. At least 4 testable groups and at most 50% backed would give FAIL. Any other result would be INCONCLUSIVE. The verdict was also to be recomputed under 200 other alignments with the same score and under 2 other scoring rules. Any disagreement would make the verdict INCONCLUSIVE. When these rules were set, Test 23a's run, including its 22 differences and their readings, had already been seen. Timm did not set the rules or see the run.

    word groups that differ between the two texts          22
    different swaps and drops among them                   28
      attested                                             1
      not attested                                         6
      untestable                                          21
    groups the dictionary alone reads as the same word     5
      backed by the codex                                  1   (do)
      not backed                                           3   (and twice, preach)
      untestable                                           1   (head)
    bar                                                    at least 4 testable, four in five or more backed for PASS, half or fewer for FAIL
    under Test 23a's alignment                             FAIL, 1 of 4 testable groups backed
    200 runs with random tie breaking                      4 FAIL, 196 INCONCLUSIVE
    two other scoring rules                                1 FAIL, 1 INCONCLUSIVE
    VERDICT                                                INCONCLUSIVE

The result was INCONCLUSIVE. Under Test 23a's alignment, 4 of the 5 same-word groups were testable. Only 1 of those 4 met the rule for support, so that alignment gave FAIL. Of 200 further runs with ties broken at random, 4 gave FAIL and 196 gave INCONCLUSIVE because fewer than 4 groups were testable. The two other scoring rules gave 1 FAIL and 1 INCONCLUSIVE. No run gave PASS.

The forms read as "do" shared 4 frames, a count no control reached. Their swap 520/670 occurred in 22 pairs of codex words. No control reached that count, and the program detected 17 of 20 planted swaps. The forms read as "head" were untestable. The program detected only 12 of 20 planted drops for sign 520. It counted 24 pairs with a drop of 520 anywhere in the word. In only 5 of those pairs could the drop be at the end, as it was here. The forms read as "preach" occurred 2 and 1 times. Their swap 060/520 occurred in only 2 pairs, a count reached by 5 controls. The two occurrences of "and" involve the same pair of spellings. The spellings occurred 1593 and 753 times and shared 9 frames, but 3 of 40 controls reached 9. The rule allowed only 2.

Of 28 distinct swaps and drops, only the swap 520/670 met the criteria for attestation. Six fell short and 21 were untestable. Of the 7 groups with no reading on one side, 2 lacked support and 5 were untestable. The 6 groups with a word in only one text were excluded. Shared frames show where two forms occur in the same surroundings. A change in a grammatical ending could give the same result. The planted variation was free to occur across words, which makes it easier to detect than a variation confined to particular words. Both sign streams still come from Király and Tokai. Whether the differences consistently change the meaning remains open.

Correction on 18 December 2026. The first run accepted positive results before checking whether the program detected at least 16 of 20 planted variations. Applying the published rule to every item reclassified drops of 520, 270 and 060 as untestable. The verdict remains INCONCLUSIVE.

## Timm's test 4 — a frozen dictionary

Timm's test 4 asks for dated dictionary versions so readers can trace meanings added as new material is read. This edition keeps a dated copy each time it fetches the dictionary. The copy fetched on 13 December 2026 is byte-for-byte identical to the copy from 20 September 2026. It has no entry from the four 1571 pages. The dictionary did not change over that interval. This does not yet show how it changes as new pages are read.

## Every run regenerated — 2026-09-22

Before publication every deterministic test was rerun from scratch and
diffed against its saved run. Eight did not match. The reason was one
commit: the readings last changed at 17:10 on 21 September, when the variant
loader was found to read only the first three spellings after a `var.` mark
and was fixed, and 234 spellings it had never seen came through; the runs
for Tests 1, 2, 2b, 5, 6, 7, 8 and 9 had been written between 16:01 and
16:52 that day, against the readings as they stood before. Nothing checked
the figures in this document against the runs, so the site and the book
quoted the old ones. `harness/check_tests.py` now does that check on every
commit.

All eight were regenerated on the final readings with the same seeds and the
same bars. The earlier files are kept beside them as `*_v2_prevariantfix.txt`.
What moved:

    test   figure                         before      after
    1      A+B sigma                        17.5       16.4
    1      C+D signs / sigma              37 / 6.2   32 / 5.6
    5      readings excluded as circular      583        581
    6      A+B gain / sigma               +73 / 6.9  +68 / 7.1
    7      read from this project alone    11.9%      11.6%
    7      recovery sigma, ten shuffles      4.4        8.4
    7      recovery sigma, hundred shuffles    —       10.3
    8      passage sigma (absolute)     33.9 (8.4%) 37.6 (6.1%)
    8      recovery sigma (absolute)     8.5 (0.9%) 15.3 (1.0%)
    9      A+B sigma / of K&T's rate    11.3 / 130%  6.9 / 115%
    2, 2b  stage 1 on K&T's own words     unchanged  unchanged
    10, 10b, 10c, 11, 12, 13              unchanged  unchanged

No verdict changed except Test 7's, and that one changed because its
control was too small to hold still, not because the readings did; the
section above tells it in full. The extension-attempt gates and the null
control that ROHONC.md reports (`ktsegment`, `ktname`, `ktalign_gate`,
`null_control`, `ktproof`) are records of attempts made on the readings of
their day and are not rerun; they date from 20 September and the document
says so where it quotes them.

## Every run regenerated again — 2026-09-28

The replay (`harness/reproduce_tests.py`) found 15 of the 20 saved runs no
longer reproduced. The cause was the same as on 22 September, over a longer
stretch: readings changed on 25 September (two readings corrected, commit
8ca1a99) and again on 28 September, when every line Király and Tokai's
dictionary cites was decided by hand and 50 of this project's readings were
replaced by theirs, and the saved runs were not rewritten. `check_tests.py`
did not notice, because it checks that each figure here stands in its saved
run, not that the run still comes out of the program. The replay was made a
gate on every build that day. On 29 September it was moved to release time:
it runs before every release, and a failing run is rerun and carried here
before the tag. Between releases a saved run can lag the readings; in a
published version it cannot.

All fifteen were rerun on the readings as they stand, with the same seeds
and the same bars. The earlier files are kept in the session's backups, and
the diff of every one was read before this was written. What moved:

    test   figure                         before      after
    1      A+B sigma / of K&T's rate      16.4 / 99%  15.4 / 100%
    5      readings excluded as circular      581        610
    5      A+B pairs / sigma               38 / 8.6   35 / 14.0
    5      C+D pairs                            2          0
    6      A+B sigma                          8.2        8.3
    7      recovery sigma, hundred shuffles  10.3       10.9
    9      A+B sigma / of K&T's rate    6.9 / 115%  8.9 / 125%
    10     rotated null kept / held out    6 / 1.9    4 / -0.6
    11     cited chapter top-1              12.4%      12.7%
    12     strict A+B / sigma          73.7% / 8.4  77.1% / 12.3
    12     over K&T's own headwords     +22.9 points +26.4 points
    13     rival in every chapter      61/94 64.9%  62/95 65.3%

No verdict changed. Test 5's C+D row no longer has a verdict to give,
because nothing is left in it. Test 12b could not be rerun on today's
readings at all: the outside readers answered a numbered sheet of 38 items,
and the scorer numbered today's pairs instead, so after the first changed
reading every answer was scored against the wrong sign. The sheet as sent is
now kept (`reglosser_key.json`) and the answers are scored against it; the
published 68.4% and 71.1% reproduce exactly. Tests 2, 3, 14, 15 and 16 did
not move.

## Six runs rerun — 2026-09-29

The numeral three with the year-or-day sign had printed "three days" on all
eighteen of its lines; it now prints "three", with "days" kept by hand on the
seven lines that mean days. That moved six saved runs a little. Each was
rerun on the readings as they stand, with the same seeds and the same bars,
and the diff of every one was read before this was written. What moved:

    test   figure                         before        after
    1      A+B held-out rate / of K&T's    25.9% / 100%  25.5% / 98%
    5      readings excluded as circular      610           611
    5      A+B pairs / sigma / of K&T     35 / 14.0 / 161%  33 / 13.9 / 159%
    6      A+B gain over the shuffle          +58           +56
    7      recovery sigma, hundred shuffles  10.9          10.8
    8      predicted passages filled         51.5%         51.2%
    12     strict A+B / sigma             77.1% / 12.3  78.8% / 13.4
    12     over K&T's own headwords       +26.4 points  +28.0 points
    12     leakage check                  1.5 sigma     0.7 sigma

No verdict changed. Test 12 still fails its leakage clause, by more. From
this date the replay runs before every release rather than on every commit
(see above).

## Folio-reference correction — 2026-09-29

The evidence parser in Tests 1, 6 and 13 required a word boundary after the
folio side. It therefore missed the corpus's usual compact citations, such as
`033v05`, and subdivision citations such as `013vc1:03`. The parser is now
shared, tested against every form in the evidence, and optionally checked
against the manuscript's folio set. The same correction was applied to Test
12's leakage diagnostic and the historical `ktproof` program.

    test   figure                              before          after
    1      A+B signs / occurrences          311 / 632       100 / 367
    1      A+B rate / shuffle / sigma   25.5 / 5.5 / 15.4  24.8 / 7.6 / 9.4
    6      A+B gain / sigma                    +56 / 8.3       +25 / 5.7
    12     leakage signs / occurrences / sigma 10 / 56 / 0.7    7 / 52 / 0.5
    13     Mad-Libs companion                  50 / 7.5%       82 / 12.2%

The old numerical bars would still be crossed, but Tests 1 and 6 are no
longer given PASS verdicts. Checking every occurrence was part of the
admission rule, so excluding only the folios written in an evidence note did
not create an independent holdout. Their corrected figures remain as
selection-conditioned diagnostics.

## Seven runs rerun — 2026-12-06

Four readings were entered on 6 December: the baptized son and the king of
the world on 154v to 158v, each with and without a prefix. Both are Király
and Tokai's own signs in combination. That moved seven saved runs. Each was
rerun on the readings as they stand, with the same seeds and the same bars,
and the diff of every one was read before this was written. Tests 6, 8 and 9
moved by more than four readings could move them on their own: each deals
its shuffle or its random 30% from the list of signs with a fixed seed, and
a list four signs longer is dealt differently. In Test 8 the new deal's seed
covers half as much of the text as the old one. What moved:

    test   figure                              before          after
    2      A+B signs / agree / sigma       437 / 63.2% / 5.2  441 / 63.0% / 4.2
    5      readings excluded as circular       611             615
    6      A+B signs / shuffle sd / sigma  670 / 10.4 / 5.7   674 / 5.0 / 12.3
    7      read from this project alone       11.6%           11.8%
    7      recovery sigma, hundred shuffles   10.8             8.2
    8      seed covers, of cited tokens       18.8%            9.4%
    8      passage sigma (absolute)        37.6 (6.0%)      55.2 (13.4%)
    8      recovery sigma (absolute)       15.3 (1.0%)      13.9 (0.8%)
    9      A+B sigma / of K&T's rate       8.9 / 125%       10.6 / 137%
    13     A/B signs counted, companion       670              674

No verdict changed. Test 2's rows are not a result, because its instrument
fails on Király and Tokai's own words. Test 6 is still reported and not a
verdict. Test 13's counts and its FAIL did not move.

## The seed spread — 2026-12-07

The rerun of 6 December showed something the single runs had hidden. Four
more signs in the list changed the deal of each test's fixed seed, and the
sigmas of Tests 6 and 8 moved by far more than four readings could move
them. A figure that moves that much with the deal was never measured by one
deal. Tests 6, 8 and 9 had controls of 20, 5 and 5 shuffles.

`harness/ktseedspread.py` runs Tests 6, 7, 8 and 9, unchanged, on seeds 1 to
20 with a hundred shuffles in each control. Its rule was written into the
script before the run: a test HOLDS if it clears its own bar on at least 18
of the 20, is SEED-DEPENDENT on 3 to 17, and DOES NOT HOLD on 2 or fewer;
anything short of HOLDS loses its PASS. The run is `work/rohonc/ktseedspread.txt`
and the eighty outputs are in `work/rohonc/seedspread/`. It takes most of an
hour, so it is not part of the replay.

    test                                  cleared   least   median   most
    6   word order, A+B (diagnostic)      19 / 20     4.8      6.6   11.0   HOLDS
    7   recovery of a hidden K&T word     20 / 20     7.3     10.1   14.3   HOLDS
    8   stage 1, which passage            20 / 20     7.6     16.9   29.1   HOLDS
    8   stage 2, hidden signs recovered    6 / 20    -0.1      3.7   10.4   SEED-DEPENDENT
    9   hidden 70% against the seed, A+B  20 / 20     7.6     10.8   13.4   HOLDS

One verdict changed. Test 8's second stage, which had printed PASS since 21
September, is withdrawn. Tests 7 and 9 and the first stage of Test 8 keep
theirs on every seed. Test 6 was not a verdict and is not one now. The
single-seed figures stay in each test's section as what they are, one deal.

## Seven runs rerun again — 2026-12-07

One reading was entered on 7 December (the baptized son with Király and
Tokai's marker 521, in their expression for *marry*, which their entry for
*wife* cites on these three lines). The same
seven runs moved, for the same reason as the day before: one more sign in
the list, a different deal. Each was rerun with the same seeds and bars and
its diff read.

    test   figure                              6 December      7 December
    2      A+B signs / agree / sigma       441 / 63.0% / 4.2  442 / 62.9% / 5.0
    5      readings excluded as circular       615             616
    6      A+B signs / sigma               674 / 12.3         675 / 12.0
    7      recovery sigma, hundred shuffles    8.2             9.1
    8      seed covers, of cited tokens        9.4%           12.0%
    8      passage sigma (absolute)        55.2 (13.4%)     85.4 (13.0%)
    8      recovery sigma (absolute)       13.9 (0.8%)       4.2 (0.5%)
    9      A+B sigma / of K&T's rate       10.6 / 137%       8.6 / 136%
    13     companion, A/B signs            82 of 674         83 of 675

One line changed on its declared seed: the second stage of Test 8 fell from
13.9 sigma to 4.2 and no longer clears its bar. That is what the seed spread
above had already said of it, and its PASS had already been withdrawn. No
other verdict changed. The seed spread itself was run on the readings of 6
December and has not been rerun.

## Eight runs rerun — 2026-12-11

On 10 December one passage was compared with Király and Tokai's grammar
paper, and the book's negatives were read against the paper and their
dictionary. The readings corrected that day moved eight saved runs. Each was rerun on the readings as
they stand, with the same seeds and the same bars, and the diff of every one
was read before this was written. As on 6 and 7 December, Tests 6, 8 and 9
moved by more than the corrections could move them on their own: the list of
signs changed length and the fixed seed dealt differently.

    test   figure                              7 December      10 December
    1      C+D signs / rate / sigma        29 / 34.7% / 6.4   28 / 35.2% / 4.9
    2      A+B signs / agree / sigma       442 / 62.9% / 5.0  443 / 63.0% / 4.1
    5      readings excluded as circular       616             622
    6      A+B signs / sigma               675 / 12.0         676 / 11.2
    7      recovery sigma, hundred shuffles    9.1             9.4
    8      seed covers, of cited tokens       12.0%           14.1%
    8      passage sigma (absolute)        85.4 (13.0%)     24.1 (7.4%)
    8      recovery sigma (absolute)        4.2 (0.5%)       8.4 (0.6%)
    9      A+B sigma / of K&T's rate        8.6 / 136%      10.3 / 130%
    9      C+D fit / sigma                 28.0% / 10.2     23.6% / 7.4
    13     companion, A/B signs            83 of 675        83 of 676

No verdict changed. The second stage of Test 8 is back above 5 sigma on its
declared seed, at 8.4. That is the third value in three reruns (13.9, 4.2,
8.4) and it is the seed spread's finding seen again, not a recovery: the
stage stays SEED-DEPENDENT and its PASS stays withdrawn. The first stage of
Test 8 fell from 85.4 sigma to 24.1 on a seed that finds 7.4% of the passages
where the last deal found 13.0%; it is still far over its bar, and the seed
spread had put its range at 7.6 to 29.1. Test 1's C+D row fell under 5 sigma;
it is a reported row with an old bar of 3 and carries no verdict. Test 2's
rows are not a result, because its instrument fails on Király and Tokai's own
words. Test 13's counts and its FAIL did not move. The seed spread was run on
the readings of 6 December and has not been rerun.

## One run recounted — 2026-12-28

Test 19 was recounted the same day. Twenty of the 43 records marked on 28
December had not been read before Király and Tokai's answer was seen: their
own evidence already named the dictionary, because the word had been taken
from an entry of theirs or built on a piece of one. Five of the six new
matches were among the twenty. They are now listed apart and left out of
every count. The 57 records marked before that day were not traced one by
one. Later that day one of the twenty, *fell among* at 105v:11, was put back
on the page because it reads better there, so nineteen are now listed apart.
No scored figure moved.

    test   figure                         first count        recounted
    19     signs / same stem / rate       100 / 21 / 21.0%   80 / 16 / 20.0%
    19     shuffle control                28.6 sigma         22.0 sigma

No other run moved.

## Nine runs rerun — 2026-12-28

Two readings were added on 28 December and 43 were marked superseded. At
025v:4 and 122r:2 a sign stands in a sentence the codex writes twice, and the
other copy has a word already read in that place: *Gabriel* went in at tier
A and *slime (of the earth)* at tier D. The 43 are signs where Király and
Tokai's dictionary cites the line for a word of their own, found by checking
every such citation against the page (Aleksandr Kudryavtsev sent the first
list). Twenty-nine were bracketed guesses, most of them one half of a word
cut by a line's end; fourteen were readings of tiers B and C. That moved nine saved
runs. Each was rerun on the readings as they stand, with the same seeds and
the same bars, and the diff of every one was read before this was written.
As before, Tests 6, 8 and 9 moved by more than two readings could move them
on their own: the list of signs is two longer and the fixed seed dealt
differently.

    test   figure                              27 December      28 December
    1      C+D signs / rate / sigma        27 / 35.6% / 5.3   26 / 35.9% / 6.3
    2      G signs / sigma                    663 / 1.5         662 / 1.8
    5      readings excluded as circular       628              653
    6      A+B signs / sigma               677 / 9.1          678 / 11.3
    7      recovery sigma, hundred shuffles    12.1             10.3
    8      passage sigma (absolute)        28.1 (5.4%)      12.9 (6.0%)
    8      recovery sigma (absolute)        2.9 (0.7%)      10.7 (0.6%)
    9      A+B sigma / of K&T's rate        8.4 / 130%       7.2 / 126%
    9      C+D fit / sigma                 27.1% / 6.5      26.4% / 9.5
    13     companion, A/B signs            83 of 677        83 of 678
    19     signs / same stem / rate        57 / 15 / 26.3%  100 / 21 / 21.0%

No verdict changed. The second stage of Test 8 is over 5 sigma on its
declared seed this time, at 10.7. That is the fifth value in five reruns
(13.9, 4.2, 8.4, 2.9, 10.7): the stage stays SEED-DEPENDENT and its PASS
stays withdrawn. Test 9's A+B row is lower, at 7.2 sigma, and still clears
both parts of its bar. Test 2's rows are not a result, because its
instrument fails on Király and Tokai's own words. Test 13's FAIL did not
move. Test 19 is now scored on 100 signs, and its rate fell from 26.3% to
21.0%: of the 43 added, six share a stem with their word. The seed spread
was run on the readings of 6 December and has not been rerun.

## Seven runs rerun — 2026-12-27

One reading was added on 27 December and one bracketed guess was marked
superseded. The sign that ends Saul's name, read on folios 216 to 220 as
Király and Tokai's grammar reads it at 220v, went in at tier A. At 216v:2
their dictionary cites the line for *take part*, where this project had
guessed *fell asleep*. That moved seven saved runs. Each was rerun on the
readings as they stand, with the same seeds and the same bars, and the diff
of every one was read before this was written. As on 6, 7 and 10 December,
Tests 6, 8 and 9 moved by more than one reading could move them on its own:
the list of signs is one longer and the fixed seed dealt differently.

    test   figure                              22 December      27 December
    5      readings excluded as circular       626              628
    6      A+B signs / sigma               676 / 11.2         677 / 9.1
    7      recovery sigma, hundred shuffles    9.4              12.1
    8      passage sigma (absolute)        24.1 (7.4%)      28.1 (5.4%)
    8      recovery sigma (absolute)        8.4 (0.6%)       2.9 (0.7%)
    9      A+B sigma / of K&T's rate       10.3 / 130%       8.4 / 130%
    9      C+D fit / sigma                 23.6% / 7.4      27.1% / 6.5
    13     companion, A/B signs            83 of 676        83 of 677
    19     signs / same stem / rate        56 / 15 / 26.8%  57 / 15 / 26.3%

No verdict changed. The second stage of Test 8 is under 5 sigma again on its
declared seed, at 2.9. That is the fourth value in four reruns (13.9, 4.2,
8.4, 2.9): the stage stays SEED-DEPENDENT and its PASS stays withdrawn. Test
9's A+B row is lower, at 8.4 sigma, and still clears both parts of its bar.
Test 13's FAIL did not move. The one added to Test 19 is a bracketed guess
and does not share a stem. The seed spread was run on the readings of 6
December and has not been rerun.

## Two runs rerun — 2026-12-22

One more of this project's readings was marked superseded on 22 December:
Király and Tokai list its spelling under heaven. That moved two saved runs.
Each was rerun with the same seeds, and the diff of each was read before
this was written.

    test   figure                              21 December        22 December
    5      readings excluded as circular       625                626
    19     signs / same stem / rate            55 / 15 / 27.3%    56 / 15 / 26.8%

The one added to Test 19 is from the eternal (heaven). It does not share a
stem. No verdict changed.

## Two runs rerun — 2026-12-21

Readings were put back to Király and Tokai's own printed translations on
20 and 21 December, and four more of this project's readings were marked
superseded. That moved two saved runs. Each was rerun with the same seeds,
and the diff of each was read before this was written.

    test   figure                              20 December        21 December
    5      readings excluded as circular       624                625
    19     signs / same stem / rate            51 / 15 / 29.4%    55 / 15 / 27.3%

The four added to Test 19 are receive (theirs twice), today (onto Olivet),
among the people (onto [the] world) and penance (not). None shares a stem.
No verdict changed.

## Four runs rerun — 2026-12-20

Readings were corrected on 11 and 13 December, and those corrections moved
four saved runs. Each was rerun on the readings as they stand, with the same
seeds and the same bars, and the diff of every one was read before this was
written.

    test   figure                              10 December        20 December
    1      C+D signs / rate / sigma        28 / 35.2% / 4.9   27 / 35.6% / 5.3
    2      C+D signs / agree / sigma       180 / 52.2% / 1.3  179 / 52.0% / 1.6
    5      readings excluded as circular       622                624
    6      A+B gain / shuffled / sigma     +25 / -38.6 / 11.2 +26 / -37.6 / 11.2

No verdict changed. Test 2's rows are not a result, because its instrument
fails on Király and Tokai's own words.

## Summary

    The transcription every other test reads, checked against an independent one:
    Test 16 | a second transcription, from 2014 | 91.1% of glyphs agree where both can be compared, against a 12.9% control, 458.5 sigma; 83.8% of the words identical | PASS

    The readings:
    Test 1  | source presence, evidence-excluded folios | A+B 9.4 sigma; 95% of K&T's own rate, after correcting compact folio references; selection-conditioned | reported, not a verdict
    Test 5  | K&T's own sentence translations | A+B 13.9 sigma; 159% of K&T | PASS
    Test 6  | word order, evidence-excluded folios | A+B 11.3 sigma on the declared seed, median 6.6 sigma over twenty seeds, after correcting compact folio references; selection-conditioned | reported, not a verdict
    Test 2  | part of speech from context | the instrument fails on K&T's own words (68.3% against a needed 70%; 4.7 sigma against a needed 5); the readings were never scored | NO VERDICT
    Test 3  | the blindfold, run clean | 4 of 24 strict, 16.7%; the declared band for that result was 15-30%, and its declared consequence, tier C passage readings become tier D, was applied | IN BAND
    Test 4  | illustrations as an independent check | The scan could not be matched reliably to the transcribed pages, so the illustration check could not run. A second run, with Aleksandr Kudryavtsev's script, matches 95.2% of pages within one line and leads the next offset by 14.1 points, against a declared 15. | BLOCKED
    Test 7  | K&T's words removed | reads 11.8% from this project's readings alone, by design: the readings extend the dictionary. Recovery of a hidden K&T word: 10.3 sigma against a declared 5, on a hundred-shuffle control, and 7.3 sigma or more on each of twenty other seeds; the ten-shuffle runs gave 4.4 before the variant fix and 8.4 after, and all three are kept | PASS
    Test 8  | bootstrap from a random 30%, which passage | 12.9 sigma (6.0% absolute) on the declared seed; 7.6 sigma or more on each of twenty other seeds, median 16.9 sigma | PASS
    Test 8  | the same, hidden signs recovered | 10.7 sigma (0.6% absolute) on the declared seed; the same seed gave 2.9, 8.4, 4.2 and 13.9 on lists a few signs different; 5 sigma is reached on 6 of twenty other seeds, median 3.7 sigma; the earlier PASS is withdrawn and stays withdrawn | SEED-DEPENDENT
    Test 9  | hidden 70% validated by the 30% | A+B 7.2 sigma; 126% of K&T's own rate; 7.6 sigma or more on each of twenty other seeds | PASS

    After the outside review by Gemini 2.5 Pro and Grok 4.7, same day:
    Test 11 | passage map from K&T's words alone | median rank 25 of 1,334; top-1 12.7%; p 8e-29 | PASS
    Test 10 | the search replayed on null books | 7 / 217 / 2 signs kept at three scales; the count rule has no power at any, so it cannot tell a search from a decipherment | NO VERDICT
    Test 10, held out | the same runs, scored where the readings were not derived | real book 8 sigma over shuffle; null books none | reported, not a verdict
    Test 12 | Test 5 rescored under the strict rule | 78.8%, 13.4 sigma; but +28.0 points over K&T's own headwords trips the declared leakage clause | FAIL on that clause
    Test 12b | two independent re-glossers, Gemini 2.5 Pro and Grok 4.7 | given K&T's words only and the sign blanked, they recover this project's gloss 68.4% and 71.1% of the time | PASS
    Test 13 | the underdetermination census | 62 of 95 A/B readings have a common verb present in every chapter their folios cite, against a bar of 40% | FAIL
    Test 13, the same rule | applied to the chosen glosses | 0 of the 95 pass it. The rivals exist; the method did not choose them. The FAIL measures the rival space, not what the method did | reported, not a verdict
    Test 14 | the blind rotated run, outside reader | rotated book 0 fills, 0 matches; real book 3.8 fills a page, 13 of 18 | PASS
    Test 15 | passage identification, outside reader | chapter level 9 of 20 against 0 of 20 shuffled; p 0.002 | PASS
    Test 17 | memory check on Test 15's reader | Given only folio numbers, the reader recalled 0 of 20 chapters and declined 19. The threshold for showing memory was at least 3 correct answers and p < 0.01. | NO MEMORY SHOWN
    Test 18 | two blind models, reader and judge | K&T's known words transfer to another chapter 46.5% against 33.3% chance, p 0.015, short of the declared 0.01; the reader lands on the project's word 12.7% of the time and on K&T's 14.1% | NO VERDICT
    Test 19 | readings Király and Tokai turned out to have read themselves | 80 signs scored against their entries, found after the readings were made: 16 share a stem, 20.0%, against 0.52 of 80 shuffled, 22.0 sigma; 12 agree once four reversed senses are taken out; tiers A and B 21.4%, C and D 25.7%; no bar, the pairs were seen first | reported, not a verdict
    Test 20 | a source found from the reading, judged blind | two outside models, shown the story of 154v–158v as published on 22 September and twenty tales of the Gesta Romanorum, each name tale 5 in 5 of 5 trials, and in 0 of 5 on control pages; chance is 1 in 20 | PASS

    Proposed by Torsten Timm (2026), run by this edition with bars declared before each run:
    Test 21 | form or neighbours predict sense | 44.4% accuracy, only 5.1 percentage points above the commonest-sense guess; form alone failed, while neighbours carried some information. | FAIL
    Test 21b | Test 21 on the signs Timm named | 43.4% accuracy, only 5.2 percentage points above the commonest-sense guess, 3.1 sigma; form alone failed. | FAIL
    Test 22 | the reverse blind test | 20 of 20 readings recovered meaning. | PASS
    Test 22b | the reverse blind test, no word breaks | 19 of 20 readings recovered meaning without word breaks using the full dictionary; this does not validate the codex reading. | PASS
    Test 22c | the reverse blind test with the published grammar | 19 of 20 readings recovered meaning from sentences written with Király and Tokai's grammar and glossary; this does not validate the codex reading. | PASS
    Test 23a | the Emmaus story twice: are the two one passage | 98 of 127 signs matched, or 77.2%, against 20.9% for other stretches, a result 14.6 sigma above the control mean. This shows that the texts are the same passage, which was not in dispute. It does not test meaning. | PASS
    Test 23b | the Emmaus differences, checked against the rest of the codex | Of 5 groups the dictionary reads as the same word, 4 were testable and only 1 (“do”) had support. Across 200 runs with alignment ties broken at random, 4 gave FAIL and 196 were inconclusive. Of 28 distinct sign changes, 1 was attested, 6 fell short and 21 were untestable. | INCONCLUSIVE

    PASS and FAIL are verdicts on the readings against a bar declared before the run.
    NO VERDICT means the instrument failed its own check on Király and Tokai's words,
    or has no power to tell a search from a decipherment; it says nothing about the
    readings either way, and it is kept on the page because it was specified.
    IN BAND is a test with declared bands rather than a bar: the result fell in the
    band it was predicted to, and the consequence declared for that band was applied.
    SEED-DEPENDENT is a test that cleared its bar on the one random seed it was declared
    with and on fewer than 18 of twenty other seeds. It is not counted as a PASS.
    INCONCLUSIVE means the result fell between the declared PASS and FAIL thresholds or
    changed between equally good ways of running the test. It is not counted as PASS.

Where that leaves the 678 tier A/B readings. The passage map survives
without them (Test 11), so the tests still have a target. Test 9 retains its
PASS, while Tests 1 and 6 are selection-conditioned diagnostics rather than
independent confirmation. Test 5 likewise measures agreement with K&T's
translations, which were available while the readings were made. The loop
run blind on rotated pages (Test 14) produced nothing when handed the wrong
passage. The guesses are measured by Test 3: one in six strict, one in
three lenient. The one outside key that arrived after the readings were
made (Test 19) agreed with them about one time in five on the 80 signs it
covers.

Also on record, from earlier the same day: K&T's own citations land on the
folio they name 89.2% of the time and the exact line 97.5% of those, against
1.9% by chance (`ktkeycheck.py`); and across all 925 readings there are zero
conflicts with their dictionary (`ktagree.py`).
