"""Static views of co-ordered matrices (matplotlib).

Every view takes a fitted :class:`~cocross.CoCross` model, or the plain
pieces it is made of (a schema and a dict of orders), and returns a
:class:`matplotlib.figure.Figure`.  Inputs are duck-typed: cells may be a
``Cells`` object from :mod:`cocross.cells` or a plain ``{set: assignment}``
dict, rank intervals may be a DataFrame or an array, and so on, so the views
work with the analysis modules and without them.

Large inputs are thinned rather than refused: the mosaic sums links into bins
above ``max_elements`` elements, the parallel lists keep the heaviest links,
and :func:`aggregated` draws cell-summed blocks for many thousands of
elements.  matplotlib is imported inside the functions only.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import wraps
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from . import _style
from ._style import Theme, get_theme

__all__ = [
    "mosaic",
    "heatmap",
    "block_matrix",
    "caption",
    "show_captions",
    "chain",
    "star",
    "parallel_lists",
    "radial",
    "schema_graph",
    "convergence",
    "before_after",
    "rank_bump",
    "rank_intervals",
    "conflict_map",
    "component_maps",
    "component_order",
    "srd",
    "small_multiples",
    "aggregated",
]

_LABEL_MAX = 60  # element labels are written up to this many elements per axis


# ====================================================================== helpers
def _themed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Run a view inside the matplotlib settings of its ``theme`` argument."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        th = get_theme(kwargs.get("theme"))
        kwargs["theme"] = th
        with _style.context(th):
            return func(*args, **kwargs)

    return wrapper


def _is_schema(obj: Any) -> bool:
    return hasattr(obj, "sets") and hasattr(obj, "relations")


def _resolve(model: Any) -> tuple[Any, dict[str, np.ndarray], dict[str, float]]:
    """Schema, orders and crossing ratios from a model or plain pieces.

    Accepts a fitted CoCross (``schema_``, ``orders_``), a ``(schema, orders)``
    pair, a dict with keys ``"schema"`` and ``"orders"``, or a bare schema
    (input orders).
    """
    if hasattr(model, "schema_") and hasattr(model, "orders_"):
        schema, orders = model.schema_, dict(model.orders_)
        ratios = dict(getattr(model, "crossing_ratios_", {}) or {})
    elif isinstance(model, tuple) and len(model) == 2 and _is_schema(model[0]):
        schema, orders, ratios = model[0], dict(model[1]), {}
    elif isinstance(model, Mapping) and "schema" in model:
        schema, orders = model["schema"], dict(model.get("orders", {}))
        ratios = dict(model.get("ratios", {}))
    elif _is_schema(model):
        schema, orders, ratios = model, {}, {}
    else:
        raise TypeError("expected a fitted CoCross, a (schema, orders) pair or a Schema")
    for name, es in schema.sets.items():
        if name not in orders:
            orders[name] = np.arange(es.n)
        orders[name] = np.asarray(orders[name], int)
    for r in schema.relations:
        if r.name not in ratios:
            ratios[r.name] = _ratio(r, orders)
    return schema, orders, ratios


def _ratio(rel: Any, orders: Mapping[str, np.ndarray]) -> float:
    from ..metrics import crossing_ratio

    try:
        return float(crossing_ratio(rel.matrix, orders[rel.source], orders[rel.target], rel.signed))
    except Exception:  # pragma: no cover - defensive
        return float("nan")


def _labels(schema: Any, name: str, order: np.ndarray) -> list[str]:
    lab = schema.sets[name].labels
    return [str(lab[i]) for i in order]


def _short(text: str, n: int = 22) -> str:
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


def _oriented(rel: Any, rows: str) -> sp.csr_matrix:
    """Matrix of a relation with ``rows`` as the row set."""
    m = sp.csr_matrix(rel.matrix)
    return m if rel.source == rows else sp.csr_matrix(m.T)


def _find_relations(schema: Any, a: str, b: str) -> list[Any]:
    rels = [r for r in schema.relations if {r.source, r.target} == {a, b} and (a != b or r.one_mode)]
    rels.sort(key=lambda r: ("core", "context", "supplementary").index(r.role))
    return rels


def _ordered_dense(rel: Any, rows: str, orders: Mapping[str, np.ndarray]) -> np.ndarray:
    cols = rel.target if rel.source == rows else rel.source
    m = _oriented(rel, rows)
    return m[orders[rows]][:, orders[cols]].toarray()


def _rgb(dense: np.ndarray, theme: Theme, signed: bool, empty: str | None = None, shade: float = 1.0
         ) -> np.ndarray:
    """Colour image of a block: intensity is the weight over the largest weight (times ``shade``)."""
    scale = float(np.abs(dense).max()) if dense.size else 0.0
    v = dense / scale if scale > 0 else dense
    if not signed and _is_binary(dense):
        v = v * 0.72  # binary links: a strong mid tone rather than the darkest end of the ramp
    img = _style.weight_colour(v * shade, theme, signed=signed, floor=0.18 * shade)
    bg = _style.to_rgb(empty or theme.surface)
    img[dense == 0] = bg
    return img


def _cell_ids(cells: Any, schema: Any, orders: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Cell id of every *position* of every set that has cells.

    Accepts a ``Cells`` object (attributes ``assignment``/``labels``/``membership``
    as ``{set: element -> cell}`` or ``boundaries`` as ``{set: cut positions}``),
    a plain dict of either form, or a ``(set, array)`` pair.  An array as long
    as the set is an assignment per element; a shorter one lists the cut
    positions along the order.
    """
    if cells is None:
        return {}
    source: Mapping[str, Any] | None = None
    mode = "auto"
    for attr in ("assignment", "assignments", "membership", "labels", "labels_", "cell_of"):
        v = getattr(cells, attr, None)
        if isinstance(v, Mapping):
            source, mode = v, "assign"
            break
    if source is None:
        for attr in ("boundaries", "boundaries_", "cuts"):
            v = getattr(cells, attr, None)
            if isinstance(v, Mapping):
                source, mode = v, "bounds"
                break
            if v is not None and getattr(cells, "on", None) is not None:
                source, mode = {cells.on: v}, "bounds"
                break
    if source is None and isinstance(cells, Mapping):
        source = cells
    if source is None and isinstance(cells, tuple) and len(cells) == 2 and isinstance(cells[0], str):
        source = {cells[0]: cells[1]}
    if source is None:
        raise TypeError("cells must be a Cells object, a {set: assignment} dict or a (set, array) pair")
    out: dict[str, np.ndarray] = {}
    codes: dict[Any, int] = {}  # shared, so equal cell names match across sets
    for name, v in source.items():
        if name not in schema.sets or v is None:
            continue
        n = schema.sets[name].n
        arr = np.asarray(v)
        if mode == "assign" or (mode == "auto" and arr.ndim == 1 and len(arr) == n and n > 0):
            along = arr[orders[name]]
            ids = np.empty(n, int)
            numeric = np.issubdtype(arr.dtype, np.number)
            for k, x in enumerate(along):
                if x is None or (isinstance(x, float) and np.isnan(x)) or (np.ndim(x) == 0 and _neg(x)):
                    ids[k] = -1
                elif numeric and float(x) == int(x):
                    ids[k] = int(x)
                else:
                    ids[k] = codes.setdefault(x, 10_000 + len(codes))
            out[name] = ids
        else:
            cuts = np.unique(np.asarray(arr, float).astype(int))
            cuts = cuts[(cuts > 0) & (cuts < n)]
            out[name] = np.searchsorted(cuts, np.arange(n), side="right")
    return out


def _neg(x: Any) -> bool:
    try:
        return bool(float(x) < 0)
    except (TypeError, ValueError):
        return False


def _breaks(ids: np.ndarray) -> np.ndarray:
    """Positions ``k`` where a new cell starts (``ids[k] != ids[k-1]``)."""
    if len(ids) < 2:
        return np.zeros(0, int)
    return np.flatnonzero(ids[1:] != ids[:-1]) + 1


def _segments(ids: np.ndarray) -> list[tuple[int, int, int]]:
    """``(start, stop, id)`` runs of equal cell ids."""
    if len(ids) == 0:
        return []
    cuts = np.r_[0, _breaks(ids), len(ids)]
    return [(int(a), int(b), int(ids[a])) for a, b in zip(cuts[:-1], cuts[1:])]


def _axis_inches(ax: Any, axis: str) -> float:
    """Length of an axis in inches (before the layout engine runs: an estimate)."""
    w, h = ax.figure.get_size_inches()
    pos = ax.get_position()
    return float(w * pos.width if axis == "x" else h * pos.height)


def _fit_font(n: int, length_in: float, max_fs: float = 8.0, fill: float = 0.8) -> float:
    """Font size (points) at which ``n`` labels fit along ``length_in`` inches."""
    if n <= 0:
        return max_fs
    return float(min(max_fs, fill * 72.0 * length_in / n))


def _ticks(ax: Any, axis: str, labels: Sequence[str], limit: int = _LABEL_MAX,
           length_in: float | None = None, max_fs: float = 8.0, force: bool = False) -> bool:
    """Write element labels as tick labels when they fit at a readable size.

    The font follows the space per label (at most ``max_fs``); labels that
    would be smaller than ``_style.MIN_FONT`` points are not written (unless
    ``force``, which writes them at the minimum size).
    """
    n = len(labels)
    target = ax.xaxis if axis == "x" else ax.yaxis
    if n == 0 or (n > limit and not force):
        target.set_ticks([])
        return False
    fs = _fit_font(n, length_in if length_in is not None else _axis_inches(ax, axis), max_fs)
    if fs < _style.MIN_FONT:
        if not force:
            target.set_ticks([])
            return False
        fs = _style.MIN_FONT
    target.set_ticks(np.arange(n))
    target.set_ticklabels([_short(t, 18) for t in labels], fontsize=fs)
    ax.tick_params(axis=axis, length=0, pad=2)
    return True


def _too_wide(labels: Sequence[str], fs: float, room_pt: float) -> bool:
    """Whether horizontal labels of font ``fs`` overflow ``room_pt`` points each (rotate them)."""
    longest = max((len(_short(t, 18)) for t in labels), default=0)
    return bool(longest * 0.6 * fs > 0.9 * room_pt)


def _text_pt(text: str, fs: float, bold: bool = False) -> float:
    """Estimated width in points of the longest line of ``text`` at font size ``fs``."""
    return max((len(s) for s in str(text).split("\n")), default=0) * (0.62 if bold else 0.6) * fs


def _fit_size(text: str, room_pt: float, max_fs: float = 8.0, min_fs: float = _style.MIN_FONT,
              bold: bool = False) -> float | None:
    """Largest font (at most ``max_fs``) at which ``text`` fits ``room_pt``; None below ``min_fs``."""
    w = _text_pt(text, 1.0, bold)
    fs = max_fs if w <= 0 else min(max_fs, room_pt / w)
    return float(fs) if fs >= min_fs - 1e-9 else None


def _fit_label(text: str, room_pt: float, max_fs: float = 8.0, min_fs: float = _style.MIN_FONT,
               bold: bool = False, min_chars: int = 3) -> tuple[str | None, float]:
    """``(text, size)`` fitting ``room_pt``: shrink, then abbreviate; ``(None, 0)`` if nothing fits."""
    fs = _fit_size(text, room_pt, max_fs, min_fs, bold)
    if fs is not None:
        return text, fs
    n = int(room_pt / ((0.62 if bold else 0.6) * min_fs))
    if n >= min_chars + 1:
        return _short(str(text).split("\n")[0], n), float(min_fs)
    return None, 0.0


def _fit_title(text: str, width_in: float, fs: float = 10.0) -> str:
    """Wrap a title at word boundaries so that it fits ``width_in`` inches."""
    import textwrap

    room = max(16, int(width_in * 72 / (0.62 * fs)))
    if not text or "\n" in text or len(text) <= room:
        return text
    return "\n".join(textwrap.wrap(text, room, break_on_hyphens=False))


def _name_ratio(name: str, q: float, room_pt: float, max_fs: float = 8.5, sep: str = "   "
                ) -> tuple[str, float]:
    """``"name   ratio 0.12"`` (or on two lines, or shortened) and the font at which it fits ``room_pt``."""
    tail = f"ratio {q:.2f}"
    head = _short(name, 28)
    if sep != "\n":
        fs = _fit_size(f"{head}{sep}{tail}", room_pt, max_fs, 6.5)
        if fs is not None:
            return f"{head}{sep}{tail}", fs
    fs = _fit_size(f"{head}\n{tail}", room_pt, max_fs, 5.5)
    if fs is not None:
        return f"{head}\n{tail}", fs
    short, fs2 = _fit_label(head, room_pt, max_fs)
    fs3 = _fit_size(tail, room_pt, max_fs) or _style.MIN_FONT
    if short is None:
        return tail, fs3
    return f"{short}\n{tail}", max(min(fs2, fs3), _style.MIN_FONT)


def _new_axes(ax: Any, figsize: tuple[float, float] | None, default: tuple[float, float]
              ) -> tuple[Any, Any, bool]:
    """``(figure, axes, created)``: a new constrained-layout figure, or the figure of ``ax``."""
    if ax is not None:
        return ax.figure, ax, False
    plt = _style.pyplot()
    fig, ax = plt.subplots(figsize=figsize or default, layout="constrained")
    return fig, ax, True


def _area(fig: Any, ax: Any, created: bool, reserve_w: float = 0.0, reserve_h: float = 0.0
          ) -> tuple[float, float]:
    """Estimated drawing area of an axes in inches.

    For an axes the view created (one axes, constrained layout): the figure size less the room
    ``reserve_w`` and ``reserve_h`` taken by labels, titles and keys; for an axes passed in: its
    position in its figure.
    """
    if created:
        w, h = fig.get_size_inches()
        return float(max(w - reserve_w, 0.4)), float(max(h - reserve_h, 0.4))
    return float(max(_axis_inches(ax, "x"), 0.3)), float(max(_axis_inches(ax, "y"), 0.3))


def _tag(ax: Any, text: str, theme: Theme, loc: str = "upper left", size: float = 7.0) -> None:
    """A small label inside an axes corner, on a light box."""
    x, ha = (0.015, "left") if "left" in loc else (0.985, "right")
    y, va = (0.985, "top") if "upper" in loc else (0.015, "bottom")
    ax.text(
        x, y, text, transform=ax.transAxes, ha=ha, va=va, fontsize=size, color=theme.ink, zorder=6,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=theme.grid, lw=0.6, alpha=0.88),
    )


def _caption(fig: Any, text: str, theme: Theme) -> None:
    """Attach the explanatory note of a view to the figure.

    The note is kept with the figure (read it with :func:`caption`) and is
    drawn under the figure only after ``show_captions(True)``: in a book or a
    report the caption belongs to the text, not inside the picture.
    """
    if not text:
        return
    clean = " ".join(text.split())
    setattr(fig, "_cocross_caption", clean)
    if _style.OPTIONS.get("captions"):
        width = int(max(40, fig.get_figwidth() * 17))
        fig.supxlabel(_wrap(clean, width), fontsize=7.5, color=theme.muted, fontweight="normal")
    else:
        lab = fig.supxlabel(clean, fontsize=7.5, color=theme.muted, fontweight="normal")
        lab.set_visible(False)
        lab.set_in_layout(False)


def caption(fig: Any) -> str:
    """The explanatory note a view attached to its figure.

    Every view writes a one-paragraph note (what the colours, line styles and
    numbers mean, what was thinned out).  It is not drawn inside the figure
    unless :func:`show_captions` is switched on; use it as a starting point
    for the caption in the text.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        A figure returned by a view.

    Returns
    -------
    str
        The note, or an empty string.

    Examples
    --------
    >>> fig = mosaic(model)  # doctest: +SKIP
    >>> print(caption(fig))  # doctest: +SKIP
    """
    return str(getattr(fig, "_cocross_caption", "") or "")


def show_captions(show: bool = True) -> bool:
    """Switch drawing the explanatory notes under the figures on or off.

    Parameters
    ----------
    show : bool, default True
        Draw the note of every later view under its figure.

    Returns
    -------
    bool
        The previous setting (to restore it).
    """
    old = bool(_style.OPTIONS.get("captions", False))
    _style.OPTIONS["captions"] = bool(show)
    return old


def _role_style(role: str) -> Any:
    return {"core": "-", "context": (0, (5, 3)), "supplementary": (0, (1.2, 2.2))}.get(role, "-")


def _fmt(x: float) -> str:
    if x is None or not np.isfinite(x):
        return "n/a"
    if abs(x - round(x)) < 1e-9 and abs(x) >= 1:
        return f"{int(round(x)):,}"
    return f"{x:.3g}" if abs(x) < 1000 else f"{x:,.0f}"


def _draw_cell_lines(ax: Any, ids_rows: np.ndarray | None, ids_cols: np.ndarray | None, theme: Theme,
                     scale_r: float = 1.0, scale_c: float = 1.0, outline: bool = True) -> None:
    """Cell boundaries as hairlines and matching cells as outlined rectangles."""
    from matplotlib.patches import Rectangle

    if ids_rows is not None:
        for k in _breaks(ids_rows):
            ax.axhline(k * scale_r - 0.5, color=theme.accent, lw=0.7, alpha=0.75, zorder=4)
    if ids_cols is not None:
        for k in _breaks(ids_cols):
            ax.axvline(k * scale_c - 0.5, color=theme.accent, lw=0.7, alpha=0.75, zorder=4)
    if outline and ids_rows is not None and ids_cols is not None:
        cseg: dict[int, list[tuple[int, int]]] = {}
        for a, b, c in _segments(ids_cols):
            cseg.setdefault(c, []).append((a, b))
        for a, b, c in _segments(ids_rows):
            if c < 0:
                continue
            for ca, cb in cseg.get(c, []):
                ax.add_patch(Rectangle((ca * scale_c - 0.5, a * scale_r - 0.5), (cb - ca) * scale_c,
                                       (b - a) * scale_r, fill=False, ec=theme.accent, lw=1.6, zorder=5))


def _bin_map(n: int, nb: int) -> np.ndarray:
    """Bin of every position when ``n`` positions are summed into ``nb`` bins."""
    return np.minimum((np.arange(n) * nb) // max(n, 1), nb - 1)


# ============================================================ one relation
@dataclass
class _One:
    """One relation ready to draw: matrix in element order, labels, orders, weights."""

    matrix: sp.csr_matrix
    name: str
    rows: str
    cols: str
    row_labels: list[str]
    col_labels: list[str]
    row_order: np.ndarray
    col_order: np.ndarray
    signed: bool
    one_mode: bool
    row_weights: np.ndarray | None
    col_weights: np.ndarray | None
    schema: Any
    orders: dict[str, np.ndarray]
    plain: bool


def _missing_mask(obj: Any, relation: Any, one: "_One") -> np.ndarray | None:
    """Unobserved entries (outside the relation's mask, or NaN in a plain matrix), element order."""
    rel = None
    if _is_model_like(obj):
        try:
            if isinstance(relation, str):
                rel = one.schema.relation(relation)
            else:
                rel = relation if relation is not None else _default_relation(one.schema)
        except Exception:  # noqa: BLE001 - drawing must not fail because of a missing mask
            rel = None
    elif hasattr(obj, "mask") and hasattr(obj, "matrix"):
        rel = obj
    if rel is not None:
        mk = getattr(rel, "mask", None)
        if mk is None:
            return None
        obs = mk.toarray().astype(bool) if sp.issparse(mk) else np.asarray(mk, bool)
        if obs.shape != one.matrix.shape:
            if obs.T.shape == one.matrix.shape:
                obs = obs.T
            else:
                return None
        return ~obs
    arr = getattr(obj, "values", obj)
    if isinstance(arr, np.ndarray) and arr.dtype.kind == "f" and arr.shape == one.matrix.shape:
        nan = np.isnan(arr)
        return nan if nan.any() else None
    return None


def _is_model_like(obj: Any) -> bool:
    return (
        (hasattr(obj, "schema_") and hasattr(obj, "orders_"))
        or (isinstance(obj, tuple) and len(obj) == 2 and _is_schema(obj[0]))
        or (isinstance(obj, Mapping) and "schema" in obj)
        or _is_schema(obj)
    )


def _default_relation(schema: Any) -> Any:
    core = [r for r in schema.relations if r.role == "core"] or list(schema.relations)
    if not core:
        raise ValueError("the schema has no relation")
    return max(core, key=lambda r: r.matrix.nnz)


def _one_relation(
    obj: Any,
    row_order: Any = None,
    col_order: Any = None,
    relation: Any = None,
    one_mode: bool | None = None,
    signed: bool | None = None,
    row_labels: Sequence[Any] | None = None,
    col_labels: Sequence[Any] | None = None,
) -> _One:
    """Resolve a model, a schema with orders, a relation or a plain matrix to one relation."""
    from ..schema import Schema

    plain = False
    if _is_model_like(obj):
        schema, orders, _ = _resolve(obj)
        if relation is None:
            rel = _default_relation(schema)
        elif isinstance(relation, str):
            rel = schema.relation(relation)
        else:
            rel = relation
    else:
        if hasattr(obj, "matrix") and hasattr(obj, "source") and hasattr(obj, "target"):
            mat, src, tgt = obj.matrix, obj.source, obj.target
            nm, sg = getattr(obj, "name", "relation"), getattr(obj, "signed", None)
            om = src == tgt if one_mode is None else bool(one_mode)
        else:
            mat, nm, sg = obj, "table", None
            plain = True
            src, tgt = "rows", "columns"
            om = one_mode
        if hasattr(mat, "index") and hasattr(mat, "columns"):
            rl = [str(x) for x in mat.index]
            cl = [str(x) for x in mat.columns]
            arr: Any = np.asarray(mat, dtype=float)
            if plain and getattr(mat.index, "name", None) and getattr(mat.columns, "name", None):
                src, tgt, plain = str(mat.index.name), str(mat.columns.name), False
        else:
            arr = mat if sp.issparse(mat) else np.asarray(mat, dtype=float)
            rl = cl = None
        n_r, n_c = arr.shape
        if om is None:
            dense = arr.toarray() if sp.issparse(arr) else arr
            om = bool(n_r == n_c and np.allclose(np.nan_to_num(dense), np.nan_to_num(dense).T)
                      and (col_order is None or np.array_equal(np.asarray(col_order), np.asarray(row_order)))
                      and (row_labels is None or col_labels is None or list(row_labels) == list(col_labels)))
        if row_labels is not None:
            rl = [str(x) for x in row_labels]
        if col_labels is not None:
            cl = [str(x) for x in col_labels]
        schema = Schema()
        if om:
            src = tgt = "elements" if plain else src
            if not plain and src == tgt == "rows":
                plain = True
            schema.add_set(src, rl or [f"{i + 1}" for i in range(n_r)])
        else:
            schema.add_set(src, rl or [f"r{i + 1}" for i in range(n_r)])
            schema.add_set(tgt, cl or [f"c{j + 1}" for j in range(n_c)])
        csr = sp.csr_matrix(np.nan_to_num(arr) if not sp.issparse(arr) else arr)
        rel = schema.add_relation(src, tgt, csr,
                                  name=str(nm), signed=sg)
        orders = {s: np.arange(es.n) for s, es in schema.sets.items()}
    orders = {k: np.asarray(v, int) for k, v in orders.items()}
    if row_order is not None:
        orders[rel.source] = np.asarray(row_order, int)
    if col_order is not None and not rel.one_mode:
        orders[rel.target] = np.asarray(col_order, int)
    sgn = bool(rel.signed) if signed is None else bool(signed)
    m = sp.csr_matrix(rel.matrix, dtype=float)
    rlab_ = [str(x) for x in schema.sets[rel.source].labels]
    clab_ = [str(x) for x in schema.sets[rel.target].labels]
    if row_labels is not None and len(row_labels) == len(rlab_):
        rlab_ = [str(x) for x in row_labels]
        if rel.one_mode and col_labels is None:
            clab_ = list(rlab_)
    if col_labels is not None and len(col_labels) == len(clab_):
        clab_ = [str(x) for x in col_labels]
    return _One(
        matrix=m, name=str(rel.name), rows=rel.source, cols=rel.target,
        row_labels=rlab_,
        col_labels=clab_,
        row_order=orders[rel.source], col_order=orders[rel.target], signed=sgn, one_mode=bool(rel.one_mode),
        row_weights=schema.sets[rel.source].weights, col_weights=schema.sets[rel.target].weights,
        schema=schema, orders=orders, plain=plain,
    )


def _group_by_cells(one: "_One", cells: Any) -> None:
    """Re-arrange the drawn orders so that the members of every cell form one run.

    Cells are kept in the order of their first member along the current order and
    elements inside a cell keep their relative order; elements in no cell go last.
    Only the display changes, not the model.
    """
    ids = _cell_ids(_plain_cells(cells, one), one.schema, one.orders)
    for name in ([one.rows] if one.one_mode else [one.rows, one.cols]):
        pid = ids.get(name)
        if pid is None:
            continue
        first: dict[int, int] = {}
        for c in pid:
            if c >= 0 and int(c) not in first:
                first[int(c)] = len(first)
        key = np.array([first.get(int(c), len(first)) if c >= 0 else len(first) for c in pid])
        new = np.asarray(one.orders[name])[np.argsort(key, kind="stable")]
        one.orders[name] = new
        if name == one.rows:
            one.row_order = new
        if name == one.cols or one.one_mode:
            one.col_order = new


def _plain_cells(cells: Any, one: _One) -> Any:
    """Accept ``(row_assignment, col_assignment)`` or one array for a plain or one-mode table."""
    if cells is None:
        return None
    if isinstance(cells, tuple) and len(cells) == 2 and not isinstance(cells[0], str):
        if one.one_mode:
            return {one.rows: cells[0]}
        return {one.rows: cells[0], one.cols: cells[1]}
    if isinstance(cells, (list, np.ndarray)):
        return {one.rows: np.asarray(cells)}
    return cells


def _binned_dense(m: sp.csr_matrix, ro: np.ndarray, co: np.ndarray, nb_r: int, nb_c: int) -> np.ndarray:
    """Matrix in the given orders, links summed into ``nb_r`` x ``nb_c`` bins."""
    c = sp.coo_matrix(m)
    pr = np.empty(m.shape[0], int)
    pr[ro] = np.arange(m.shape[0])
    pc = np.empty(m.shape[1], int)
    pc[co] = np.arange(m.shape[1])
    rr, cc = pr[c.row], pc[c.col]
    if nb_r < m.shape[0]:
        rr = _bin_map(m.shape[0], nb_r)[rr]
    if nb_c < m.shape[1]:
        cc = _bin_map(m.shape[1], nb_c)[cc]
    out = np.zeros((nb_r, nb_c))
    np.add.at(out, (rr, cc), c.data)
    return out


def _is_binary(values: np.ndarray) -> bool:
    v = np.abs(np.asarray(values, float))
    v = v[v > 0]
    return bool(v.size == 0 or np.allclose(v, v[0]))


def _weight_key(fig: Any, ax: Any, th: Theme, *, wmax: float, signed: bool, binary: bool, label: str,
                relative: bool = False) -> None:
    """Colour bar of the link weights, or a two-entry key for signed binary links."""
    plt = _style.pyplot()
    from matplotlib.colors import Normalize

    if binary:
        if signed:
            from matplotlib.patches import Patch

            hs = [Patch(fc=th.pos, ec="none", label="positive link"),
                  Patch(fc=th.neg, ec="none", label="negative link")]
            target = ax[0] if isinstance(ax, (list, tuple)) else ax
            target.legend(handles=hs, loc="upper left", bbox_to_anchor=(0.0, -0.01), ncol=2, fontsize=7.5,
                          handlelength=1.0, handleheight=0.8, borderaxespad=0.2, columnspacing=1.0)
        return
    top = 1.0 if relative else (wmax if wmax > 0 else 1.0)
    norm = Normalize(-top, top) if signed else Normalize(0.0, top)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=_style.weight_cmap(th, signed=signed))
    cb = fig.colorbar(sm, ax=ax, shrink=0.6, aspect=18, pad=0.02, fraction=0.05)
    cb.set_label(label, fontsize=7.5)
    cb.ax.tick_params(labelsize=7, length=2)
    cb.outline.set_visible(False)


# ====================================================================== heatmap
@_themed
def heatmap(
    obj: Any,
    row_order: Sequence[int] | None = None,
    col_order: Sequence[int] | None = None,
    *,
    relation: str | None = None,
    cells: Any = None,
    signed: bool | None = None,
    labels: bool | str = "auto",
    highlight_exceptions: bool | str = True,
    colorbar: bool = True,
    ax: Any = None,
    one_mode: bool | None = None,
    annotate: bool | str = "auto",
    row_labels: Sequence[Any] | None = None,
    col_labels: Sequence[Any] | None = None,
    max_elements: int = 1200,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
    group_cells: bool = False,
) -> Any:
    """One relation as a heat map in its co-ordered orders.

    The rows and the columns are shown in their orders (a one-mode relation
    uses one order on both axes), the shade of a square is the link weight
    (a diverging pair for signed relations, white for no link), cells are
    framed, and links that fall outside every cell (exceptional elements in
    the language of cell formation) are outlined.  Labels are written when
    they fit at 5 points or more.

    Parameters
    ----------
    obj : CoCross, (Schema, dict), Schema, Relation, array-like, sparse matrix or DataFrame
        A fitted model or schema (with ``relation``), one relation, or a
        plain table (a DataFrame gives the labels).
    row_order, col_order : sequence of int, optional
        Orders (element indices first to last); default the model orders or
        the input order.  A one-mode relation uses ``row_order`` on both axes.
    relation : str, optional
        Relation of a model or schema; default the core relation with the
        most links.
    cells : Cells, dict, array or (array, array), optional
        Cells to frame: a ``Cells`` result, ``{set: cell per element}``, or for
        a plain table the cell of every row and of every column.
    signed : bool, optional
        Draw with the diverging pair; default from the relation (negative
        entries present).
    labels : bool or "auto", default "auto"
        Element labels; "auto" writes them when they fit at 5 points or more,
        True always (at least 5 points), False never.
    highlight_exceptions : bool or "all", default True
        Outline links outside the cells; "all" also marks the voids (empty
        squares inside a cell) with a small circle.
    colorbar : bool, default True
        Colour bar of the weights (not drawn for binary links; signed binary
        links get a two-entry key instead).
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    one_mode : bool, optional
        Treat a plain square table as one-mode (one order); default when it
        is symmetric.
    annotate : bool or "auto", default "auto"
        Write the weight in every non-empty square; "auto" for weighted
        tables of at most 15 x 15.
    row_labels, col_labels : sequence, optional
        Labels of a plain table.
    max_elements : int, default 1200
        Above this many rows plus columns the links are summed into bins.
    title : str, optional
        Axes title; default the relation name with its crossings.
    figsize : (float, float), optional
        Figure size in inches (new figure only).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.
    group_cells : bool, default False
        With ``cells``, draw the rows and columns grouped by cell (cells in the order of
        their first member, members in their order), so that a segmentation whose cells
        are not runs of the order (e.g. a joint segmentation) reads as a block diagonal.
        Only the display changes.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> import numpy as np
    >>> fig = heatmap(np.eye(4)[[2, 0, 3, 1]])  # doctest: +SKIP
    """
    plt = _style.pyplot()
    from ..metrics import crossing_ratio, crossings

    th: Theme = theme
    one = _one_relation(obj, row_order, col_order, relation, one_mode, signed, row_labels, col_labels)
    if group_cells and cells is not None:
        _group_by_cells(one, cells)
    m = one.matrix
    n_r, n_c = m.shape
    total = n_r + (0 if one.one_mode else n_c)
    binned = total > max_elements
    nb_r, nb_c = n_r, n_c
    if binned:
        nb_r = max(1, min(n_r, int(round(n_r * max_elements / total))))
        nb_c = nb_r if one.one_mode else max(1, min(n_c, int(round(n_c * max_elements / total))))
    dense = _binned_dense(m, one.row_order, one.col_order, nb_r, nb_c)
    wmax = float(np.abs(dense).max()) if dense.size else 0.0
    binary = _is_binary(dense)
    rlab = [one.row_labels[i] for i in one.row_order]
    clab = [one.col_labels[j] for j in one.col_order]
    cmax = max((len(_short(t, 18)) for t in clab), default=0)
    created = ax is None
    if created:
        c = float(np.clip(min(5.4 / nb_c, 5.0 / nb_r), 0.03, 0.30))
        fs0 = _fit_font(1, c)
        want = labels is True or (labels == "auto" and fs0 >= _style.MIN_FONT and not binned)
        fsl = max(fs0, _style.MIN_FONT)
        long_cols = cmax * 0.6 * fsl > 0.9 * 72 * c
        lw_r = (max((len(_short(t, 18)) for t in rlab), default=1) * 0.6 * fsl / 72 + 0.1) if want else 0.0
        clen = max((len(_short(t, 18)) for t in clab), default=1) if long_cols else 1.2
        lh_c = (clen * 0.6 * fsl / 72 + 0.1) \
            if want else 0.0
        key_w = 0.95 if (colorbar and not binary) else 0.15
        extra = 0.3 if one.signed and binary else 0.0
        size = figsize or (nb_c * c + lw_r + 0.45 + key_w, nb_r * c + lh_c + 0.75 + extra)
        fig, ax = plt.subplots(figsize=size, layout="constrained")
        len_x, len_y = nb_c * c, nb_r * c
    else:
        fig = ax.figure
        len_x, len_y = _axis_inches(ax, "x"), _axis_inches(ax, "y")
        c = min(len_x / max(nb_c, 1), len_y / max(nb_r, 1))
        long_cols = cmax * 0.6 * max(_fit_font(1, c), _style.MIN_FONT) > 0.9 * 72 * c
    ax.imshow(_rgb(dense, th, one.signed), interpolation="nearest", aspect="equal" if created else "auto")
    miss = None if binned else _missing_mask(obj, relation, one)
    n_miss = 0
    if miss is not None and miss.any():
        from matplotlib.collections import PatchCollection
        from matplotlib.patches import Rectangle

        mi = miss[np.ix_(one.row_order, one.col_order)]
        n_miss = int(mi.sum())
        ax.add_collection(PatchCollection(
            [Rectangle((j - 0.5, i - 0.5), 1, 1) for i, j in zip(*np.nonzero(mi))],
            facecolor=th.paper, edgecolor=th.muted, hatch="////", linewidth=0.3, zorder=3))
    cell_pt = 72.0 * c
    if cell_pt >= 6.5 and nb_r * nb_c <= 40000:
        ax.set_xticks(np.arange(-0.5, nb_c, 1.0), minor=True)
        ax.set_yticks(np.arange(-0.5, nb_r, 1.0), minor=True)
        ax.grid(which="minor", color=th.grid, lw=0.5)
        ax.tick_params(which="minor", length=0)
    for s_ in ax.spines.values():
        s_.set_color(th.ink)
        s_.set_linewidth(0.8)
    show = (labels is not False) and not binned
    if show:
        _ticks(ax, "y", rlab, limit=10**6, length_in=len_y, force=labels is True)
        if _ticks(ax, "x", clab, limit=10**6, length_in=len_x, force=labels is True):
            ax.tick_params(axis="x", labelrotation=90 if long_cols else 0)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    if not one.plain:
        ax.set_ylabel(f"{one.rows} ({n_r})", color=th.brand, fontweight="bold")
        ax.set_xlabel(f"{one.cols} ({n_c})", color=th.brand, fontweight="bold")
    # values in the squares
    do_ann = annotate is True or (annotate == "auto" and not binary and nb_r <= 15 and nb_c <= 15)
    fs_v = min(7.5, 0.42 * cell_pt)
    if do_ann and fs_v >= _style.MIN_FONT:
        integer = np.allclose(dense, np.round(dense))
        for i, j in zip(*np.nonzero(dense)):
            v = dense[i, j]
            dark = abs(v) > 0.55 * wmax
            ax.text(j, i, f"{int(round(v))}" if integer else f"{v:.2g}", ha="center", va="center",
                    fontsize=fs_v,
                    color="white" if dark else th.ink, zorder=6)
    # cells and exceptional links
    ids = _cell_ids(_plain_cells(cells, one), one.schema, one.orders)
    ir, ic = ids.get(one.rows), ids.get(one.cols)
    n_exc = n_void = 0
    if ir is not None or ic is not None:
        _draw_cell_lines(ax, ir, ic, th, scale_r=nb_r / max(n_r, 1), scale_c=nb_c / max(n_c, 1))
        if highlight_exceptions and ir is not None and ic is not None and not binned:
            from matplotlib.collections import PatchCollection
            from matplotlib.patches import Circle, Rectangle

            ri, ci = np.nonzero(dense)
            bad = (ir[ri] >= 0) & (ic[ci] >= 0) & (ir[ri] != ic[ci])
            n_exc = int(bad.sum())
            if n_exc:
                col = th.ink if one.signed else th.neg
                ax.add_collection(PatchCollection(
                    [Rectangle((j - 0.5, i - 0.5), 1, 1) for i, j in zip(ri[bad], ci[bad])],
                    facecolor="none", edgecolor=col, linewidth=1.1 if cell_pt > 5 else 0.6, zorder=5))
            if highlight_exceptions == "all":
                inside = (ir[:, None] == ic[None, :]) & (ir[:, None] >= 0) & (dense == 0)
                vi, vj = np.nonzero(inside)
                n_void = len(vi)
                if n_void:
                    ax.add_collection(PatchCollection(
                        [Circle((j, i), 0.16) for i, j in zip(vi, vj)], facecolor="none", edgecolor=th.muted,
                        linewidth=0.6, zorder=5))
    if colorbar:
        _weight_key(fig, ax, th, wmax=wmax, signed=one.signed, binary=binary,
                    label="summed link weight" if binned else "link weight")
    cr = crossings(m, one.row_order, one.col_order, one.signed)
    q = crossing_ratio(m, one.row_order, one.col_order, one.signed)
    if title is None:
        title = _crossing_title(None if one.plain else one.name, cr, q, _is_binary(m.data))
    ax.set_title(title, loc="left", fontsize=9.5, pad=4)
    axes_txt = ", columns " + one.cols if not one.one_mode else " on both axes (one order)"
    note = [f"Rows {one.rows}{axes_txt} in the orders shown; shade: link weight, white: no link"]
    if one.signed:
        note.append("blue positive, vermillion negative")
    if ir is not None or ic is not None:
        note.append("green frames: cells")
        if n_exc:
            note.append(f"{n_exc} outlined squares: links outside their cells (exceptional elements)")
        if n_void:
            note.append(f"{n_void} circles: voids inside cells")
    if n_miss:
        note.append(f"{n_miss} hatched squares: entries not observed (missing, not zero)")
    if binned:
        note.append(f"links summed into {nb_r} x {nb_c} bins (from {n_r} x {n_c} elements)")
    _caption(fig, "; ".join(note) + ".", th)
    return fig


def _crossing_title(name: str | None, cr: float, q: float, binary: bool) -> str:
    """``name: 12 crossings, ratio 0.31`` (``weighted crossings`` for weighted links)."""
    what = "crossings" if binary else "weighted crossings"
    head = f"{_short(name, 30)}: " if name else ""
    if binary:
        return f"{head}{_fmt(cr)} {what}, ratio {q:.2f}"
    return f"{head}{what} {_fmt(cr)}, ratio {q:.2f}"


# ======================================================================= mosaic
def _set_sequence(schema: Any, names: Sequence[str]) -> list[str]:
    """Sets in breadth-first order from the most connected one (ties: input order)."""
    names = list(names)
    adj: dict[str, set[str]] = {s: set() for s in names}
    for r in schema.relations:
        if r.source in adj and r.target in adj and not r.one_mode:
            adj[r.source].add(r.target)
            adj[r.target].add(r.source)
    out: list[str] = []
    rest = list(names)
    while rest:
        start = max(rest, key=lambda s: (len(adj[s]), -names.index(s)))
        queue = [start]
        while queue:
            cur = queue.pop(0)
            if cur in out:
                continue
            out.append(cur)
            rest.remove(cur)
            queue += sorted((x for x in adj[cur] if x not in out), key=names.index)
    return out


def _compact_layout(schema: Any, names: Sequence[str], rels: Sequence[Any]
                    ) -> tuple[list[str], list[str], list[tuple[Any, str, str]]] | None:
    """Row sets, column sets and the block of every relation, with the least empty area.

    Each set is a row band, a column band or both (a one-mode relation needs
    both); every relation is drawn once, transposed when needed.  Exhaustive
    over the ``3**k`` choices for ``k <= 8`` sets; None when no layout fits.
    """
    from itertools import product

    used_sets = [s for s in names if any(s in (r.source, r.target) for r in rels)]
    k = len(used_sets)
    if k == 0 or k > 8:
        return None
    size = {s: schema.sets[s].n for s in used_sets}
    need_both = {r.source for r in rels if r.one_mode}
    seq = _set_sequence(schema, used_sets)
    best: tuple[Any, ...] | None = None
    for roles in product((0, 1, 2), repeat=k):
        role = dict(zip(used_sets, roles))
        if any(role[s] != 2 for s in need_both):
            continue
        place: list[tuple[Any, str, str]] = []
        taken: set[tuple[str, str]] = set()
        ok = True
        for r in rels:
            options = [(r.source, r.source)] if r.one_mode else [(r.source, r.target), (r.target, r.source)]
            for a, b in options:
                if role[a] in (0, 2) and role[b] in (1, 2) and (a, b) not in taken:
                    place.append((r, a, b))
                    taken.add((a, b))
                    break
            else:
                ok = False
                break
        if not ok:
            continue
        rows = [s for s in seq if role[s] in (0, 2)]
        cols = [s for s in seq if role[s] in (1, 2)]
        empty = sum(size[a] * size[b] for a in rows for b in cols if (a, b) not in taken)
        area = sum(size[a] for a in rows) * sum(size[b] for b in cols)
        flips = sum(1 for r, a, _ in place if a != r.source)
        key = (empty, area, flips, len(rows) * len(cols))
        if best is None or key < best[0]:
            best = (key, rows, cols, place)
    if best is None:
        return None
    return best[1], best[2], best[3]


def _ordered_block(rel: Any, a: str, b: str, orders: Mapping[str, np.ndarray], nb_a: int, nb_b: int
                   ) -> np.ndarray:
    m = _oriented(rel, a)
    return _binned_dense(sp.csr_matrix(m), orders[a], orders[b], nb_a, nb_b)


@_themed
def mosaic(
    model: Any,
    cells: Any = None,
    sets: Sequence[str] | None = None,
    *,
    mirror: bool = True,
    labels: bool | str = "auto",
    max_elements: int = 1200,
    layout: str = "compact",
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Matrix of matrices: every relation in its block, every set in its order.

    The compact layout (default) draws only the blocks that hold a relation:
    every set is a band of rows, of columns or both, chosen so that the least
    area stays empty, and every relation appears once.  A star becomes one
    row of blocks sharing the centre's order, a chain a staircase, and a
    schema with a single relation is drawn by :func:`heatmap`.  The full
    layout puts every set on both axes, as in a multiple-domain matrix, with
    a one-mode relation on the diagonal and pale transposed copies.  Colour
    intensity is the link weight relative to the strongest link of the same
    relation; signed relations use the two-colour diverging pair.

    Parameters
    ----------
    model : CoCross or (Schema, dict) or Schema
        A fitted model, or a schema with orders (input orders when missing).
    cells : Cells or dict, optional
        Cells to outline (see :mod:`cocross.cells`); a ``{set: cell id per
        element}`` dict works too.
    sets : sequence of str, optional
        Sets to show and their order on the axes; default all sets.
    mirror : bool, default True
        Full layout only: draw the transpose of every two-mode relation,
        lighter, in the mirrored block.
    labels : bool or "auto", default "auto"
        Write element labels; "auto" when they fit at 5 points or more.
    max_elements : int, default 1200
        Above this many elements the links are summed into bins.
    layout : {"compact", "full"}, default "compact"
        Only the blocks that hold a relation, or every set on both axes (see
        also :func:`block_matrix`).
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> fig = mosaic(model)  # doctest: +SKIP
    """
    th: Theme = theme
    if layout not in ("compact", "full"):
        raise ValueError("layout must be 'compact' or 'full'")
    schema, orders, ratios = _resolve(model)
    names = list(sets) if sets is not None else list(schema.sets)
    rels = [r for r in schema.relations if r.source in names and r.target in names]
    if layout == "compact" and len(rels) == 1:
        return heatmap((schema, orders), relation=rels[0].name, cells=cells, labels=labels,
                       max_elements=max_elements, title=title, figsize=figsize, theme=th)
    plan = _compact_layout(schema, names, rels) if layout == "compact" and rels else None
    if plan is None:
        return _mosaic_full(schema, orders, ratios, names, rels, cells, mirror=mirror, shade=0.4,
                            labels=labels, max_elements=max_elements, title=title, figsize=figsize, th=th)
    return _mosaic_compact(schema, orders, ratios, plan, cells, labels=labels, max_elements=max_elements,
                           title=title, figsize=figsize, th=th)


def _mosaic_compact(schema: Any, orders: Mapping[str, np.ndarray], ratios: Mapping[str, float],
                    plan: tuple[list[str], list[str], list[tuple[Any, str, str]]], cells: Any, *,
                    labels: bool | str, max_elements: int, title: str | None,
                    figsize: tuple[float, float] | None, th: Theme) -> Any:
    plt = _style.pyplot()
    rows, cols, place = plan
    used = list(dict.fromkeys(rows + cols))
    sizes = {s: schema.sets[s].n for s in used}
    total = sum(sizes.values())
    binned = total > max_elements
    nb = dict(sizes)
    if binned:
        nb = {s: max(1, min(n, int(round(n * max_elements / total)))) for s, n in sizes.items()}
    tot_r = sum(nb[s] for s in rows)
    tot_c = sum(nb[s] for s in cols)
    c = float(np.clip(min(6.0 / tot_c, 6.4 / tot_r), 0.03, 0.26))
    rels_all = [p[0] for p in place]
    weighted = any(not _is_binary(r.matrix.data) for r in rels_all)
    any_signed = any(r.signed for r in rels_all)
    key_w = 1.0 if weighted else 0.2
    len_r = max((len(_short(t, 18)) for s in rows for t in schema.sets[s].labels), default=1)
    len_c = max((len(_short(t, 18)) for s in cols for t in schema.sets[s].labels), default=1)

    def _label_room(c_: float) -> tuple[bool, float, float, float]:
        f0 = _fit_font(1, c_)
        on = (labels is True or (labels == "auto" and f0 >= _style.MIN_FONT)) and not binned
        f = max(f0, _style.MIN_FONT)
        rot = len_c * 0.6 * f > 0.8 * 72 * c_
        lw = (len_r * 0.6 * f / 72 + 0.1) if on else 0.0
        lh = ((len_c * 0.6 * f / 72 if rot else 1.3 * f / 72) + 0.1) if on else 0.0
        return on, f, lw, lh

    show, fsl, lab_w, lab_h = _label_room(c)
    if figsize is not None:  # cell size from the given figure (labels, set names, tags and keys around it)
        for _ in range(4):
            c = float(max(0.01, min((figsize[0] - lab_w - 0.5 - key_w) / tot_c,
                                    (figsize[1] - lab_h - 0.75 - 0.3 * len(rows)) / tot_r)))
            show, fsl, lab_w, lab_h = _label_room(c)
    lab_in = max(lab_w, lab_h)
    size = figsize or (tot_c * c + lab_in + 0.5 + key_w, tot_r * c + lab_in + 0.75 + 0.3 * len(rows))
    fig = plt.figure(figsize=size, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.03, h_pad=0.03, wspace=0.02, hspace=0.02)
    gs = fig.add_gridspec(len(rows), len(cols), width_ratios=[nb[s] for s in cols],
                          height_ratios=[nb[s] for s in rows])
    ids = _cell_ids(cells, schema, orders)
    grid = {(rows.index(a), cols.index(b)): (r, a, b) for r, a, b in place}
    axes = []
    for (i, j), (r, a, b) in sorted(grid.items()):
        ax = fig.add_subplot(gs[i, j])
        axes.append(ax)
        block = _ordered_block(r, a, b, orders, nb[a], nb[b])
        ax.imshow(_rgb(block, th, r.signed), aspect="auto", interpolation="nearest")
        if 72 * c >= 6.5 and nb[a] * nb[b] <= 40000:
            ax.set_xticks(np.arange(-0.5, nb[b], 1.0), minor=True)
            ax.set_yticks(np.arange(-0.5, nb[a], 1.0), minor=True)
            ax.grid(which="minor", color=th.grid, lw=0.45)
            ax.tick_params(which="minor", length=0)
        ax.set_xticks([])
        ax.set_yticks([])
        for s_ in ax.spines.values():
            s_.set_color(th.ink if r.role == "core" else th.brand)
            s_.set_linestyle(_role_style(r.role))
            s_.set_linewidth(0.9 if r.role == "core" else 1.3)
        ia, ib = ids.get(a), ids.get(b)
        if ia is not None or ib is not None:
            _draw_cell_lines(ax, ia, ib, th, scale_r=nb[a] / sizes[a], scale_c=nb[b] / sizes[b])
        leftmost = min(jj for (ii, jj) in grid if ii == i) == j
        topmost = min(ii for (ii, jj) in grid if jj == j) == i
        if leftmost:
            if show:
                _ticks(ax, "y", _labels(schema, a, orders[a]), limit=10**6, length_in=nb[a] * c,
                       force=labels is True)
            ax.set_ylabel(f"{a} ({sizes[a]})", color=th.brand, fontweight="bold")
        if topmost:
            ax.xaxis.tick_top()
            ax.xaxis.set_label_position("top")
            if show:
                lab = _labels(schema, b, orders[b])
                if _ticks(ax, "x", lab, limit=10**6, length_in=nb[b] * c, force=labels is True):
                    wide = max((len(_short(t, 18)) for t in lab), default=0) * 0.6 * fsl > 0.8 * 72 * c
                    ax.tick_params(axis="x", labelrotation=90 if wide else 0)
            ax.set_xlabel(f"{b} ({sizes[b]})", color=th.brand, fontweight="bold")
        width_chars = int(max(6, nb[b] * c * 72 / (0.56 * 7.0)))
        q = ratios.get(r.name, np.nan)
        tag = f"{_short(r.name, width_chars)}" + (" (transposed)" if a != r.source and not r.one_mode else "")
        txt = f"{tag}  ratio {q:.2f}" if len(tag) + 12 <= width_chars else f"{tag}\nratio {q:.2f}"
        ax.text(0.0, -0.012, txt, transform=ax.transAxes, ha="left", va="top", fontsize=7, color=th.ink)
    if weighted or any_signed:
        _weight_key(fig, axes, th, wmax=1.0, signed=any_signed, binary=not weighted,
                    label="link weight / strongest of its relation", relative=True)
    n_sets = len(used)
    fig.suptitle(title if title is not None
        else f"{len(place)} relations among {n_sets} sets in their co-ordered orders",
                 x=0.01, ha="left", fontsize=10.5)
    note = ["Only blocks that hold a relation are drawn; blocks in one row share the order of their row set, "
            "blocks in one column the order of their column set",
            "shade: link weight relative to the strongest link of its relation"]
    if any_signed:
        note.append("blue positive, vermillion negative")
    if any(r.role != "core" for r in rels_all):
        note.append("dashed frame context, dotted supplementary")
    if ids:
        note.append("green frames: cells")
    if binned:
        note.append(f"links summed into bins ({sum(nb.values())} bins from {total} elements)")
    _caption(fig, "; ".join(note) + ".", th)
    return fig


def _mosaic_full(schema: Any, orders: Mapping[str, np.ndarray], ratios: Mapping[str, float], names: list[str],
                 rels: list[Any], cells: Any, *, mirror: bool, shade: float, labels: bool | str,
                 max_elements: int, title: str | None, figsize: tuple[float, float] | None, th: Theme,
                 mode: str = "links", what: str = "Mosaic") -> Any:
    """Every set on both axes (multiple-domain matrix); ``shade`` of the transposed copies."""
    plt = _style.pyplot()
    from matplotlib.patches import Rectangle

    sizes = np.array([schema.sets[s].n for s in names])
    total = int(sizes.sum())
    binned = total > max_elements
    nbins = sizes.copy()
    if binned:
        nbins = np.maximum(1, np.round(sizes * max_elements / max(total, 1)).astype(int))
    nbins = np.minimum(nbins, sizes)
    off = dict(zip(names, np.r_[0, np.cumsum(nbins)[:-1]].astype(int)))
    nb = dict(zip(names, nbins.astype(int)))
    big = int(nbins.sum())
    img = np.tile(_style.to_rgb(th.paper), (big, big, 1))
    own = {(r.source, r.target) for r in rels} | {(r.target, r.source) for r in rels if r.one_mode}
    drawn: list[tuple[Any, str, str, bool]] = []
    for r in rels:
        for a, b, light in ((r.source, r.target, False), (r.target, r.source, True)):
            if light and (r.one_mode or not mirror or (a, b) in own):
                continue
            drawn.append((r, a, b, light))
            y0, x0 = off[a], off[b]
            if mode == "blocks":
                tint = th.accent if r.one_mode else th.brand
                col = _style.mix(tint, "#FFFFFF", 0.62 if not light else 0.8)
                img[y0: y0 + nb[a], x0: x0 + nb[b]] = _style.to_rgb(col)
                continue
            block = _ordered_block(r, a, b, orders, nb[a], nb[b])
            img[y0: y0 + nb[a], x0: x0 + nb[b]] = _rgb(block, th, r.signed, shade=shade if light else 1.0)
    side_in = float(np.clip(3.2 + big * 0.06, 4.0, 6.2)) if mode == "links" else 4.2
    size = figsize or (side_in + 1.3, side_in + 0.9)
    maxlen = max((len(_short(t, 16)) for s in names for t in schema.sets[s].labels), default=1)
    side = side_in
    caps: dict[str, tuple[str | None, float, bool]] = {}
    for _ in range(3):  # matrix side, element labels and set captions depend on each other
        fs = _fit_font(big, side * 0.82)
        show = mode == "links" and not binned and (labels is True
                                                   or (labels == "auto" and fs >= _style.MIN_FONT))
        tick_in = (maxlen * 0.6 * max(fs, _style.MIN_FONT) / 72 + 0.05) if show else 0.0
        caps = _set_captions(schema, names, nb, big, 72.0 * side, 0.22 * 72.0 * min(size))
        across = [_text_pt(t, f, bold=True) / 72 for t, f, rot in caps.values() if t and rot]
        along = [1.3 * f / 72 for t, f, rot in caps.values() if t and not rot]
        cap_in = max(across + along + [0.12]) + 0.04
        avail = min(size[0] - tick_in - cap_in - 0.3, size[1] - tick_in - cap_in - (0.4 if title else 0.15))
        side = float(max(min(avail, side_in) if figsize is None else avail, 0.8))
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    ax.imshow(img, interpolation="nearest", aspect="equal")
    for s in names[1:]:
        ax.axhline(off[s] - 0.5, color=th.ink, lw=1.0, zorder=3)
        ax.axvline(off[s] - 0.5, color=th.ink, lw=1.0, zorder=3)
    for r in rels:
        if r.role == "core":
            continue
        for a, b in {(r.source, r.target), (r.target, r.source)}:
            ax.add_patch(Rectangle((off[b] - 0.5, off[a] - 0.5), nb[b], nb[a], fill=False, ec=th.brand,
                                   lw=1.3, ls=_role_style(r.role), zorder=4))
    ids = _cell_ids(cells, schema, orders)
    if ids and mode == "links":
        for a in names:
            for b in names:
                ia, ib = ids.get(a), ids.get(b)
                related = (a, b) in own or (b, a) in own
                if (ia is None and ib is None) or not related:
                    continue
                _block_cells(ax, ia, ib, off[a], off[b], nb[a], nb[b], schema.sets[a].n, schema.sets[b].n, th,
                             related)
    if show:
        lab = sum((_labels(schema, s, orders[s]) for s in names), [])
        fsl = max(fs, _style.MIN_FONT)
        ax.set_xticks(np.arange(big))
        ax.set_xticklabels([_short(t, 16) for t in lab], rotation=90, fontsize=fsl)
        ax.set_yticks(np.arange(big))
        ax.set_yticklabels([_short(t, 16) for t in lab], fontsize=fsl)
        ax.xaxis.tick_top()
        ax.tick_params(length=0, pad=1.5)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    hidden = []
    for s in names:
        cpos = off[s] + nb[s] / 2 - 0.5
        lab_s, fs_s, rot = caps[s]
        if lab_s is None:
            hidden.append(f"{s} ({schema.sets[s].n})")
            continue
        ax.text(cpos, big - 0.5 + big * 0.012, lab_s, ha="center", va="top", fontsize=fs_s,
                fontweight="bold", color=th.brand, clip_on=False, rotation=90 if rot else 0)
        ax.text(big - 0.5 + big * 0.012, cpos, lab_s, ha="left", va="center", fontsize=fs_s,
                fontweight="bold", color=th.brand, rotation=0 if rot else 270, clip_on=False)
    if mode == "blocks":
        unit_pt = 72.0 * side / max(big, 1)
        for r, a, b, light in drawn:
            w_pt, h_pt = nb[b] * unit_pt - 4, nb[a] * unit_pt - 3
            txt = _short(r.name, 14) + ("\n(transposed)" if light else "")
            txt_f, fs_b = _fit_label(txt, w_pt, 7.5 if not light else 6.5)
            if txt_f is None or len(txt_f.split("\n")) * 1.2 * fs_b > h_pt:
                txt_f, fs_b = _fit_label(_short(r.name, 14), w_pt, 7.5 if not light else 6.5)
            if txt_f is None or 1.2 * fs_b > h_pt:
                continue
            ax.text(off[b] + nb[b] / 2 - 0.5, off[a] + nb[a] / 2 - 0.5, txt_f, ha="center", va="center",
                    fontsize=fs_b, color=th.ink if not light else th.muted, zorder=6)
    for sp_ in ax.spines.values():
        sp_.set_color(th.ink)
    ttl = title if title is not None else f"{what} of {len(names)} sets and {len(rels)} relations"
    ax.set_title(_fit_title(ttl, size[0] * 0.95, 10.0), loc="left", pad=6)
    note = ["Every set on both axes in its order; empty blocks grey"]
    if mode == "links":
        note.append("shade: link weight relative to the strongest link of its relation")
    if any(r.signed for r in rels) and mode == "links":
        note.append("blue positive, vermillion negative")
    if mirror and any(not r.one_mode for r in rels):
        note.append("pale blocks repeat a relation transposed" if shade < 1 else
                    "each two-mode relation appears in both off-diagonal blocks")
    if any(r.role != "core" for r in rels):
        note.append("dashed frame context, dotted supplementary")
    if binned:
        note.append(f"links summed into {big} bins (from {total} elements)")
    if hidden:
        note.append("sets too small to name: " + ", ".join(hidden))
    if len(rels) <= 6 and mode == "links":
        note.append("crossing ratio " + ", ".join(f"{_short(r.name, 16)} {ratios.get(r.name, np.nan):.2f}"
                                                  for r in rels))
    _caption(fig, "; ".join(note) + ".", th)
    return fig


# ================================================================ block matrix
@_themed
def block_matrix(
    model_or_schema: Any,
    *,
    orders: Mapping[str, Sequence[int]] | None = None,
    cells: Any = None,
    sets: Sequence[str] | None = None,
    mode: str = "links",
    symmetric: bool = True,
    labels: bool | str = "auto",
    max_elements: int = 1200,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """The structured block matrix (supra-adjacency) of a multipartite graph.

    All sets are stacked on both axes, each in its order and separated by a
    grid line; a relation between two sets fills their off-diagonal block
    (and, when ``symmetric``, its transpose fills the mirrored block), a
    one-mode relation sits on the diagonal, and blocks without a relation are
    light grey.  The arrangement of the filled blocks shows the shape of the
    schema: a star gives an arrowhead, a chain a block-tridiagonal matrix, a
    cycle a block-cyclic one, one-mode tables a block diagonal.

    Parameters
    ----------
    model_or_schema : CoCross or (Schema, dict) or Schema
        Fitted model or schema (input orders when no orders are known).
    orders : dict of str to sequence of int, optional
        Orders that override those of the model.
    cells : Cells or dict, optional
        Cells outlined in every block.
    sets : sequence of str, optional
        Sets and their order along the axes; default the schema order.
    mode : {"links", "blocks"}, default "links"
        Draw every link, or only the pattern of filled blocks with the
        relation names (for small multiples of schema shapes).
    symmetric : bool, default True
        Fill the mirrored block of every two-mode relation too.
    labels : bool or "auto", default "auto"
        Element labels; "auto" when they fit at 5 points or more.
    max_elements : int, default 1200
        Above this many elements the links are summed into bins.
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    th: Theme = theme
    if mode not in ("links", "blocks"):
        raise ValueError("mode must be 'links' or 'blocks'")
    schema, ords, ratios = _resolve(model_or_schema)
    if orders is not None:
        for k, v in orders.items():
            ords[k] = np.asarray(v, int)
    names = list(sets) if sets is not None else list(schema.sets)
    rels = [r for r in schema.relations if r.source in names and r.target in names]
    ttl = (
        title if title is not None
        else f"Block matrix of a {schema.kind()} schema: {len(names)} sets, {len(rels)} relations"
    )
    return _mosaic_full(schema, ords, ratios, names, rels, cells, mirror=symmetric, shade=1.0, labels=labels,
                        max_elements=max_elements, title=ttl, figsize=figsize, th=th, mode=mode,
                        what="Block matrix")


def _set_captions(schema: Any, names: Sequence[str], nb: Mapping[str, int], big: int, side_pt: float,
                  max_len_pt: float) -> dict[str, tuple[str | None, float, bool]]:
    """Caption of every set band of a block matrix: ``(text, size, across)``.

    All captions run along their bands ("name (size)") at one font size when every one fits at
    6.5 points or more; otherwise all run across the bands (rotated), shortened to
    ``max_len_pt``, and a band too thin for a 5-point line gets no caption (``text`` None).
    """
    room = {s: side_pt * nb[s] / max(big, 1) - 3.0 for s in names}
    full = {s: f"{s} ({schema.sets[s].n})" for s in names}
    fits = {s: _fit_size(full[s], room[s], 9.0, 6.5, bold=True) for s in names}
    if all(v is not None for v in fits.values()):
        fs = float(min(v for v in fits.values() if v is not None))
        return {s: (full[s], fs, False) for s in names}
    thick = {s: room[s] / 1.3 for s in names}
    common = float(np.clip(min([t for t in thick.values() if t >= 6.0], default=6.0), 6.0, 7.5))
    texts = {s: f"{_short(s, 12)} ({schema.sets[s].n})" for s in names}
    if max(_text_pt(t, common, bold=True) for t in texts.values()) > max_len_pt:
        texts = {s: _short(s, 12) for s in names}
    chars = int(max_len_pt / (0.62 * common))
    texts = {s: (t if len(t) <= chars else _short(t, max(chars, 4))) for s, t in texts.items()}
    out: dict[str, tuple[str | None, float, bool]] = {}
    for s in names:
        fs = common if thick[s] >= common else thick[s]
        out[s] = (texts[s], float(fs), True) if fs >= _style.MIN_FONT else (None, 0.0, True)
    return out


def _block_cells(ax: Any, ia: np.ndarray | None, ib: np.ndarray | None, y0: int, x0: int, ha: int, wb: int,
                 na: int, nbb: int, th: Theme, related: bool) -> None:
    """Cell boundaries inside one mosaic block (positions scaled when binned)."""
    from matplotlib.patches import Rectangle

    sa, sb = ha / max(na, 1), wb / max(nbb, 1)
    if ia is not None:
        for k in _breaks(ia):
            ax.plot([x0 - 0.5, x0 + wb - 0.5], [y0 + k * sa - 0.5] * 2, color=th.accent, lw=0.6, alpha=0.6,
                    zorder=4)
    if ib is not None:
        for k in _breaks(ib):
            ax.plot([x0 + k * sb - 0.5] * 2, [y0 - 0.5, y0 + ha - 0.5], color=th.accent, lw=0.6, alpha=0.6,
                    zorder=4)
    if related and ia is not None and ib is not None:
        cseg: dict[int, list[tuple[int, int]]] = {}
        for a, b, c in _segments(ib):
            cseg.setdefault(c, []).append((a, b))
        for a, b, c in _segments(ia):
            if c < 0:
                continue
            for ca, cb in cseg.get(c, []):
                ax.add_patch(Rectangle((x0 + ca * sb - 0.5, y0 + a * sa - 0.5), (cb - ca) * sb, (b - a) * sa,
                                       fill=False, ec=th.accent, lw=1.4, zorder=5))


def _wrap(text: str, width: int) -> str:
    import textwrap

    return "\n".join(textwrap.wrap(text, width))


# ======================================================================== chain
@_themed
def chain(
    model: Any,
    path: Sequence[str],
    cells: Any = None,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Staircase of the relations along a path of sets, shared axes aligned.

    For a path ``A, B, C, D`` the blocks are A x B, then C x B below it (the
    columns of B line up), then C x D to its right (the rows of C line up),
    and so on, like the chained houses of quality function deployment or the
    levels of a bill of materials.

    Parameters
    ----------
    model : CoCross or (Schema, dict)
        Fitted model or schema with orders.
    path : sequence of str
        At least two sets; consecutive sets must share a relation.
    cells : Cells or dict, optional
        Cells drawn as boundaries and outlines in every block.
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the blocks fill it and the labels follow the
        space per element (at least 5 points, else not written).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    schema, orders, ratios = _resolve(model)
    path = list(path)
    if len(path) < 2:
        raise ValueError("a chain needs at least two sets")
    row_sets = path[0::2]
    col_sets = path[1::2]
    n_r = [schema.sets[s].n for s in row_sets]
    n_c = [schema.sets[s].n for s in col_sets]
    tot_r, tot_c = sum(n_r), sum(n_c)
    unit = float(np.clip(7.5 / max(tot_r, tot_c, 1), 0.04, 0.22))
    size = figsize or (max(4.5, tot_c * unit + 2.2), max(4.0, tot_r * unit + 1.8))
    if figsize is not None:
        len_r = max((len(_short(t, 18)) for s in row_sets for t in schema.sets[s].labels), default=1)
        len_c = max((len(_short(t, 18)) for s in col_sets for t in schema.sets[s].labels), default=1)
        for _ in range(4):
            f = _fit_font(1, unit)
            on = f >= _style.MIN_FONT
            lw = (len_r * 0.6 * f / 72 + 0.1 if on else 0.0) + 0.3
            lh = (len_c * 0.6 * f / 72 + 0.1 if on else 0.0) + 0.3
            unit = float(max(0.005, min((size[0] - lw - 0.2) / max(tot_c, 1),
                                        (size[1] - lh - 0.35 - 0.3 * len(row_sets)) / max(tot_r, 1))))
    fig = plt.figure(figsize=size, layout="constrained")
    gs = fig.add_gridspec(len(row_sets), len(col_sets), width_ratios=n_c, height_ratios=n_r,
                          wspace=0.01, hspace=0.01)
    ids = _cell_ids(cells, schema, orders)
    axes = {}
    for k in range(len(path) - 1):
        if k % 2 == 0:
            gi, gj, rows, cols = k // 2, k // 2, path[k], path[k + 1]
        else:
            gi, gj, rows, cols = (k + 1) // 2, (k - 1) // 2, path[k + 1], path[k]
        rels = _find_relations(schema, rows, cols)
        ax = fig.add_subplot(gs[gi, gj])
        axes[(gi, gj)] = (ax, rows, cols)
        if not rels:
            ax.text(0.5, 0.5, f"no relation\n{rows} - {cols}", ha="center", va="center",
                    transform=ax.transAxes, color=th.muted)
            ax.set_facecolor(th.paper)
            continue
        r = rels[0]
        dense = _ordered_dense(r, rows, orders)
        ax.imshow(_rgb(dense, th, r.signed), aspect="auto", interpolation="nearest")
        _draw_cell_lines(ax, ids.get(rows), ids.get(cols), th)
        head, fs_h = _name_ratio(r.name, ratios.get(r.name, np.nan), 72 * schema.sets[cols].n * unit - 2)
        ax.set_title(head, fontsize=fs_h, fontweight="normal", color=th.ink, loc="left", pad=3)
        for s_ in ax.spines.values():
            s_.set_color(th.ink if r.role == "core" else th.brand)
            s_.set_linestyle(_role_style(r.role))
        ax.set_xticks([])
        ax.set_yticks([])
    for (gi, gj), (ax, rows, cols) in axes.items():
        leftmost = min(j for (i, j) in axes if i == gi) == gj
        lowest = max(i for (i, j) in axes if j == gj) == gi
        if leftmost:
            _ticks(ax, "y", _labels(schema, rows, orders[rows]), length_in=schema.sets[rows].n * unit)
            lab, fs_l = _fit_label(rows, 72 * schema.sets[rows].n * unit, 9.0, 6.0, bold=True)
            ax.set_ylabel(lab or "", color=th.brand, fontweight="bold", fontsize=max(fs_l, _style.MIN_FONT))
        if lowest:
            if _ticks(ax, "x", _labels(schema, cols, orders[cols]), length_in=schema.sets[cols].n * unit):
                ax.tick_params(axis="x", labelrotation=90)
            lab, fs_l = _fit_label(cols, 72 * schema.sets[cols].n * unit, 9.0, 6.0, bold=True)
            ax.set_xlabel(lab or "", color=th.brand, fontweight="bold", fontsize=max(fs_l, _style.MIN_FONT))
    head = title if title is not None else "Staircase along " + " → ".join(path)
    fig.suptitle(_fit_title(head, size[0] * 0.95, 12.0), x=0.02, ha="left")
    _caption(fig, "Consecutive blocks share an axis: columns line up vertically, rows horizontally. "
                  "Colour: weight relative to the strongest link of each relation.", th)
    return fig


# ========================================================================= star
@_themed
def star(
    model: Any,
    centre: str,
    cells: Any = None,
    *,
    sets: Sequence[str] | None = None,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """The centre set as shared rows, every attribute matrix beside it.

    Parameters
    ----------
    model : CoCross or (Schema, dict)
        Fitted model or schema with orders.
    centre : str
        The set whose order is shared by all blocks (rows).
    cells : Cells or dict, optional
        Cells of the centre (and of the other sets) drawn in every block.
    sets : sequence of str, optional
        Neighbouring sets to show and their order; default all neighbours
        (a one-mode relation of the centre comes first).
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the blocks fill it and the labels follow the
        space per element (at least 5 points, else not written).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    schema, orders, ratios = _resolve(model)
    if centre not in schema.sets:
        raise KeyError(centre)
    rels = [r for r in schema.relations if centre in (r.source, r.target)]
    if sets is not None:
        keep = list(sets)
        rels = [r for r in rels if (r.target if r.source == centre else r.source) in keep]
        rels.sort(key=lambda r: keep.index(r.target if r.source == centre else r.source))
    else:
        rels.sort(key=lambda r: (not r.one_mode, ("core", "context", "supplementary").index(r.role)))
    if not rels:
        raise ValueError(f"set {centre!r} has no relation")
    widths = [schema.sets[r.target if r.source == centre else r.source].n for r in rels]
    n = schema.sets[centre].n
    unit = float(np.clip(8.0 / max(sum(widths), n, 1), 0.04, 0.22))
    size = figsize or (max(5.0, sum(widths) * unit + 2.5), max(3.5, n * unit + 2.0))
    if figsize is not None:
        len_r = max((len(_short(t, 18)) for t in schema.sets[centre].labels), default=1)
        others = [r.target if r.source == centre else r.source for r in rels]
        len_c = max((len(_short(t, 18)) for o in others for t in schema.sets[o].labels), default=1)
        for _ in range(4):
            f = _fit_font(1, unit)
            on = f >= _style.MIN_FONT
            lw = (len_r * 0.6 * f / 72 + 0.1 if on else 0.0) + 0.3
            lh = (len_c * 0.6 * f / 72 + 0.1 if on else 0.0) + 0.3
            unit = float(max(0.005, min((size[0] - lw - 0.2 - 0.04 * len(rels)) / max(sum(widths), 1),
                                        (size[1] - lh - 0.4 - 0.35) / max(n, 1))))
    fig = plt.figure(figsize=size, layout="constrained")
    gs = fig.add_gridspec(1, len(rels), width_ratios=widths, wspace=0.02)
    ids = _cell_ids(cells, schema, orders)
    for k, r in enumerate(rels):
        other = r.target if r.source == centre else r.source
        ax = fig.add_subplot(gs[0, k])
        dense = _ordered_dense(r, centre, orders)
        ax.imshow(_rgb(dense, th, r.signed), aspect="auto", interpolation="nearest")
        _draw_cell_lines(ax, ids.get(centre), ids.get(other), th)
        ax.set_yticks([])
        room = 72 * widths[k] * unit
        if k == 0:
            _ticks(ax, "y", _labels(schema, centre, orders[centre]), length_in=n * unit)
            lab, fs_l = _fit_label(centre, 72 * n * unit, 9.0, 6.0, bold=True)
            ax.set_ylabel(lab or "", color=th.brand, fontweight="bold", fontsize=max(fs_l, _style.MIN_FONT))
        if _ticks(ax, "x", _labels(schema, other, orders[other]), limit=45, length_in=widths[k] * unit):
            ax.tick_params(axis="x", labelrotation=90)
        lab, fs_l = _fit_label(other if not r.one_mode else f"{other} (one-mode)", room, 9.0, 6.0, bold=True)
        ax.set_xlabel(lab or "", color=th.brand, fontweight="bold", fontsize=max(fs_l, _style.MIN_FONT))
        head, fs_h = _name_ratio(r.name, ratios.get(r.name, np.nan), room, sep="\n")
        ax.set_title(head, fontsize=fs_h, fontweight="normal", color=th.ink)
        for s_ in ax.spines.values():
            s_.set_color(th.ink if r.role == "core" else th.brand)
            s_.set_linestyle(_role_style(r.role))
    head = title if title is not None else f"Star around {centre}: all blocks share its order"
    fig.suptitle(_fit_title(head, size[0] * 0.95, 12.0), x=0.02, ha="left")
    _caption(fig, "Colour: weight relative to the strongest link of each relation; dashed frame context, "
                  "dotted supplementary.", th)
    return fig


# =============================================================== parallel lists
@_themed
def parallel_lists(
    model: Any,
    sets: Sequence[str],
    bundles: Any = None,
    sankey: bool = False,
    max_edges: int = 3000,
    *,
    labels: bool | str = "auto",
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Sets as vertical lists in their orders, links drawn between neighbours.

    Parameters
    ----------
    model : CoCross or (Schema, dict)
        Fitted model or schema with orders.
    sets : sequence of str
        The columns, left to right; links are drawn between neighbouring
        columns that share a relation.
    bundles : Cells or dict, optional
        Cells: links are coloured by the cell of their left end and every
        column gets a bar of cell segments.
    sankey : bool, default False
        Curved bands whose width follows the link weight; otherwise straight
        lines whose opacity follows the weight.
    max_edges : int, default 3000
        Keep at most this many links (the heaviest) in total.
    labels : bool or "auto", default "auto"
        Write element labels; "auto" up to 40 elements per column and when
        they fit at 5 points or more (the font follows the spacing).
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    from matplotlib.collections import LineCollection, PathCollection
    from matplotlib.path import Path

    th: Theme = theme
    schema, orders, ratios = _resolve(model)
    sets = list(sets)
    k = len(sets)
    if k < 2:
        raise ValueError("give at least two sets")
    ids = _cell_ids(bundles, schema, orders)
    nmax = max(schema.sets[s].n for s in sets)
    fig, ax, created = _new_axes(ax, figsize,
                                 (max(5.5, 2.6 * k + 1.0), float(np.clip(2.5 + 0.16 * nmax, 4.0, 10.0))))
    has_title = title is None or bool(title)
    wa, ha_in = _area(fig, ax, created, 0.1, 0.32 if has_title else 0.05)
    # label font per column from the spacing of its elements; room for the outer labels beside the axes
    lab_fs: dict[str, float | None] = {}
    for s in sets:
        n_s = schema.sets[s].n
        pitch = 72.0 * ha_in / 1.15 / max(n_s, 1)
        f = float(min(8.5, 0.85 * pitch))
        want = (n_s <= 40 and f >= _style.MIN_FONT) if labels == "auto" else bool(labels)
        lab_fs[s] = max(f, _style.MIN_FONT) if want else None

    def _end_w(s: str, chars: int = 20) -> float:
        f = lab_fs[s]
        return 0.0 if f is None else max((len(_short(t, chars)) for t in schema.sets[s].labels), default=0) \
            * 0.6 * f / 72 + 0.08

    end_chars = 20
    while True:
        side_l, side_r = _end_w(sets[0], end_chars), _end_w(sets[-1], end_chars)
        unit_in = (wa - side_l - side_r - 0.1) / max(k - 1, 1)
        if unit_in >= 0.45 * wa / max(k - 1, 1) or end_chars <= 4:
            break
        end_chars -= 2
    unit_in = max(unit_in, 0.2)
    gap_pt = 72.0 * unit_in

    def ypos(s: str) -> np.ndarray:
        n = schema.sets[s].n
        pos = np.empty(n)
        pos[orders[s]] = 1.0 - (np.arange(n) + 0.5) / n
        return pos

    gaps = []
    for i in range(k - 1):
        rels = _find_relations(schema, sets[i], sets[i + 1])
        gaps.append(rels)
    total_links = sum(r.matrix.nnz for g in gaps for r in g)
    per_gap = max(1, max_edges // max(1, sum(1 for g in gaps if g)))
    dropped = 0
    dx = 0.04
    note_top = 1.07
    for i, rels in enumerate(gaps):
        if not rels:
            continue
        a, b = sets[i], sets[i + 1]
        ya, yb = ypos(a), ypos(b)
        pa_pos = np.empty(schema.sets[a].n, int)
        pa_pos[orders[a]] = np.arange(schema.sets[a].n)
        segs, cols, widths, styles = [], [], [], []
        allw = []
        for r in rels:
            m = sp.coo_matrix(_oriented(r, a))
            allw.append(np.abs(m.data))
        wmax = max((w.max() for w in allw if w.size), default=1.0)
        for r in rels:
            m = sp.coo_matrix(_oriented(r, a))
            keep = np.argsort(-np.abs(m.data), kind="stable")[:per_gap]
            dropped += m.nnz - len(keep)
            for e in keep:
                i0, j0, w = m.row[e], m.col[e], m.data[e]
                y0, y1 = ya[i0], yb[j0]
                t = abs(w) / wmax if wmax > 0 else 1.0
                if ids.get(a) is not None:
                    cid = ids[a][pa_pos[i0]]
                    base = th.colour(cid % len(th.categorical)) if cid >= 0 else th.muted
                else:
                    base = th.pos
                if w < 0:
                    base = th.neg
                rgba = list(_style.to_rgb(base)) + [0.12 + 0.7 * t if not sankey else 0.35 + 0.3 * t]
                segs.append(((i + dx, y0), (i + 1 - dx, y1)))
                cols.append(rgba)
                widths.append(0.3 + 3.2 * t * float(np.clip(5.0 / np.sqrt(nmax), 0.3, 1.2)) if sankey
                              else 0.6 + 0.9 * t)
                styles.append("--" if w < 0 else "-")
        if sankey:
            paths = []
            for (p0, p1) in segs:
                xm = (p0[0] + p1[0]) / 2
                paths.append(Path([p0, (xm, p0[1]), (xm, p1[1]), p1],
                                  [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]))
            pc = PathCollection(paths, facecolors="none", edgecolors=cols, linewidths=widths, zorder=2)
            pc.set_capstyle("butt")
            ax.add_collection(pc)
        else:
            lc = LineCollection(segs, colors=cols, linewidths=widths, linestyles=styles, zorder=2)
            ax.add_collection(lc)
        txt = "\n".join(f"{_short(r.name, 30)}: ratio {ratios.get(r.name, np.nan):.2f}" for r in rels)
        fs_n = _fit_size(txt, 0.95 * gap_pt, 7.5, 6.0)
        if fs_n is None:
            txt = "\n".join(_name_ratio(r.name, ratios.get(r.name, np.nan), 0.95 * gap_pt, 7.5, sep="\n")[0]
                            for r in rels)
            fs_n = _fit_size(txt, 0.95 * gap_pt, 7.5) or _style.MIN_FONT
        ax.text(i + 0.5, 1.035, txt, ha="center", va="bottom", fontsize=fs_n, color=th.muted)
        note_top = max(note_top, 1.035 + len(txt.split("\n")) * 1.25 * fs_n / 72 / ha_in * 1.15)
    fits_n = [_fit_size(f"{s}\n({schema.sets[s].n})", 0.95 * gap_pt, 9.0, 6.0, bold=True) for s in sets]
    fs_names = min(fits_n) if all(f is not None for f in fits_n) else None  # type: ignore[type-var]
    for i, s in enumerate(sets):
        n = schema.sets[s].n
        y = 1.0 - (np.arange(n) + 0.5) / n
        ax.scatter(np.full(n, i), y, s=float(np.clip(900 / n, 4, 30)), color=th.ink, zorder=3, marker="_",
                   linewidths=1.6)
        if ids.get(s) is not None:
            for a0, b0, c in _segments(ids[s]):
                col = th.colour(c % len(th.categorical)) if c >= 0 else th.grid
                ax.plot([i - 0.012, i - 0.012] if i == 0 else [i + 0.012, i + 0.012],
                        [1.0 - a0 / n, 1.0 - b0 / n], color=col, lw=4, solid_capstyle="butt", zorder=3)
        fs_e = lab_fs[s]
        if fs_e is not None:
            lab = _labels(schema, s, orders[s])
            mid_chars = min(14, int(0.5 * gap_pt / (0.6 * 0.92 * fs_e)))
            pad_x = 0.03 / max(unit_in, 0.2)  # about 0.03 inches beside the axis
            for yy, t in zip(y, lab):
                if i == 0:
                    ax.text(i - pad_x, yy, _short(t, end_chars), ha="right", va="center", fontsize=fs_e,
                            color=th.ink)
                elif i == k - 1:
                    ax.text(i + pad_x, yy, _short(t, end_chars), ha="left", va="center", fontsize=fs_e,
                            color=th.ink)
                elif mid_chars >= 3:
                    ax.text(i, yy, _short(t, mid_chars), ha="center", va="center", fontsize=fs_e * 0.92,
                            color=th.ink, zorder=5,
                            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
        name_s, fs_s = (f"{s}\n({n})", fs_names) if fs_names is not None else \
            _fit_label(f"{s}\n({n})", 0.95 * gap_pt, 6.0, _style.MIN_FONT, bold=True)
        if name_s is not None:
            if "\n" not in name_s:
                name_s = f"{name_s}\n({n})"
            ax.text(i, -0.03, name_s, ha="center", va="top", fontsize=fs_s, fontweight="bold", color=th.brand)
    m_l = (side_l + 0.05) / max(unit_in, 1e-9)
    m_r = (side_r + 0.05) / max(unit_in, 1e-9)
    ax.set_xlim(-max(m_l, 0.08), k - 1 + max(m_r, 0.08))
    ax.set_ylim(-0.08, max(1.07, note_top + 0.01))
    ax.axis("off")
    kind = "Sankey bands" if sankey else "Parallel lists"
    head = title if title is not None else f"{kind}: {' | '.join(sets)} in co-ordered order"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95, 10.0), loc="left")
    note = "Each column lists a set from first (top) to last; " + (
        "band width follows the link weight" if sankey else "line opacity follows the link weight")
    if ids:
        note += "; colour marks the cell of the left end"
    if any(r.signed for g in gaps for r in g):
        note += "; dashed vermillion links are negative"
    if dropped:
        note += f"; the {total_links - dropped:,} heaviest of {total_links:,} links shown"
    _caption(fig, note + ".", th)
    return fig


# ======================================================================= radial
def _cycle_order(schema: Any) -> list[str]:
    names = [s for s in schema.sets]
    adj: dict[str, list[str]] = {s: [] for s in names}
    for r in schema.relations:
        if not r.one_mode:
            adj[r.source].append(r.target)
            adj[r.target].append(r.source)
    if not names:
        return []
    start = max(names, key=lambda s: len(adj[s]))
    out, cur = [start], start
    while True:
        nxt = [s for s in adj[cur] if s not in out]
        if not nxt:
            break
        cur = min(nxt, key=lambda s: len(adj[s]))
        out.append(cur)
    out += [s for s in names if s not in out]
    return out


def _circle_order(schema: Any) -> list[str]:
    """Sets around a circle so that as many relations as possible join neighbouring axes."""
    from itertools import permutations

    names = list(schema.sets)
    k = len(names)
    if k <= 3:
        return _cycle_order(schema)
    if k > 8:
        return _cycle_order(schema)
    pairs: dict[frozenset, int] = {}
    for r in schema.relations:
        if not r.one_mode:
            key = frozenset((r.source, r.target))
            pairs[key] = pairs.get(key, 0) + 1
    best, best_score = names, -1
    for rest in permutations(names[1:]):
        if rest and rest[0] > rest[-1]:
            continue  # a ring read backwards is the same ring
        ring = [names[0], *rest]
        score = sum(pairs.get(frozenset((ring[i], ring[(i + 1) % k])), 0) for i in range(k))
        if score > best_score:
            best, best_score = ring, score
    return best


@_themed
def radial(
    model: Any,
    sets: Sequence[str] | None = None,
    cells: Any = None,
    *,
    labels: bool | str = "auto",
    max_edges: int = 3000,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Radial (hive) layout: one axis per set around the centre, for cyclic schemas.

    Elements sit on their set's axis from the centre outwards in their order,
    and every link is a curve between two axes; two links between adjacent
    axes cross exactly when they cross in the two-layer drawing, so a cycle
    of relations closes without breaking any of them.

    Parameters
    ----------
    model : CoCross or (Schema, dict)
        Fitted model or schema with orders.
    sets : sequence of str, optional
        Sets clockwise from the top; default follows the cycle of the schema.
    cells : Cells or dict, optional
        Links coloured by the cell of their source element.
    labels : bool or "auto", default "auto"
        Element labels along the axes; "auto" up to 18 per set.  The font
        follows the spacing of the elements (at least 5 points); when they
        are too close, every second (third) label is written, and labels
        near the centre are shortened or left out where the neighbouring
        axis leaves no room.
    max_edges : int, default 3000
        Keep at most this many links (the heaviest).
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    from matplotlib.collections import PathCollection
    from matplotlib.path import Path

    th: Theme = theme
    schema, orders, ratios = _resolve(model)
    names = list(sets) if sets is not None else _circle_order(schema)
    k = len(names)
    ang = {s: np.pi / 2 - 2 * np.pi * i / k for i, s in enumerate(names)}
    r0 = 0.18
    ids = _cell_ids(cells, schema, orders)

    def radius(s: str) -> np.ndarray:
        n = schema.sets[s].n
        r = np.empty(n)
        r[orders[s]] = r0 + (1 - r0) * (np.arange(n) + 0.5) / n
        return r

    fig, ax, created = _new_axes(ax, figsize, (7.2, 7.2))
    has_title = title is None or bool(title)
    wa, ha_in = _area(fig, ax, created, 0.1, 0.4 if has_title else 0.1)
    # one data unit (the length of an axis) in points, set-name size and the room the set names need
    def _anchor(u: np.ndarray, centred: bool) -> tuple[str, str]:
        """Alignment of a set name at the end of its axis (growing outwards)."""
        if centred and abs(u[0]) > abs(u[1]):  # near-horizontal axis: on the side without element labels
            return "center", ("top" if u[0] > 0 else "bottom")
        return ("left" if u[0] > 0.2 else ("right" if u[0] < -0.2 else "center"),
                "bottom" if u[1] > 0.2 else ("top" if u[1] < -0.2 else "center"))

    def _name_box(s: str, fs_: float, unit_: float, centred: bool) -> tuple[float, float, float, float]:
        x0, y0, w_, h_, _, _ = _name_place(s, fs_, unit_, centred)
        return x0, y0, w_, h_

    def _name_place(s: str, fs_: float, unit_: float, centred: bool
                    ) -> tuple[float, float, float, float, float, float]:
        """Box ``(x0, y0, w, h)`` of a set name and its anchor point."""
        u = np.array([np.cos(ang[s]), np.sin(ang[s])])
        w_ = _text_pt(f"{s} ({schema.sets[s].n})", fs_, bold=True) / unit_
        h_ = 1.25 * fs_ / unit_
        hz, vt = _anchor(u, centred)
        px, py = 1.06 * u[0], 1.06 * u[1]
        if hz == "center" and vt != "center" and abs(u[0]) > abs(u[1]):  # clear of the axis line
            px = u[0]
            py = u[1] + (0.05 + w_ / 2 * abs(u[1] / u[0])) * (1.0 if vt == "bottom" else -1.0)
        x0 = px - {"left": 0.0, "right": w_, "center": w_ / 2}[hz]
        y0 = py - {"bottom": 0.0, "top": h_, "center": h_ / 2}[vt]
        return x0, y0, w_, h_, px, py

    best = (-1.0, False, 10.0)
    for centred in (False, True):
        unit_pt, fs_set = 72.0 * min(wa, ha_in) / 2.6, 10.0
        for _ in range(3):
            fs_set = float(np.clip(unit_pt / 11.0, 6.5, 10.0))
            lim = np.array([-1.02, 1.02, -1.02, 1.02])
            for s in names:
                x0, y0, w_, h_ = _name_box(s, fs_set, unit_pt, centred)
                lim = np.array([min(lim[0], x0 - 0.04), max(lim[1], x0 + w_ + 0.04),
                                min(lim[2], y0 - 0.04), max(lim[3], y0 + h_ + 0.04)])
            unit_pt = 72.0 * min(wa / (lim[1] - lim[0]), ha_in / (lim[3] - lim[2]))
        if unit_pt > best[0] * 1.05:
            best = (unit_pt, centred, fs_set)
    unit_pt, centred, fs_set = best
    unit_pt *= 0.95  # element labels may stick out a little beyond the set names
    ext: list[np.ndarray] = []
    rels = [r for r in schema.relations if r.source in ang and r.target in ang and not r.one_mode]
    nnz = sum(r.matrix.nnz for r in rels)
    per = max(1, max_edges // max(len(rels), 1))
    paths, cols, lws = [], [], []
    thinned = False
    fade = float(np.clip(9.0 / np.sqrt(max(min(nnz, max_edges), 1)), 0.12, 0.7))
    for ri, r in enumerate(rels):
        a, b = r.source, r.target
        ta, tb = ang[a], ang[b]
        d = (tb - ta + np.pi) % (2 * np.pi) - np.pi
        ra, rb = radius(a), radius(b)
        m = sp.coo_matrix(r.matrix)
        keep = np.argsort(-np.abs(m.data), kind="stable")[:per]
        wmax = float(np.abs(m.data).max()) if m.nnz else 1.0
        posa = np.empty(m.shape[0], int)
        posa[orders[a]] = np.arange(m.shape[0])
        for e in keep:
            i0, j0, w = m.row[e], m.col[e], m.data[e]
            p0 = ra[i0] * np.array([np.cos(ta), np.sin(ta)])
            p1 = rb[j0] * np.array([np.cos(tb), np.sin(tb)])
            c0 = ra[i0] * np.array([np.cos(ta + d / 3), np.sin(ta + d / 3)])
            c1 = rb[j0] * np.array([np.cos(tb - d / 3), np.sin(tb - d / 3)])
            paths.append(Path([p0, c0, c1, p1], [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]))
            if w < 0:
                base = th.neg
            elif ids.get(a) is not None and ids[a][posa[i0]] >= 0:
                base = th.colour(ids[a][posa[i0]] % len(th.categorical))
            else:
                safe = [c for c in th.categorical if c != th.neg]
                base = safe[ri % len(safe)]
            t = abs(w) / wmax if wmax > 0 else 1.0
            cols.append(list(_style.to_rgb(base)) + [fade * (0.35 + 0.65 * t)])
            lws.append(0.6 + 1.0 * t)
    ax.add_collection(PathCollection(paths, facecolors="none", edgecolors=cols, linewidths=lws, zorder=2))
    for s in names:
        t = ang[s]
        u = np.array([np.cos(t), np.sin(t)])
        ax.plot([r0 * u[0], u[0]], [r0 * u[1], u[1]], color=th.ink, lw=1.4, zorder=3, solid_capstyle="round")
        n = schema.sets[s].n
        rr = r0 + (1 - r0) * (np.arange(n) + 0.5) / n
        ax.scatter(rr * u[0], rr * u[1], s=float(np.clip(500 / n, 3, 18)), color=th.ink, zorder=4)
        # anchor the set name on its side facing the axis end, so it grows outwards
        ha_, va_ = _anchor(u, centred)
        x0, y0, w_, h_, px, py = _name_place(s, fs_set, unit_pt, centred)
        ax.text(px, py, f"{s} ({n})", ha=ha_, va=va_, fontsize=fs_set, fontweight="bold", color=th.brand)
        ext += [np.array([x0, y0]), np.array([x0 + w_, y0 + h_]), u, r0 * u]
        pitch = (1 - r0) * unit_pt / max(n, 1)  # points between neighbouring elements
        step = 1 if 0.85 * pitch >= _style.MIN_FONT else int(np.ceil(_style.MIN_FONT / (0.85 * pitch)))
        show = (n <= 18 and step <= 3) if labels == "auto" else bool(labels) and step <= max(3, n // 4)
        if show:
            fs = float(min(7.0, 0.85 * pitch * step))
            if step > 1:
                thinned = True
            perp = np.array([-u[1], u[0]])
            rot = (np.degrees(t) + 90.0) % 360.0
            if 90.0 < rot < 270.0:
                rot -= 180.0
            tdir = np.array([np.cos(np.radians(rot)), np.sin(np.radians(rot))])
            ha = "left" if tdir @ perp > 0 else "right"
            lab = _labels(schema, s, orders[s])
            wedge = np.sin(min(2 * np.pi / max(k, 1), np.pi / 2)) if k > 1 else 1.0
            for j, (rad, txt) in enumerate(zip(rr, lab)):
                if j % step:
                    continue
                room = 0.9 * rad * unit_pt * wedge - 0.045 * unit_pt  # up to the neighbouring axis
                chars = int(room / (0.6 * fs))
                if chars < 3:
                    continue
                p = rad * u + 0.045 * perp  # clear of the element dot
                txt_s = _short(txt, min(12, chars))
                ax.text(p[0], p[1], txt_s, fontsize=fs, color=th.ink, rotation=rot,
                        ha=ha, va="center", rotation_mode="anchor", zorder=5)
                ext.append(p + (1.0 if ha == "left" else -1.0) * tdir * _text_pt(txt_s, fs) / unit_pt)
    if ext:
        q = np.array(ext)
        lim = np.array([q[:, 0].min() - 0.04, q[:, 0].max() + 0.04,
                        q[:, 1].min() - 0.04, q[:, 1].max() + 0.04])
    ax.set_xlim(lim[0], lim[1])
    ax.set_ylim(lim[2], lim[3])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(_fit_title(title if title is not None
                            else f"Radial layout of a {schema.kind()} schema with {k} sets",
                            float(fig.get_figwidth()) * 0.95, 10.0), loc="left")
    note = "Each axis lists a set from the centre (first) outwards (last); two links between adjacent axes " \
           "cross only when they cross in the two-layer drawing. Crossing ratio: " + ", ".join(
               f"{_short(r.name, 14)} {ratios.get(r.name, np.nan):.2f}" for r in rels[:8]) + "."
    if nnz > max_edges:
        note += f" The {min(nnz, per * len(rels)):,} heaviest of {nnz:,} links are drawn."
    if thinned:
        note += " Where the elements are too close, only every second or third label is written."
    _caption(fig, _wrap(note, 110), th)
    return fig


# ================================================================= schema graph
def _tension(schema: Any, ratios: Mapping[str, float]) -> dict[str, float]:
    """Share of the objective carried by a relation over its share of the weight."""
    lam = {r.name: max(r.strength, 0.0) for r in schema.relations}
    tot_l = sum(lam.values())
    contrib = {k: lam[k] * float(ratios.get(k, 0.0)) for k in lam}
    tot_c = sum(contrib.values())
    out = {}
    for k in lam:
        if tot_l <= 0 or tot_c <= 0 or lam[k] <= 0:
            out[k] = float(ratios.get(k, 0.0))
        else:
            out[k] = (contrib[k] / tot_c) / (lam[k] / tot_l)
    return out


def _tree_layout(names: Sequence[str], nbrs: Mapping[str, Sequence[str]], horizontal: bool
                 ) -> dict[str, np.ndarray]:
    """Layered drawing of a tree: the centre of the tree first, every child one level further.

    Leaves get consecutive slots, a parent sits at the mean slot of its children, so no two
    sets of one level share a place.
    """
    import networkx as nx

    g = nx.Graph()
    g.add_nodes_from(names)
    g.add_edges_from((a, b) for a in names for b in nbrs[a])
    ecc = {}
    for comp in nx.connected_components(g):
        ecc.update(nx.eccentricity(g.subgraph(comp)))
    roots: list[str] = []
    seen: set[str] = set()
    for s in sorted(names, key=lambda x: (ecc[x], -len(nbrs[x]), list(names).index(x))):
        if s not in seen:
            roots.append(s)
            seen |= nx.node_connected_component(g, s)
    depth: dict[str, int] = {}
    slot: dict[str, float] = {}
    nxt = [0.0]

    def visit(s: str, d: int, parent: str | None) -> float:
        depth[s] = d
        kids = [x for x in nbrs[s] if x != parent and x not in depth]
        if not kids:
            slot[s] = nxt[0]
            nxt[0] += 1.0
        else:
            slot[s] = float(np.mean([visit(x, d + 1, s) for x in kids]))
        return slot[s]

    for r in roots:
        visit(r, 0, None)
        nxt[0] += 0.5
    if horizontal:
        return {s: np.array([float(depth[s]), -slot[s]]) for s in names}
    return {s: np.array([slot[s], -float(depth[s])]) for s in names}


def _schema_positions(schema: Any, kind: str, horizontal: bool) -> dict[str, np.ndarray]:
    """Raw positions of the sets of a schema graph (any scale; the view fits them to the axes)."""
    import networkx as nx

    names = list(schema.sets)
    nbrs = {s: [x for x in schema.neighbours(s, active_only=False) if x != s] for s in names}
    if kind == "star" and len(names) > 3:
        hub = max(names, key=lambda s: len(schema.neighbours(s, active_only=False)))
        others = [s for s in names if s != hub]
        pos = {hub: np.zeros(2)}
        for i, s in enumerate(others):
            t = np.pi / 2 + 2 * np.pi * i / len(others) + (np.pi / 2 if len(others) == 2 else 0.0)
            pos[s] = np.array([np.cos(t), np.sin(t)])
        return pos
    if kind in ("chain", "pair", "star") or len(names) <= 2:
        seq = _cycle_order(schema)
        ends = [x for x in seq if len(nbrs[x]) <= 1]
        start = ends[0] if ends else seq[0]
        path, cur = [start], start
        while True:
            nxt = [x for x in nbrs[cur] if x not in path]
            if not nxt:
                break
            cur = nxt[0]
            path.append(cur)
        path += [x for x in names if x not in path]
        if horizontal:
            return {x: np.array([float(i), 0.5 * (i % 2)]) for i, x in enumerate(path)}
        return {x: np.array([0.5 * (i % 2), -float(i)]) for i, x in enumerate(path)}
    if kind == "tree":
        return _tree_layout(names, nbrs, horizontal)
    g = nx.Graph()
    g.add_nodes_from(names)
    g.add_edges_from((a, b) for a in names for b in nbrs[a])
    if kind == "cycle" or len(names) <= 3:
        lay = nx.circular_layout(g)
    else:
        lay = nx.kamada_kawai_layout(g)
    return {k: np.asarray(v, float) for k, v in lay.items()}


def _boxes_overlap(xy: np.ndarray, hw: np.ndarray, hh: np.ndarray, gap: float) -> bool:
    """Whether any two axis-aligned boxes (centres ``xy``, half sizes ``hw``, ``hh``) overlap."""
    dx = np.abs(xy[:, None, 0] - xy[None, :, 0]) - (hw[:, None] + hw[None, :] + gap)
    dy = np.abs(xy[:, None, 1] - xy[None, :, 1]) - (hh[:, None] + hh[None, :] + gap)
    hit = (dx < 0) & (dy < 0)
    np.fill_diagonal(hit, False)
    return bool(hit.any())


def _seg_dist(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    """Distance of point ``p`` from the segment ``a``-``b``."""
    d = b - a
    t = float(np.clip(np.dot(p - a, d) / max(float(np.dot(d, d)), 1e-12), 0.0, 1.0))
    return float(np.hypot(*(p - a - t * d)))


@_themed
def schema_graph(
    schema_or_model: Any,
    values: Mapping[str, float] | None = None,
    metric: str = "ratio",
    *,
    pos: Mapping[str, Sequence[float]] | None = None,
    legend: bool | None = None,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """The schema as a graph: sets are nodes, relations are edges.

    Sets are boxes (name and size), relations are lines between them (a loop
    for a one-mode relation), whose width follows the number of links and,
    for a fitted model, whose colour shows the crossing ratio or the tension.
    A star is drawn around its centre, a chain as a zigzag, a tree in levels
    from its centre (so that no two boxes overlap), a cycle on a circle; the
    drawing is stretched to fill the axes, and the font shrinks (down to 5
    points) until no two boxes overlap.

    Parameters
    ----------
    schema_or_model : Schema or CoCross or (Schema, dict)
        A schema (edges in plain ink) or a fitted model (edges coloured).
    values : dict of str to float, optional
        A value per relation name for the edge colour; overrides ``metric``.
    metric : {"ratio", "tension"}, default "ratio"
        Crossing ratio (0 clean blocks, 1 random), or tension: the share of
        the objective carried by a relation over its share of the weight
        (above 1 means the relation is served worse than average).
    pos : dict of str to (float, float), optional
        Positions of (some of) the sets in any units; the drawing is scaled
        to fill the axes, and sets without a position are placed by a spring
        layout around the given ones.
    legend : bool, optional
        Key of the line styles of the relation roles; default only when a
        context or supplementary relation is present.
    title : str, optional
        Axes title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only); the drawing fills it.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> fig = schema_graph(model, figsize=(5, 2.8))  # doctest: +SKIP
    """
    plt = _style.pyplot()
    import networkx as nx
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, FancyArrowPatch

    th: Theme = theme
    fitted = not (_is_schema(schema_or_model) and not hasattr(schema_or_model, "orders_"))
    schema, orders, ratios = _resolve(schema_or_model)
    if values is not None:
        vals, vname = dict(values), "value"
    elif metric == "tension":
        try:
            from ..context import tension as _ctx_tension

            vals = _ctx_tension(schema, orders)
        except ImportError:  # pragma: no cover - optional module
            vals = _tension(schema, ratios)
        vals = {k: float(min(v, 9.99)) for k, v in vals.items()}
        vname = "tension (1 = average)"
    else:
        vals, vname = ratios, "crossing ratio (0 clean, 1 random)"
    coloured = fitted or values is not None
    names = list(schema.sets)
    kind = schema.kind()
    if figsize is not None:
        horizontal = figsize[0] >= figsize[1]
    elif ax is not None:
        horizontal = _axis_inches(ax, "x") >= _axis_inches(ax, "y")
    else:
        horizontal = True
    raw = _schema_positions(schema, kind, horizontal)
    if pos is not None:
        given = {k: np.asarray(v, float) for k, v in pos.items() if k in schema.sets}
        if given and len(given) < len(names):
            g0 = nx.Graph()
            g0.add_nodes_from(names)
            g0.add_edges_from((r.source, r.target) for r in schema.relations if r.source != r.target)
            span0 = max(float(np.ptp(np.array(list(given.values())), axis=0).max()), 1.0)
            init = {k: (given[k] if k in given else raw[k] * span0) for k in names}
            lay = nx.spring_layout(g0, pos=init, fixed=list(given), seed=0,
                                   k=span0 / max(len(names) ** 0.5, 1))
            raw = {k: np.asarray(lay[k], float) for k in names}
        elif given:
            raw = given
    roles = {r.role for r in schema.relations}
    show_legend = bool(legend) if legend is not None else bool(roles - {"core"})
    has_title = title is None or bool(title)
    if ax is None and figsize is None:  # default size from the shape of the layout (as before)
        pts0 = np.array([raw[s] for s in names])
        if len(pts0) > 1:
            dd = np.hypot(*(pts0[:, None, :] - pts0[None, :, :]).transpose(2, 0, 1))
            dmin = float(dd[~np.eye(len(pts0), dtype=bool)].min())
            span = max(float(np.ptp(pts0, axis=0).max()), 1e-9)
            pts0 = pts0 * min(1.5 / max(dmin, 1e-9), 4.5 / span)
        ext = np.ptp(pts0, axis=0) + 1.3
        default = (float(np.clip(1.6 * ext[0] + 1.8, 6.0, 11.5)),
                   float(np.clip(1.6 * ext[1] + 1.4, 3.8, 8.5)))
    else:
        default = (6.4, 4.0)
    fig, ax, created = _new_axes(ax, figsize, default)
    wa, ha = _area(fig, ax, created, reserve_w=(0.85 if coloured else 0.1),
                   reserve_h=(0.32 if has_title else 0.08) + (0.28 if show_legend else 0.0))
    # fit the layout to the drawing area (inches as data units), shrinking the font until boxes are clear
    anchors = getattr(schema, "anchors", {})
    node_txt = {s: f"{_short(s, 18)}\n{schema.sets[s].n} elements" + ("\nanchored" if s in anchors else "")
                for s in names}
    pts = np.array([raw[s] for s in names], float)
    lo_, span_ = pts.min(axis=0), np.ptp(pts, axis=0)
    unit = np.where(span_ > 1e-12, (pts - lo_) / np.where(span_ > 1e-12, span_, 1.0), 0.5)
    fs = 8.5
    while True:
        hw = np.array([(_text_pt(node_txt[s], fs, bold=True) + 1.1 * fs + 3) / 144 for s in names])
        hh = np.array([(len(node_txt[s].split("\n")) * 1.22 * fs + 1.1 * fs + 3) / 144 for s in names])
        mx, my = float(hw.max()) + 0.03, float(hh.max()) + 0.03
        xy = np.column_stack([mx + unit[:, 0] * max(wa - 2 * mx, 0.0),
                              my + unit[:, 1] * max(ha - 2 * my, 0.0)])
        if fs <= _style.MIN_FONT or not _boxes_overlap(xy, hw, hh, 0.05):
            break
        fs = max(_style.MIN_FONT, fs - 0.5)
    fs_e = max(_style.MIN_FONT, fs - 1.0)
    P = {s: xy[i] for i, s in enumerate(names)}
    HW = {s: float(hw[i]) for i, s in enumerate(names)}
    HH = {s: float(hh[i]) for i, s in enumerate(names)}
    cmap = LinearSegmentedColormap.from_list("tension", [th.pos, "#A9B1BA", th.neg])
    vmax = 2.0 if metric == "tension" and values is None else max(1.0, max(vals.values(), default=1.0))
    norm = Normalize(0.0, vmax)
    groups: dict[tuple[str, str], list[Any]] = {}
    for r in schema.relations:
        groups.setdefault(tuple(sorted((r.source, r.target))), []).append(r)
    segs = [(P[a], P[b]) for (a, b) in groups if a != b]
    dirs = [np.array([0.0, 1.0]), np.array([0.0, -1.0]), np.array([1.0, 0.0]), np.array([-1.0, 0.0])]
    dirs += [d / np.hypot(*d) for d in (np.array([1.0, 1.0]), np.array([-1.0, 1.0]), np.array([1.0, -1.0]),
                                         np.array([-1.0, -1.0]))]
    ext_pts: list[np.ndarray] = []
    scale_lw = float(np.clip(fs / 8.5, 0.6, 1.0))
    for (a, b), rs in groups.items():
        for j, r in enumerate(rs):
            col = cmap(norm(vals.get(r.name, 0.0))) if coloured else th.ink
            lw = (2.0 + 2.5 * min(np.log10(1 + r.matrix.nnz) / 4, 1.0)) * scale_lw
            txt = _short(r.name, 22) + (f"\n{vals.get(r.name, np.nan):.2f}" if coloured else "")
            if a == b:
                rr_ = (0.11 + 0.05 * j) * float(np.clip(fs / 8.5, 0.7, 1.0))
                best_d, best_score = dirs[0], -np.inf
                for d in dirs:
                    ext_d = min(HW[a] / abs(d[0]) if abs(d[0]) > 1e-9 else np.inf,
                                HH[a] / abs(d[1]) if abs(d[1]) > 1e-9 else np.inf)
                    c = P[a] + d * (ext_d + 0.8 * rr_)
                    far = c + d * (rr_ + 0.25)
                    score = min([max(abs(c[0] - P[o][0]) - HW[o], abs(c[1] - P[o][1]) - HH[o]) - rr_
                                 for o in names if o != a]
                                + [_seg_dist(c, p, q) - rr_ for p, q in segs] + [9.0])
                    out = (max(0.0, -far[0]) + max(0.0, far[0] - wa)
                           + max(0.0, -far[1]) + max(0.0, far[1] - ha))
                    score -= 2.0 * out + (0.02 if abs(d[0]) > 1e-9 and abs(d[1]) > 1e-9 else 0.0)
                    if score > best_score + 1e-9:
                        best_d, best_score = d, score
                d = best_d
                ext_d = min(HW[a] / abs(d[0]) if abs(d[0]) > 1e-9 else np.inf,
                            HH[a] / abs(d[1]) if abs(d[1]) > 1e-9 else np.inf)
                c = P[a] + d * (ext_d + 0.8 * rr_)
                ax.add_patch(Circle(tuple(c), rr_, fill=False, ec=col, lw=lw, ls=_role_style(r.role),
                                    zorder=1))
                lp = c + d * (rr_ + 0.04)
                ha_ = "left" if d[0] > 0.3 else ("right" if d[0] < -0.3 else "center")
                va_ = "bottom" if d[1] > 0.3 else ("top" if d[1] < -0.3 else "center")
                ext_pts += [c - rr_, c + rr_]
            else:
                rad = 0.0 if len(rs) == 1 else (j - (len(rs) - 1) / 2) * 0.35
                ax.add_patch(FancyArrowPatch(tuple(P[r.source]), tuple(P[r.target]), arrowstyle="-",
                                             connectionstyle=f"arc3,rad={rad}", color=col, lw=lw,
                                             ls=_role_style(r.role), zorder=1, shrinkA=0, shrinkB=0))
                mid = (P[a] + P[b]) / 2
                dv = P[b] - P[a]
                nrm = np.array([-dv[1], dv[0]]) / max(np.hypot(*dv), 1e-9)
                sgn = 1 if r.source == a else -1
                lp = mid - sgn * rad * np.hypot(*dv) / 2 * nrm
                ha_, va_ = "center", "center"
            tw, th_ = _text_pt(txt, fs_e) / 72, len(txt.split("\n")) * 1.2 * fs_e / 72
            if a != b:  # move a label hidden by a box off the line (to the upper side)
                up = nrm if nrm[1] >= 0 else -nrm
                for _ in range(12):
                    if not any(abs(lp[0] - P[x][0]) < HW[x] + tw / 2
                               and abs(lp[1] - P[x][1]) < HH[x] + th_ / 2 for x in names):
                        break
                    lp = lp + up * 0.05
            ox = {"left": (0.0, tw), "right": (-tw, 0.0), "center": (-tw / 2, tw / 2)}[ha_]
            oy = {"bottom": (0.0, th_), "top": (-th_, 0.0), "center": (-th_ / 2, th_ / 2)}[va_]
            ext_pts += [lp + np.array([ox[0], oy[0]]), lp + np.array([ox[1], oy[1]])]
            ax.text(lp[0], lp[1], txt, ha=ha_, va=va_, fontsize=fs_e, color=th.ink, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    for s in names:
        anchored = s in anchors
        ax.text(P[s][0], P[s][1], node_txt[s], ha="center", va="center", fontsize=fs, fontweight="bold",
                color=th.brand, zorder=5,
                bbox=dict(boxstyle="round,pad=0.55", fc=_style.mix(th.brand, "#FFFFFF", 0.88), ec=th.brand,
                          lw=2.2 if anchored else 1.2))
        ext_pts += [P[s] - np.array([HW[s], HH[s]]), P[s] + np.array([HW[s], HH[s]])]
    allq = np.array(ext_pts)
    ax.set_xlim(min(0.0, float(allq[:, 0].min()) - 0.02), max(wa, float(allq[:, 0].max()) + 0.02))
    ax.set_ylim(min(0.0, float(allq[:, 1].min()) - 0.02), max(ha, float(allq[:, 1].max()) + 0.02))
    ax.set_aspect("auto")
    ax.axis("off")
    handles = [Line2D([], [], color=th.ink, lw=1.6, ls=_role_style(x), label=x)
               for x in ("core", "context", "supplementary") if x in roles]
    if handles and show_legend:
        ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=len(handles),
                  fontsize=max(_style.MIN_FONT, min(7.5, fs)), handlelength=2.4, borderaxespad=0.1)
    if coloured:
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = fig.colorbar(sm, ax=ax, shrink=0.8, pad=0.01, fraction=0.05, aspect=18)
        bar_pt = 0.8 * 72 * ha
        lab, fs_cb = _fit_label(vname, bar_pt, max_fs=8.0, min_fs=5.5)
        if lab is None or lab != vname:
            lab, fs_cb = _fit_label(vname.split(" (")[0], bar_pt, max_fs=8.0)
        if lab:
            cb.set_label(lab, fontsize=fs_cb)
        cb.ax.tick_params(labelsize=max(_style.MIN_FONT, min(7.5, fs_cb or 7.5)), length=2)
        cb.outline.set_visible(False)
    head = title if title is not None \
        else f"Schema: {len(names)} sets, {len(schema.relations)} relations ({kind})"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95, 10.0), loc="left")
    _caption(fig, "Edge width follows the number of links; a thick frame marks an anchored set.", th)
    return fig


# ================================================================== convergence
@_themed
def convergence(
    model_or_models: Any,
    names: Sequence[str] | None = None,
    *,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Objective after every sweep, for one model or several.

    Parameters
    ----------
    model_or_models : CoCross, list of CoCross, dict of str to CoCross, or list of lists
        Fitted models (their ``history_``; the other restarts are drawn thin
        when a model also has ``histories_``) or plain objective sequences.
    names : sequence of str, optional
        Legend entries; default the method and start of each model.
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    th: Theme = theme
    if isinstance(model_or_models, Mapping):
        items = list(model_or_models.items())
    else:
        seq = model_or_models if isinstance(model_or_models, (list, tuple)) and not np.isscalar(
            model_or_models[0] if len(model_or_models) else 0) else [model_or_models]
        items = [(None, m) for m in seq]
    fig, ax, created = _new_axes(ax, figsize, (6.4, 3.9))
    small = float(fig.get_figheight()) < 3.0 or float(fig.get_figwidth()) < 4.0
    for i, (nm, m) in enumerate(items):
        hist = np.asarray(getattr(m, "history_", m), float)
        if names is not None:
            label = names[i]
        elif nm is not None:
            label = str(nm)
        elif hasattr(m, "method"):
            init = m.init if isinstance(m.init, str) else "given"
            label = f"{m.method}, {init} start"
        else:
            label = f"run {i + 1}"
        col = th.colour(i)
        for run in getattr(m, "histories_", None) or []:
            ax.plot(np.arange(len(run)), np.asarray(run, float), color=col, lw=0.8, alpha=0.3)
        x = np.arange(len(hist))
        ax.plot(x, hist, color=col, lw=1.6 if small else 2, marker="o", ms=3 if small else 4, label=label)
        if len(hist):
            j = int(np.argmin(hist))
            ax.annotate(f"{hist[j]:.3g}", (j, hist[j]), textcoords="offset points", xytext=(4, -10),
                        fontsize=6.5 if small else 7.5, color=th.ink)
    ax.set_xlabel("sweep (0 = start)", fontsize=7.5 if small else None)
    ax.set_ylabel("objective" if small else "objective (weighted crossing ratios)",
                  fontsize=7.5 if small else None)
    if small:
        ax.tick_params(labelsize=7)
    ax.grid(axis="y", color=th.grid)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if len(items) > 1:
        ax.legend(fontsize=7 if small else None)
    ax.xaxis.get_major_locator().set_params(integer=True)
    head = title if title is not None else "Convergence of the sweeps (best run)"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95, 10.0), loc="left")
    return fig


# ================================================================= before/after
@_themed
def before_after(
    schema: Any,
    model: Any,
    relation: str | None = None,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """One relation in its input order and in the co-ordered order, side by side.

    Parameters
    ----------
    schema : Schema
        The schema in input order.
    model : CoCross or dict of str to ndarray
        Fitted model, or the orders themselves.
    relation : str, optional
        Relation name; default the core relation with the most links.
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the two panels fill it (squares need not
        stay square) and the labels follow the space per element.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    from ..metrics import crossing_ratio, crossings

    th: Theme = theme
    if isinstance(model, Mapping):
        _, orders, _ = _resolve((schema, dict(model)))
    else:
        _, orders, _ = _resolve(model)
    if relation is None:
        core = [r for r in schema.relations if r.role == "core"] or list(schema.relations)
        rel = max(core, key=lambda r: r.matrix.nnz)
    else:
        rel = schema.relation(relation)
    ident = {s: np.arange(es.n) for s, es in schema.sets.items()}
    n_r, n_c = rel.matrix.shape
    asp = n_r / max(n_c, 1)
    w = 10.0
    h = float(np.clip((w - 2.2) / 2 * asp + 1.3, 3.0, 8.5))
    size = figsize or (w, h)
    len_x, len_y = None, None
    if figsize is not None:  # drawing area of a panel: labels, set names and titles around it
        len_r = max((len(_short(t, 18)) for t in schema.sets[rel.source].labels), default=1)
        len_c = max((len(_short(t, 18)) for t in schema.sets[rel.target].labels), default=1)
        len_x, len_y = (size[0] - 0.8) / 2, size[1] - 1.0
        for _ in range(3):
            fx, fy = _fit_font(n_c, len_x), _fit_font(n_r, len_y)
            lw = (len_r * 0.6 * fy / 72 + 0.1) if fy >= _style.MIN_FONT and n_r <= 40 else 0.0
            lh = (len_c * 0.6 * fx / 72 + 0.1) if fx >= _style.MIN_FONT and n_c <= 40 else 0.0
            len_x, len_y = max((size[0] - 2 * lw - 0.75) / 2, 0.3), max(size[1] - lh - 0.95, 0.3)
    fig, axes = plt.subplots(1, 2, figsize=size, layout="constrained")
    room = 72.0 * (len_x if len_x is not None else (size[0] - 2.2) / 2) + 20
    panels = ((axes[0], ident, "Input order"), (axes[1], orders, "Co-ordered"))
    heads = []
    for _, ords, word in panels:
        c = crossings(rel.matrix, ords[rel.source], ords[rel.target], rel.signed)
        q = crossing_ratio(rel.matrix, ords[rel.source], ords[rel.target], rel.signed)
        heads.append((f"{word}: {_fmt(c)} crossings", f"ratio {q:.2f}"))
    fits = [_fit_size(f"{a}, {b}", room, 9.5, 7.0) for a, b in heads]
    if all(f is not None for f in fits):
        titles, fs_t = [f"{a}, {b}" for a, b in heads], float(min(f for f in fits if f is not None))
    else:
        titles = [f"{a},\n{b}" for a, b in heads]
        fs_t = float(min(_fit_size(t, room, 9.5) or _style.MIN_FONT for t in titles))
    for (ax, ords, word), head in zip(panels, titles):
        dense = _ordered_dense(rel, rel.source, ords)
        ax.imshow(_rgb(dense, th, rel.signed),
                  aspect="auto" if (figsize is not None or not 0.4 < asp < 2.5) else "equal",
                  interpolation="nearest")
        ax.set_title(head, loc="left", fontsize=fs_t)
        if _ticks(ax, "x", _labels(schema, rel.target, ords[rel.target]), limit=40, length_in=len_x):
            ax.tick_params(axis="x", labelrotation=90)
        _ticks(ax, "y", _labels(schema, rel.source, ords[rel.source]), limit=40, length_in=len_y)
        ax.set_xlabel(rel.target, color=th.brand, fontweight="bold")
        ax.set_ylabel(rel.source, color=th.brand, fontweight="bold")
    head = title if title is not None else f"Relation {rel.name}: before and after co-ordering"
    fig.suptitle(_fit_title(head, size[0] * 0.95, 12.0), x=0.02, ha="left")
    return fig


# ====================================================================== ranking
def _as_orders(orders_list: Any) -> tuple[list[str], list[np.ndarray]]:
    if isinstance(orders_list, Mapping):
        names = [str(k) for k in orders_list]
        seq = list(orders_list.values())
    else:
        seq = list(orders_list)
        names = [f"{i + 1}" for i in range(len(seq))]
    return names, [np.asarray(o, int) for o in seq]


@_themed
def rank_bump(
    orders_list: Any,
    labels: Sequence[str] | None = None,
    *,
    names: Sequence[str] | None = None,
    highlight: Sequence[int] | int | None = 6,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Bump chart: the rank of every element across several orders.

    Parameters
    ----------
    orders_list : list or dict of array-like
        Orders (element indices, first to last), one per table, method or
        period; a dict gives the column names.
    labels : sequence of str, optional
        Element names.
    names : sequence of str, optional
        Column names (override the dict keys).
    highlight : int or sequence of int, default 6
        Elements drawn in colour: a list of element indices, or the number of
        elements with the largest rank changes; the others are grey.
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only); fonts follow the space.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    th: Theme = theme
    cols, ords = _as_orders(orders_list)
    if names is not None:
        cols = [str(x) for x in names]
    n = len(ords[0])
    T = len(ords)
    ranks = np.empty((n, T))
    for t, o in enumerate(ords):
        ranks[o, t] = np.arange(1, n + 1)
    lab = [str(x) for x in labels] if labels is not None else [str(i) for i in range(n)]
    if isinstance(highlight, (int, np.integer)):
        change = ranks.max(axis=1) - ranks.min(axis=1)
        hl = list(np.argsort(-change, kind="stable")[: int(highlight)])
        hl = [i for i in hl if change[i] > 0]
    else:
        hl = list(highlight or [])
    fig, ax, created = _new_axes(ax, figsize,
                                 (max(5.5, 1.5 * T + 3.5), float(np.clip(1.6 + 0.24 * n, 3.6, 11))))
    has_title = title is None or bool(title)
    wa, ha_in = _area(fig, ax, created, 0.0, (0.3 if has_title else 0.0) + 0.25)
    x = np.arange(T)
    for i in range(n):
        if i in hl:
            continue
        ax.plot(x, ranks[i], color=_style.mix(th.muted, "#FFFFFF", 0.45), lw=1.1, zorder=1)
    for j, i in enumerate(hl):
        col = th.colour(j)
        ax.plot(x, ranks[i], color=col, lw=2.4, marker="o", ms=5, zorder=3)
    pitch = 72.0 * ha_in / (n + 0.4)
    fs = float(min(8.5, 0.85 * pitch))
    show = n <= 45 and fs >= _style.MIN_FONT
    fs = max(fs, _style.MIN_FONT)
    chars = max(4, min(18, int(0.27 * 72 * wa / (0.6 * fs)) - 4))  # each side may take about a quarter
    for i in range(n):
        strong = i in hl
        col = th.ink if strong else th.muted
        if show or strong:
            ax.text(-0.08, ranks[i, 0], f"{_short(lab[i], chars)}  {int(ranks[i, 0])}", ha="right",
                    va="center", fontsize=fs, color=col, fontweight="bold" if strong else "normal")
            ax.text(T - 1 + 0.08, ranks[i, -1], f"{int(ranks[i, -1])}  {_short(lab[i], chars)}", ha="left",
                    va="center", fontsize=fs, color=col, fontweight="bold" if strong else "normal")
    side_in = 2 * (max((len(_short(t, chars)) for t in lab), default=1) + 4) * 0.6 * fs / 72
    col_room = 72.0 * max(wa - side_in, 0.5) / max(T, 1)
    fs_c = min(8.0, min((_fit_size(c, 0.95 * col_room, 8.0) or _style.MIN_FONT) for c in cols))
    ax.set_xticks(x)
    ax.set_xticklabels([c if _text_pt(c, fs_c) <= col_room
                        else _short(c, max(3, int(col_room / (0.6 * fs_c)))) for c in cols], fontsize=fs_c)
    ax.xaxis.tick_top()
    ax.set_ylim(n + 0.7, 0.3)
    ax.set_yticks([])
    ax.set_xlim(-0.6 - 0.04 * T, T - 0.4 + 0.04 * T)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    for t in x:
        ax.axvline(t, color=th.grid, lw=0.8, zorder=0)
    head = title if title is not None else "Rank changes across orders (1 = first)"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95 - side_in / 2, 10.0), loc="left")
    if hl:
        which = "highlighted elements"
        if isinstance(highlight, (int, np.integer)):
            which = "the elements with the largest rank changes"
        _caption(fig, f"Coloured: {which}; "
                      "labels give the first and last rank.", th)
    return fig


def _pick(frame: Any, keys: Sequence[str]) -> np.ndarray | None:
    cols = {str(c).lower(): c for c in getattr(frame, "columns", [])}
    for k in keys:
        if k in cols:
            return np.asarray(frame[cols[k]], float)
    return None


@_themed
def rank_intervals(
    intervals: Any,
    labels: Sequence[str] | None = None,
    *,
    point: Sequence[float] | None = None,
    leagues: Sequence[Any] | None = None,
    percent: bool | None = None,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Per-element rank intervals as horizontal bars, best first.

    Parameters
    ----------
    intervals : DataFrame, array of shape (n, 2) or (n, 3), or dict
        Lower and upper rank (or percentile) of every element, optionally a
        point value (median) as third column.  DataFrame columns are matched
        by name (``lower``/``low``/``lo``, ``upper``/``high``/``hi``,
        ``median``/``point``/``rank``/``mean``), and its index gives labels.
    labels : sequence of str, optional
        Element names.
    point : sequence of float, optional
        Point value per element (overrides the one found in ``intervals``).
    leagues : sequence, optional
        League (cell) of every element: bars coloured by league.
    percent : bool, optional
        Axis in percentiles; default when every value lies in ``[0, 1]``.
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only); fonts follow the space.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    th: Theme = theme
    lo = hi = mid = None
    lab = list(labels) if labels is not None else None
    if hasattr(intervals, "columns"):
        lo = _pick(intervals, ("lower", "low", "lo", "q_low", "min", "rank_low", "lower_rank"))
        hi = _pick(intervals, ("upper", "high", "hi", "q_high", "max", "rank_high", "upper_rank"))
        mid = _pick(intervals, ("median", "point", "rank", "mean", "mid", "estimate"))
        if lab is None:
            cols_ = {str(c).lower(): c for c in intervals.columns}
            key = cols_.get("label", cols_.get("name"))
            lab = [str(x) for x in (intervals[key] if key is not None else intervals.index)]
        if lo is None or hi is None:
            arr = np.asarray(intervals.select_dtypes("number"), float)
            lo, hi = arr[:, 0], arr[:, 1]
            mid = arr[:, 2] if arr.shape[1] > 2 and mid is None else mid
    elif isinstance(intervals, Mapping):
        keys = list(intervals)
        lab = lab or [str(k) for k in keys]
        arr = np.array([np.asarray(intervals[k], float)[:3] for k in keys])
        lo, hi = arr[:, 0], arr[:, 1]
        mid = arr[:, 2] if arr.shape[1] > 2 else None
    else:
        arr = np.asarray(intervals, float)
        lo, hi = arr[:, 0], arr[:, 1]
        mid = arr[:, 2] if arr.shape[1] > 2 else None
    if point is not None:
        mid = np.asarray(point, float)
    if mid is None:
        mid = (lo + hi) / 2
    n = len(lo)
    lab = lab or [str(i) for i in range(n)]
    if percent is None:
        percent = bool(min(lo.min(), hi.min()) >= 0 and max(lo.max(), hi.max()) <= 1 and n > 1)
    order = np.lexsort((lo, mid))
    fig, ax, created = _new_axes(ax, figsize, (6.6, float(np.clip(1.4 + 0.22 * n, 3.0, 12))))
    has_title = title is None or bool(title)
    wa, ha_in = _area(fig, ax, created, 1.0, (0.32 if has_title else 0.05) + 0.4)
    y = np.arange(n)
    if leagues is not None:
        lg = list(leagues)
        codes: dict[Any, int] = {}
        for i in order:
            codes.setdefault(lg[i], len(codes))
        colour = [th.colour(codes[lg[i]] % len(th.categorical)) for i in order]
    else:
        colour = [th.pos] * n
    scale = 100.0 if percent else 1.0
    ax.hlines(y, lo[order] * scale, hi[order] * scale, colors=colour, lw=5, alpha=0.45)
    ax.scatter(mid[order] * scale, y, color=colour, s=22, zorder=3, edgecolor="white", linewidths=0.6)
    shown = _ticks(ax, "y", [lab[i] for i in order], limit=70, length_in=ha_in)
    lab_in = max((len(_short(t, 18)) for t in lab), default=1) * 0.6 * _fit_font(n, ha_in) / 72 \
        if shown else 0.0
    ax.set_ylim(n - 0.4, -0.6)
    ax.set_xlabel("percentile of the rank (0 = first)" if percent else "rank (1 = first)")
    ax.grid(axis="x", color=th.grid)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    width = (hi - lo) * scale
    head = title if title is not None else "Rank intervals: bar from lower to upper bound, dot at the median"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95 - lab_in, 10.0), loc="left")
    _caption(fig, f"Median interval width {np.median(width):.3g}; widest for "
                  f"{_short(lab[int(np.argmax(width))], 24)} ({width.max():.3g}).", th)
    if leagues is not None:
        from matplotlib.patches import Patch

        small = float(fig.get_figwidth()) < 5.5
        ax.legend(handles=[Patch(color=th.colour(c % len(th.categorical)), label=str(k), alpha=0.6)
                           for k, c in codes.items()][:8], title="league", loc="upper left",
                  bbox_to_anchor=(1.01, 1.0), fontsize=7 if small else None,
                  title_fontsize=7.5 if small else None)
    return fig


# ================================================================= conflict map
def _seriate(dist: np.ndarray) -> np.ndarray:
    """Order minimising the sum of neighbour distances (optimal leaf ordering)."""
    from scipy.cluster.hierarchy import leaves_list, linkage, optimal_leaf_ordering
    from scipy.spatial.distance import squareform

    k = len(dist)
    if k <= 2:
        return np.arange(k)
    d = np.asarray(dist, float).copy()
    d = (d + d.T) / 2
    np.fill_diagonal(d, 0.0)
    d = d - min(d.min(), 0.0)
    cond = squareform(d, checks=False)
    z = linkage(cond, method="average")
    return leaves_list(optimal_leaf_ordering(z, cond))


@_themed
def conflict_map(
    conflict_matrix: Any,
    labels: Sequence[str] | None = None,
    order: Sequence[int] | None = None,
    *,
    annotate: bool | str = "auto",
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Heat map of criterion-pair conflicts (crossings), seriated.

    Parameters
    ----------
    conflict_matrix : array-like or DataFrame of shape (k, k)
        Conflict of every criterion pair, e.g. the number of alternative
        pairs ranked oppositely by the two criteria.
    labels : sequence of str, optional
        Criterion names (default the DataFrame index).
    order : sequence of int, optional
        Order of the criteria; default a seriation that puts criteria with
        little conflict next to each other.
    annotate : bool or "auto", default "auto"
        Write the values; "auto" up to 14 criteria (and when they fit at 5
        points or more).
    title : str, optional
        Figure title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only); fonts follow the space.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    th: Theme = theme
    if labels is None and hasattr(conflict_matrix, "index"):
        labels = [str(x) for x in conflict_matrix.index]
    c = np.asarray(conflict_matrix, float)
    k = len(c)
    labels = list(labels) if labels is not None else [f"c{i + 1}" for i in range(k)]
    o = np.asarray(order, int) if order is not None else _seriate(c)
    cc = c[np.ix_(o, o)].copy()
    off = ~np.eye(k, dtype=bool)
    vmax = float(cc[off].max()) if k > 1 else 1.0
    show = cc.copy()
    np.fill_diagonal(show, np.nan)
    side = float(np.clip(2.5 + 0.42 * k, 4.2, 10))
    fig, ax, created = _new_axes(ax, figsize, (side + 1.2, side))
    has_title = title is None or bool(title)
    lab = [labels[i] for i in o]
    wa, ha_in = _area(fig, ax, created, 0.95, 0.4 if has_title else 0.1)
    maxlen = max((len(_short(t, 18)) for t in lab), default=1)
    L = min(wa, ha_in)
    for _ in range(3):  # side of the (square) matrix after the labels on two sides
        f = _fit_font(k, L)
        lab_in = maxlen * 0.6 * f / 72 + 0.08 if (f >= _style.MIN_FONT and k <= 40) else 0.0
        L = max(min(wa - lab_in, ha_in - lab_in), 0.5)
    cmap = _style.seq_cmap(th).with_extremes(bad=th.paper)
    im = ax.imshow(show, cmap=cmap, vmin=0, vmax=vmax if vmax > 0 else 1, interpolation="nearest")
    if _ticks(ax, "x", lab, limit=40, length_in=L):
        ax.tick_params(axis="x", labelrotation=90)
    _ticks(ax, "y", lab, limit=40, length_in=L)
    ax.xaxis.tick_top()
    fs_v = min(7.5, 0.4 * 72 * L / max(k, 1))
    if ((annotate == "auto" and k <= 14) or annotate is True) and fs_v >= _style.MIN_FONT:
        integer = np.allclose(cc[off], np.round(cc[off]))
        for i in range(k):
            for j in range(k):
                if i == j:
                    continue
                v = cc[i, j]
                ax.text(j, i, f"{int(round(v))}" if integer else f"{v:.2f}", ha="center", va="center",
                        fontsize=fs_v, color="white" if v > 0.55 * vmax else th.ink)
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
    cb_lab, cb_fs = _fit_label("conflict (alternative pairs in trade-off)", 0.7 * 72 * L, 8.0, 6.0)
    if cb_lab is None or cb_lab.endswith("…"):
        cb_lab, cb_fs = _fit_label("conflict", 0.7 * 72 * L, 8.0)
    if cb_lab:
        cb.set_label(cb_lab, fontsize=cb_fs)
    cb.ax.tick_params(labelsize=max(_style.MIN_FONT, min(7.5, cb_fs or 7.5)))
    cb.outline.set_visible(False)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    head = title if title is not None \
        else "Conflict map: criteria seriated so that compatible ones are neighbours"
    ax.set_title(_fit_title(head, L + 0.8, 10.0), loc="left", fontsize=10)
    tot = cc[np.triu_indices(k, 1)]
    if k > 1:
        i, j = np.unravel_index(np.argmax(np.where(off, cc, -np.inf)), cc.shape)
        _caption(fig, f"Strongest conflict: {lab[i]} versus {lab[j]} ({_fmt(cc[i, j])}); "
                      f"mean over pairs {_fmt(float(tot.mean()))}.", th)
    return fig


# =============================================================== component maps
def srd(values: Any, reference: Any, normalize: bool = True) -> np.ndarray:
    """Sum of ranking differences of every column to a reference column.

    The objects are ranked by every column (ties share their average rank)
    and by the reference; the SRD of a column is the sum of absolute rank
    differences.  Normalised, it is divided by its largest possible value
    (``floor(n**2 / 2)``), so 0 means the same ranking and 1 the reversed one.

    Parameters
    ----------
    values : array-like of shape (n,) or (n, k)
        Scores of ``n`` objects in ``k`` columns.
    reference : array-like of shape (n,)
        Reference scores (the goal).
    normalize : bool, default True
        Divide by the largest possible SRD.

    Returns
    -------
    ndarray of shape (k,)

    Examples
    --------
    >>> srd([[1, 3], [2, 2], [3, 1]], [1, 2, 3])
    array([0., 1.])
    """
    from scipy.stats import rankdata

    v = np.asarray(values, float)
    if v.ndim == 1:
        v = v[:, None]
    n = v.shape[0]
    ref = rankdata(np.asarray(reference, float))
    out = np.array([np.abs(rankdata(v[:, j]) - ref).sum() for j in range(v.shape[1])])
    if normalize:
        out = out / max(np.floor(n * n / 2.0), 1.0)
    return out


def _discordance(X: np.ndarray) -> np.ndarray:
    """Share of discordant object pairs between every two columns (Kendall)."""
    from scipy.stats import kendalltau

    k = X.shape[1]
    d = np.zeros((k, k))
    for i in range(k):
        for j in range(i + 1, k):
            tau = kendalltau(X[:, i], X[:, j]).statistic
            d[i, j] = d[j, i] = 0.5 if not np.isfinite(tau) else (1.0 - tau) / 2.0
    return d


def _as_table(X: Any, labels: Sequence[str] | None) -> tuple[np.ndarray, list[str], list[str] | None]:
    if hasattr(X, "columns"):
        arr = np.asarray(X, float)
        var = [str(c) for c in X.columns]
        obj = [str(i) for i in X.index]
    else:
        arr = np.asarray(X, float)
        if arr.ndim == 1:
            arr = arr[:, None]
        var = [f"v{j + 1}" for j in range(arr.shape[1])]
        obj = None
    if labels is not None:
        var = [str(x) for x in labels]
    return arr, var, obj


def component_order(
    X: Any,
    goal: str | int | None = None,
    labels: Sequence[str] | None = None,
    *,
    balance: bool = True,
) -> dict[str, Any]:
    """Panel order of the goal-oriented component maps.

    Without a goal the variables are seriated so that neighbours have few
    crossings between their rank orders (Kendall discordance), by optimal
    leaf ordering.  With a goal, the goal is the centre panel; every other
    variable is placed by the angle-based method after Ipkovich, Héberger and
    Abonyi (2021, doi:10.3390/math9243203): its distance from the goal is its SRD to the goal, the
    angle between two variables follows from their mutual SRD (law of
    cosines), and the side (left or right) is the sign of the projection on
    the main direction of the placed points.  Within each side the nearer
    variables sit closer to the goal.

    Parameters
    ----------
    X : DataFrame or array of shape (n_objects, n_variables)
        The data.
    goal : str or int, optional
        Goal variable (name or column index).
    labels : sequence of str, optional
        Variable names for an array.
    balance : bool, default True
        Split the variables evenly between the two sides (the goal stays in
        the centre); otherwise the sign of the projection decides.

    Returns
    -------
    dict
        ``order`` (column indices, left to right), ``names``, ``goal``
        (index or None), ``srd`` (normalised SRD to the goal per column),
        ``discordance`` (k x k), ``xy`` (angle-based coordinates, goal at the
        origin) and ``neighbour_discordance`` (mean over adjacent panels).
    """
    arr, var, _ = _as_table(X, labels)
    k = arr.shape[1]
    disc = _discordance(arr) if k > 1 else np.zeros((1, 1))
    out: dict[str, Any] = {"names": var, "discordance": disc, "goal": None, "srd": None, "xy": None}
    if goal is None:
        order = _seriate(disc) if k > 2 else np.arange(k)
    else:
        g = var.index(str(goal)) if not isinstance(goal, (int, np.integer)) else int(goal)
        out["goal"] = g
        s_all = np.column_stack([srd(arr, arr[:, j]) for j in range(k)])  # s_all[i, j] = SRD(i, ref j)
        dmat = (s_all + s_all.T) / 2
        r = dmat[:, g]
        others = [j for j in np.argsort(r, kind="stable") if j != g]
        xy = np.zeros((k, 2))
        placed: list[int] = []
        for j in others:
            if not placed or r[j] <= 1e-12:
                xy[j] = [r[j], 0.0]
                placed.append(j)
                continue
            p0 = placed[0]
            cosang = (r[j] ** 2 + r[p0] ** 2 - dmat[j, p0] ** 2) / max(2 * r[j] * r[p0], 1e-12)
            th = float(np.arccos(np.clip(cosang, -1, 1)))
            best, best_err = None, np.inf
            for sgn in (1.0, -1.0):
                cand = r[j] * np.array([np.cos(sgn * th), np.sin(sgn * th)])
                err = sum((np.hypot(*(cand - xy[q])) - dmat[j, q]) ** 2 for q in placed)
                if err < best_err:
                    best, best_err = cand, err
            xy[j] = best
            placed.append(j)
        out["srd"] = r
        out["xy"] = xy
        if others:
            pts = xy[others]
            _, _, vt = np.linalg.svd(pts, full_matrices=False)
            axis = vt[0]
            if axis @ pts.sum(axis=0) < 0:
                axis = -axis
            proj = pts @ axis
            if balance:
                srt = np.argsort(proj, kind="stable")
                n_left = len(others) // 2
                left_set = {others[i] for i in srt[:n_left]}
            else:
                left_set = {others[i] for i in range(len(others)) if proj[i] < 0}
            left = sorted(left_set, key=lambda j: r[j])
            right = sorted([j for j in others if j not in left_set], key=lambda j: r[j])
            order = np.array(left[::-1] + [g] + right, int)
        else:
            order = np.array([g])
    order = np.asarray(order, int)
    out["order"] = order
    out["neighbour_discordance"] = float(np.mean([disc[a, b] for a, b in zip(order[:-1], order[1:])])) \
        if k > 1 else 0.0
    return out


@_themed
def component_maps(
    X: Any,
    labels: Sequence[str] | None = None,
    goal: str | int | None = None,
    row_order: Sequence[int] | None = None,
    cells: Any = None,
    ncols: int | None = None,
    extra: Any = None,
    *,
    on: str | None = None,
    second: Mapping[str, Any] | None = None,
    object_labels: Sequence[str] | None = None,
    balance: bool = True,
    max_panels: int = 40,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Goal-oriented component maps: one panel per variable, ordered panels.

    Every panel shows one variable along the common object order (top to
    bottom), so variables that move together look alike.  Panels are ordered
    so that neighbours have few crossings between their rank orders; with a
    goal the goal panel is in the centre and the others sit left or right of
    it by their SRD distance (see :func:`component_order`).  Context panels
    (``extra``) use the same object order and a lighter dashed frame; cell
    boundaries are drawn identically on every panel.

    Parameters
    ----------
    X : DataFrame, array of shape (n_objects, n_variables), (array, labels) pair, or CoCross
        The data.  A fitted model with ``on`` gives the matrices of every
        relation of set ``on`` side by side (one variable per element of the
        other sets).
    labels : sequence of str, optional
        Variable names for an array.
    goal : str or int, optional
        Goal variable: centre panel, and the default object order.
    row_order : sequence of int, optional
        Common object order; default the model order of ``on``, else the goal
        ranking (highest first), else the first principal component.
    cells : Cells or dict or array, optional
        Cells of the objects: an assignment per object or cut positions.
    ncols : int, optional
        Panels per row; default all in one row up to 9 panels.
    extra : DataFrame or array, optional
        Context variables (same objects), drawn after the ordered panels.
    on : str, optional
        Set of the objects when ``X`` is a model.
    second : dict of str to array of shape (n_objects, m), optional
        A second axis per variable (time, another set): the panel becomes a
        heat strip with ``m`` columns.
    object_labels : sequence of str, optional
        Object names (default the DataFrame index).
    balance : bool, default True
        Even split of panels around the goal.
    max_panels : int, default 40
        Keep at most this many variables: those nearest the goal (by SRD),
        or the most variable ones without a goal.
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the panels fill it, and titles and labels
        shrink to the panel size (at least 5 points, else not written).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    if isinstance(X, tuple) and len(X) == 2 and not hasattr(X[0], "sets"):
        X, labels = X[0], (labels if labels is not None else X[1])
    if hasattr(X, "schema_") and on is not None:
        schema, orders, _ = _resolve(X)
        blocks, var = [], []
        for r in schema.relations:
            if on in (r.source, r.target) and not r.one_mode:
                m = _oriented(r, on).toarray()
                other = r.target if r.source == on else r.source
                blocks.append(m)
                var += [f"{other}: {x}" for x in schema.sets[other].labels]
        arr = np.hstack(blocks) if blocks else np.zeros((schema.sets[on].n, 0))
        obj = list(schema.sets[on].labels)
        if row_order is None:
            row_order = orders[on]
    else:
        arr, var, obj = _as_table(X, labels)
    if object_labels is not None:
        obj = [str(x) for x in object_labels]
    n, k = arr.shape
    obj = obj or [str(i) for i in range(n)]
    dropped = 0
    if k > max_panels:
        g_idx = None if goal is None else (var.index(str(goal)) if not isinstance(goal, int) else int(goal))
        if g_idx is not None:
            keep = list(np.argsort(srd(arr, arr[:, g_idx]), kind="stable")[:max_panels])
            if g_idx not in keep:
                keep = [g_idx] + keep[:-1]
        else:
            keep = list(np.argsort(-np.nanstd(arr, axis=0), kind="stable")[:max_panels])
        keep = sorted(int(x) for x in keep)
        dropped = k - len(keep)
        arr, var = arr[:, keep], [var[j] for j in keep]
        if g_idx is not None and isinstance(goal, int):
            goal = keep.index(g_idx)
        n, k = arr.shape
    info = component_order(arr, goal=(var.index(str(goal)) if goal is not None and not isinstance(goal, int)
                                      else goal), labels=var, balance=balance)
    if row_order is None:
        if info["goal"] is not None:
            row_order = np.argsort(-arr[:, info["goal"]], kind="stable")
        else:
            z = (arr - arr.mean(0)) / np.where(arr.std(0) > 0, arr.std(0), 1)
            u = np.linalg.svd(z, full_matrices=False)[0][:, 0] if k > 1 else z[:, 0]
            row_order = np.argsort(u, kind="stable")
    row_order = np.asarray(row_order, int)
    ext: np.ndarray | None = None
    ext_var: list[str] = []
    if extra is not None:
        ext, ext_var, _ = _as_table(extra, None)
        ref = arr[:, info["goal"]] if info["goal"] is not None else None
        if ref is not None:
            ex_order = np.argsort(srd(ext, ref), kind="stable")
            ext, ext_var = ext[:, ex_order], [ext_var[i] for i in ex_order]
    panels = [("main", int(j)) for j in info["order"]] + [("extra", j) for j in range(len(ext_var))]
    total = len(panels)
    ncols = ncols or (total if total <= 9 else int(np.ceil(np.sqrt(total * 1.6))))
    nrows = int(np.ceil(total / ncols))
    height = float(np.clip(1.2 + 0.11 * n, 2.6, 7.5))
    size = figsize or (min(1.55 * ncols + 1.6, 16), height * nrows + 0.9)
    panel_h = max((size[1] - 0.45 - 0.62 * nrows) / nrows, 0.3)
    f_obj = _fit_font(n, panel_h)
    obj_in = (max((len(_short(t, 18)) for t in obj), default=1) * 0.6 * f_obj / 72 + 0.1) \
        if (f_obj >= _style.MIN_FONT and n <= 70) else 0.0
    panel_w = max((size[0] - obj_in - 0.2) / ncols - 0.08, 0.2)
    room_t = 72.0 * panel_w + 4
    fig, axes = plt.subplots(nrows, ncols, figsize=size, squeeze=False, sharey=True, layout="constrained")
    if figsize is not None:
        fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.02, hspace=0.04)
    if isinstance(cells, (list, np.ndarray)):
        cells = ("_objects", np.asarray(cells))
    ids = None
    if cells is not None:
        fake = type("S", (), {})()
        fake.sets = {"_objects": type("E", (), {"n": n})()}
        if isinstance(cells, tuple):
            c_in: Any = {"_objects": cells[1]}
        elif isinstance(cells, Mapping) and on in cells:
            c_in = {"_objects": cells[on]}
        elif on is not None:
            got = _cell_ids(cells, X.schema_ if hasattr(X, "schema_") else fake, {on: row_order}) \
                if hasattr(X, "schema_") else {}
            ids = got.get(on)
            c_in = None
        else:
            c_in = cells
        if ids is None and c_in is not None:
            ids = _cell_ids(c_in, fake, {"_objects": row_order}).get("_objects")
    cmap = _style.seq_cmap(th, floor=0.08)
    y = np.arange(n)
    for p, (kind, j) in enumerate(panels):
        ax = axes[p // ncols][p % ncols]
        col = arr[:, j] if kind == "main" else ext[:, j]  # type: ignore[index]
        name = var[j] if kind == "main" else ext_var[j]
        v = col[row_order]
        lo_, hi_ = np.nanmin(v), np.nanmax(v)
        t = (v - lo_) / (hi_ - lo_) if hi_ > lo_ else np.full(n, 0.5)
        key = name if kind == "main" else None
        if second is not None and key is not None and key in second:
            sec = np.asarray(second[key], dtype=np.float64)[row_order]
            ax.imshow(sec, aspect="auto", cmap=cmap, interpolation="nearest")
            ax.set_xticks([])
        elif n <= 90:
            pad = 0.03 * (hi_ - lo_) if hi_ > lo_ else 1.0
            ax.barh(y, v - lo_ + pad, left=lo_ - pad, height=0.82, color=cmap(t), edgecolor="none")
            ax.set_xlim(lo_ - pad, hi_ + pad)
        else:
            ax.imshow(t[:, None], aspect="auto", cmap=cmap, extent=(lo_, hi_, n - 0.5, -0.5),
                      interpolation="nearest", alpha=0.55)
            ax.plot(v, y, color=th.ink, lw=0.7)
        ax.set_ylim(n - 0.5, -0.5)
        if ids is not None:
            for b in _breaks(ids):
                ax.axhline(b - 0.5, color=th.accent, lw=0.9, zorder=5)
        is_goal = kind == "main" and info["goal"] == j
        name_t, fs_t = _fit_label(_short(name, 16), room_t, 8.5, 5.5, bold=is_goal)
        ax.set_title(name_t or "", fontsize=max(fs_t, _style.MIN_FONT), color=th.brand if is_goal else th.ink,
                     fontweight="bold" if is_goal else "normal")
        if is_goal:
            sub = "goal"
        elif info["srd"] is not None:
            val = info["srd"][j] if kind == "main" else float(srd(col, arr[:, info["goal"]])[0])
            sub = f"SRD {val:.2f}" + (" · context" if kind == "extra" else "")
        else:
            sub = "context" if kind == "extra" else ""
        sub_t, fs_sub = _fit_label(sub, room_t, 7.5, 5.5)
        ax.set_xlabel(sub_t or "", fontsize=max(fs_sub, _style.MIN_FONT), color=th.muted)
        ax.tick_params(axis="x", labelsize=float(np.clip(panel_w * 72 / 16, _style.MIN_FONT, 6.5)),
                       colors=th.muted)
        ax.xaxis.set_major_locator(plt.MaxNLocator(2))
        for s_ in ax.spines.values():
            if is_goal:
                s_.set_color(th.brand)
                s_.set_linewidth(2.2)
            elif kind == "extra":
                s_.set_color(_style.mix(th.muted, "#FFFFFF", 0.35))
                s_.set_linestyle((0, (3, 2)))
            else:
                s_.set_color("#B8C0C8")
        if kind == "extra":
            ax.set_facecolor(_style.mix(th.paper, "#FFFFFF", 0.3))
        if p % ncols == 0:
            _ticks(ax, "y", [obj[i] for i in row_order], limit=70, length_in=panel_h)
        else:
            ax.tick_params(axis="y", length=0)
    for p in range(total, nrows * ncols):
        axes[p // ncols][p % ncols].axis("off")
    rnd = float(np.mean(info["discordance"][np.triu_indices(k, 1)])) if k > 1 else 0.0
    head = title if title is not None else ("Component maps around the goal " + _short(var[info["goal"]], 24)
                     if info["goal"] is not None else "Component maps in a common object order")
    fig.suptitle(_fit_title(head, size[0] * 0.95, 12.0), x=0.01, ha="left")
    note = (f"Objects in the same order on every panel; neighbouring panels disagree on "
            f"{100 * info['neighbour_discordance']:.0f}% of object pairs "
            f"(all pairs of panels: {100 * rnd:.0f}%).")
    if info["goal"] is not None:
        note += " Panels nearer the goal rank the objects more like the goal (smaller SRD)."
    if dropped:
        note += f" {dropped} further variables are not shown."
    _caption(fig, _wrap(note, 130), th)
    return fig


# ============================================================== small multiples
@_themed
def small_multiples(
    models: Any,
    relation: str | None = None,
    names: Sequence[str] | None = None,
    *,
    common: str = "own",
    ncols: int | None = None,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """One relation over time: a panel per period with stable orders.

    The note under a panel gives the share of element pairs of the row set
    swapped since the previous period; panel titles and notes shrink (and
    wrap) to fit the panel width.

    Parameters
    ----------
    models : list of CoCross or list of (Schema, dict)
        One fitted model per period (for example from
        :func:`cocross.dynamic.fit_sequence`).
    relation : str, optional
        Relation name, present in every period; default the first relation.
    names : sequence of str, optional
        Period names.
    common : {"own", "first", "last"}, default "own"
        Use every period's own orders, or one period's orders for all.
    ncols : int, optional
        Panels per row (default up to 6).
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the panels fill it.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    parts = [_resolve(m) for m in models]
    T = len(parts)
    names = [str(x) for x in names] if names is not None else [f"period {t + 1}" for t in range(T)]
    rel_name = relation or parts[0][0].relations[0].name
    ref = {"first": 0, "last": T - 1}.get(common)
    ncols = ncols or min(T, 6)
    nrows = int(np.ceil(T / ncols))
    r0 = parts[0][0].relation(rel_name)
    n_r, n_c = r0.matrix.shape
    asp = n_r / max(n_c, 1)
    pw = float(np.clip(12.0 / ncols, 1.8, 3.4))
    size = figsize or (pw * ncols + 0.6, pw * asp * nrows + 1.3)
    pw = (size[0] - 0.45) / ncols
    room = 72.0 * pw - 8.0
    fig, axes = plt.subplots(nrows, ncols, figsize=size, squeeze=False, layout="constrained")
    if figsize is not None:
        fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.03, hspace=0.03)
    prev = None
    for t, (schema, orders, ratios) in enumerate(parts):
        ax = axes[t // ncols][t % ncols]
        r = schema.relation(rel_name)
        use = parts[ref][1] if ref is not None else orders
        dense = _ordered_dense(r, r.source, use)
        ax.imshow(_rgb(dense, th, r.signed), aspect="auto", interpolation="nearest")
        ax.set_xticks([])
        ax.set_yticks([])
        ratio = _ratio(r, use)
        head = f"{names[t]}  ratio {ratio:.2f}"
        fs_t = _fit_size(head, room, 8.5, 6.0)
        if fs_t is None:
            head = f"{names[t]}\nratio {ratio:.2f}"
            head, fs_t = _fit_label(head, room, 8.5)
        ax.set_title(head or "", fontsize=max(fs_t, _style.MIN_FONT), loc="left")
        cur = use[r.source]
        if prev is not None and len(prev) == len(cur):
            from scipy.stats import kendalltau

            pa = np.empty(len(cur))
            pa[prev] = np.arange(len(cur))
            pb = np.empty(len(cur))
            pb[cur] = np.arange(len(cur))
            tau = kendalltau(pa, pb).statistic
            sub = f"{100 * (1 - tau) / 2:.0f}% of pairs swapped"
            fs_s = _fit_size(sub, room, 7.5, 6.0)
            if fs_s is None:
                sub = sub.replace(" pairs ", " pairs\n")
                fs_s = _fit_size(sub, room, 7.5) or _style.MIN_FONT
            ax.set_xlabel(sub, fontsize=fs_s, color=th.muted, linespacing=1.0)
        prev = cur
        if t % ncols == 0:
            ax.set_ylabel(r.source, color=th.brand, fontweight="bold")
    for p in range(T, nrows * ncols):
        axes[p // ncols][p % ncols].axis("off")
    fig.suptitle(title if title is not None else f"Relation {rel_name} over {T} periods", x=0.01, ha="left")
    _caption(fig, f"Rows {r0.source}, columns {r0.target}; " + (
        "each period in its own orders" if ref is None else f"all periods in the orders of {names[ref]}") +
        f"; the note under a panel is the share of element pairs of {r0.source} swapped since the previous "
        "period.", th)
    return fig


# =================================================================== aggregated
@_themed
def aggregated(
    model: Any,
    cells: Any = None,
    relations: Sequence[str] | None = None,
    n_bins: int = 30,
    *,
    ncols: int | None = None,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Cell-summed blocks for large data: the density of every cell pair.

    Each relation becomes a small matrix of cell pairs whose widths and
    heights follow the cell sizes, coloured by density (sum of weights over
    the number of possible links).  Sets without cells are cut into
    ``n_bins`` equal runs along their order, which gives a density heat map
    of the ordered matrix.

    Parameters
    ----------
    model : CoCross or (Schema, dict)
        Fitted model or schema with orders.
    cells : Cells or dict, optional
        Cells per set.
    relations : sequence of str, optional
        Relations to draw (default all).
    n_bins : int, default 30
        Runs per set without cells.
    ncols : int, optional
        Panels per row (default up to 3).
    title : str, optional
        Figure title.
    figsize : (float, float), optional
        Figure size in inches; the panels fill it, and titles and values
        shrink to the space (values are left out below 5 points).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    schema, orders, ratios = _resolve(model)
    ids = _cell_ids(cells, schema, orders)
    for s, es in schema.sets.items():
        if s not in ids:
            ids[s] = _bin_map(es.n, min(n_bins, es.n))
    rels = [schema.relation(x) for x in relations] if relations is not None else list(schema.relations)
    ncols = ncols or min(3, len(rels))
    nrows = int(np.ceil(len(rels) / ncols))
    size = figsize or (4.4 * ncols + 0.8, 4.0 * nrows + 0.9)
    small = figsize is not None and size[0] / ncols < 3.0
    pw = max(size[0] / ncols - (1.05 if small else 1.3), 0.3)  # colour bar, tick and set labels of a panel
    ph = max((size[1] - 0.35) / nrows - (0.75 if small else 0.9), 0.3)
    fig, axes = plt.subplots(nrows, ncols, figsize=size, squeeze=False, layout="constrained")
    cmap = _style.seq_cmap(th)
    fs_ax = 7.0 if small else 9.0
    for p, r in enumerate(rels):
        ax = axes[p // ncols][p % ncols]
        a, b = r.source, r.target
        ia, ib = ids[a], ids[b]
        ua = np.array(sorted(np.unique(ia[ia >= 0]), key=lambda c: np.flatnonzero(ia == c).mean()), int)
        ub = np.array(sorted(np.unique(ib[ib >= 0]), key=lambda c: np.flatnonzero(ib == c).mean()), int)
        m = sp.coo_matrix(r.matrix)
        pa = np.empty(m.shape[0], int)
        pa[orders[a]] = np.arange(m.shape[0])
        pb = np.empty(m.shape[1], int)
        pb[orders[b]] = np.arange(m.shape[1])
        ca, cb = ia[pa[m.row]], ib[pb[m.col]]
        ok = (ca >= 0) & (cb >= 0)
        ma = {c: i for i, c in enumerate(ua)}
        mb = {c: i for i, c in enumerate(ub)}
        tot = np.zeros((len(ua), len(ub)))
        np.add.at(tot, (np.array([ma[c] for c in ca[ok]], int), np.array([mb[c] for c in cb[ok]], int)),
                  np.abs(m.data[ok]))
        sa = np.array([(ia == c).sum() for c in ua], float)
        sb = np.array([(ib == c).sum() for c in ub], float)
        dens = tot / np.maximum(np.outer(sa, sb), 1)
        ea, eb = np.r_[0, np.cumsum(sa)], np.r_[0, np.cumsum(sb)]
        mesh = ax.pcolormesh(eb, ea, dens, cmap=cmap, vmin=0, shading="flat", edgecolors="white",
                             linewidth=0.4 if len(ua) * len(ub) < 900 else 0)
        ax.set_ylim(ea[-1], 0)
        ax.set_xlim(0, eb[-1])
        for setter, nm, room in ((ax.set_xlabel, b, pw), (ax.set_ylabel, a, ph)):
            txt, fs_l = _fit_label(f"{nm} ({schema.sets[nm].n})", 72 * room, fs_ax, 6.0, bold=True)
            setter(txt or "", color=th.brand, fontweight="bold", fontsize=max(fs_l, _style.MIN_FONT))
        head, fs_h = _name_ratio(r.name, ratios.get(r.name, np.nan), 72 * pw + 24, fs_ax, sep="  ")
        ax.set_title(head, fontsize=fs_h, loc="left")
        ax.tick_params(labelsize=6 if small else 7)
        if len(ua) * len(ub) <= 64:
            hi = dens.max() if dens.size else 1
            for i in range(len(ua)):
                for j in range(len(ub)):
                    if dens[i, j] > 0:
                        txt = f"{dens[i, j]:.2g}"
                        w_pt = 72 * pw * (eb[j + 1] - eb[j]) / max(eb[-1], 1)
                        h_pt = 72 * ph * (ea[i + 1] - ea[i]) / max(ea[-1], 1)
                        fs_v = min(7.0, (w_pt - 2) / max(_text_pt(txt, 1.0), 1e-9), 0.8 * h_pt)
                        if fs_v < _style.MIN_FONT:
                            continue
                        ax.text((eb[j] + eb[j + 1]) / 2, (ea[i] + ea[i + 1]) / 2, txt,
                                fontsize=fs_v, ha="center", va="center",
                                color="white" if dens[i, j] > 0.55 * hi else th.ink)
        cb_ = fig.colorbar(mesh, ax=ax, shrink=0.8, pad=0.02, fraction=0.08 if small else 0.15)
        cb_.outline.set_visible(False)
        cb_.ax.tick_params(labelsize=6 if small else 7)
    for p in range(len(rels), nrows * ncols):
        axes[p // ncols][p % ncols].axis("off")
    head = title if title is not None else "Aggregated view: link density of every pair of cells"
    fig.suptitle(_fit_title(head, size[0] * 0.95, 12.0), x=0.01, ha="left")
    _caption(fig, "Block widths and heights follow the cell sizes (axes count elements in the co-ordered "
                  "order); colour is the summed weight over the number of possible links.", th)
    return fig
