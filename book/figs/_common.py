"""Shared helpers for the per-chapter figure scripts ``book/figs/chNN.py``.

Every chapter script defines functions whose names start with ``fig_``, ``num_`` or
``table_``. ``book/build_figures.py`` imports the script, runs these functions in the order
in which they are defined and stores the numbers each one records with :func:`num` in
``book/figures/numbers/chNN.json``. Figures are written with :func:`save` to
``book/figures/<name>.pdf`` and tables with :func:`save_table` to
``book/figures/<name>.tex``.

Rules for chapter scripts
-------------------------
* Compute with ``cocross``: never re-implement a method of the package here. If the package
  lacks something the book needs, the package is extended, not this file.
* Use the views of ``cocross.viz`` where one fits; draw with matplotlib only what is
  specific to a didactic figure.
* Name figures ``chNN_<topic>``; number keys ``chNN_<topic>_<what>``.
* Use the house style below (Okabe--Ito colours, 8 pt text, no titles inside figures unless
  they label panels; captions belong to LaTeX).
"""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Any

import numpy as np

BOOK = pathlib.Path(__file__).resolve().parents[1]
ROOT = BOOK.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

FIG = BOOK / "figures"
FIG.mkdir(exist_ok=True)
NUMDIR = FIG / "numbers"
NUMDIR.mkdir(exist_ok=True)

# Okabe--Ito colours of the house style (cover/brand.tex)
BLUE, VERM, GREEN, ORANGE, PURPLE, SKY, YELLOW, GRAY, BRAND, INK = (
    "#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7", "#56B4E9", "#F0E442", "#6B7785",
    "#285780", "#1F2A36")
PALETTE = [BLUE, VERM, GREEN, ORANGE, PURPLE, SKY, YELLOW, GRAY]
CMAP = LinearSegmentedColormap.from_list("cx", ["#FFFFFF", "#9CC3E6", BRAND, "#14304A"])
DIV = LinearSegmentedColormap.from_list("cxdiv", [VERM, "#FFFFFF", BLUE])
TEXTWIDTH_IN = 4.98  # width of the text block in inches (book class, 11pt a4: 360 pt)

plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "legend.fontsize": 7, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
    "font.family": "sans-serif", "pdf.fonttype": 42,
})


class _Numbers:
    """The numbers of one chapter, kept in ``figures/numbers/<chapter>.json``."""

    def __init__(self) -> None:
        self.chapter: str | None = None
        self.values: dict[str, Any] = {}

    def open(self, chapter: str) -> None:
        self.chapter = chapter
        path = NUMDIR / f"{chapter}.json"
        self.values = json.loads(path.read_text()) if path.exists() else {}

    def write(self) -> None:
        if self.chapter is None:
            return
        path = NUMDIR / f"{self.chapter}.json"
        path.write_text(json.dumps(self.values, indent=1, sort_keys=True))


NUMBERS = _Numbers()


def num(key: str, value: Any, digits: int = 3) -> Any:
    """Record a number for the text: ``\\cx{key}`` prints it. Returns the stored value.

    Floats are rounded to ``digits`` significant decimals (integral floats become ints);
    booleans become ``true``/``false``; anything else is stored as a string.
    """
    if NUMBERS.chapter is not None and not key.startswith(NUMBERS.chapter):
        raise ValueError(f"number key {key!r} must start with {NUMBERS.chapter!r}")
    if isinstance(value, (bool, np.bool_)):
        v: Any = str(bool(value)).lower()
    elif isinstance(value, (int, np.integer)):
        v = int(value)
    elif isinstance(value, (float, np.floating)):
        f = float(value)
        v = int(round(f)) if abs(f - round(f)) < 1e-9 and abs(f) < 1e12 else round(f, digits)
    else:
        v = str(value)
    NUMBERS.values[key] = v
    return v


def save(fig: Any, name: str) -> None:
    """Save a matplotlib figure as ``figures/<name>.pdf`` and close it."""
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


def save_table(name: str, tex: str) -> None:
    """Write a generated LaTeX table body to ``figures/<name>.tex``."""
    (FIG / f"{name}.tex").write_text(tex, encoding="utf-8")


def latex_table(rows: list[list[Any]], header: list[str], align: str | None = None,
                fmt: str = "{:.3g}") -> str:
    """A small booktabs tabular from rows of values (numbers formatted with ``fmt``)."""
    def cell(x: Any) -> str:
        if isinstance(x, (float, np.floating)):
            return fmt.format(float(x))
        return str(x).replace("_", r"\_").replace("&", r"\&").replace("%", r"\%")
    align = align or "l" + "r" * (len(header) - 1)
    lines = [rf"\begin{{tabular}}{{{align}}}", r"\toprule", " & ".join(header) + r" \\", r"\midrule"]
    lines += [" & ".join(cell(x) for x in r) + r" \\" for r in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def width(fraction: float = 1.0, height_ratio: float = 0.6) -> tuple[float, float]:
    """Figure size for a given fraction of the text width."""
    w = TEXTWIDTH_IN * fraction
    return (w, w * height_ratio)
