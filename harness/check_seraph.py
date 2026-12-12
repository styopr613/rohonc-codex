"""The Codex Seraphinianus page must agree with the saved runs it is built from.

The bar is ZERO mismatches, declared here before the first run.

    python3 check_seraph.py          # fast: the gate
    python3 check_seraph.py --full   # also reruns ktseraph.py and ktthree.py and requires the saved files back, digit for digit

Three things are checked.

  1. Every number in the page's prose (ktseraph_copy.json) stands in the fact sheet
     built from the saved runs, and no banned word is in it.
  2. The page assembles: every piece of copy the layout places is present, every
     chart has its data, and the verdicts the prose reports are the saved ones.
  3. With --full: both programs reproduce their saved output. This needs Marco
     Ponzi's file in data/ref/seraphinianus/, which is his and is not in the
     repository, so it is not part of the fast gate.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
BAD = []


def main(argv):
    import ktseraphcopy
    import ktseraphpage
    copy = json.load(open(ktseraphcopy.OUT, encoding="utf-8"))
    if not ktseraphcopy.check(copy, ktseraphcopy.fact_sheet()):
        BAD.append("the copy has a number or a word the fact sheet does not allow")
    body, head, title, desc = ktseraphpage.page()
    for need in ('id="cs-twice"', 'id="cs-cross"', 'id="cs-map"', 'id="cs-keep"', 'id="cs-local"', 'id="cs-fail"', 'id="cs-data"'):
        if need not in body:
            BAD.append(f"the page is missing {need}")
    if not title.startswith("Codex Seraphinianus"):
        BAD.append("the title does not begin with the book's name")
    if len(desc) > 160:
        BAD.append(f"the description is {len(desc)} characters, over 160")
    T = json.load(open(ktseraphpage.THREE, encoding="utf-8"))
    S = json.load(open(ktseraphpage.SERAPH, encoding="utf-8"))
    want = {"twice_rohonc": "HELD DOWN", "twice_voynich": "PILED UP", "twice_seraph": "PILED UP",
            "cross_rohonc": "CARRIES OVER", "cross_seraph": "STARTS FRESH", "order_usable": False}
    for k, v in want.items():
        if T["verdict"].get(k) != v:
            BAD.append(f"the prose reports {k} = {v}; the saved run says {T['verdict'].get(k)}")
    if S["verdict"].get("edge") != "NOT CALLED" or S["verdict"].get("edge_local") != "ORDER MATTERS":
        BAD.append("the saved letter-link verdicts are not the ones the prose reports")
    if "--full" in argv:
        import ktseraph
        import ktthree
        for mod, path in ((ktseraph, ktseraph.OUT), (ktthree, ktthree.OUT)):
            os.chdir(HERE)
            new = json.dumps(mod.build(), ensure_ascii=False, indent=1, sort_keys=True)
            if new != open(path, encoding="utf-8").read():
                BAD.append(f"{os.path.basename(path)} does not reproduce: rerun {mod.__name__}.py and look at the diff")
    for b in BAD:
        print("  FAIL", b)
    print("check_seraph: " + ("FAIL" if BAD else "the page agrees with the saved runs"))
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
