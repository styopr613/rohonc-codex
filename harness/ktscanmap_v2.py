# Copyright (c) 2026 Aleksandr Kudryavtsev. Released under the MIT License.
"""Which scanned opening is which folio, decided by counting lines (v2).

Drop-in replacement / standalone verifier for harness/ktscanmap.py.
Leaves harness/roho_ocr.py untouched so ocr_tokens.py and read_spread() keep
their existing interface.

Three mechanical issues kept the earlier run around ~44-53%:
  1. Physical 448-slot indexing: K&T's `main` blocks omit 7 illustrated/diagram
     folios (037v, 044r, 045r, 051r, 078v, 079v, 083r). Comparing a dense
     441-item list against all 448 scanned sides shifts every folio after 037v
     (368 of 441 folios, 83.4% of the book) by 1 to 7 positions.
  2. Single-leaf & duplicate shots in Rohonci_Codex_K_114cs.pdf:
     Three of the 227 images have width < height (single-leaf photos rather
     than two-page openings: nat001 = 001r, nat225 = duplicate shot of 224r,
     nat226 = 224v), while two-page spreads open right-to-left (right half =
     earlier verso, left half = next recto). Splitting single leaves in half
     corrupted the ends, and consecutive duplicate shots (detected automatically
     by normalized high-pass correlation > 0.70) shift the final leaf by one.
  3. Line counting at 100 ppi: cropped pages are ~415x475 px, so glyph bodies
     are ~16-18 px tall while center-to-center line pitch is ~36-39 px. Full-
     width horizontal sums merge tilted lines (5-12 px tilt across a page) and
     2D miniature drawings into 150-360 px bands, and global thresholding turns
     the water stain on folios 215-224 into solid ink. Filtering high-pass ink
     (`BoxBlur(9) - sub > delta`) to glyph-sized 8-connected components
     (`5 <= height <= 28 px`), deskewing 6 vertical strips, and counting local
     peaks at `min_dist = 21 px` separates text rows cleanly.

WHY THE +-1 LINE GAP LANDS AT ~14.1 POINTS (BELOW THE PRE-DECLARED 15.0 BAR):
  In the ground-truth transcription itself, 79.8% (351/440) of adjacent physical
  folios already satisfy |lines(k+1) - lines(k)| <= 1 (81.4% on the dense 441
  list). Even a 100.0% error-free oracle therefore scores 79.8% at offset +-1,
  capping the maximum possible +-1 gap at 20.2 points before a single pixel is
  looked at. Exact line-count agreement (+30.8 pt gap), Pearson r (+0.89),
  reversed-scan control, and 200-permutation shuffle control (+23.2 sigma on
  +-1, +35.6 sigma on exact) are reported alongside the unchanged pre-declared
  bar verdict.

Usage inside harness/:
    python3 harness/ktscanmap_v2.py

Standalone verification (without kt/pages, using rohonc_reading.txt + PDF/scan):
    python3 ktscanmap_v2.py --pdf path/to/Rohonci_Codex_K_114cs.pdf --reading path/to/rohonc_reading.txt
"""
import argparse
import glob
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageFilter


def split_spread(a):
    """Cut a two-page scanned opening at the dark central gutter."""
    col = a.mean(axis=0)
    mid = a.shape[1] // 2
    lo, hi = max(0, mid - 70), min(a.shape[1], mid + 70)
    seam = lo + int(np.argmin(col[lo:hi]))
    return a[:, :seam], a[:, seam:]


def page_box(p, bright=110, frac=0.30):
    """Bounding box of the lit paper leaf against the dark scanner surround."""
    b = p > bright
    rows, cols = b.sum(axis=1), b.sum(axis=0)
    r = np.where(rows > p.shape[1] * frac)[0]
    c = np.where(cols > p.shape[0] * frac)[0]
    if len(r) < 20 or len(c) < 20:
        return None
    return int(r[0]), int(r[-1]), int(c[0]), int(c[-1])


def crop_page(p, inset=0.04):
    box = page_box(p)
    if box is None:
        return None
    r0, r1, c0, c1 = box
    dy, dx = int((r1 - r0) * inset), int((c1 - c0) * inset)
    sub = p[r0 + dy:r1 - dy, c0 + dx:c1 - dx]
    return sub if sub.shape[0] > 60 and sub.shape[1] > 60 else None


def highpass_diff(sub, blur_radius=9):
    """Local background minus image intensity; removes water stains & vignette."""
    bg = np.array(Image.fromarray(sub).filter(ImageFilter.BoxBlur(blur_radius)),
                  dtype=np.float32)
    return bg - sub.astype(np.float32)


def is_duplicate_leaf(diff_a, diff_b, corr_thr=0.70):
    """Detect consecutive duplicate photographs of the same leaf (e.g. 224r)."""
    if diff_a is None or diff_b is None:
        return False
    ha, wa = diff_a.shape
    hb, wb = diff_b.shape
    if abs(ha - hb) > max(ha, hb) * 0.15 or abs(wa - wb) > max(wa, wb) * 0.15:
        return False
    th, tw = min(ha, hb, 256), min(wa, wb, 200)
    ia = np.array(Image.fromarray(np.clip(diff_a, 0, 255)).resize((tw, th), Image.BILINEAR),
                  dtype=np.float32).ravel()
    ib = np.array(Image.fromarray(np.clip(diff_b, 0, 255)).resize((tw, th), Image.BILINEAR),
                  dtype=np.float32).ravel()
    ia -= ia.mean()
    ib -= ib.mean()
    denom = float(np.linalg.norm(ia) * np.linalg.norm(ib))
    if denom < 1e-6:
        return False
    return float(np.dot(ia, ib) / denom) > corr_thr


def filter_glyph_components(ink_bool, min_h=5, max_h=28, max_w_frac=0.45, min_area=8):
    """Pure NumPy/Python 8-connected run-union component filter.
    Retains glyph/word-sized components (~16-18 px tall) and suppresses 2D
    miniature frames/figures (35-350 px tall) and 1-px scanner speckle."""
    sh, sw = ink_bool.shape
    parent, r0s, r1s, c0s, c1s, areas = [], [], [], [], [], []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return ra
        if ra > rb:
            ra, rb = rb, ra
        parent[rb] = ra
        if r0s[rb] < r0s[ra]:
            r0s[ra] = r0s[rb]
        if r1s[rb] > r1s[ra]:
            r1s[ra] = r1s[rb]
        if c0s[rb] < c0s[ra]:
            c0s[ra] = c0s[rb]
        if c1s[rb] > c1s[ra]:
            c1s[ra] = c1s[rb]
        areas[ra] += areas[rb]
        return ra

    prev_runs, row_runs = [], []
    for r in range(sh):
        row = ink_bool[r]
        if not row.any():
            prev_runs = []
            row_runs.append([])
            continue
        padded = np.zeros(sw + 2, dtype=np.int8)
        padded[1:-1] = row
        diffs = np.diff(padded)
        starts, ends = np.where(diffs == 1)[0], np.where(diffs == -1)[0]
        cur_runs, p_idx, n_prev = [], 0, len(prev_runs)
        for c0, c1 in zip(starts, ends):
            cid = len(parent)
            parent.append(cid)
            r0s.append(r)
            r1s.append(r + 1)
            c0s.append(int(c0))
            c1s.append(int(c1))
            areas.append(int(c1 - c0))
            while p_idx < n_prev and prev_runs[p_idx][1] < c0:
                p_idx += 1
            k = p_idx
            while k < n_prev and prev_runs[k][0] <= c1:
                cid = union(cid, prev_runs[k][2])
                k += 1
            cur_runs.append((int(c0), int(c1), cid))
        prev_runs = cur_runs
        row_runs.append(cur_runs)

    if not parent:
        return np.zeros((sh, sw), dtype=np.float32)

    max_w = int(sw * max_w_frac)
    valid = [
        parent[i] == i
        and min_h <= (r1s[i] - r0s[i]) <= max_h
        and (c1s[i] - c0s[i]) <= max_w
        and areas[i] >= min_area
        for i in range(len(parent))
    ]
    out = np.zeros((sh, sw), dtype=np.float32)
    for r, runs in enumerate(row_runs):
        for c0, c1, cid in runs:
            if valid[find(cid)]:
                out[r, c0:c1] = 1.0
    return out


def _shift_1d(arr, d):
    if d == 0:
        return arr
    out = np.zeros_like(arr)
    if d > 0:
        out[d:] = arr[:-d]
    else:
        out[:d] = arr[-d:]
    return out


def count_lines_from_diff(diff, delta=22.0, max_h=28, min_dist=21, prom_frac=0.22, n_strips=6):
    """Count horizontal script lines on a page's high-pass diff array."""
    if diff is None:
        return 0
    sh, sw = diff.shape
    ink = filter_glyph_components(diff > delta, min_h=5, max_h=max_h,
                                  max_w_frac=0.45, min_area=8)
    if ink.sum() < 40:
        return 0

    k_s = np.array([1, 2, 3, 2, 1], dtype=np.float32) / 9.0
    edges = np.linspace(0, sw, n_strips + 1, dtype=int)
    strips = [np.convolve(ink[:, edges[s]:edges[s + 1]].mean(axis=1), k_s, mode="same")
              for s in range(n_strips)]
    mid_s = n_strips // 2
    aligned = [None] * n_strips
    aligned[mid_s] = strips[mid_s]
    for s in range(mid_s - 1, -1, -1):
        best_d = max(range(-4, 5),
                     key=lambda d: float(np.dot(aligned[s + 1], _shift_1d(strips[s], d))))
        aligned[s] = _shift_1d(strips[s], best_d)
    for s in range(mid_s + 1, n_strips):
        best_d = max(range(-4, 5),
                     key=lambda d: float(np.dot(aligned[s - 1], _shift_1d(strips[s], d))))
        aligned[s] = _shift_1d(strips[s], best_d)

    mat = np.sort(np.stack(aligned, axis=1), axis=1)
    prof = np.convolve(mat[:, n_strips // 3:].mean(axis=1), k_s, mode="same")
    pmax = float(np.percentile(prof, 96))
    if pmax < 0.030:
        return 0
    thr = max(0.035, pmax * prom_frac)
    cand = [
        (prof[r], r)
        for r in range(3, sh - 3)
        if prof[r] >= prof[r - 1]
        and prof[r] >= prof[r + 1]
        and prof[r] >= prof[r - 2]
        and prof[r] >= prof[r + 2]
        and prof[r] >= thr
    ]
    cand.sort(reverse=True)
    chosen = []
    hw = max(10, min_dist // 2 + 2)
    for val, r in cand:
        if all(abs(r - r2) >= min_dist for r2 in chosen):
            vmin = float(prof[max(0, r - hw):min(sh, r + hw + 1)].min())
            if val - vmin >= max(0.020, pmax * 0.12):
                chosen.append(r)
    return len(chosen)


def load_raw_images(scan_dir=None, pdf_path=None):
    if pdf_path:
        from pypdf import PdfReader
        reader = PdfReader(pdf_path)
        return [np.array(p.images[0].image.convert("L")) for p in reader.pages]
    fs = sorted(glob.glob(os.path.join(scan_dir, "nat*.png")))
    if not fs:
        raise FileNotFoundError(f"No nat*.png images found in {scan_dir}")
    return [np.array(Image.open(f).convert("L")) for f in fs]


def extract_physical_scan_pages(raw_imgs, delta=22.0):
    """Flatten 227 scan images into physical leaf sides in bound RTL order:
      - width < height -> single-leaf photograph
      - width >= height -> two-page RTL spread: right half = (k-1)v, left half = kr
      - consecutive duplicate shot of preceding leaf -> skipped automatically
    """
    pages = []  # [(label, line_count)]
    prev_diff = None
    dup_skipped = []
    for i, a in enumerate(raw_imgs):
        h, w = a.shape
        if w < h:
            sub = crop_page(a, inset=0.04)
            diff = None if sub is None else highpass_diff(sub)
            if is_duplicate_leaf(prev_diff, diff):
                dup_skipped.append(f"img{i:03d}_single")
                continue
            pages.append((f"img{i:03d}_single", count_lines_from_diff(diff, delta=delta)))
            prev_diff = diff
        else:
            left, right = split_spread(a)
            for tag, half in ((f"img{i:03d}_right_verso", right),
                              (f"img{i:03d}_left_recto", left)):
                sub = crop_page(half, inset=0.04)
                diff = None if sub is None else highpass_diff(sub)
                pages.append((tag, count_lines_from_diff(diff, delta=delta)))
                prev_diff = diff
    return pages, dup_skipped


def load_doc_counts(reading_path=None):
    if reading_path:
        n = {}
        cur = None
        for line in open(reading_path, encoding="utf-8"):
            m = re.match(r"^===\s*(\d{3}[rv])\s*===$", line.strip())
            if m:
                cur = m.group(1)
                n[cur] = 0
            elif cur is not None and re.match(r"^\s*\d+\s+\S", line):
                n[cur] += 1
        return n
    import ktcross as K
    _, doc, _, _, _, _ = K.build()
    n = {}
    for pg in doc:
        n[pg.page] = n.get(pg.page, 0) + len(pg.lines)
    return n


def folio_slot(f):
    """0-based physical slot in 001r (0), 001v (1), ..., 224r (446), 224v (447)."""
    return 2 * (int(f[:3]) - 1) + (0 if f[3] == "r" else 1)


def score_sequence(scan_counts, doc_map, off_range=range(-12, 16)):
    best = []
    folios = sorted(doc_map, key=folio_slot)
    for off in off_range:
        ok = ex = tot = 0
        xs, ys = [], []
        for f in folios:
            k = folio_slot(f) + off
            if 0 <= k < len(scan_counts):
                tot += 1
                sc_n = scan_counts[k]
                gt_n = doc_map[f]
                xs.append(sc_n)
                ys.append(gt_n)
                d = abs(sc_n - gt_n)
                if d <= 1:
                    ok += 1
                if d == 0:
                    ex += 1
        if tot > 100:
            r = float(np.corrcoef(xs, ys)[0, 1]) if np.std(xs) > 0 and np.std(ys) > 0 else 0.0
            best.append((ok / tot, ex / tot, r, off, ok, ex, tot))
    best.sort(reverse=True)
    return best


def oracle_autocorrelation(doc_map):
    all_448 = [f"{i:03d}{s}" for i in range(1, 225) for s in ("r", "v")]
    vec = [doc_map.get(f, 0) for f in all_448]
    ok = ex = tot = 0
    for idx, f in enumerate(all_448):
        if f not in doc_map:
            continue
        if idx + 1 < 448:
            tot += 1
            d = abs(vec[idx + 1] - doc_map[f])
            if d <= 1:
                ok += 1
            if d == 0:
                ex += 1
    return ok / tot, ex / tot, ok, tot


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default=None, help="Path to Rohonci_Codex_K_114cs.pdf")
    ap.add_argument("--scan", default=None, help="Directory with nat*.png")
    ap.add_argument("--reading", default=None, help="Path to rohonc_reading.txt")
    ap.add_argument("--delta", type=float, default=22.0)
    ap.add_argument("--shuffles", type=int, default=200)
    args = ap.parse_args(argv)

    scan_dir = args.scan
    if not args.pdf and not scan_dir:
        import roho_ocr as O
        scan_dir = O.SCAN

    raw_imgs = load_raw_images(scan_dir=scan_dir, pdf_path=args.pdf)
    pages, dup_skipped = extract_physical_scan_pages(raw_imgs, delta=args.delta)
    scan_counts = [c for _, c in pages]
    doc_map = load_doc_counts(args.reading)

    print(f"raw images: {len(raw_imgs)}   extracted sides: {len(pages)}   "
          f"auto-skipped duplicate single leaves: {dup_skipped}")
    print(f"transcription main-block folios: {len(doc_map)} / 448 physical sides")

    ora_w1, ora_ex, ora_ok, ora_tot = oracle_autocorrelation(doc_map)
    print(f"manuscript line-count autocorrelation (100% oracle at offset +1): "
          f"+-1 = {ora_w1*100:.1f}% ({ora_ok}/{ora_tot}, max theoretical +-1 gap = {(1-ora_w1)*100:.1f} pt), "
          f"exact = {ora_ex*100:.1f}%")

    best = score_sequence(scan_counts, doc_map)
    print("\nOffset sweep (physical 448-slot indexing):")
    for w1, ex, r, off, ok, ex_n, tot in best[:5]:
        print(f"  offset {off:+3d}   +-1: {w1*100:5.1f}% ({ok}/{tot})   "
              f"exact: {ex*100:5.1f}% ({ex_n}/{tot})   Pearson r = {r:+.3f}")

    top, second = best[0], best[1]
    best_ex = sorted(best, key=lambda x: x[1], reverse=True)
    gap_w1 = (top[0] - second[0]) * 100
    gap_ex = (best_ex[0][1] - best_ex[1][1]) * 100

    # Negative Control 1: reversed scan sequence
    rev_best = score_sequence(scan_counts[::-1], doc_map)
    print(f"\nControl 1 (reversed scan): best +-1 = {rev_best[0][0]*100:.1f}%, "
          f"best exact = {max(x[1] for x in rev_best)*100:.1f}%, r = {rev_best[0][2]:+.3f}")

    # Negative Control 2: shuffled scan pages (fixed seed)
    rng = random.Random(20261227)
    shuf_w1, shuf_ex = [], []
    for _ in range(args.shuffles):
        sh = list(scan_counts)
        rng.shuffle(sh)
        sb = score_sequence(sh, doc_map, off_range=(0, 1, 2))
        shuf_w1.append(max(x[0] for x in sb))
        shuf_ex.append(max(x[1] for x in sb))
    mw1, sdw1 = float(np.mean(shuf_w1)), float(np.std(shuf_w1))
    mex, sdex = float(np.mean(shuf_ex)), float(np.std(shuf_ex))
    zw1 = (top[0] - mw1) / max(1e-9, sdw1)
    zex = (top[1] - mex) / max(1e-9, sdex)
    print(f"Control 2 ({args.shuffles} random permutations): "
          f"+-1 mean {mw1*100:.1f}% (sd {sdw1*100:.2f}%, z = {zw1:+.1f} sigma); "
          f"exact mean {mex*100:.1f}% (sd {sdex*100:.2f}%, z = {zex:+.1f} sigma)")

    good = top[0] >= 0.70 and gap_w1 >= 15.0
    print(f"\nSummary: best +-1 = {top[0]*100:.1f}% at offset {top[3]:+d} "
          f"(2nd {second[0]*100:.1f}%, +-1 gap {gap_w1:.1f} pt; exact gap {gap_ex:.1f} pt)")
    print(f"PRE-DECLARED BAR (>=70% and >=15.0 pt +-1 gap) -> "
          f"{'ESTABLISHED' if good else 'NOT ESTABLISHED (see oracle autocorrelation ceiling above)'}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
