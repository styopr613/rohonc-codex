#!/opt/publish-app/venv/bin/python
"""Build and deploy every public Rohonc book artifact.

The public reader and the two download buttons use three separate paths. This
command rebuilds from the saved shelf design, validates the EPUB, and replaces
all three only after their candidates have been built successfully.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, "/opt/publish-app")
import gen  # noqa: E402

EPUBCHECK = "/opt/publish-app/tools/epubcheck/epubcheck.jar"
READER_EPUB = Path("/var/www/oona13/read/books/rohonc-codex.epub")
DOWNLOAD_EPUB = Path("/var/www/oona13/rohonc/book/the-rohonc-codex.epub")
# THE REPOSITORY CARRIES THE BOOK TOO, and nothing wrote it. It was published once by
# hand and then sat at whatever build that was while the site and the reader moved on:
# on 2026-09-22 it was five formatting fixes behind the two live copies, and the only
# way to notice was to compare hashes. A copy nothing updates is a copy that is wrong.
REPO_EPUB = Path("/home/ubuntu/voynich/book/the-rohonc-codex.epub")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def deploy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file():
        subprocess.run(
            ["sudo", "cp", str(destination), str(destination) + ".pre-update"],
            check=True,
        )
    staged = Path(str(destination) + ".new")
    subprocess.run(
        ["sudo", "install", "-o", "www-data", "-g", "www-data", "-m", "644",
         str(source), str(staged)],
        check=True,
    )
    subprocess.run(["sudo", "mv", str(staged), str(destination)], check=True)
    source_hash, deployed_hash = digest(source), digest(destination)
    if source_hash != deployed_hash:
        raise SystemExit(f"deployed file does not match validated build: {destination}")
    print(f"published {destination}  sha256 {deployed_hash}")


def print_faults(pdf, pages):
    """What a reader or KDP would refuse in the print file. KDP's inside margin
    is 0.75 in up to 700 pages, which is what the book is set to."""
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                          capture_output=True, text=True, check=True).stdout
    sheets = [[l.strip() for l in p.split("\n") if l.strip()] for p in text.split("\f")]
    out = [] if pages <= 700 else [f"{pages} pages needs a wider inside margin than 0.75 in"]
    if len(sheets) > 3 and not any("version" in l for l in sheets[3]):
        out.append("page 4: the copyright page runs over onto a second page")
    notes = next((i for i, s in enumerate(sheets) if s[:1] == ["Notes"]), len(sheets))
    for i, s in enumerate(sheets):
        if i < 4 and any(re.search(r"\w ?[-\u2010\u00ad]$", l) for l in s) and len(s) < 8:
            out.append(f"page {i + 1}: a title is hyphenated")
        body = s[:-1] if s and re.fullmatch(r"\d+|[ivxlc]+", s[-1]) else s
        if body and re.fullmatch(r"\d{3}[rv]( — .*)?", body[-1]):
            out.append(f"page {i + 1}: folio heading alone at the foot: {body[-1][:40]}")
        if i >= notes and body and re.fullmatch(r"\d{1,3}", body[-1]):
            out.append(f"page {i + 1}: note number alone at the foot: {body[-1]}")
    return out


def publish(shelf):
    shelf = Path(shelf).resolve()
    book_path = shelf / "book.json"
    if not book_path.is_file():
        raise SystemExit(f"no book.json on shelf: {shelf}")
    book = json.loads(book_path.read_text(encoding="utf-8"))
    if book.get("title") != "The Rohonc Codex":
        raise SystemExit(f"refusing to publish a different book: {book.get('title')!r}")

    final_epub = shelf / "the-rohonc-codex.epub"
    candidate_epub = shelf / "the-rohonc-codex.candidate.epub"
    gen.build_epub(book, candidate_epub, shelf)
    subprocess.run(
        ["java", "-jar", EPUBCHECK, str(candidate_epub)],
        check=True,
    )
    os.replace(candidate_epub, final_epub)

    trim_file = shelf / "print.meta"
    trim = trim_file.read_text(encoding="utf-8").strip() if trim_file.is_file() else "6x9"
    if trim not in gen.PRINT_TRIMS:
        trim = "6x9"
    final_pdf = shelf / "print.pdf"
    candidate_pdf = shelf / "print.candidate.pdf"
    pages = gen.build_pdf(
        book, shelf, candidate_pdf, trim, recto=True,
        folio_pos="bottom-center", folio_style="plain", front_folios=True,
    )
    if not pages or not candidate_pdf.is_file():
        raise SystemExit("print PDF build produced no pages")
    faults = print_faults(candidate_pdf, pages)
    if faults:
        raise SystemExit("print PDF refused:\n  " + "\n  ".join(faults))
    os.replace(candidate_pdf, final_pdf)
    trim_file.write_text(trim, encoding="utf-8")

    deploy(final_epub, READER_EPUB)
    deploy(final_epub, DOWNLOAD_EPUB)
    if REPO_EPUB.parent.is_dir():
        deploy(final_epub, REPO_EPUB)
    # The print PDF is NOT served. It is still built, because it is what goes
    # to KDP and the site reads its page count off the shelf copy; it is just
    # not published or linked. The owner's call, 2026-09-22: the EPUB is the
    # edition people read, and a second downloadable of the same book is one
    # more artefact to keep in step with the readings.
    print(f"print PDF {pages} pages at {trim} (shelf only, not published)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shelf", required=True)
    args = ap.parse_args()
    publish(args.shelf)


if __name__ == "__main__":
    main()
