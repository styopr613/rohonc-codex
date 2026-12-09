"""The Voynich page and the documents that quote its figures must agree with the saved run.

The bar is ZERO mismatches, declared here before the first run.

    python3 check_voynich.py          # fast: the gate
    python3 check_voynich.py --full   # also recomputes work/voynich/page.json from the raw files (two minutes)

Three things are checked.

  1. Every number in the page's prose (ktvoynich_copy.json) stands in the fact
     sheet built from work/voynich/page.json, and no banned word is in it.
  2. Every figure RESULTS.md section 4.2.5, CONCLUSION.md, ROHONC.md and the
     two regenerated tables quote from that run is in the run, formatted the
     same way.
  3. The page assembles: every piece of copy the layout places is present.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
BAD = []


def need(doc, text, token, what):
    if token not in text:
        BAD.append(f"{doc}: {what}: {token!r} is not in the document")


def main(argv):
    d = json.load(open(os.path.join(ROOT, "work", "voynich", "page.json"), encoding="utf-8"))
    so = d["second_opinion"]
    E = {r["id"]: r for r in so["edge"]}
    X = {r["id"]: r for r in d["cross"]}
    P = {r["id"]: r for r in d["pen"]}
    L, RH = so["layout"], so["rhyme"]
    n = 0

    # 1. the prose against its fact sheet
    # (the copy-writer and the layout are site builder files and are not in the public repository;
    #  where they are absent, parts 1 and 3 are skipped and said to be)
    try:
        import ktvoynichcopy
    except ModuleNotFoundError:
        ktvoynichcopy = None
        print("  skipped: part 1, the site's copy-writer is not in this copy of the repository")
    if ktvoynichcopy:
        copy = json.load(open(ktvoynichcopy.OUT, encoding="utf-8"))
        if not ktvoynichcopy.check(copy, ktvoynichcopy.fact_sheet()):
            BAD.append("ktvoynich_copy.json: a number or a banned word (see above)")

    # 2. the documents against the run
    flat = lambda p: re.sub(r"\s+", " ", open(os.path.join(ROOT, p), encoding="utf-8").read())
    res, con, roh = flat("RESULTS.md"), flat("CONCLUSION.md"), flat("ROHONC.md")
    for idn in ("IT2a-n", "ZL3b-n", "GC2a-n", "FG2a-n", "it-prose", "la-prose"):
        r = E[idn]
        need("RESULTS.md", res, f"| {r['within']:.4f} | {r['across']:.4f} | {r['z']} | {r['keeps']}% |", idn); n += 1
    r = E["verse-all"]
    need("RESULTS.md", res, f"| {r['within']:.4f} | {r['across']:.4f} | {r['z']} | {r['keeps']}% |", "verse, whole poem"); n += 1
    r = E["verse-cut"]
    need("RESULTS.md", res, f"| {r['within']:.4f} | {r['across']:.4f} | {r['z']} | {r['keeps']}% |", "verse, cut"); n += 1
    need("RESULTS.md", res, f"{r['keeps_lo']}% to {r['keeps_hi']}% kept", "verse range"); n += 1
    for doc, text in (("RESULTS.md", res),):
        need(doc, text, f"{E['RF1b-e']['keeps']}% and {E['VT0e-n']['keeps']}%", "files without paragraph marks")
        need(doc, text, f"{E['IT-merged']['keeps']}% at {E['IT-merged']['z']} sigma", "paragraph marks ignored")
        need(doc, text, f"{P['verse']['across']:.4f} across a break at {P['verse']['z']} sigma", "verse, harness pen test")
        need(doc, text, f"{P['voynich']['across']:.4f} at {P['voynich']['z']}", "manuscript, harness pen test")
        need(doc, text, f"{d['opening']['verse']:.4f}", "verse openings")
        for row in d["strip"]["verse"][:3]:
            need(doc, text, f"{row['value']:.4f}", f"verse strip {row['drop']}")
        need(doc, text, f"+{d['alike']['voynich']['within_z']} sigma", "alike, manuscript")
        need(doc, text, f"−{abs(d['alike']['verse']['within_z'])}", "alike, verse")
        need(doc, text, f"{L['neighbour_r']['voynich']} | −{abs(L['neighbour_r']['verse'])}", "neighbouring line lengths")
        n += 9 + 3
        for c in d["copy"]["rows"]:
            cell = f"{c['rate']:.2f}"
            need(doc, text, f"{cell} | {c['h2']:.2f} | {c['ttr']:.3f} | {c['mi']:.3f} | {c['alike_z']} |".replace("| 0.00 | 1.79", "| 0.00** | **1.79")
                 if c["rate"] else f"**{cell}** | **{c['h2']:.2f}** | **{c['ttr']:.3f}** | **{c['mi']:.3f}** | **{c['alike_z']}** |", f"copy rate {cell}"); n += 1
        for g in d["grille"]["rows"]:
            need(doc, text, f"| {g['rows']:,} | {g['types']:,} | {g['ttr']:.3f} | {g['h2']:.2f} | {g['mi']:.3f} |", f"grille {g['rows']}"); n += 1
    for doc, text in (("RESULTS.md", res), ("CONCLUSION.md", con)):
        need(doc, text, f"{d['page_lengths']['p5']:.0f} to {d['page_lengths']['p95']:.0f}", "line length by page")
        need(doc, text, f"{L['verse_line_chars']['p5']} to {L['verse_line_chars']['p95']}", "verse line length")
        need(doc, text, f"{L['last_line']['voynich_short']}%", "short last lines")
        need(doc, text, f"{L['interrupted']['pct']}%", "interrupted lines")
        need(doc, text, f"{RH['voynich_end'][1]['obs']}%", "rhyme, manuscript")
        need(doc, text, f"{RH['voynich_end'][1]['chance']}%", "rhyme, manuscript shuffled")
        need(doc, text, f"{RH['verse_end'][1]['obs']}%", "rhyme, verse")
        need(doc, text, f"{RH['verse_end'][1]['chance']}%", "rhyme, verse shuffled")
        n += 8
    for doc, text in (("RESULTS.md", res), ("CONCLUSION.md", con), ("ROHONC.md", roh)):
        need(doc, text, f"{X['verse']['n2']['obs']}% against {X['verse']['n2']['chance']}%", "verse, cross-line"); n += 1
    marked = [r["keeps"] for r in so["edge"] if r["kind"] == "voynich" and r["paragraphs_marked"]]
    need("CONCLUSION.md", con, f"{min(marked)}% and {max(marked)}%", "kept, four files")
    need("CONCLUSION.md", con, f"{E['verse-cut']['keeps']}%", "verse kept")
    need("CONCLUSION.md", con, f"{E['verse-cut']['keeps_lo']}% to {E['verse-cut']['keeps_hi']}%", "verse range")
    need("ROHONC.md", roh, f"headroom of {X['verse']['n2']['headroom']}%", "verse headroom")
    n += 4

    # 3. the page assembles
    try:
        import ktvoynichpage
        body, head, title, desc = ktvoynichpage.page()
        for i in ("vy-game", "vy-rule", "vy-grid", "vy-keep", "vy-cross", "vy-pages", "vy-last", "vy-rhyme", "vy-ent",
                  "vy-wall", "vy-copy", "vy-grille", "vy-rank", "vy-strip", "vy-open", "vy-anat"):
            if f'id="{i}"' not in body:
                BAD.append(f"the page has no {i}")
            n += 1
        missing = [p for p, _ in ktvoynichpage.images() if not os.path.exists(p)]
        if missing:
            BAD.append("pictures not fetched (run ktvoynichpics.py): " + ", ".join(os.path.basename(m) for m in missing))
    except ModuleNotFoundError:
        print("  skipped: part 3, the site's layout is not in this copy of the repository")
    except Exception as e:
        BAD.append(f"the page does not assemble: {e!r}")

    if "--full" in argv:
        r = subprocess.run([os.path.join(ROOT, ".venv", "bin", "python"), os.path.join(HERE, "ktvoynich.py"), "--check"],
                           capture_output=True, text=True)
        print(" ", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-300:])
        if r.returncode:
            BAD.append("work/voynich/page.json does not reproduce from the raw files")

    for b in BAD:
        print("  FAIL ", b)
    print(f"{'FAIL' if BAD else 'PASS'}: {len(BAD)} mismatches, of {n} checked; bar was 0")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
