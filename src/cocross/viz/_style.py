"""Colours, themes and small drawing helpers shared by the views (internal).

The default theme uses the Okabe--Ito colours, which stay distinct for the
common forms of colour blindness, and the ink and brand blues of the book.
``theme="pe"`` switches to the colours of the University of Pannonia (dark
blue and turquoise) while keeping the same colour-blind-safe diverging pair.
Nothing here imports matplotlib at module level.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import Any, Iterator

import numpy as np

__all__ = [
    "Theme",
    "DEFAULT",
    "PE",
    "get_theme",
    "pyplot",
    "context",
    "seq_cmap",
    "div_cmap",
    "mix",
    "to_rgb",
    "to_hex",
    "weight_colour",
    "weight_cmap",
    "replace_theme",
    "OPTIONS",
    "MIN_FONT",
]

#: Smallest font size (points) a view writes; labels that would be smaller are hidden.
MIN_FONT = 5.0

#: Global switches of the views (change them with :func:`cocross.viz.show_captions`).
OPTIONS: dict[str, Any] = {"captions": False}


@dataclass(frozen=True)
class Theme:
    """A set of colours used by every view.

    Parameters
    ----------
    name : str
        Name of the theme.
    categorical : tuple of str
        Series colours, assigned in this fixed order.
    ink, muted, grid, paper, surface : str
        Text, secondary text, hairlines, empty blocks and the background.
    brand : str
        Frames, set names and the goal panel.
    accent : str
        Highlights (pinned elements, cell outlines).
    seq : tuple of str
        Sequential ramp from "nothing" to "much" (one hue).
    pos, neg, mid : str
        Poles and neutral midpoint of the diverging (signed) ramp.
    font : tuple of str
        Preferred sans-serif families.
    """

    name: str
    categorical: tuple[str, ...]
    ink: str
    muted: str
    grid: str
    paper: str
    surface: str
    brand: str
    accent: str
    seq: tuple[str, ...]
    pos: str
    neg: str
    mid: str
    font: tuple[str, ...] = field(default=("DejaVu Sans", "Arial", "Helvetica"))

    def colour(self, i: int) -> str:
        """Categorical colour ``i``; beyond the palette the muted grey."""
        return self.categorical[i] if 0 <= i < len(self.categorical) else self.muted


#: Default theme: Okabe--Ito series colours, book ink and brand blue.
DEFAULT = Theme(
    name="default",
    categorical=("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#6B7785"),
    ink="#1F2A36",
    muted="#6B7785",
    grid="#E3E7EB",
    paper="#F4F6F8",
    surface="#FFFFFF",
    brand="#285780",
    accent="#009E73",
    seq=("#FFFFFF", "#C6DBEF", "#6BAED6", "#2171B5", "#14304A"),
    pos="#0072B2",
    neg="#D55E00",
    mid="#F2F2F2",
)

#: University of Pannonia theme: dark blue and turquoise.
PE = Theme(
    name="pe",
    categorical=("#003865", "#00B0B9", "#D55E00", "#E69F00", "#CC79A7", "#009E73", "#6B7785"),
    ink="#1B2633",
    muted="#5F6B78",
    grid="#E1E6EB",
    paper="#F3F6F8",
    surface="#FFFFFF",
    brand="#003865",
    accent="#00B0B9",
    seq=("#FFFFFF", "#C9D7E6", "#6F95BC", "#235A8C", "#002A4D"),
    pos="#003865",
    neg="#D55E00",
    mid="#F2F2F2",
)

_THEMES = {"default": DEFAULT, "pe": PE}


def get_theme(theme: "str | Theme | None" = None) -> Theme:
    """Resolve a theme name (``None``, ``"default"``, ``"pe"``) or pass a Theme through."""
    if theme is None:
        return DEFAULT
    if isinstance(theme, Theme):
        return theme
    key = str(theme).lower()
    if key not in _THEMES:
        raise ValueError(f"unknown theme {theme!r}; use one of {sorted(_THEMES)}")
    return _THEMES[key]


def pyplot() -> Any:
    """Import :mod:`matplotlib.pyplot` with a helpful message when it is missing."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise ImportError("Drawing needs matplotlib. Install it with: pip install cocross[plot]") from exc
    return plt


@contextmanager
def context(theme: Theme) -> Iterator[None]:
    """Matplotlib settings of a theme (fonts, sizes, hairline axes)."""
    plt = pyplot()
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": list(theme.font) + list(plt.rcParams["font.sans-serif"]),
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.titlecolor": theme.ink,
        "axes.labelsize": 9,
        "axes.labelcolor": theme.ink,
        "axes.edgecolor": "#B8C0C8",
        "axes.linewidth": 0.8,
        "axes.facecolor": theme.surface,
        "xtick.color": theme.muted,
        "ytick.color": theme.muted,
        "xtick.labelcolor": theme.ink,
        "ytick.labelcolor": theme.ink,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "legend.frameon": False,
        "figure.facecolor": theme.surface,
        "figure.titlesize": 12,
        "figure.titleweight": "bold",
        "savefig.facecolor": theme.surface,
        "savefig.bbox": "tight",
        "text.color": theme.ink,
        "image.interpolation": "nearest",
    }
    with plt.rc_context(rc):
        yield


def to_rgb(colour: str) -> np.ndarray:
    """``"#RRGGBB"`` to an RGB triple in ``[0, 1]``."""
    h = colour.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float) / 255.0


def to_hex(rgb: Any) -> str:
    """An RGB triple in ``[0, 1]`` to ``"#rrggbb"``."""
    r = np.clip(np.asarray(rgb, float)[:3], 0, 1)
    return "#" + "".join(f"{int(round(v * 255)):02x}" for v in r)


def _ramp(stops: tuple[str, ...], t: np.ndarray) -> np.ndarray:
    """Piecewise-linear interpolation of colour stops at ``t`` in ``[0, 1]``."""
    t = np.clip(np.asarray(t, float), 0.0, 1.0)
    cols = np.array([to_rgb(c) for c in stops])
    xs = np.linspace(0.0, 1.0, len(stops))
    return np.stack([np.interp(t, xs, cols[:, k]) for k in range(3)], axis=-1)


def mix(a: str, b: str, t: float) -> str:
    """Blend colour ``a`` towards ``b`` by ``t`` (0 gives ``a``)."""
    return to_hex((1 - t) * to_rgb(a) + t * to_rgb(b))


def weight_colour(values: Any, theme: Theme, signed: bool = False, floor: float = 0.18) -> np.ndarray:
    """RGB colours of link weights already scaled to ``[-1, 1]``.

    Unsigned weights use the sequential ramp starting at ``floor`` so the
    weakest link stays visible; signed weights use the diverging pair.
    """
    v = np.asarray(values, float)
    if signed:
        pos = _ramp((theme.mid, theme.pos), floor + (1 - floor) * np.clip(v, 0, 1))
        neg = _ramp((theme.mid, theme.neg), floor + (1 - floor) * np.clip(-v, 0, 1))
        return np.where((v < 0)[..., None], neg, pos)
    return _ramp(theme.seq, floor + (1 - floor) * np.clip(np.abs(v), 0, 1))


def weight_cmap(theme: Theme, signed: bool = False, floor: float = 0.18) -> Any:
    """Colormap that matches :func:`weight_colour` (for colour bars).

    Unsigned: values in ``[0, 1]`` along the sequential ramp from ``floor``;
    signed: values in ``[-1, 1]`` along the diverging pair.
    """
    from matplotlib.colors import ListedColormap

    t = np.linspace(-1.0, 1.0, 257) if signed else np.linspace(0.0, 1.0, 256)
    return ListedColormap(weight_colour(t, theme, signed=signed, floor=floor), name=f"{theme.name}_w")


def seq_cmap(theme: Theme, floor: float = 0.0) -> Any:
    """Sequential matplotlib colormap of a theme."""
    from matplotlib.colors import LinearSegmentedColormap

    t = np.linspace(floor, 1.0, 256)
    return LinearSegmentedColormap.from_list(f"{theme.name}_seq", _ramp(theme.seq, t))


def div_cmap(theme: Theme) -> Any:
    """Diverging matplotlib colormap (negative to positive) of a theme."""
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list(f"{theme.name}_div", [theme.neg, theme.mid, theme.pos])


def replace_theme(theme: Theme, **changes: Any) -> Theme:
    """A copy of ``theme`` with some colours changed."""
    return replace(theme, **changes)
