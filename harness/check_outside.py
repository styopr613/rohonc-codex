"""Every figure OUTSIDE.md prints must stand in TESTS.md or in a saved run.

OUTSIDE.md is a plain-words page for the public site. It may not say a number
the record does not: each number followed by % in it must appear in TESTS.md,
and each "Nth of M" / "N of M" pair must appear in TESTS.md or in one of the
saved runs it draws on. Bar: zero figures unaccounted for.

    python3 check_outside.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = ["ktgesta.txt", "ktgesta2.txt", "ktopen.txt", "ktpassid.txt", "ktpassid2.txt",
        "ktsuperseded.txt", "ktkeycheck.txt"]


def main():
    doc = open(os.path.join(ROOT, "OUTSIDE.md"), encoding="utf-8").read()
    rec = open(os.path.join(ROOT, "TESTS.md"), encoding="utf-8").read()
    for r in RUNS:
        p = os.path.join(ROOT, "work", "rohonc", r)
        if os.path.exists(p):
            rec += "\n" + open(p, encoding="utf-8").read()
    flat = re.sub(r"[,\s]+", " ", rec)
    bad = []
    figs = re.findall(r"(\d+(?:\.\d+)?)%", doc)
    for f in figs:
        if not re.search(r"(?<![\d.])" + re.escape(f) + r"(?![\d])", rec):
            bad.append(f + "%")
    pairs = re.findall(r"(\d+)(?:st|nd|rd|th)? of ([\d,]+)", doc)
    for a, b in pairs:
        b2 = b.replace(",", "")
        ok = any(re.search(rf"(?<!\d){a}(?:st|nd|rd|th)? (?:of|/) {x}(?!\d)", flat) for x in {b, b2}) or \
            re.search(rf"rank {a} of {b2}(?!\d)", flat)
        if not ok:
            bad.append(f"{a} of {b}")
    for b in bad:
        print(f"  FAIL  {b} is not in TESTS.md or its runs")
    n = len(figs) + len(pairs)
    print(f"{'PASS' if not bad else 'FAIL'}: {len(bad)} figures not in the record, of {n} checked; bar was 0")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
