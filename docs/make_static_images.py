"""Logo, favicon and banner of the documentation, from the brand sources of the book.

Usage::

    python docs/make_static_images.py

The logo mark (``book/cover/logo.tex``) and the banner (``book/cover/banner.tex`` with its
artwork ``banner_art.tex``) are compiled in a temporary folder with LuaLaTeX and XeLaTeX and
converted with Poppler (``pdftocairo``, ``pdftoppm``):

* ``_static/logo.svg`` (navigation bar) and ``_static/logo.png`` (default gallery thumbnail),
* ``_static/favicon.png`` (64 x 64),
* ``_static/banner.png`` (landing page and README, 2:1).

The cover of the book, ``_static/book-cover.png``, is rendered by ``collect_book.py``.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
COVER = HERE.parent / "book" / "cover"
STATIC = HERE / "_static"


def run(*cmd: str, cwd: pathlib.Path) -> None:
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, timeout=300)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        for name in ("brand.tex", "logo.tex", "banner.tex", "banner_art.tex"):
            shutil.copy(COVER / name, work / name)
        run("lualatex", "-interaction=nonstopmode", "logo.tex", cwd=work)
        run("xelatex", "-interaction=nonstopmode", "banner.tex", cwd=work)
        run("pdftocairo", "-svg", "logo.pdf", str(STATIC / "logo.svg"), cwd=work)
        run("pdftoppm", "-png", "-r", "300", "-singlefile", "logo.pdf", "logo", cwd=work)
        run("pdftoppm", "-png", "-r", "150", "-singlefile", "banner.pdf", "banner", cwd=work)
        logo = Image.open(work / "logo.png").convert("RGBA")
        logo.save(STATIC / "logo.png")
        # favicon: the mark centred on a transparent square
        side = max(logo.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(logo, ((side - logo.width) // 2, (side - logo.height) // 2))
        square.resize((64, 64), Image.LANCZOS).save(STATIC / "favicon.png")
        Image.open(work / "banner.png").convert("RGB").save(STATIC / "banner.png", optimize=True)
    print("logo.svg, logo.png, favicon.png and banner.png written to", STATIC)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"could not build the images (LaTeX and Poppler are needed): {exc}")
