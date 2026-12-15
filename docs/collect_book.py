"""Copy the built book into the documentation (docs/_extra) and render its cover.

Usage::

    python docs/collect_book.py

after the book has been built (``latexmk -xelatex main.tex`` in ``book/``,
``python book/epub/make_epub.py``, ``python book/web/make_web.py``). The documentation
serves the files next to its pages:

============================== ==========================================
built file                     served as
============================== ==========================================
``book/main.pdf``              ``cocross-book.pdf``
``book/_build_epub/*.epub``    ``cocross-book.epub``
``book/_build_web/site/``      ``book/`` (the web edition)
``book/cover/cover.pdf``       ``_static/book-cover.png`` (first page)
============================== ==========================================

Missing files are skipped; ``docs/conf.py`` calls :func:`collect` at the start of every
build, so the documentation picks up whatever part of the book exists.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
BOOK = HERE.parent / "book"
EXTRA = HERE / "_extra"
STATIC = HERE / "_static"


def _newer(src: pathlib.Path, dst: pathlib.Path) -> bool:
    return src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime)


def _is_this_book(pdf: pathlib.Path) -> bool:
    """False for a cover or book that still carries the template of another package."""
    try:
        text = subprocess.run(["pdftotext", "-l", "2", str(pdf), "-"], capture_output=True, text=True,
                              timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return True
    return "hingekit" not in text.lower() and "hinging" not in text.lower()


def collect(verbose: bool = True) -> list[str]:
    """Copy what exists of the built book into docs/_extra; return what was copied."""
    done: list[str] = []
    pdf = BOOK / "main.pdf"
    if _newer(pdf, EXTRA / "cocross-book.pdf") and _is_this_book(pdf):
        EXTRA.mkdir(exist_ok=True)
        shutil.copy2(pdf, EXTRA / "cocross-book.pdf")
        done.append("cocross-book.pdf")
    epubs = sorted((BOOK / "_build_epub").glob("*.epub"), key=lambda p: p.stat().st_mtime)
    if epubs and "hingekit" not in epubs[-1].name and _newer(epubs[-1], EXTRA / "cocross-book.epub"):
        EXTRA.mkdir(exist_ok=True)
        shutil.copy2(epubs[-1], EXTRA / "cocross-book.epub")
        done.append("cocross-book.epub")
    site = BOOK / "_build_web" / "site"
    if (site / "index.html").exists() and _newer(site / "index.html", EXTRA / "book" / "index.html"):
        shutil.rmtree(EXTRA / "book", ignore_errors=True)
        shutil.copytree(site, EXTRA / "book")
        done.append("book/ (web edition)")
    cover = BOOK / "cover" / "cover.pdf"
    png = STATIC / "book-cover.png"
    if _newer(cover, png) and _is_this_book(cover) and shutil.which("pdftoppm"):
        stem = STATIC / "book-cover-render"
        try:
            subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", "1", "-l", "1", "-singlefile", str(cover),
                            str(stem)], check=True, capture_output=True, timeout=120)
            shutil.move(f"{stem}.png", png)
            done.append("_static/book-cover.png")
        except (OSError, subprocess.SubprocessError):
            pass
    if verbose:
        print("book files collected: " + (", ".join(done) if done else "none new"))
    return done


if __name__ == "__main__":
    collect()
