"""ktreverseblind.py -- Test 22: the reverse blind test. Can the dictionary carry a
message nobody has seen?

Torsten Timm, "A Scribe Who Would Not Write on Request" (2026), section 12,
test 1: "A third party composes a number of short, non-biblical sentences using
only the published glossary and grammar; the decipherers, or anyone applying
their method, read them without knowledge of their content. A system that
carries information should return the content." This is his test, run here with
three outside models in three separate roles. None sees another's prompt.

  WRITER  openai/gpt-6.1-sol. Given a list of Király and Tokai's dictionary
          headwords (no proper names), it writes 20 short everyday sentences that
          are not from the Bible, five to nine headwords each, and returns for
          each the English and the ordered list of headwords it used.
  CODER   this program, no model. Each headword becomes its sign code, in the
          writer's order, one sign per word. Nothing else is written: no grammar
          marks, because the dictionary's grammar marks almost nothing.
  READER  google/gemini-3.1-pro-preview. Given ONLY the 20 sign sequences and,
          for every sign in them, Király and Tokai's whole dictionary entry (all
          senses, their examples), it writes what each sequence says. It is told
          the sentences are short everyday sentences in no particular source, and
          nothing else.
  JUDGE   x-ai/grok-4.7. Shown one original and one reading at a time, it scores
          meaning recovered: 0 nothing, 1 some words but not the meaning, 2 the
          main meaning with errors, 3 the same meaning.

CONTROL. Every reading is also judged against a DIFFERENT sentence's original
(a fixed derangement, seed 2213). That measures how generous the judge is.

THE BAR, declared before the first run (2026-12-13), not to be moved:
  PASS if at least 12 of the 20 readings score 2 or 3 against their own
  sentence, AND the mean score on real pairs is at least 1.0 above the mean on
  control pairs, AND no more than 2 of the 20 control pairs score 2 or 3.
  FAIL otherwise. A near miss is a miss.

Two things this test leans in the dictionary's favour, stated in advance: each
word is one sign written separately (the codex often joins them), and the writer
may only use words the dictionary has. And one against: a reader of the codex
would know its language's habits; this reader has only the dictionary.

CORRECTION, 2026-12-13, after the first run, which broke its own protocol and is kept as a protocol failure in
work/rohonc/reverseblind/run1-protocol-failure/ (it printed PASS, 15 of 20). Two faults, both in the dictionary's
favour: (1) the writer returned 3 to 5 headwords a sentence, not 5 to 9, and nothing checked; (2) entries_for() kept
only the FIRST dictionary entry for a code, so the reader never saw the second entry of 4 signs (080 "and"/"eleven",
ae1, 520382, 520ae0520). Now: the writer's reply is checked (exactly 20 sentences, 5 to 9 listed headwords each, every
id on the list) and sent back with the errors, up to three tries; the reader sees EVERY entry for each code; a sentence
the reader leaves out scores 0. The bar is not touched.

TEST 22b, THE HARDER VERSION, declared 2026-12-13 before its first run, at the owner's request and on the outside
referee's (Kimi K3) proposal. Same writer, same rules for the writer, same judge, same control, SAME BAR as above.
Two things change, both against the dictionary:
  (1) each sentence reaches the reader as ONE unbroken stream of glyphs: the signs' glyph codes run together with
      no mark where one word ends and the next begins (the glyphs themselves are separated, as a reader of the
      manuscript can see them). The reader must find the words.
  (2) the reader gets the WHOLE dictionary, every entry, not only the entries for the signs used.
Writer and judge are run fresh: 22b does not reuse 22a's sentences. Output: work/rohonc/reverseblind_b/.

    python3 ktreverseblind.py --hard     # Test 22b
    python3 ktreverseblind.py            # runs all three roles, writes work/rohonc/reverseblind/
    python3 ktreverseblind.py --score    # re-prints the verdict from the saved replies
"""
import json
import os
import random
import re
import sys

import corpus
import ktor

SEED = 2213
N = 20
DICT = os.path.join(corpus.DATA, "rohonc", "kt", "dict_en.json")
OUT = os.path.join(os.path.dirname(corpus.DATA), "work", "rohonc", "reverseblind")
HARD = "--hard" in sys.argv
if HARD:
    OUT = OUT + "_b"
WRITER, READER, JUDGE = "openai/gpt-6.1-sol", "google/gemini-3.1-pro-preview", "x-ai/grok-4.7"


def hx(s):
    return "".join("%03x" % (ord(c) - 0xE000) for c in s if 0xE000 <= ord(c) <= 0xEFFF)


def entry_text(v):
    return "".join(("<" + hx(x["text"]) + ">") if x.get("style") == "rohonc" else x.get("text", "") for x in v["entry"])


def lexicon():
    """[(id, headword, code)] -- one-word or two-word headwords, no proper names, one row per code."""
    d = json.load(open(DICT, encoding="utf-8"))
    out, seen = [], set()
    for v in d:
        code = hx(v.get("code", ""))
        if not code or len(code) % 3 or code in seen:
            continue
        lem = [x["text"].strip() for x in v["entry"] if x.get("style") == "lemma"]
        if not lem:
            continue
        w = lem[0].strip(" ,")
        if len(w.split()) > 2 or not re.fullmatch(r"[a-z' ,()-]+", w):
            continue
        seen.add(code)
        out.append((f"w{len(out) + 1}", w, code))
    return out


def entries_for(codes):
    """Every dictionary entry for each code, joined; the first version kept only the first (see CORRECTION)."""
    d = json.load(open(DICT, encoding="utf-8"))
    by = {}
    for v in d:
        c = hx(v.get("code", ""))
        if c in codes:
            e = re.sub(r"\s+", " ", entry_text(v)).strip()
            by[c] = (by[c] + "  ||  SECOND ENTRY FOR THE SAME SIGN: " + e) if c in by else e
    return by


def _json(reply):
    m = re.search(r"[\[{].*[\]}]", reply, re.S)
    return json.loads(m.group(0))


def write(lex):
    listing = "\n".join(f"{i}  {w}" for i, w, _ in lex)
    prompt = f"""Write {N} short everyday sentences of ordinary life -- trade, weather, family, work, travel, food.
None may come from the Bible, the liturgy or any religious story, and none may name a biblical person or place.
Each sentence must be built from 5 to 9 words chosen ONLY from the list below (you may add small English function
words like "the", "a", "of" in your English, but every content word must be one of the listed headwords).
Return JSON only: a list of {N} objects, each {{"english": "...", "ids": ["w12", "w40", ...]}} giving the listed
words in the order they appear in the sentence.

LIST (id  headword):
{listing}
"""
    return prompt


def all_entries():
    d = json.load(open(DICT, encoding="utf-8"))
    by = {}
    for v in d:
        c = hx(v.get("code", ""))
        if c:
            e = re.sub(r"\s+", " ", entry_text(v)).strip()
            by[c] = (by[c] + "  ||  SECOND ENTRY FOR THE SAME SIGN: " + e) if c in by else e
    return by


def stream(seq):
    """22b: the glyphs of all the sentence's signs, in order, with no word boundary marked."""
    g = [c[i:i + 3] for c in seq for i in range(0, len(c), 3)]
    return "<" + ".".join(g) + ">"


def read(seqs, entries):
    if HARD:
        blocks = "\n".join(f"S{k + 1}: " + stream(s) for k, s in enumerate(seqs))
        dic = "\n".join(f"<{c}> {entries[c]}" for c in sorted(entries))
        prompt = f"""Below are {N} short sentences written in the script of the Rohonc Codex. Each is given as ONE stream of
glyph codes (three hex characters a glyph, separated by dots) in reading order. Word boundaries are NOT marked: a
dictionary sign is usually several glyphs long, and you must find where each word starts and ends. They are short
everyday sentences from no particular source. Below them is the whole published dictionary of the script: every sign,
written as its glyph codes run together, with all its senses.
Read each sentence. Return JSON only: a list of {N} objects {{"id": "S1", "reading": "your English sentence"}}.

SENTENCES:
{blocks}

THE WHOLE DICTIONARY:
{dic}
"""
        reply, usage = ktor.ask(READER, prompt, temperature=0, extra={"reasoning": {"effort": "high"}, "max_tokens": 30000})
        return prompt, reply, usage
    blocks = "\n".join(f"S{k + 1}: " + " ".join(f"<{c}>" for c in s) for k, s in enumerate(seqs))
    dic = "\n".join(f"<{c}> {entries[c]}" for c in sorted(entries))
    prompt = f"""Below are {N} short sentences written in the script of the Rohonc Codex, each given as a sequence of
sign codes in reading order, one sign per word. They are short everyday sentences from no particular source.
Below them is the published dictionary entry for every sign that occurs, with all its senses.
Read each sentence. Return JSON only: a list of {N} objects {{"id": "S1", "reading": "your English sentence"}}.

SENTENCES:
{blocks}

DICTIONARY ENTRIES:
{dic}
"""
    reply, usage = ktor.ask(READER, prompt, temperature=0, extra={"reasoning": {"effort": "medium"}, "max_tokens": 12000})
    return prompt, reply, usage


def judge(orig, reading):
    prompt = f"""An original sentence and someone's attempt to read it back from a coded form are below.
Score how much of the original MEANING the reading recovers:
0 = nothing; 1 = some words right but not the meaning; 2 = the main meaning, with errors; 3 = the same meaning.
Return JSON only: {{"score": n, "why": "one short sentence"}}.

ORIGINAL: {orig}
READING: {reading}
"""
    for attempt in range(3):   # a cut-off reply is asked again; the question does not change
        reply, usage = ktor.ask(JUDGE, prompt, temperature=0, extra={"reasoning": {"effort": "low", "exclude": True}, "max_tokens": 3000})
        try:
            return _json(reply), usage
        except Exception:
            continue
    raise SystemExit("judge gave no readable score three times for: " + orig)


def derangement(n, seed):
    rng = random.Random(seed)
    while True:
        p = list(range(n))
        rng.shuffle(p)
        if all(i != p[i] for i in range(n)):
            return p


def verdict(rec):
    real = [r["real"]["score"] for r in rec]
    ctl = [r["control"]["score"] for r in rec]
    good = sum(s >= 2 for s in real)
    cgood = sum(s >= 2 for s in ctl)
    mr, mc = sum(real) / len(real), sum(ctl) / len(ctl)
    ok = good >= 12 and mr - mc >= 1.0 and cgood <= 2
    lines = [("Test 22b -- the reverse blind test, harder: unbroken glyph stream, whole dictionary" if HARD else
              "Test 22 -- the reverse blind test (Timm 2026, test 1)"),
             f"sentences                       {len(rec)}",
             f"real pairs scoring 2 or 3       {good} of {len(rec)}   (bar: at least 12)",
             f"mean score, real pairs          {mr:.2f}",
             f"mean score, control pairs       {mc:.2f}   margin {mr - mc:+.2f}   (bar: at least +1.00)",
             f"control pairs scoring 2 or 3    {cgood} of {len(rec)}   (bar: at most 2)",
             f"VERDICT                         {'PASS' if ok else 'FAIL'}", "",
             "Each sentence: original | reading | real score | control score"]
    for r in rec:
        lines.append(f"  {r['english']} | {r['reading']} | {r['real']['score']} | {r['control']['score']}")
    return "\n".join(lines)


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    if "--score" in argv:
        print(verdict(json.load(open(os.path.join(OUT, "scored.json"), encoding="utf-8"))))
        return 0
    lex = lexicon()
    ids = {i: (w, c) for i, w, c in lex}
    if "--resume" in argv:   # reuse the saved writer and reader replies; only the judging is redone
        W = json.load(open(os.path.join(OUT, "writer.json"), encoding="utf-8"))
        sents = _json(W["replies"][-1])
        seqs = [[ids[i][1] for i in s["ids"]] for s in sents]
        Rd = json.load(open(os.path.join(OUT, "reader.json"), encoding="utf-8"))
        readings = {r["id"]: r["reading"] for r in _json(Rd["reply"])}
        perm = derangement(len(sents), SEED)
        rec, cost = [], (W["usage"].get("cost") or 0) + (Rd["usage"].get("cost") or 0)
        for k, s in enumerate(sents):
            rd = readings.get(f"S{k + 1}", "")
            real, u3 = judge(s["english"], rd)
            ctl, u4 = judge(sents[perm[k]]["english"], rd)
            cost += (u3.get("cost") or 0) + (u4.get("cost") or 0)
            rec.append({"english": s["english"], "words": [ids[i][0] for i in s["ids"]], "signs": seqs[k],
                        "reading": rd, "real": real, "control": ctl, "control_against": perm[k] + 1})
        json.dump(rec, open(os.path.join(OUT, "scored.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(verdict(rec))
        print(f"\ncost ${cost:.4f} (writer and reader from the saved run)")
        return 0
    p0 = write(lex)
    p, tries, u1 = p0, [], {"cost": 0}
    for attempt in range(3):
        reply, u = ktor.ask(WRITER, p, temperature=0.7, extra={"reasoning": {"effort": "low"}, "max_tokens": 9000})
        u1["cost"] += u.get("cost") or 0
        tries.append(reply)
        try:
            sents = _json(reply)
        except Exception:
            sents = []
        errs = []
        if len(sents) != N:
            errs.append(f"You returned {len(sents)} sentences; exactly {N} are required.")
        for k, s in enumerate(sents):
            n_ids = len(s.get("ids", []))
            if not 5 <= n_ids <= 9:
                errs.append(f"Sentence {k + 1} uses {n_ids} listed headwords; it must use 5 to 9.")
            bad = [i for i in s.get("ids", []) if i not in ids]
            if bad:
                errs.append(f"Sentence {k + 1} uses ids not on the list: {bad}.")
        if not errs:
            break
        p = p0 + "\n\nYOUR LAST REPLY BROKE THE RULES. Fix these and return all " + str(N) + " sentences again:\n" + "\n".join(errs)
    json.dump({"model": WRITER, "prompt": p0, "replies": tries, "usage": u1}, open(os.path.join(OUT, "writer.json"), "w"), ensure_ascii=False, indent=1)
    if errs:
        raise SystemExit("writer broke the protocol three times; NOT RUN:\n" + "\n".join(errs))
    seqs = [[ids[i][1] for i in s["ids"]] for s in sents]
    entries = all_entries() if HARD else entries_for({c for s in seqs for c in s})
    p, reply, u2 = read(seqs, entries)
    json.dump({"model": READER, "prompt": p, "reply": reply, "usage": u2}, open(os.path.join(OUT, "reader.json"), "w"), ensure_ascii=False, indent=1)
    readings = {r["id"]: r["reading"] for r in _json(reply)}
    perm = derangement(len(sents), SEED)
    rec, cost = [], (u1.get("cost") or 0) + (u2.get("cost") or 0)
    for k, s in enumerate(sents):
        rd = readings.get(f"S{k + 1}", "")
        real, u3 = judge(s["english"], rd)
        ctl, u4 = judge(sents[perm[k]]["english"], rd)
        cost += (u3.get("cost") or 0) + (u4.get("cost") or 0)
        rec.append({"english": s["english"], "words": [ids[i][0] for i in s["ids"]], "signs": seqs[k],
                    "reading": rd, "real": real, "control": ctl, "control_against": perm[k] + 1})
    json.dump(rec, open(os.path.join(OUT, "scored.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(verdict(rec))
    print(f"\ncost ${cost:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
