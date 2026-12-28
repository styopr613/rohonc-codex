"""THE READINGS KIRALY AND TOKAI LATER TURNED OUT TO HAVE READ THEMSELVES.

On 2026-09-28 every sign this project read was put back to Kiraly and Tokai's
dictionary by hand. For 51 of them the exact spelling turned out to stand in
one of their entries: a variant listed under a word, or a sign read in a worked
example, that the parse of the dictionary had missed. The published pages print
their reading from that day on, and this project's reading stays in
proposals.json marked SUPERSEDED, with theirs quoted in its evidence.

That is the one place where an outside answer arrived AFTER this project had
committed a reading. Each of the 51 was made the way every other reading here
was made, was checked at every occurrence, and was given a tier. Then the key
was found. This program scores them against it.

It is a census, not a sample: every SUPERSEDED entry is scored, agreeing or not.

WHAT IS MEASURED, declared in this docstring before the program was run:

  STRICT   this project's gloss and theirs share a content stem.
  CONTROL  their 51 glosses shuffled among the 51 signs, 2,000 times, same rule.

NO BAR. This is a measurement and not a gate, and it must be read as one,
because it was not blind: the list of pairs was printed and looked at before
this file was written (2026-11-13), so no threshold set here would be a
prediction. The table prints every pair so that a reader can apply their own
rule; the strict rule is mechanical and misses synonyms (law / commandment,
city / town), which are listed as they stand.

WHAT IT CAN AND CANNOT SAY. These 51 are signs Kiraly and Tokai could read.
Many are function words (and said, not, as, who, than), which a reading from a
passage gets wrong more easily than a noun. The readings that remain are mostly
content words that occur once or twice. So the rate here is an estimate for
this project's own inference on the commoner signs, and the per-kind split is
printed for that reason. None of the 51 is printed in the book: all were
replaced by their reading the day they were found.

NOT SCORED, added 2026-12-28. The test is about readings made before their
answer was seen. A record whose own evidence already named their dictionary
when it was marked was not made that way: its word was taken from an entry of
theirs, or built on a piece of one. Such a record carries "not scored in Test
19" in its SUPERSEDED line, set by hand, and is listed apart and left out of
every count. Twenty of the 43 records marked on 28 December are of this kind.
The 57 marked before that day were not traced one by one.

    python3 harness/ktsuperseded.py > work/rohonc/ktsuperseded.txt
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set("a an the of to in on at by for from and or but he she it is was be "
           "are his her its this that these those with as who whom which i you "
           "we they them him one person".split())
FUNCTION = set("and then said not as who than until up that somebody he is it "
               "but rather with again whosoever".split())


def stems(gloss):
    out = set()
    for w in re.split(r"[^a-z]+", gloss.lower().replace("_", " ")):
        if not w or w in STOP:
            continue
        for suf in ("ing", "ed", "es", "s", "e"):
            if len(w) > len(suf) + 2 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        out.add(w[:6])
    return out


def is_function(theirs):
    ws = [w for w in re.split(r"[^a-z]+", theirs.lower()) if w]
    return bool(ws) and all(w in FUNCTION or w in STOP for w in ws)


def main():
    p = json.load(open(os.path.join(HERE, "proposals.json"), encoding="utf-8"))
    rows, apart = [], []
    for k, v in p.items():
        if not isinstance(v, dict):
            continue
        e = str(v.get("evidence", ""))
        if "SUPERSEDED" not in e[:60]:
            continue
        m = re.search(r"read this spelling as '([^']+)'", e) or re.search(r"as '([^']+)'", e)
        if not m:
            raise SystemExit("no K&T reading quoted in the evidence of " + k)
        row = (v["tier"], int(v.get("n") or 0), v["gloss"], m.group(1))
        (apart if "not scored in Test 19" in e[:160] else rows).append(row)
    rows.sort(key=lambda r: (r[0], -r[1]))
    apart.sort(key=lambda r: (r[0], -r[1]))

    def hit(a, b):
        return bool(stems(a) & stems(b))

    print("THE SUPERSEDED READINGS, SCORED AGAINST KIRALY AND TOKAI'S OWN")
    print("  %d signs, %d words of the manuscript\n" % (len(rows), sum(r[1] for r in rows)))
    print("  tier  words  ours                          theirs                 strict")
    for t, n, ours, theirs in rows:
        print("  %s    %5d  %-28s  %-22s %s" % (t, n, ours[:28], theirs[:22],
                                                "same" if hit(ours, theirs) else "-"))

    def rate(sel):
        sel = list(sel)
        h = sum(1 for r in sel if hit(r[2], r[3]))
        w = sum(r[1] for r in sel)
        hw = sum(r[1] for r in sel if hit(r[2], r[3]))
        return h, len(sel), hw, w

    print("\n  group              signs same        words same")
    groups = [("all", rows),
              ("tier A", [r for r in rows if r[0] == "A"]),
              ("tier B", [r for r in rows if r[0] == "B"]),
              ("tier C", [r for r in rows if r[0] == "C"]),
              ("tier D", [r for r in rows if r[0] == "D"]),
              ("A+B, printed as read", [r for r in rows if r[0] in "AB"]),
              ("C+D, printed word*", [r for r in rows if r[0] in "CD"]),
              ("theirs a function word", [r for r in rows if is_function(r[3])]),
              ("theirs a content word", [r for r in rows if not is_function(r[3])])]
    for name, sel in groups:
        h, n, hw, w = rate(sel)
        print("  %-22s %2d / %2d  %5.1f%%   %4d / %4d  %5.1f%%"
              % (name, h, n, 100.0 * h / n if n else 0, hw, w, 100.0 * hw / w if w else 0))

    rng = random.Random(20261113)
    theirs = [r[3] for r in rows]
    obs = sum(1 for r in rows if hit(r[2], r[3]))
    sh = []
    for _ in range(2000):
        t = theirs[:]
        rng.shuffle(t)
        sh.append(sum(1 for r, x in zip(rows, t) if hit(r[2], x)))
    mean = sum(sh) / len(sh)
    sd = (sum((x - mean) ** 2 for x in sh) / len(sh)) ** 0.5
    print("\n  CONTROL  their glosses shuffled among the signs, 2,000 times")
    print("    observed %d of %d   shuffled mean %.2f (sd %.2f)   %.1f sigma"
          % (obs, len(rows), mean, sd, (obs - mean) / sd if sd else 0))
    neg = [r for r in rows if re.match(r"not\b", r[3]) or r[3] == "not"]
    print("\n  their reading begins with 'not': %d signs, %d words; ours carried the negative in %d"
          % (len(neg), sum(r[1] for r in neg),
             sum(1 for r in neg if re.search(r"not|n't|cannot", r[2]))))
    flip = [r for r in rows if hit(r[2], r[3]) and re.match(r"not\b", r[3])
            and not re.search(r"not|n't|cannot", r[2])]
    print("  (added after the first run, 2026-11-13: the strict rule counts 'take' and"
          "\n   'not take' as the same stem. %d of the %d strict hits are such a pair, with"
          "\n   the sense reversed; with those taken out, %d of %d signs agree.)"
          % (len(flip), obs, obs - len(flip), len(rows)))
    print("\n  NOT SCORED  %d records whose own evidence already named their dictionary"
          "\n  (added 2026-12-28; %d of them share a stem with their reading)"
          % (len(apart), sum(1 for r in apart if hit(r[2], r[3]))))
    for t, n, ours, theirs in apart:
        print("  %s    %5d  %-28s  %-22s %s" % (t, n, ours[:28], theirs[:22],
                                                "same" if hit(ours, theirs) else "-"))
    print("\n  NO BAR: a measurement, not a gate. The pairs were seen before this was written.")


if __name__ == "__main__":
    main()
