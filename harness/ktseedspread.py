"""SEED SPREAD: do Tests 6, 7, 8 and 9 hold on other deals of the cards?

Each of these four tests draws its shuffles, and Tests 8 and 9 their random
30% of the signs, from one fixed seed. On 2026-12-06 four readings were
entered, the list of signs grew by four, the same seed dealt differently, and
the published sigmas moved by far more than four readings could move them
(Test 6 from 5.7 to 12.3, Test 8's passage stage from 37.6 to 55.2). Test 8,
run by hand on five other seeds with its five shuffles, cleared both its bars
on none of them. One seed with a handful of shuffles is not a measurement.

This runs each test, unchanged, on TWENTY seeds (1 to 20) with ONE HUNDRED
shuffles in the control. The programs are not edited: the seed and the
shuffle count are set from outside, the way ktbootstrap's own --seed and
--shuf flags set them. Test 9 makes five splits per run, so it gets 20
shuffles a split, a hundred in all.

DECLARED BEFORE THE RUN, 2026-12-06, and not to be moved:

  Each test keeps the bar it already has (5 sigma; Test 9 also 70% of
  Kiraly and Tokai's own rate). Over the twenty seeds:

    HOLDS            the bar is cleared on at least 18 of the 20
    SEED-DEPENDENT   cleared on 3 to 17
    DOES NOT HOLD    cleared on 2 or fewer

  Test 8 has two stages and each is read on its own. Test 6 carries no
  verdict (it is selection-conditioned); its line is reported the same way
  against its old bar and stays a diagnostic.

  The published single-seed figures stay on the page as what they are: one
  deal. Where this run says SEED-DEPENDENT or DOES NOT HOLD, the test's
  PASS is withdrawn and the line says so.

    python3 ktseedspread.py            # about an hour on four cores
"""
import os
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "work", "rohonc", "seedspread")
SEEDS = list(range(1, 21))
NSHUF = 100

PATCH = ("import sys, ktrederive as R, {mod} as M\n"
         "R.SEED = {seed}\n"
         "{extra}\n"
         "sys.exit(M.main({argv}))\n")

JOBS = {
    "6": ("ktorder", "M.NSHUF = 100", "[]"),
    "7": ("ktrecover", "M.NSHUF = 100", "[]"),
    "8": ("ktbootstrap", "", "['--seed', '{seed}', '--shuf', '100']"),
    "9": ("ktseedcheck", "M.NSHUF = 20", "[]"),
}


def run(job):
    test, seed = job
    mod, extra, argv = JOBS[test]
    path = os.path.join(OUT, f"test{test}_seed{seed}.txt")
    if os.path.exists(path) and os.path.getsize(path):
        return test, seed, open(path, encoding="utf-8").read()
    code = PATCH.format(mod=mod, seed=seed, extra=extra, argv=argv.format(seed=seed))
    env = dict(os.environ, PYTHONHASHSEED="0")
    p = subprocess.run([sys.executable, "-c", code], cwd=HERE, env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode not in (0, 1) or not p.stdout.strip():
        raise SystemExit(f"test {test} seed {seed}: exit {p.returncode}\n{p.stderr[-600:]}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(p.stdout)
    return test, seed, p.stdout


def sig(line):
    return float(re.search(r"(-?\d+(?:\.\d+)?) sigma", line).group(1))


def measures(test, txt):
    """-> {row label: (sigma, cleared the bar?)}"""
    L = txt.splitlines()
    if test == "6":
        s = sig(next(l for l in L if l.strip().startswith("A+B, ev-excluded")))
        return {"6  word order, A+B (diagnostic)": (s, s >= 5)}
    if test == "7":
        s = sig(next(l for l in L if "ours A-D presence" in l))
        return {"7  recovery of a hidden K&T word": (s, s >= 5)}
    if test == "8":
        a, b = [sig(l) for l in L if "seed shuffled" in l]
        return {"8  stage 1, which passage": (a, a >= 5),
                "8  stage 2, hidden signs recovered": (b, b >= 5)}
    if test == "9":
        row = next(l for l in L if l.strip().startswith("A+B")).split()
        s = float(row[-1])
        pc = int(re.search(r"reach (\d+)% of K&T", txt).group(1))
        return {"9  hidden 70% against the seed, A+B": (s, s >= 5 and pc >= 70)}
    raise KeyError(test)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(t, s) for t in JOBS for s in SEEDS]
    rows = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for test, seed, txt in ex.map(run, jobs):
            for label, (s, ok) in measures(test, txt).items():
                rows.setdefault(label, []).append((seed, s, ok))
    print(f"SEED SPREAD: Tests 6, 7, 8, 9 on seeds {SEEDS[0]}-{SEEDS[-1]}, {NSHUF} shuffles each")
    print("  bar on each: 5 sigma (Test 9 also 70% of K&T's rate)")
    print("  HOLDS >= 18 of 20   SEED-DEPENDENT 3-17   DOES NOT HOLD <= 2\n")
    print(f"  {'test':38s}{'cleared':>9s}{'min':>7s}{'median':>8s}{'max':>7s}   reading")
    for label, r in rows.items():
        ss = [s for _, s, _ in r]
        n = sum(1 for _, _, ok in r if ok)
        verdict = "HOLDS" if n >= 18 else "DOES NOT HOLD" if n <= 2 else "SEED-DEPENDENT"
        print(f"  {label:38s}{n:>4d}/{len(r):<4d}{min(ss):7.1f}{statistics.median(ss):8.1f}"
              f"{max(ss):7.1f}   {verdict}")
    print("\n  sigma by seed")
    for label, r in rows.items():
        print(f"  {label}")
        print("    " + "  ".join(f"{s:.1f}" for _, s, _ in sorted(r)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
