"""ktreverseblind_c.py -- Test 22c: the reverse blind test with the published GRAMMAR as well as the glossary.

Torsten Timm, "A Scribe Who Would Not Write on Request" (2026), section 12, test 1:
"A third party composes a number of short, non-biblical sentences using only the
published glossary and grammar; the decipherers, or anyone applying their method,
read them without knowledge of their content." Tests 22 and 22b used the glossary
only: one sign per English word, in English order, no grammar. Test 22c adds the
grammar on both sides, which is what Timm asked for.

THE GRAMMAR is Király and Tokai, "The grammar of the Rohonc Codex", Cryptologia
(2026), DOI 10.1080/01611194.2026.2693467, its text as extracted from the
publisher's PDF (data/ref/ktgrammar2026/grammar.txt). Its figures, which show the
signs as pictures, do not come through as text; writer and reader lose them alike.

  WRITER  openai/gpt-6.1-sol. Gets the grammar's text; the same headword list as
          Test 22; and, in full, every dictionary entry that marks a grammatical
          function (subject and dative markers, personal pronouns, auxiliaries,
          suffix forms). It writes 20 short everyday non-biblical sentences
          DIRECTLY in the system: each sentence is a list of words, each word a
          list of one or more listed ids written together as one word (so a verb
          or pronoun may carry a personal suffix, as the grammar describes). For
          each sentence it names the grammar rules it applied, by the grammar's
          own section headings, and gives its English.
  CODER   this program, no model. Each word becomes its ids' sign codes run
          together; words are separated, as in Test 22.
  READER  google/gemini-3.1-pro-preview. Gets ONLY the 20 coded sentences, the
          dictionary entries for every sign that occurs in them (and for every
          sign a word could be split into), and the same grammar text.
  JUDGE   x-ai/grok-4.7, the same judge, prompt and 0-3 scale as Test 22.

CONTROL, the same as Test 22: every reading is also judged against a different
sentence's original (a fixed derangement, seed 2213).

PROTOCOL, enforced before anything is sent to the reader (three tries, then NOT RUN):
  20 sentences; each word's ids on the list; 4 to 9 words a sentence; at least one
  named grammar rule a sentence; at least one grammar-marking entry or one
  multi-sign word a sentence (so the grammar is in the signs, not only claimed).

THE BAR, the same as Test 22, declared before the first run (2026-12-13), not to be moved:
  PASS if at least 12 of the 20 readings score 2 or 3 against their own sentence,
  AND the mean on real pairs is at least 1.0 above the mean on control pairs,
  AND no more than 2 of the 20 control pairs score 2 or 3. FAIL otherwise.

    python3 ktreverseblind_c.py            # writes work/rohonc/reverseblind_c/
    python3 ktreverseblind_c.py --score    # re-prints the verdict from the saved run
"""
import json
import os
import re
import sys

import corpus
import ktor
import ktreverseblind as R

N = R.N
OUT = os.path.join(os.path.dirname(corpus.DATA), "work", "rohonc", "reverseblind_c")
GRAMMAR = os.path.join(corpus.DATA, "ref", "ktgrammar2026", "grammar.txt")
WRITER, READER, JUDGE = R.WRITER, R.READER, R.JUDGE
GRAM_MARK = re.compile(r"<(marker|personal pronoun|auxiliary|suffix|copula)|suffix form|as suffix|\(suffixed\)", re.I)


def grammar_text():
    t = open(GRAMMAR, encoding="utf-8").read()
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n{3,}", "\n\n", t)


def grammar_entries():
    """{code: full entry text} for entries that mark a grammatical function."""
    full = R.all_entries()
    return {c: e for c, e in full.items() if GRAM_MARK.search(e)}


def lexicon():
    """Test 22's headword list, plus every grammar-marking entry, each with an id."""
    lex = list(R.lexicon())
    have = {c for _, _, c in lex}
    g = grammar_entries()
    for c in sorted(g):
        if c not in have:
            m = re.match(r"<[0-9a-f]+>\s*(.{0,60})", g[c])
            lex.append((f"g{len(lex) + 1}", "(grammar) " + (m.group(1) if m else ""), c))
    return lex


def write_prompt(lex, gram, gents):
    listing = "\n".join(f"{i}  <{c}>  {w}" for i, w, c in lex)
    gdict = "\n".join(f"<{c}> {e}" for c, e in sorted(gents.items()))
    return f"""You will write in the reconstructed language of the Rohonc Codex, using ONLY its published grammar and glossary.

Write {N} short everyday sentences of ordinary life -- trade, weather, family, work, travel, food. None may come from
the Bible, the liturgy or any religious story, and none may name a biblical person or place.

Compose each sentence DIRECTLY in the system, following the grammar below: its word order, its markers, its
personal suffixes, its auxiliaries and its negation, wherever the grammar says they are used. A sentence is a list
of 4 to 9 WORDS. A word is a list of one or more ids from the list, written together as one word: use more than one
id in a word only where the grammar describes such a combination (for example a verb or pronoun carrying a personal
suffix, or a suffix form). Every sentence must use at least one grammatical device from the grammar, and must
carry it in the signs (a grammar-marking entry, or a word of more than one id).

Return JSON only: a list of {N} objects, each
{{"english": "the sentence in English",
  "words": [["w12"], ["w40", "g700"], ...],
  "rules": ["the grammar's own section heading for each rule you applied", ...]}}

THE GRAMMAR (Király and Tokai, Cryptologia 2026; its figures are not included):
{gram}

GRAMMAR-MARKING DICTIONARY ENTRIES, in full:
{gdict}

THE LIST (id  <sign code>  headword):
{listing}
"""


def check(sents, ids, gcodes):
    errs = []
    if len(sents) != N:
        errs.append(f"You returned {len(sents)} sentences; exactly {N} are required.")
    for k, s in enumerate(sents):
        ws = s.get("words", [])
        if not 4 <= len(ws) <= 9:
            errs.append(f"Sentence {k + 1} has {len(ws)} words; it must have 4 to 9.")
        bad = [i for w in ws for i in (w if isinstance(w, list) else [w]) if i not in ids]
        if bad:
            errs.append(f"Sentence {k + 1} uses ids not on the list: {bad}.")
        if not s.get("rules"):
            errs.append(f"Sentence {k + 1} names no grammar rule.")
        if not bad and not any(len(w) > 1 if isinstance(w, list) else False for w in ws) and \
                not any(ids[i][1] in gcodes for w in ws for i in (w if isinstance(w, list) else [w])):
            errs.append(f"Sentence {k + 1} carries no grammar in its signs: use a grammar-marking entry or a word of more than one id.")
    return errs


def coded(s, ids):
    return ["".join(ids[i][1] for i in (w if isinstance(w, list) else [w])) for w in s["words"]]


def read_prompt(seqs, entries, gram):
    blocks = "\n".join(f"S{k + 1}: " + " ".join(f"<{c}>" for c in s) for k, s in enumerate(seqs))
    dic = "\n".join(f"<{c}> {entries[c]}" for c in sorted(entries))
    return f"""Below are {N} short sentences written in the script of the Rohonc Codex, each a sequence of words in reading
order, each word given as its sign code. A word may be one dictionary sign or several written together (for example
with a personal suffix), as the grammar below describes. They are short everyday sentences from no particular source.
Below them are the published grammar of the script and the published dictionary entry for every sign that occurs.
Read each sentence. Return JSON only: a list of {N} objects {{"id": "S1", "reading": "your English sentence"}}.

SENTENCES:
{blocks}

THE GRAMMAR (Király and Tokai, Cryptologia 2026; its figures are not included):
{gram}

DICTIONARY ENTRIES:
{dic}
"""


def verdict(rec):
    out = R.verdict(rec).split("\n")
    out[0] = "Test 22c -- the reverse blind test with the published grammar as well as the glossary (Timm 2026, test 1)"
    return "\n".join(out)


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    if "--score" in argv:
        print(verdict(json.load(open(os.path.join(OUT, "scored.json"), encoding="utf-8"))))
        return 0
    lex = lexicon()
    ids = {i: (w, c) for i, w, c in lex}
    gram = grammar_text()
    gents = grammar_entries()
    p0 = write_prompt(lex, gram, gents)
    p, tries, cost = p0, [], 0.0
    for attempt in range(3):
        reply, u = ktor.ask(WRITER, p, temperature=0.7, extra={"reasoning": {"effort": "medium"}, "max_tokens": 16000})
        cost += u.get("cost") or 0
        tries.append(reply)
        try:
            sents = R._json(reply)
        except Exception:
            sents = []
        errs = check(sents, ids, set(gents))
        if not errs:
            break
        p = p0 + "\n\nYOUR LAST REPLY BROKE THE RULES. Fix these and return all " + str(N) + " sentences again:\n" + "\n".join(errs)
    json.dump({"model": WRITER, "replies": tries, "cost": cost}, open(os.path.join(OUT, "writer.json"), "w"), ensure_ascii=False, indent=1)
    if errs:
        raise SystemExit("writer broke the protocol three times; NOT RUN:\n" + "\n".join(errs))
    seqs = [coded(s, ids) for s in sents]
    used = {ids[i][1] for s in sents for w in s["words"] for i in (w if isinstance(w, list) else [w])}
    full = R.all_entries()
    entries = {c: full[c] for c in used | {w for s in seqs for w in s} if c in full}
    p, reply, u2 = None, None, None
    p = read_prompt(seqs, entries, gram)
    reply, u2 = ktor.ask(READER, p, temperature=0, extra={"reasoning": {"effort": "high"}, "max_tokens": 30000})
    cost += u2.get("cost") or 0
    saved = p.replace(gram, "[THE GRAMMAR'S TEXT WAS HERE: Király and Tokai, Cryptologia 2026, DOI 10.1080/01611194.2026.2693467; "
                            "not reproduced: copyright.]")   # the paper's text must not go into the public repo
    json.dump({"model": READER, "prompt": saved, "reply": reply, "usage": u2}, open(os.path.join(OUT, "reader.json"), "w"), ensure_ascii=False, indent=1)
    readings = {r["id"]: r["reading"] for r in R._json(reply)}
    perm = R.derangement(len(sents), R.SEED)
    rec = []
    for k, s in enumerate(sents):
        rd = readings.get(f"S{k + 1}", "")
        real, u3 = R.judge(s["english"], rd)
        ctl, u4 = R.judge(sents[perm[k]]["english"], rd)
        cost += (u3.get("cost") or 0) + (u4.get("cost") or 0)
        rec.append({"english": s["english"], "words": [[ids[i][0] for i in (w if isinstance(w, list) else [w])] for w in s["words"]],
                    "rules": s.get("rules", []), "signs": seqs[k], "reading": rd, "real": real, "control": ctl,
                    "control_against": perm[k] + 1})
    json.dump(rec, open(os.path.join(OUT, "scored.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(verdict(rec))
    print(f"\ncost ${cost:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
