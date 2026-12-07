"""TEST 20: does a blind reader find the tale that folios 154v-158v retell?

The first edition, version 1.0.0 of 22 September 2026, told a story on folios
154v to 158v for which nobody had a source: a robber takes a son captive, a
king of the world, the robber's daughter kept in a house, how a ransom is to
be had, the daughter to be the son's wife, a flight by night, a father, and a
marriage at the end. On 7 December 2026 the outline was put to a web search
and one candidate came back: tale 5 of the Gesta Romanorum, the pirate's
daughter.

The person who found the match cannot judge it. So two models from other
labs judge it blind. Neither is told there is a codex, a project or a claim.

  SHOWN    the text, and twenty tales of the Gesta Romanorum in Swan's
           English (revised by Hooper, 1905), each whole with its moral,
           titles and numbers removed, lettered A to T, in a fresh order
           every trial.
  ASKED    "Does the text retell one of these tales? Answer with one letter,
           or NONE."
  TALES    tale 5; tales 75 and 9, the two a word-count ranked above it; and
           seventeen more drawn from the other 178 with a fixed seed. Nobody
           chose the seventeen.
  JUDGES   Grok 4.7 and Gemini 3.1 Pro, through OpenRouter, temperature 0.
           Five trials each on every arm.

ARMS
  A  the September text: the paragraphs of Book One for 154v-158v exactly as
     published in v1.0.0. THE BAR IS ON THIS ARM.
  B  the close English of the same folios as released in v1.21.0 on
     6 December, the day before the search.                      (reported)
  C  arm A with its sentences in a shuffled order, seed fixed: the same
     words without the order of the story.                       (reported)
  D  CONTROL: the paragraphs of Book One, v1.0.0, for five other folios,
     099v to 103v, which retell the Gospels. A judge that sees tale 5 in
     everything will see it here. THE BAR IS ON THIS ARM TOO.

BAR, declared 2026-12-07 before any reply was requested, not to be moved:

  PASS only if, for BOTH judges,
    arm A names tale 5 in at least 4 of 5 trials, and
    arm D names tale 5 in at most 1 of 5 trials.
  Anything else is a FAIL.

WHAT A PASS WOULD AND WOULD NOT SHOW. That readers with no stake find the
same tale in a text published ten weeks before anyone looked for it. Not
that the reading is right word by word; not that these twenty tales are the
only candidates in the world; and a judge can be led by the moral's words
(the world, Christ) more than by the plot -- arm C is there to show how much
of the answer survives without the order.

    python3 ktsourcejudge.py            score the cached replies; no network
    python3 ktsourcejudge.py --refresh  request the replies that are not cached
"""
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR = os.path.join(ROOT, "work", "rohonc", "outside", "source_judge")
SWAN = os.path.join(ROOT, "data", "ref", "rohonc", "gesta", "swan1905_djvu.txt")
SEED = 20261207
JUDGES = ["x-ai/grok-4.7", "google/gemini-3.1-pro-preview"]
TRIALS = 5
TALE = 5
FORCED = [75, 9]
BLOCK = ["154v", "155r", "155v", "156r", "156v", "157r", "157v", "158r", "158v"]
CONTROL = ["099v", "100r", "100v", "101r", "101v", "102r", "102v", "103r", "103v"]
SKIP = {"PAGE", "VOL."}

ASK = """Below is a TEXT, and after it twenty TALES lettered A to T.

The text is a rough summary of a damaged old manuscript passage. It may be garbled, and it may have gaps.

Does the text retell one of the twenty tales? Compare what happens, to whom, and in what order.

Answer on the first line with exactly one letter (A to T), or the word NONE if it retells none of them. Then give one sentence saying why.

TEXT
{text}

TALES
{tales}
"""


def git(tag, path):
    return subprocess.check_output(["git", "show", f"{tag}:{path}"], cwd=ROOT).decode("utf-8")


def paragraphs(md, folios):
    """Book One's paragraphs whose closing tag names one of the folios."""
    out = []
    for para in md.split("\n\n"):
        m = re.search(r"\(([0-9a-z–\-, ]+)\)\s*$", para.strip())
        if m and any(f in m.group(1) for f in folios):
            out.append(re.sub(r"\s*\([0-9a-z–\-, ]+\)\s*$", "", para.strip()))
    return out


def swan_tales():
    t = open(SWAN, "rb").read().decode("utf-8", errors="replace")
    heads = [m for m in re.finditer(r"\n[ \t]*TALE[ \t]+(\S+)[^\n]*\n", t) if m.group(1) not in SKIP]
    if len(heads) != 181:
        raise SystemExit(f"ktsourcejudge: {len(heads)} tale headings in Swan, expected 181")
    end = t.find("\nNOTES", heads[-1].end())
    cut = [m.start() for m in heads] + [end if end > 0 else len(t)]
    out = {}
    for i, m in enumerate(heads):
        body = t[m.end():cut[i + 1]]
        keep = []
        for ln in body.split("\n"):
            s = ln.strip()
            if not s:
                keep.append("")
                continue
            letters = re.sub(r"[^A-Za-z]", "", s)
            if not letters or letters.isupper() or re.fullmatch(r"[\divxlc .\[\]]+", s):
                continue                      # titles, running heads, page numbers
            keep.append(re.sub(r"\s+", " ", s))
        out[i + 1] = re.sub(r"\n{2,}", "\n\n", "\n".join(keep)).strip()
    return out


def build():
    """Everything a trial needs, written once and then only read."""
    os.makedirs(DIR, exist_ok=True)
    path = os.path.join(DIR, "inputs.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    T = swan_tales()
    rng = random.Random(SEED)
    rest = [k for k in sorted(T) if k not in [TALE] + FORCED]
    picked = sorted([TALE] + FORCED + rng.sample(rest, 17))
    book1 = git("v1.0.0", "work/rohonc/translation/reading.md")
    a = paragraphs(book1, BLOCK)
    d = paragraphs(book1, CONTROL)
    eng = json.loads(git("v1.21.0", "work/rohonc/translation/english.json"))
    b = [eng[f]["english"] for f in BLOCK]
    sents = [s.strip() for s in re.split(r"(?<=[.!?”\]])\s+", " ".join(a)) if s.strip()]
    random.Random(SEED + 1).shuffle(sents)
    inp = {"tales": {str(k): T[k] for k in picked},
           "arms": {"A": "\n\n".join(a), "B": "\n\n".join(b), "C": " ".join(sents), "D": "\n\n".join(d)}}
    json.dump(inp, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return inp


def trial(inp, arm, n):
    """The prompt of one trial and the letter tale 5 carries in it."""
    keys = sorted(inp["tales"], key=int)
    rng = random.Random(f"{SEED}-{arm}-{n}")
    rng.shuffle(keys)
    letters = "ABCDEFGHIJKLMNOPQRST"
    tales = "\n\n".join(f"TALE {letters[i]}\n{inp['tales'][k]}" for i, k in enumerate(keys))
    return ASK.format(text=inp["arms"][arm], tales=tales), letters[keys.index(str(TALE))], \
        {letters[i]: int(k) for i, k in enumerate(keys)}


def answer(reply):
    m = re.search(r"\b(NONE|[A-T])\b", reply.strip().split("\n")[0].upper().replace("TALE ", ""))
    return m.group(1) if m else "?"


def main(argv):
    inp = build()
    jobs = [(j, arm, n) for j in JUDGES for arm in "ABCD" for n in range(TRIALS)]

    def cache(j, arm, n):
        return os.path.join(DIR, f"{j.split('/')[-1]}_{arm}_{n}.json")

    if "--refresh" in argv:
        import ktor

        def fetch(job):
            j, arm, n = job
            p = cache(j, arm, n)
            if os.path.exists(p):
                return 0.0
            prompt, want, key = trial(inp, arm, n)
            txt, usage = ktor.ask(j, prompt, temperature=0, extra={"max_tokens": 6000})
            json.dump({"judge": j, "arm": arm, "trial": n, "tale5_letter": want, "key": key,
                       "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                       "reply": txt, "usage": usage}, open(p, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            return float(usage.get("cost") or 0)
        with ThreadPoolExecutor(6) as ex:
            spent = sum(ex.map(fetch, jobs))
        print(f"(requested; this call spent ${spent:.2f})", file=sys.stderr)

    print("TEST 20: A BLIND READER, TWENTY TALES, FOLIOS 154v-158v")
    print(f"  tales shown: {', '.join(sorted(inp['tales'], key=int))}  (tale {TALE} is the candidate)")
    print(f"  judges: {', '.join(j.split('/')[-1] for j in JUDGES)}; {TRIALS} trials an arm; chance 1 in 20\n")
    name = {"A": "A  first edition, 22 Sept (BAR)", "B": "B  close English, 6 Dec",
            "C": "C  arm A, sentences shuffled", "D": "D  control: other folios (BAR)"}
    hits, missing = {}, 0
    for j in JUDGES:
        print(f"  {j.split('/')[-1]}")
        for arm in "ABCD":
            got = []
            for n in range(TRIALS):
                p = cache(j, arm, n)
                if not os.path.exists(p):
                    missing += 1
                    got.append("-")
                    continue
                r = json.load(open(p, encoding="utf-8"))
                a = answer(r["reply"])
                got.append("5" if a == r["tale5_letter"] else "none" if a == "NONE"
                           else "?" if a == "?" else str(r["key"][a]))
            hits[(j, arm)] = got.count("5")
            print(f"    {name[arm]:34s} tale 5 in {got.count('5')} of {TRIALS}   answers: {' '.join(got)}")
        print()
    if missing:
        print(f"  {missing} replies not cached; run with --refresh")
        return 2
    ok = all(hits[(j, "A")] >= 4 and hits[(j, "D")] <= 1 for j in JUDGES)
    print(f"  BAR: both judges name tale {TALE} in >= 4 of 5 on arm A and <= 1 of 5 on arm D"
          f"  ->  {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
