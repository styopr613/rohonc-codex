"""ktlazarus.py -- an outside check that arrived after publication: Kiraly and Tokai's own translation of 088v-090v.

    python3 ktlazarus.py            # asks the judges (cached), writes ../work/rohonc/lazarus_check.json
    python3 ktlazarus.py --show     # prints the saved result

WHAT HAPPENED

This edition's reading of folios 088v to 090v (the rich man and Lazarus) was public, with a DOI, in its first release
(git tag v1.0.0). After that, Kiraly and Tokai published "The grammar of the Rohonc Codex" (Cryptologia, 2026), which
prints their own interlinear translation of the same five folios (pp. 35-41). Two readings of the same pages, the
second made by the people who deciphered the script and published after the first. This program compares them.

WHAT IS COMPARED

    OURS    the line-by-line English of rohonc_translation.md AS IT STOOD AT v1.0.0, read out of git, so nothing
            corrected since can leak in. (Five readings on these folios were corrected from their paper on
            2026-12-10; those corrections are NOT in what is compared.)
    THEIRS  their running translation, typed from the paper and cut at their own line numbers
            (data/ref/rohonc/kt_grammar_lazarus.json). It is their text: it is used here and not published.

The owner's point, 2026-12-12: matching line by line is the small part. What tells is the SENSE: two readings that
tell the same story, event for event, when the same reading laid against any other text matches nothing.

Both readings rest on Kiraly and Tokai's dictionary, and both sets of readers knew the passage retells Luke 16. So
agreement on what the Gospel says proves little. The telling part is test S3: the places where the codex DEPARTS from
the Gospel. A reading copied from the Bible would not have them; a wrong reading would not have the same ones.

THE JUDGES are two outside models from different labs. Neither is told which reading is whose.

THE BARS -- written on 2026-12-12 before the first call. They do not move.

  S1  WHICH TEXT IS IT. Each judge is shown our reading and five unlabelled passages in a fixed shuffled order: their
      translation, another Gospel parable (the prodigal son), the opening of the Odyssey's ninth book, the opening of
      Kafka's Metamorphosis, and a passage of Josephus. PASS: both judges pick their translation.

  S2  THE SAME STORY, EVENT FOR EVENT. One judge lists the events of their translation in order, without seeing ours.
      Both judges then look for each event in our reading. The same list is looked for in the three control texts,
      and the prodigal son's events are looked for in our reading.
      SAME STORY: both judges find at least 70% of the events in our reading (found whole or in part), at least 50%
      found whole, no more than 10% of the found events out of order, and no control above 10%.
      Anything else: NOT SHOWN. A near miss is a miss.

  S3  THE CODEX'S OWN DETAILS. One judge lists what their translation says that Luke 16:19-31 (King James) does not
      say or says differently. Both judges then look for each in our reading. Reported WITHOUT a bar: nobody has
      measured this before, so there is nothing honest to set one from.

  L   LINE BY LINE. Each judge marks each of the 54 lines MATCH (the same thing in other words), PARTIAL (the same
      people doing the same thing, with a part missing, unread or different) or DIFFERS. Where the judges disagree the
      harsher mark stands. Reported without a bar.

Every reply is cached under data/ref/rohonc/lazarus_judges/ (not in the repository: the replies quote their text),
so a rerun costs nothing and gives the same file.
"""
import hashlib
import json
import os
import random
import re
import subprocess
import sys

import ktor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REF = os.path.join(ROOT, "data", "ref", "rohonc")
THEIRS = os.path.join(REF, "kt_grammar_lazarus.json")
CACHE = os.path.join(REF, "lazarus_judges")
OUT = os.path.join(ROOT, "work", "rohonc", "lazarus_check.json")
TAG = "v1.0.0"
FOLIOS = [("088v", 13), ("089r", 12), ("089v", 12), ("090r", 11), ("090v", 6)]
# The first judge was to be deepseek-v4-pro. Its first three calls cost two cents each in thinking and the third was cut
# off unfinished, before any result had been read, so the plain model is used instead. Changed for cost, not for an answer.
J1 = ("deepseek/deepseek-v3.2", {"reasoning": {"enabled": False}, "max_tokens": 6000})
J2 = ("openai/gpt-6.1-sol", {"reasoning": {"effort": "low"}, "max_tokens": 6000})
SEED = 20261212
ORDER = {"MATCH": 0, "PARTIAL": 1, "DIFFERS": 2}


def ours():
    """{folio: {line: english}} from the first release."""
    t = subprocess.check_output(["git", "-C", ROOT, "show", f"{TAG}:work/rohonc/translation/rohonc_translation.md"]).decode("utf-8")
    out = {}
    for fol, n in FOLIOS:
        m = re.search(r"^## " + fol + r"\b.*?\n(.*?)(?=^## |\Z)", t, re.S | re.M)
        rows = re.findall(r"\*\*(\d+)\*\*\s+(.*?)\n`", m.group(1), re.S)
        out[fol] = {int(k): " ".join(v.split()) for k, v in rows if int(k) <= n}
        assert len(out[fol]) == n, (fol, len(out[fol]))
    return out


def kjv(ch, a, b):
    t = open(os.path.join(REF, "bible_kjv_verses.txt"), encoding="utf-8", errors="replace").read()
    luke = t[t.rfind("The Gospel According to Saint Luke"):]
    luke = luke[:luke.find("The Gospel According to Saint John")]
    end = luke.find(f"\n{ch}:{b + 1} ")
    if end < 0:                                   # the passage runs to the end of its chapter
        end = luke.find(f"\n{ch + 1}:1 ")
    s = luke[luke.find(f"\n{ch}:{a} "):end]
    return " ".join(re.sub(r"\b\d+:\d+ ", "", s).split())


def opening(path, start, words=400, nth=1):
    """`words` words of a file, from the nth place `start` stands."""
    t = open(path, encoding="utf-8", errors="replace").read()
    i = -1
    for _ in range(nth):
        i = t.find(start, i + 1)
        assert i >= 0, (path, start)
    return " ".join(t[i:].split()[:words])


def controls():
    return {"prodigal": kjv(15, 11, 32),
            "odyssey": opening("/opt/odyssey/butler_full.txt", "And Ulysses answered, \u201cKing Alcinous"),   # Butler, book nine
            "kafka": opening("/opt/publish-app/samples/metamorphosis.txt", "One morning,"),
            "josephus": opening(os.path.join(REF, "josephus_wars.txt"), "1. At the same time that Antiochus")}


def ask(judge, prompt, tag):
    """One cached call. Returns parsed JSON."""
    model, extra = judge
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha256((model + "\n" + prompt).encode("utf-8")).hexdigest()[:16]
    f = os.path.join(CACHE, f"{tag}_{model.split('/')[0]}_{key}.json")
    if os.path.isfile(f):
        reply = json.load(open(f, encoding="utf-8"))["reply"]
    else:
        reply, usage = ktor.ask(model, prompt, temperature=0, extra=extra)
        json.dump({"model": model, "prompt": prompt, "reply": reply, "usage": usage}, open(f, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"   asked {model} [{tag}] cost {usage.get('cost')}", flush=True)
    m = re.search(r"(\{.*\}|\[.*\])", reply, re.S)
    if not m:
        raise SystemExit(f"{tag}: no JSON in the reply of {model}:\n{reply[:800]}")
    return json.loads(m.group(1))


RULES = ("You are checking two texts against each other for a study of an undeciphered manuscript. Judge only what the "
         "texts say. Square brackets, [?] and <?> mark places a translator could not read or was unsure of. "
         "Return ONE JSON value and nothing else.\n\n")


def find_events(judge, events, text, tag):
    p = (RULES + "Below is a numbered list of EVENTS and then a TEXT. For each event say whether the TEXT tells it: "
         "\"WHOLE\" (the same event, even in other words), \"PART\" (the event is there but a part of it is missing, "
         "unread or different) or \"NO\". For WHOLE and PART give the label of the line where it stands (the labels look "
         "like 088v09), or null if the text has no labels.\n"
         "Return a JSON array with one object per event, in order: {\"n\": <event number>, \"found\": \"WHOLE|PART|NO\", \"at\": <label or null>}.\n\n"
         "EVENTS\n" + "\n".join(f"{i + 1}. {e}" for i, e in enumerate(events)) + "\n\nTEXT\n" + text)
    r = ask(judge, p, tag)
    assert len(r) == len(events), (tag, len(r), len(events))
    return [{"found": x["found"].upper(), "at": x.get("at")} for x in r]


def tally(rows):
    n = len(rows)
    whole = sum(r["found"] == "WHOLE" for r in rows)
    part = sum(r["found"] == "PART" for r in rows)
    at = [r["at"] for r in rows if r["found"] in ("WHOLE", "PART") and r.get("at")]
    inv = sum(1 for a, b in zip(at, at[1:]) if b < a)
    return {"n": n, "whole": whole, "part": part, "found_pct": round(100 * (whole + part) / n, 1),
            "whole_pct": round(100 * whole / n, 1), "out_of_order": inv,
            "out_of_order_pct": round(100 * inv / max(1, len(at)), 1)}


def build():
    O = ours()
    K = json.load(open(THEIRS, encoding="utf-8"))
    C = controls()
    ours_lab = "\n".join(f"{f}{n:02d}  {O[f][n]}" for f, k in FOLIOS for n in range(1, k + 1))
    theirs_run = " ".join(K["lines"][f][str(n)] for f, k in FOLIOS for n in range(1, k + 1))
    out = {"_about": {"ours": f"rohonc_translation.md at git tag {TAG}", "theirs": K["source"],
                      "judges": [J1[0], J2[0]], "lines": sum(k for _, k in FOLIOS)}}

    # ---- S1 which text is it
    cands = [("theirs", theirs_run)] + [(k, C[k]) for k in ("prodigal", "odyssey", "kafka", "josephus")]
    random.Random(SEED).shuffle(cands)
    p = (RULES + "READING is an attempt to translate five pages of an undeciphered manuscript. One of the five PASSAGES "
         "below is another translation of the same pages. Which one? Return {\"pick\": <passage number>, \"sure\": <0 to 100>}.\n\n"
         "READING\n" + ours_lab + "\n\n" + "\n\n".join(f"PASSAGE {i + 1}\n{t}" for i, (_, t) in enumerate(cands)))
    s1 = {}
    for j in (J1, J2):
        r = ask(j, p, "s1")
        s1[j[0]] = {"picked": cands[int(r["pick"]) - 1][0], "sure": r.get("sure")}
    out["s1"] = {"order_shown": [k for k, _ in cands], "judges": s1, "verdict": "PASS" if all(v["picked"] == "theirs" for v in s1.values()) else "FAIL"}

    # ---- S2 the same story, event for event
    def events_of(text, tag):
        p = (RULES + "List the events of this story in the order they are told, one short plain clause each, naming who "
             "does what. Between 20 and 30 events. Do not skip small details. Return a JSON array of strings.\n\nSTORY\n" + text)
        return ask(J1, p, tag)
    ev = events_of(theirs_run, "events_theirs")
    evp = events_of(C["prodigal"], "events_prodigal")
    s2 = {"events": len(ev), "ours": {}, "controls": {}}
    rows = {}
    for j in (J1, J2):
        rows[j[0]] = find_events(j, ev, ours_lab, "s2_ours")
        s2["ours"][j[0]] = tally(rows[j[0]])
    for k in ("prodigal", "odyssey", "kafka"):
        s2["controls"][k] = tally(find_events(J1, ev, C[k], "s2_" + k))
    s2["controls"]["prodigal_events_in_ours"] = tally(find_events(J1, evp, ours_lab, "s2_reverse"))
    ok = (all(t["found_pct"] >= 70 and t["whole_pct"] >= 50 and t["out_of_order_pct"] <= 10 for t in s2["ours"].values())
          and all(t["found_pct"] <= 10 for t in s2["controls"].values()))
    s2["verdict"] = "SAME STORY" if ok else "NOT SHOWN"
    s2["list"] = [{"event": e, **{m.split("/")[0]: rows[m][i]["found"] for m in rows}, "at": rows[J2[0]][i]["at"] or rows[J1[0]][i]["at"]}
                  for i, e in enumerate(ev)]
    out["s2"] = s2

    # ---- S3 the codex's own details
    p = (RULES + "TRANSLATION is a translation of a manuscript passage that retells the Gospel story in GOSPEL. List every "
         "detail the TRANSLATION states that the GOSPEL does not state, or states differently: added events, added people, "
         "changed wording of substance. Ignore the places marked <?>. One short plain clause each, at most 25. "
         "Return a JSON array of strings.\n\nTRANSLATION\n" + theirs_run + "\n\nGOSPEL (Luke 16:19-31, King James)\n" + kjv(16, 19, 31))
    det = ask(J2, p, "details")
    s3 = {"details": len(det), "ours": {}}
    drows = {}
    for j in (J1, J2):
        drows[j[0]] = find_events(j, det, ours_lab, "s3_ours")
        s3["ours"][j[0]] = tally(drows[j[0]])
    s3["list"] = [{"detail": e, **{m.split("/")[0]: drows[m][i]["found"] for m in drows}, "at": drows[J2[0]][i]["at"] or drows[J1[0]][i]["at"]}
                  for i, e in enumerate(det)]
    out["s3"] = s3

    # ---- L line by line
    pairs = "\n".join(f"{f}{n:02d}\n  A: {O[f][n]}\n  B: {K['lines'][f][str(n)]}" for f, k in FOLIOS for n in range(1, k + 1))
    p = (RULES + "Two translations, A and B, of the same 54 manuscript lines. English word order can push a word onto the "
         "next line; allow for that by reading the neighbouring lines. Mark each line: \"MATCH\" (A and B say the same thing "
         "in other words), \"PARTIAL\" (the same people doing the same thing, but a part is missing, unread or different) or "
         "\"DIFFERS\" (a different sense, or one of them is mostly unread).\n"
         "Return a JSON array of 54 objects in order: {\"line\": \"088v01\", \"mark\": \"MATCH|PARTIAL|DIFFERS\"}.\n\n" + pairs)
    marks = {}
    for j in (J1, J2):
        r = ask(j, p, "lines")
        assert len(r) == 54, (j[0], len(r))
        marks[j[0]] = {x["line"]: x["mark"].upper() for x in r}
    lines = []
    for f, k in FOLIOS:
        for n in range(1, k + 1):
            lab = f"{f}{n:02d}"
            ms = [marks[j[0]][lab] for j in (J1, J2)]
            lines.append({"line": lab, "ours": O[f][n], "page": K["pages"][f][str(n)],
                          "marks": dict(zip(("deepseek", "openai"), ms)), "mark": max(ms, key=lambda m: ORDER[m])})
    cnt = lambda key: {m: sum(1 for x in lines if (x["marks"][key] if key != "final" else x["mark"]) == m) for m in ORDER}
    out["lines"] = {"n": len(lines), "deepseek": cnt("deepseek"), "openai": cnt("openai"), "final": cnt("final"), "rows": lines}
    return out


def show(d):
    print("S1 which text:", d["s1"]["verdict"], d["s1"]["judges"])
    s2 = d["s2"]
    print("S2 same story:", s2["verdict"], "|", s2["events"], "events")
    for k, t in s2["ours"].items(): print("     ours, judged by", k, t)
    for k, t in s2["controls"].items(): print("     control", k, t)
    s3 = d["s3"]
    print("S3 the codex's own details:", s3["details"])
    for k, t in s3["ours"].items(): print("     ours, judged by", k, t)
    for x in s3["list"]: print("       ", x["deepseek"], x["openai"], "|", x["detail"][:110], "|", x["at"])
    L = d["lines"]
    print("L  lines:", L["n"], "| deepseek", L["deepseek"], "| openai", L["openai"], "| harsher of the two", L["final"])


def main(argv):
    if "--show" in argv:
        show(json.load(open(OUT, encoding="utf-8"))); return 0
    d = build()
    open(OUT, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True))
    show(d)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
