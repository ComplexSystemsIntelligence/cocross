"""Layered node-link views: two-layer drawings, barycentre sweeps, k layers, rank flows.

A two-mode table is a bipartite graph, and its crossings are the crossings of
the straight-line drawing with the two sets on two parallel layers, each in
its order.  :func:`bipartite` draws that picture with every crossing marked;
:func:`bipartite_compare` shows one table in several orders;
:func:`sweep_steps` traces the barycentre heuristic half-step by half-step;
:func:`multipartite` generalises the drawing to ``k`` layers (one per set,
one-mode relations as arcs); :func:`alluvial` shows how ranks flow between
periods.  matplotlib is imported inside the functions only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from . import _style
from ._style import Theme
from .static import (
    _area,
    _axis_inches,
    _caption,
    _cell_ids,
    _crossing_title,
    _fit_label,
    _fit_size,
    _fit_title,
    _fmt,
    _is_binary,
    _new_axes,
    _one_relation,
    _resolve,
    _segments,
    _short,
    _themed,
)

__all__ = ["bipartite", "bipartite_compare", "sweep_steps", "multipartite", "alluvial"]

_MAX_DOTS = 2500  # crossing dots are drawn up to this many crossings


# ====================================================================== helpers
def _crossing_pairs(pa: np.ndarray, pb: np.ndarray, limit: int | None = None
                    ) -> tuple[np.ndarray, np.ndarray, bool]:
    """Pairs of links that cross in a two-layer drawing.

    Link ``e`` joins position ``pa[e]`` of one layer to ``pb[e]`` of the other;
    links ``e < f`` cross when ``(pa[e] - pa[f]) * (pb[e] - pb[f]) < 0``.

    Returns
    -------
    i, j : ndarray of int
        Indices of the crossing pairs (``i < j``).
    complete : bool
        False when the search stopped at ``limit`` pairs.
    """
    pa = np.asarray(pa, float)
    pb = np.asarray(pb, float)
    e = len(pa)
    out_i: list[np.ndarray] = []
    out_j: list[np.ndarray] = []
    found = 0
    if e < 2:
        return np.zeros(0, int), np.zeros(0, int), True
    step = max(1, min(e, 4_000_000 // max(e, 1)))
    for a in range(0, e, step):
        b = min(e, a + step)
        dr = pa[a:b, None] - pa[None, :]
        dc = pb[a:b, None] - pb[None, :]
        hit = (dr * dc) < 0
        hit &= np.arange(e)[None, :] > np.arange(a, b)[:, None]
        ii, jj = np.nonzero(hit)
        out_i.append(ii + a)
        out_j.append(jj)
        found += len(ii)
        if limit is not None and found > limit:
            return np.concatenate(out_i), np.concatenate(out_j), False
    return np.concatenate(out_i), np.concatenate(out_j), True


def _num(x: float) -> str:
    """Short number for annotations: at most two decimals, no trailing zeros."""
    if not np.isfinite(x):
        return "–"
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _barycentres(m: sp.csr_matrix, other_pos: np.ndarray, signed: bool, median: bool = False) -> np.ndarray:
    """Weighted barycentre (or median) of every row over 1-based positions of the columns.

    A negative link of a signed relation pulls towards the mirrored position
    (the mirror rule of cocross).  Rows without links get NaN.
    """
    n_other = len(other_pos)
    m = sp.csr_matrix(m)
    out = np.full(m.shape[0], np.nan)
    for i in range(m.shape[0]):
        a, b = m.indptr[i], m.indptr[i + 1]
        if a == b:
            continue
        cols, w = m.indices[a:b], m.data[a:b]
        p = other_pos[cols].astype(float) + 1.0
        if signed:
            p = np.where(w < 0, n_other + 1.0 - p, p)
        w = np.abs(w)
        if w.sum() <= 0:
            continue
        if median:
            o = np.argsort(p, kind="stable")
            cw = np.cumsum(w[o])
            out[i] = p[o][np.searchsorted(cw, 0.5 * cw[-1])]
        else:
            out[i] = float((w * p).sum() / w.sum())
    return out


def _element_weights(spec: Any, one: Any) -> tuple[np.ndarray | None, np.ndarray | None]:
    """Element weights of the rows and the columns from the ``element_weights`` argument."""
    if spec is None:
        return one.row_weights, (one.row_weights if one.one_mode else one.col_weights)
    if isinstance(spec, str):
        if spec != "degree":
            raise ValueError("element_weights must be None, 'degree', a dict or a (rows, cols) pair")
        a = np.abs(one.matrix)
        return np.asarray(a.sum(axis=1)).ravel(), np.asarray(a.sum(axis=0)).ravel()
    if isinstance(spec, Mapping):
        rw = spec.get(one.rows)
        cw = spec.get(one.cols)
        return ((None if rw is None else np.asarray(rw, float)),
                (None if cw is None else np.asarray(cw, float)))
    if isinstance(spec, tuple) and len(spec) == 2:
        return (None if spec[0] is None else np.asarray(spec[0], float),
                None if spec[1] is None else np.asarray(spec[1], float))
    arr = np.asarray(spec, float)
    return arr, (arr if one.one_mode else None)


@dataclass
class _Layer:
    """One layer of a layered drawing."""

    name: str
    labels: list[str]
    order: np.ndarray
    weights: np.ndarray | None = None
    ann: list[str] | None = None
    node_colour: str | None = None
    tag: str | None = None
    emph: np.ndarray | None = None  # bool per element: drawn emphasised
    cells: np.ndarray | None = None  # cell id per position
    u: np.ndarray = field(default_factory=lambda: np.zeros(0))
    v: float = 0.0

    @property
    def n(self) -> int:
        return len(self.labels)


@dataclass
class _Links:
    """Links between two layers (element indices of each layer and weights)."""

    name: str
    ia: np.ndarray
    ib: np.ndarray
    w: np.ndarray
    signed: bool
    colour: str | None = None


def _links_of(m: sp.csr_matrix, name: str, signed: bool, max_links: int) -> tuple[_Links, int]:
    c = sp.coo_matrix(m)
    keep = np.flatnonzero(c.data != 0)
    dropped = 0
    if len(keep) > max_links:
        keep = keep[np.argsort(-np.abs(c.data[keep]), kind="stable")[:max_links]]
        dropped = int((c.data != 0).sum()) - len(keep)
    lk = _Links(name, c.row[keep].astype(int), c.col[keep].astype(int), c.data[keep].astype(float), signed)
    return lk, dropped


def _place(layers: list[_Layer]) -> float:
    """Coordinates along the layers: every layer spans the length of the longest one."""
    big = max(max(lay.n for lay in layers), 2)
    span = float(big - 1)
    for k, lay in enumerate(layers):
        u = np.empty(lay.n)
        if lay.n == 1:
            u[lay.order] = span / 2
        else:
            u[lay.order] = np.arange(lay.n) * span / (lay.n - 1)
        lay.u = u
        lay.v = float(k)
    return span


def _xy(u: Any, v: Any, orientation: str) -> tuple[Any, Any]:
    if orientation == "vertical":
        return v, -np.asarray(u, float) if np.ndim(u) else -u
    return u, -np.asarray(v, float) if np.ndim(v) else -v


def _text_w(texts: Sequence[str], fs: float) -> float:
    """Width in points of the longest of ``texts`` at font size ``fs`` (estimate)."""
    return max((len(t) for t in texts), default=0) * 0.58 * fs


def _draw_layers(
    ax: Any,
    layers: list[_Layer],
    gaps: list[list[_Links]],
    th: Theme,
    *,
    orientation: str = "vertical",
    spacing_pt: float = 18.0,
    weights: str | None = "width",
    highlight: Any = "crossings",
    labels: bool | str = True,
    arcs: Sequence[tuple[int, _Links]] = (),
    gap_notes: bool = False,
    header: bool = True,
    note_room_pt: float | None = None,
) -> dict[str, Any]:
    """Draw layers, links, crossing dots and labels into ``ax``; return the crossing counts."""
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Arc

    span = _place(layers)
    k = len(layers)
    fs_lab = float(min(8.5, 0.72 * spacing_pt))
    show_lab = labels is True or (labels == "auto" and fs_lab >= _style.MIN_FONT)
    fs_lab = max(fs_lab, _style.MIN_FONT)
    fs_ann = max(_style.MIN_FONT, fs_lab - 1.0)
    d0 = float(np.clip(0.42 * spacing_pt, 3.0, 8.5))
    # emphasised elements (highlight given as labels)
    hl_keys: set[tuple[int, int]] = set()
    if highlight not in (None, "crossings", False):
        wanted = {str(highlight)} if isinstance(highlight, (str, int)) else {str(x) for x in highlight}
        for li, lay in enumerate(layers):
            for e, lab in enumerate(lay.labels):
                if lab in wanted:
                    hl_keys.add((li, e))
                    if lay.emph is None:
                        lay.emph = np.zeros(lay.n, bool)
                    lay.emph[e] = True
    result: dict[str, Any] = {"gaps": [], "total": 0, "dots": 0}
    all_w = np.concatenate([lk.w for g in gaps for lk in g]) if any(g for g in gaps) else np.zeros(0)
    binary = _is_binary(all_w)
    wmax = float(np.abs(all_w).max()) if all_w.size else 1.0
    n_links = len(all_w)
    alpha = float(np.clip(1.05 - n_links / 1500.0, 0.3, 0.9))
    lw_base = float(np.clip(1.6 - n_links / 400.0, 0.5, 1.3))
    dot_d = float(np.clip(0.26 * spacing_pt, 2.6, 4.6))
    for g, links_list in enumerate(gaps):
        A, B = layers[g], layers[g + 1]
        gap_info = []
        for r_i, lk in enumerate(links_list):
            ua, ub = A.u[lk.ia], B.u[lk.ib]
            x0, y0 = _xy(ua, np.full(len(ua), A.v), orientation)
            x1, y1 = _xy(ub, np.full(len(ub), B.v), orientation)
            t = np.abs(lk.w) / wmax if wmax > 0 else np.ones(len(lk.w))
            neg = lk.w < 0
            base = lk.colour or th.pos
            if weights in ("shade", "both") and not binary:
                cols = _style.weight_colour(t, th, floor=0.32)
                cols[neg] = _style.weight_colour(-t[neg], th, signed=True, floor=0.32)
            else:
                cols = np.tile(_style.to_rgb(base), (len(t), 1))
                cols[neg] = _style.to_rgb(th.neg)
            if weights in ("width", "both") and not binary:
                lws = 0.5 + 2.6 * t
            else:
                lws = np.full(len(t), lw_base)
            hl_link = np.zeros(len(t), bool)
            if hl_keys:
                hl_link = np.array([(g, a) in hl_keys or (g + 1, b) in hl_keys
                                    for a, b in zip(lk.ia, lk.ib)], bool)
            rgba = np.column_stack([cols, np.full(len(t), alpha)])
            if hl_keys:
                rgba[~hl_link, 3] = 0.18
                rgba[hl_link, :3] = _style.to_rgb(th.accent) if not lk.colour else _style.to_rgb(base)
                rgba[hl_link & neg, :3] = _style.to_rgb(th.neg)
                rgba[hl_link, 3] = 0.95
            segs = np.stack([np.column_stack([x0, y0]), np.column_stack([x1, y1])], axis=1)
            styles = ["--" if x else "-" for x in neg]
            ax.add_collection(LineCollection(list(segs), colors=rgba, linewidths=lws, linestyles=styles,
                                             zorder=2, capstyle="round", clip_on=False))
            # crossings: geometric crossings between positive links (the pairs every crossing rule counts)
            pos_idx = np.flatnonzero(~neg) if lk.signed else np.arange(len(t))
            ci, cj, complete = _crossing_pairs(ua[pos_idx], ub[pos_idx], limit=200_000)
            ci, cj = pos_idx[ci], pos_idx[cj]
            if hl_keys:
                sel = hl_link[ci] | hl_link[cj]
                ci, cj = ci[sel], cj[sel]
            count = len(ci) if complete else None
            wsum = float((np.abs(lk.w[ci]) * np.abs(lk.w[cj])).sum()) if complete else None
            gap_info.append({"name": lk.name, "count": count, "weighted": wsum, "signed": lk.signed,
                             "binary": _is_binary(lk.w), "pairs": (ci, cj)})
            if highlight is not None and highlight is not False and complete and 0 < len(ci) <= _MAX_DOTS:
                den = (ub[ci] - ua[ci]) - (ub[cj] - ua[cj])
                tt = np.where(np.abs(den) > 1e-12, (ua[cj] - ua[ci]) / np.where(den == 0, 1, den), 0.5)
                uu = ua[ci] + tt * (ub[ci] - ua[ci])
                vv = A.v + tt * (B.v - A.v)
                px, py = _xy(uu, vv, orientation)
                ax.scatter(px, py, s=dot_d ** 2, color=th.neg, edgecolors="white", linewidths=0.5, zorder=4,
                           clip_on=False)
                result["dots"] += len(ci)
        result["gaps"].append(gap_info)
    # one-mode arcs beside a layer
    for li, lk in arcs:
        lay = layers[li]
        side = -1.0 if (li == k - 1 and k > 1) else 1.0
        ua, ub = lay.u[lk.ia], lay.u[lk.ib]
        keep = lk.ia != lk.ib
        t = np.abs(lk.w) / (float(np.abs(lk.w).max()) or 1.0)
        for a, b, w, tt, ok in zip(ua, ub, lk.w, t, keep):
            if not ok:
                continue
            depth = 0.42 * (abs(a - b) / max(span, 1.0)) ** 0.7
            col = th.neg if w < 0 else (lk.colour or th.colour(2))
            cx, cy = _xy((a + b) / 2, lay.v, orientation)
            h = abs(a - b)
            if orientation == "vertical":
                arc = Arc((cx, cy), 2 * depth, h, theta1=-90 if side > 0 else 90,
                          theta2=90 if side > 0 else 270,
                          color=col, lw=0.6 + 1.4 * tt if (weights and not _is_binary(lk.w)) else lw_base,
                          ls="--" if w < 0 else "-", alpha=alpha, zorder=2)
            else:
                arc = Arc((cx, cy), h, 2 * depth, theta1=180 if side > 0 else 0,
                          theta2=360 if side > 0 else 180,
                          color=col, lw=0.6 + 1.4 * tt if (weights and not _is_binary(lk.w)) else lw_base,
                          ls="--" if w < 0 else "-", alpha=alpha, zorder=2)
            ax.add_patch(arc)
    # nodes, annotations and labels
    for li, lay in enumerate(layers):
        x, y = _xy(lay.u, np.full(lay.n, lay.v), orientation)
        if lay.weights is not None and np.nanmax(lay.weights) > 0:
            wv = np.clip(np.asarray(lay.weights, float) / np.nanmax(lay.weights), 0, 1)
            diam = d0 * (0.45 + 0.9 * np.sqrt(wv))
        else:
            diam = np.full(lay.n, d0)
        colour = lay.node_colour or th.ink
        face = np.tile(_style.to_rgb(colour), (lay.n, 1))
        if lay.cells is not None:
            for a0, b0, cid in _segments(lay.cells):
                if cid >= 0:
                    face[lay.order[a0:b0]] = _style.to_rgb(th.colour(cid % len(th.categorical)))
        if lay.emph is not None:
            face[lay.emph] = _style.to_rgb(th.accent)
        ax.scatter(x, y, s=diam ** 2, c=face, edgecolors="white", linewidths=0.6, zorder=5, clip_on=False)
        first, last = li == 0, li == k - 1
        if orientation == "vertical":
            outward = -1.0 if first else 1.0
            mid = not first and not last
        else:
            outward = 1.0 if first else -1.0
            mid = not first and not last
        texts = [_short(t, 22) for t in lay.labels]
        ann_w = _text_w(lay.ann, fs_ann) + 4.0 if lay.ann is not None else 0.0
        rot = 0.0
        if orientation == "horizontal" and show_lab and _text_w(texts, fs_lab) > 0.92 * spacing_pt:
            rot = 90.0
        for e in range(lay.n):
            r_pt = diam[e] / 2 + 2.5
            bold = lay.emph is not None and bool(lay.emph[e])
            if lay.ann is not None and lay.ann[e] != "":
                if orientation == "vertical":
                    off = (outward * r_pt, 0.0) if not mid else (r_pt, 0.0)
                    ha = "right" if (outward < 0 and not mid) else "left"
                    va = "center"
                else:
                    off = (0.0, outward * r_pt) if not mid else (0.0, r_pt)
                    ha, va = "center", ("bottom" if (outward > 0 or mid) else "top")
                ax.annotate(lay.ann[e], (x[e], y[e]), xytext=off, textcoords="offset points", ha=ha, va=va,
                            fontsize=fs_ann, color=th.brand, zorder=6,
                            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
            if not show_lab:
                continue
            if mid:
                ax.annotate(texts[e], (x[e], y[e]), xytext=(0, 0), textcoords="offset points", ha="center",
                            va="center", fontsize=fs_lab * 0.92, color=th.ink, zorder=7,
                            fontweight="bold" if bold else "normal",
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
                continue
            gap_pt = r_pt + (ann_w if lay.ann is not None else 0.0) + 1.5
            if orientation == "vertical":
                ax.annotate(texts[e], (x[e], y[e]), xytext=(outward * gap_pt, 0), textcoords="offset points",
                            ha="right" if outward < 0 else "left", va="center", fontsize=fs_lab, color=th.ink,
                            fontweight="bold" if bold else "normal", zorder=6)
            else:
                ax.annotate(texts[e], (x[e], y[e]), xytext=(0, outward * gap_pt), textcoords="offset points",
                            ha="center", va="bottom" if outward > 0 else "top", rotation=rot, fontsize=fs_lab,
                            color=th.ink, fontweight="bold" if bold else "normal",
                            zorder=6)
        if header:
            head = f"{_short(lay.name, 18)} ({lay.n})" + (f"\n{lay.tag}" if lay.tag else "")
            if orientation == "vertical":
                hx, hy = _xy(-0.0, lay.v, orientation)
                ax.annotate(head, (hx, 0.0), xytext=(0, 10), textcoords="offset points",
                            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=th.brand,
                            linespacing=1.1)
            else:
                hx, hy = _xy(-0.0, lay.v, orientation)
                ax.annotate(head, (0.0, hy), xytext=(-12, 0), textcoords="offset points", ha="right",
                            va="center", fontsize=8.5, fontweight="bold", color=th.brand, linespacing=1.1)
    # limits
    pad_u = 0.6 if span > 0 else 0.8
    if orientation == "vertical":
        ax.set_xlim(-0.04, max(k - 1, 1) + 0.04 if k > 1 else 0.5)
        ax.set_ylim(-span - pad_u, pad_u)
    else:
        ax.set_xlim(-pad_u, span + pad_u)
        ax.set_ylim(-(max(k - 1, 1)) - 0.06, 0.06)
    ax.axis("off")
    for g in result["gaps"]:
        for info in g:
            result["total"] += info["count"] or 0
    result["notes"] = "none"
    result["notes_height"] = 0.0
    if gap_notes:
        def _cnt(i: dict[str, Any]) -> str:
            return f"{_fmt(i['count']) if i['count'] is not None else 'many'} crossings"

        full = ["\n".join(f"{_short(i['name'], 20)}: {_cnt(i)}" for i in lst) for lst in result["gaps"]]
        short = ["\n".join(_cnt(i) for i in lst) for lst in result["gaps"]]
        if orientation == "vertical":
            room = note_room_pt if note_room_pt is not None else 72.0 * _axis_inches(ax, "x") / max(k - 1, 1)
            plan = None
            for texts, mode in ((full, "full"), (short, "short")):
                for stagger in (False, True):
                    for fs_n in (7.5, 6.5, _style.MIN_FONT + 0.5):
                        lim = (1.9 if stagger else 0.95) * room
                        if all(_text_w(t.split("\n"), fs_n) <= lim for t in texts if t):
                            plan = (texts, mode, stagger, fs_n)
                            break
                    if plan or (k - 1) < 2:
                        break
                if plan:
                    break
            if plan is not None:
                texts, mode, stagger, fs_n = plan
                lines = [len(t.split("\n")) if t else 0 for t in texts]
                row_h = max(lines[0::2], default=0) * 1.2 * fs_n + 3.0
                for g, txt in enumerate(texts):
                    if not txt:
                        continue
                    dy = 30.0 + (row_h if stagger and g % 2 == 1 else 0.0)
                    ax.annotate(txt, (g + 0.5, 0.0), xytext=(0, dy), textcoords="offset points", ha="center",
                                va="bottom", fontsize=fs_n, color=th.muted)
                top = max([30.0 + (row_h if stagger and g % 2 == 1 else 0.0) + lines[g] * 1.2 * fs_n
                           for g in range(len(texts)) if lines[g]] + [30.0])
                result["notes"] = mode + (" staggered" if stagger else "")
                result["notes_height"] = top
        else:
            for g, txt in enumerate(full):
                if txt:
                    ax.annotate(txt, (span, -(g + 0.5)), xytext=(14, 0), textcoords="offset points",
                                ha="left", va="center", fontsize=7.5, color=th.muted)
            result["notes"] = "full"
    return result


def _wrap_title(text: str, width_in: float, fs: float) -> str:
    """Wrap a title to the figure width (two lines at most)."""
    import textwrap

    room = max(20, int(width_in * 72 / (0.6 * fs)))
    lines = textwrap.wrap(text, room)
    return "\n".join(lines[:2] + ([" ".join(lines[2:])] if len(lines) > 2 else []))


def _layer_figure(n_max: int, k: int, orientation: str, label_pt: float, ann_pt: float, spacing_in: float,
                  gap_in: float) -> tuple[tuple[float, float], float]:
    """Figure size for a layered drawing and the spacing of neighbouring elements in points."""
    along = float(np.clip(max(n_max - 1, 1) * spacing_in, 1.2, 8.6))
    side = (label_pt + ann_pt) / 72.0 + 0.25
    if orientation == "vertical":
        w = max(k - 1, 0.4) * gap_in + 2 * side + 0.2
        h = along + 0.95
    else:
        w = along + 1.6
        h = max(k - 1, 0.4) * gap_in + 2 * side + 0.6
    return (float(w), float(h)), 72.0 * along / max(n_max - 1, 1)


def _two_layers(one: Any, *, annotate: Any, ew: tuple[Any, Any], cells: Any = None) -> list[_Layer]:
    rows = _Layer(one.rows if not one.one_mode else f"{one.rows}", one.row_labels, one.row_order, ew[0])
    cols = _Layer(one.cols if not one.one_mode else f"{one.cols} (copy)", one.col_labels, one.col_order,
                  ew[1])
    pr = np.empty(len(one.row_order), int)
    pr[one.row_order] = np.arange(len(one.row_order))
    pc = np.empty(len(one.col_order), int)
    pc[one.col_order] = np.arange(len(one.col_order))
    if annotate == "positions":
        rows.ann = [str(p + 1) for p in pr]
        cols.ann = [str(p + 1) for p in pc]
    elif annotate in ("barycentres", "barycenters"):
        rows.ann = [_num(x) for x in _barycentres(one.matrix, pc, one.signed)]
        cols.ann = [_num(x) for x in _barycentres(one.matrix.T.tocsr(), pr, one.signed)]
    elif annotate == "crossings":
        c = sp.coo_matrix(one.matrix)
        keep = c.data != 0
        ra, cb, w = c.row[keep], c.col[keep], c.data[keep]
        pos_only = ~(w < 0) if one.signed else np.ones(len(w), bool)
        ii, jj, _ = _crossing_pairs(pr[ra][pos_only], pc[cb][pos_only])
        idx = np.flatnonzero(pos_only)
        rcount = np.zeros(len(pr), int)
        ccount = np.zeros(len(pc), int)
        for q in (idx[ii], idx[jj]):
            np.add.at(rcount, ra[q], 1)
            np.add.at(ccount, cb[q], 1)
        rows.ann = [str(x) for x in rcount]
        cols.ann = [str(x) for x in ccount]
    elif annotate is not None:
        raise ValueError("annotate must be None, 'positions', 'barycentres' or 'crossings'")
    if cells is not None:
        ids = _cell_ids(cells, one.schema, one.orders)
        rows.cells = ids.get(one.rows)
        cols.cells = ids.get(one.cols)
    return [rows, cols]


def _title_of(name: str | None, info: dict[str, Any], one: Any, highlight: Any) -> str:
    from ..metrics import crossing_ratio, crossings

    g = info["gaps"][0][0] if info["gaps"] and info["gaps"][0] else None
    if g is None:
        return name or ""
    head = f"{_short(name, 28)}: " if name else ""
    if highlight not in (None, "crossings", False):
        who = [highlight] if isinstance(highlight, (str, int)) else list(highlight)
        names_ = ", ".join(_short(str(x), 12) for x in who[:3]) + (" …" if len(who) > 3 else "")
        return f"links of {names_}: {_fmt(g['count'])} crossings"
    if one.signed:
        return f"{head}{_fmt(g['count'])} crossings of positive links"
    if g["count"] is None:
        cr = crossings(one.matrix, one.row_order, one.col_order, False)
        q = crossing_ratio(one.matrix, one.row_order, one.col_order, False)
        return _crossing_title(name, cr, q, g["binary"])
    if g["binary"]:
        return f"{head}{_fmt(g['count'])} crossings"
    return f"{head}{_fmt(g['count'])} crossings, weighted {_fmt(g['weighted'])}"


# ==================================================================== bipartite
@_themed
def bipartite(
    obj: Any,
    row_order: Sequence[int] | None = None,
    col_order: Sequence[int] | None = None,
    *,
    relation: str | None = None,
    orientation: str = "vertical",
    highlight: Any = "crossings",
    annotate: str | None = None,
    weights: str | None = "width",
    element_weights: Any = None,
    labels: bool | str = "auto",
    cells: Any = None,
    ax: Any = None,
    signed: bool | None = None,
    one_mode: bool | None = None,
    row_labels: Sequence[Any] | None = None,
    col_labels: Sequence[Any] | None = None,
    max_links: int = 4000,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Two-layer drawing of one relation with every crossing marked.

    The rows sit on one layer and the columns on a parallel layer, each in
    its order, and every link is a straight line.  Two links cross exactly
    when their ends come in opposite orders on the two layers; each crossing
    is marked with a small dot and the count is written in the title, so the
    drawing shows what the crossing number of an order counts.  Node size
    can follow element weights (volumes, capacities), line width or shade the
    link weights; negative links of a signed relation are dashed in the
    second colour (their crossings follow the mirror rule and are not dotted).

    Parameters
    ----------
    obj : CoCross, (Schema, dict), Schema, Relation, array-like or DataFrame
        A fitted model or schema (with ``relation``), one relation, or a
        plain table (a DataFrame gives the labels).
    row_order, col_order : sequence of int, optional
        Orders of the two layers (element indices first to last); default the
        model orders or the input order.
    relation : str, optional
        Relation of a model or schema; default the core relation with the
        most links.
    orientation : {"vertical", "horizontal"}, default "vertical"
        Direction of the two layers: vertical layers side by side (rows left,
        columns right) or horizontal layers (rows on top, columns below).
    highlight : "crossings", None or sequence of str, default "crossings"
        Mark every crossing with a dot; None draws no dots; a list of element
        labels emphasises the links of those elements and dots only the
        crossings they take part in.
    annotate : {None, "positions", "barycentres", "crossings"}, optional
        Write next to every node its position (1 = first), its barycentre (the
        weighted mean position of its partners on the other layer) or the
        number of crossings its links take part in.
    weights : {"width", "shade", "both"} or None, default "width"
        How link weights are drawn (binary links are drawn plainly).
    element_weights : None, "degree", dict, (array, array) or array, optional
        Node size: default the element weights of the schema sets (equal size
        when there are none); "degree" uses the weighted degree.
    labels : bool or "auto", default "auto"
        Element labels; "auto" when they fit at 5 points or more.
    cells : Cells, dict or (array, array), optional
        Colour the nodes by cell.
    ax : matplotlib Axes, optional
        Draw into this axes.
    signed : bool, optional
        Treat negative entries as repulsive links; default from the relation.
    one_mode : bool, optional
        For a plain square table: draw one set on both layers with one order.
    row_labels, col_labels : sequence, optional
        Labels of a plain table.
    max_links : int, default 4000
        Draw at most this many links (the heaviest).
    title : str, optional
        Axes title; default the crossing count.
    figsize : (float, float), optional
        Figure size in inches (new figure only).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> import numpy as np
    >>> fig = bipartite(np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0]]), annotate="positions")  # doctest: +SKIP
    """
    plt = _style.pyplot()
    th: Theme = theme
    if orientation not in ("vertical", "horizontal"):
        raise ValueError("orientation must be 'vertical' or 'horizontal'")
    one = _one_relation(obj, row_order, col_order, relation, one_mode, signed, row_labels, col_labels)
    ew = _element_weights(element_weights, one)
    layers = _two_layers(one, annotate=annotate, ew=ew, cells=cells)
    links, dropped = _links_of(one.matrix, one.name, one.signed, max_links)
    n_max = max(layers[0].n, layers[1].n)
    fs_guess = 8.0
    lab_pt = _text_w([_short(t, 22) for lay in layers for t in lay.labels], fs_guess) if labels else 0.0
    ann_pt = _text_w([a for lay in layers for a in (lay.ann or [])], 7.0) + 4 if annotate else 0.0
    spacing_in = 0.27 if orientation == "vertical" else 0.34
    if ax is None:
        size, sp_pt = _layer_figure(n_max, 2, orientation, lab_pt, ann_pt, spacing_in,
                                    gap_in=2.0 if orientation == "vertical" else 1.5)
        fig, ax = plt.subplots(figsize=figsize or size, layout="constrained")
        if figsize is not None:
            sp_pt = 72.0 * (figsize[1 if orientation == "vertical" else 0] - 1.0) / max(n_max - 1, 1)
    else:
        fig = ax.figure
        w_in, h_in = fig.get_size_inches()
        pos = ax.get_position()
        sp_pt = 72.0 * (h_in * pos.height if orientation == "vertical" else w_in * pos.width) / max(n_max, 2)
    created = fig.get_layout_engine() is not None and len(fig.axes) == 1
    info = _draw_layers(ax, layers, [[links]], th, orientation=orientation, spacing_pt=sp_pt, weights=weights,
                        highlight=highlight, labels=labels)
    ttl = title if title is not None else _title_of(None if one.plain else one.name, info, one, highlight)
    if created:
        fig.suptitle(_wrap_title(ttl, fig.get_figwidth(), 10.0), fontsize=10)
    else:
        ax.set_title(ttl, loc="center", fontsize=9.5, pad=22 if orientation == "vertical" else 6)
    note = [f"Two-layer drawing: {one.rows} on the {'left' if orientation == 'vertical' else 'upper'} layer, "
            f"{one.cols} on the {'right' if orientation == 'vertical' else 'lower'} layer, each in its order "
            "(first at the " + ("top" if orientation == "vertical" else "left") + ")"]
    if highlight == "crossings":
        note.append("a dot marks every crossing of two links")
    if one.signed:
        from ..metrics import crossings as _cr

        c_signed = _cr(one.matrix, one.row_order, one.col_order, True, weighted=False)
        note.append("dashed vermillion links are negative; their crossings follow the mirror rule and are "
                    "not "
                    f"dotted (signed crossing count {_fmt(c_signed)})")
    if weights and not _is_binary(one.matrix.data):
        note.append({"width": "line width", "shade": "line shade", "both": "line width and shade"}[weights]
                    + " follows the link weight")
    if ew[0] is not None or ew[1] is not None:
        note.append("node size follows the element weight")
    if annotate:
        note.append({"positions": "numbers: positions (1 = first)",
                     "barycentres": "numbers: barycentres, the weighted mean position of the partners",
                     "barycenters": "numbers: barycentres, the weighted mean position of the partners",
                     "crossings": "numbers: crossings each element's links take part in"}[annotate])
    if dropped:
        note.append(f"the {max_links:,} heaviest links are drawn, {dropped:,} omitted")
    _caption(fig, "; ".join(note) + ".", th)
    return fig


# ============================================================ bipartite_compare
@_themed
def bipartite_compare(
    matrix: Any,
    orders: Mapping[str, tuple[Sequence[int], Sequence[int]]],
    ncols: int = 3,
    *,
    annotate: str | None = None,
    labels: bool | str = "auto",
    figsize: tuple[float, float] | None = None,
    weights: str | None = "width",
    element_weights: Any = None,
    highlight: Any = "crossings",
    row_labels: Sequence[Any] | None = None,
    col_labels: Sequence[Any] | None = None,
    relation: str | None = None,
    title: str | None = None,
    theme: Any = None,
) -> Any:
    """Small multiples: one table drawn in several orders, crossings counted per panel.

    Parameters
    ----------
    matrix : array-like, DataFrame, Relation, Schema or CoCross
        The table (with ``relation`` for a schema or model).
    orders : dict of str to (row_order, col_order)
        Panel name and the two orders; panels appear in the dict order.
    ncols : int, default 3
        Panels per row.
    annotate : {None, "positions", "barycentres", "crossings"}, optional
        Numbers next to the nodes (see :func:`bipartite`).
    labels : bool or "auto", default "auto"
        Element labels.
    figsize : (float, float), optional
        Size of the whole figure in inches; by default it follows the table size.
    weights : {"width", "shade", "both"} or None, default "width"
        How link weights are drawn.
    element_weights : optional
        Node sizes (see :func:`bipartite`).
    highlight : "crossings" or None, default "crossings"
        Dots on the crossings.
    row_labels, col_labels : sequence, optional
        Labels of a plain table.
    relation : str, optional
        Relation of a schema or model.
    title : str, optional
        Figure title.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    items = list(orders.items())
    if not items:
        raise ValueError("give at least one order")
    p = len(items)
    ncols = max(1, min(ncols, p))
    nrows = int(np.ceil(p / ncols))
    base = _one_relation(matrix, None, None, relation, None, None, row_labels, col_labels)
    n_max = max(base.matrix.shape)
    lab_pt = _text_w([_short(t, 22) for t in base.row_labels + base.col_labels], 7.5) if labels else 0.0
    ann_pt = 22.0 if annotate else 0.0
    panel_w = 1.15 + 2 * (lab_pt + ann_pt) / 72.0 + 0.3
    panel_w = max(panel_w, max(len(_short(str(k_), 22)) for k_ in orders) * 0.62 * 8.5 / 72 + 0.3)
    panel_h = float(np.clip((n_max - 1) * 0.24, 1.1, 7.0)) + 1.05
    if figsize is not None:
        panel_w, panel_h = figsize[0] / ncols, figsize[1] / nrows
    fig, axes = plt.subplots(nrows, ncols, figsize=(panel_w * ncols, panel_h * nrows), squeeze=False,
                             layout="constrained")
    sp_pt = 72.0 * (panel_h - 0.85) / max(n_max - 1, 1)
    results = {}
    for k, (name, (ro, co)) in enumerate(items):
        ax = axes[k // ncols][k % ncols]
        one = _one_relation(matrix, ro, co, relation, base.one_mode, None, row_labels, col_labels)
        ew = _element_weights(element_weights, one)
        layers = _two_layers(one, annotate=annotate, ew=ew)
        links, _ = _links_of(one.matrix, one.name, one.signed, 4000)
        info = _draw_layers(ax, layers, [[links]], th, spacing_pt=sp_pt, weights=weights, highlight=highlight,
                            labels=labels)
        g = info["gaps"][0][0]
        cnt = g["count"]
        results[name] = cnt
        ax.set_title(f"{_short(str(name), 22)}\n{_fmt(cnt) if cnt is not None else 'many'} crossings",
                     loc="center", fontsize=8.5, pad=20, linespacing=1.2)
    for k in range(p, nrows * ncols):
        axes[k // ncols][k % ncols].axis("off")
    if title:
        fig.suptitle(title, x=0.01, ha="left", fontsize=10.5)
    best = min((v for v in results.values() if v is not None), default=None)
    _caption(fig, "The same table in " + str(p) + " orders; rows on the left layer, columns on the right, "
             "first at the top; dots mark crossings"
             + (f"; fewest crossings: {_fmt(best)}" if best is not None else "")
             + ".", th)
    return fig


# ================================================================== sweep_steps
@_themed
def sweep_steps(
    matrix: Any,
    *,
    n_steps: int = 4,
    start: tuple[Sequence[int], Sequence[int]] | None = None,
    method: str = "barycenter",
    first: str = "rows",
    relation: str | None = None,
    row_labels: Sequence[Any] | None = None,
    col_labels: Sequence[Any] | None = None,
    labels: bool | str = "auto",
    ncols: int | None = None,
    title: str | None = None,
    theme: Any = None,
) -> Any:
    """The barycentre heuristic step by step: a row of two-layer drawings.

    The first panel shows the start orders; every further panel shows the
    drawing after one half-step, in which one layer is kept fixed and the
    other is re-sorted by the barycentres of its elements (the weighted mean
    position of their partners; ``method="median"`` takes the weighted
    median).  The fixed layer carries its positions (1 = first) and the
    moved layer its barycentres, so every number can be checked by hand;
    the first panel shows the barycentres before they are sorted.  Elements
    without links keep their place; ties keep their previous order.

    Parameters
    ----------
    matrix : array-like, DataFrame, Relation, Schema or CoCross
        The table (with ``relation`` for a schema or model).
    n_steps : int, default 4
        Number of half-steps.
    start : (row_order, col_order), optional
        Start orders; default the input order.
    method : {"barycenter", "barycentre", "median"}, default "barycenter"
        Sorting key of a half-step.
    first : {"rows", "columns"}, default "rows"
        The layer moved in the first half-step.
    relation : str, optional
        Relation of a schema or model.
    row_labels, col_labels : sequence, optional
        Labels of a plain table.
    labels : bool or "auto", default "auto"
        Element labels.
    ncols : int, optional
        Panels per row; default one row up to four panels, otherwise two
        rows.
    title : str, optional
        Figure title.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> import numpy as np
    >>> fig = sweep_steps(np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0]]), n_steps=2)  # doctest: +SKIP
    """
    plt = _style.pyplot()
    th: Theme = theme
    if method not in ("barycenter", "barycentre", "median"):
        raise ValueError("method must be 'barycenter' or 'median'")
    if first not in ("rows", "columns"):
        raise ValueError("first must be 'rows' or 'columns'")
    ro0 = None if start is None else start[0]
    co0 = None if start is None else start[1]
    base = _one_relation(matrix, ro0, co0, relation, False, None, row_labels, col_labels)
    m = base.matrix
    med = method == "median"
    ro, co = base.row_order.copy(), base.col_order.copy()

    def pos(order: np.ndarray) -> np.ndarray:
        p = np.empty(len(order), int)
        p[order] = np.arange(len(order))
        return p

    def keys(side: str, ro_: np.ndarray, co_: np.ndarray) -> np.ndarray:
        if side == "rows":
            return _barycentres(m, pos(co_), base.signed, med)
        return _barycentres(m.T.tocsr(), pos(ro_), base.signed, med)

    def resort(order: np.ndarray, key: np.ndarray) -> np.ndarray:
        p = pos(order)
        k = np.where(np.isnan(key), p + 1.0, key)  # no links: keep the place
        return np.asarray(sorted(order, key=lambda e: (k[e], p[e])), int)

    states: list[dict[str, Any]] = []
    side = first
    k0 = keys(side, ro, co)
    states.append(dict(ro=ro.copy(), co=co.copy(), moved=None, nxt=side, key=k0))
    for step in range(n_steps):
        k_ = keys(side, ro, co)
        if side == "rows":
            ro = resort(ro, k_)
        else:
            co = resort(co, k_)
        states.append(dict(ro=ro.copy(), co=co.copy(), moved=side, key=k_))
        side = "columns" if side == "rows" else "rows"
    p = len(states)
    ncols = ncols or (p if p <= 4 else int(np.ceil(p / 2)))
    nrows = int(np.ceil(p / ncols))
    n_max = max(m.shape)
    lab_pt = _text_w([_short(t, 22) for t in base.row_labels + base.col_labels], 7.5) if labels else 0.0
    panel_w = 0.95 + 2 * (lab_pt + 22.0) / 72.0 + 0.2
    panel_h = float(np.clip((n_max - 1) * 0.25, 1.1, 7.0)) + 1.0
    fig, axes = plt.subplots(nrows, ncols, figsize=(panel_w * ncols, panel_h * nrows), squeeze=False,
                             layout="constrained")
    sp_pt = 72.0 * (panel_h - 1.0) / max(n_max - 1, 1)
    word = "median" if med else "barycentre"
    counts = []
    for k, st in enumerate(states):
        ax = axes[k // ncols][k % ncols]
        one = _one_relation(matrix, st["ro"], st["co"], relation, False, None, row_labels, col_labels)
        layers = _two_layers(one, annotate=None, ew=(None, None))
        pr, pc = pos(st["ro"]), pos(st["co"])
        moved = st["moved"] if st["moved"] is not None else st["nxt"]
        fixed_layer, moved_layer = (layers[1], layers[0]) if moved == "rows" else (layers[0], layers[1])
        fixed_pos = pc if moved == "rows" else pr
        fixed_layer.ann = [str(x + 1) for x in fixed_pos]
        moved_layer.ann = [_num(x) for x in st["key"]]
        moved_layer.node_colour = th.accent
        fixed_layer.tag = "fixed"
        moved_layer.tag = "sorted" if st["moved"] is not None else f"{word}s"
        links, _ = _links_of(m, one.name, one.signed, 4000)
        info = _draw_layers(ax, layers, [[links]], th, spacing_pt=sp_pt, weights="width",
                            highlight="crossings",
                            labels=labels)
        cnt = info["gaps"][0][0]["count"]
        counts.append(cnt)
        if st["moved"] is None:
            head = f"Start\n{_fmt(cnt)} crossings"
        else:
            head = f"Step {k}: {'rows' if st['moved'] == 'rows' else 'columns'} sorted\n{_fmt(cnt)} crossings"
        ax.set_title(head, loc="center", fontsize=8.5, pad=30, linespacing=1.2)
    for k in range(p, nrows * ncols):
        axes[k // ncols][k % ncols].axis("off")
    kind = "Median" if med else "Barycentre"
    fig.suptitle(title if title is not None else f"{kind} sweep in {n_steps} half-steps: {_fmt(counts[0])} → "
                 f"{_fmt(counts[-1])} crossings", x=0.01, ha="left", fontsize=10)
    _caption(fig, "Each panel: rows on the left layer, columns on the right, first at the top. The fixed "
                  f"layer shows positions (1 = first); the green layer shows the {word}s of its elements, "
                  "the "
                  "weighted mean position of their partners on the fixed layer, and is sorted by them in the "
                  "next panel "
                  f"(in the first panel the {word}s are not yet sorted). Dots mark crossings.", th)
    return fig


# ================================================================= multipartite
def _layer_path(schema: Any, names: Sequence[str]) -> list[str]:
    """Order of the layers: as many relations as possible between neighbouring layers."""
    from itertools import permutations

    names = list(names)
    pairs: dict[frozenset[str], int] = {}
    for r in schema.relations:
        if r.source in names and r.target in names and not r.one_mode:
            key = frozenset((r.source, r.target))
            pairs[key] = pairs.get(key, 0) + 1
    if len(names) <= 2:
        return names
    if len(names) > 7:
        from .static import _set_sequence

        return _set_sequence(schema, names)
    best, best_key = names, (-1, 0)
    sizes = {s: schema.sets[s].n for s in names}
    for perm in permutations(names):
        if perm[0] > perm[-1]:
            continue
        hits = sum(pairs.get(frozenset((perm[i], perm[i + 1])), 0) for i in range(len(perm) - 1))
        # prefer big sets in the middle (their labels are written on both sides less often)
        mid = -sum(abs(i - (len(perm) - 1) / 2) * sizes[s] for i, s in enumerate(perm)) / 1e6
        key = (hits, mid)
        if key > best_key:
            best, best_key = list(perm), key
    return best


@_themed
def multipartite(
    model: Any,
    *,
    layers: Sequence[str] | None = None,
    one_mode: str = "arcs",
    show_crossings: bool = True,
    cells: Any = None,
    labels: bool | str = "auto",
    weights: str | None = "width",
    element_weights: Any = None,
    max_links: int = 3000,
    orientation: str = "vertical",
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders.

    Neighbouring layers are joined by the links of the relations between
    their sets (parallel relations in different colours), one-mode relations
    are drawn as arcs beside their layer, and the number of crossings of
    every relation is written in the margin above its gap.  Relations
    between sets that are not neighbouring layers are listed in the note
    (repeat a set in ``layers`` to draw them).

    Parameters
    ----------
    model : CoCross or (Schema, dict) or Schema
        Fitted model or schema with orders.
    layers : sequence of str, optional
        Sets from left to right (a set may appear twice); default the order
        that puts as many relations as possible between neighbouring layers.
    one_mode : {"arcs", "none"}, default "arcs"
        Draw one-mode relations as arcs beside their layer, or not at all.
    show_crossings : bool, default True
        Dots on the crossings and counts in the margin.
    cells : Cells or dict, optional
        Colour the nodes by cell.
    labels : bool or "auto", default "auto"
        Element labels; "auto" when they fit at 5 points or more.
    weights : {"width", "shade", "both"} or None, default "width"
        How link weights are drawn.
    element_weights : None or dict, optional
        Node sizes per set (default the element weights of the schema).
    max_links : int, default 3000
        Draw at most this many links per relation (the heaviest).
    orientation : {"vertical", "horizontal"}, default "vertical"
        Direction of the layers.
    title : str, optional
        Axes title.
    figsize : (float, float), optional
        Figure size in inches.
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    plt = _style.pyplot()
    th: Theme = theme
    if one_mode not in ("arcs", "none"):
        raise ValueError("one_mode must be 'arcs' or 'none'")
    schema, orders, ratios = _resolve(model)
    names = list(layers) if layers is not None else _layer_path(schema, [s for s in schema.sets
                                                                          if schema.incident(s, False)])
    ids = _cell_ids(cells, schema, orders)
    lay_objs: list[_Layer] = []
    for s in names:
        es = schema.sets[s]
        w = element_weights.get(s) if isinstance(element_weights, Mapping) else es.weights
        lay_objs.append(_Layer(s, [str(x) for x in es.labels], orders[s],
                               None if w is None else np.asarray(w, float),
                               cells=ids.get(s)))
    palette = [c for c in th.categorical if c != th.neg]
    gaps: list[list[_Links]] = []
    drawn: set[str] = set()
    dropped = 0
    for i in range(len(names) - 1):
        a, b = names[i], names[i + 1]
        g: list[_Links] = []
        rels = [r for r in schema.relations if {r.source, r.target} == {a, b} and (a != b or r.one_mode)]
        for j, r in enumerate(rels):
            m = sp.csr_matrix(r.matrix if r.source == a else r.matrix.T)
            lk, dr = _links_of(m, r.name, r.signed, max_links)
            dropped += dr
            lk.colour = palette[j % len(palette)] if len(rels) > 1 else None
            g.append(lk)
            drawn.add(r.name)
        gaps.append(g)
    arcs: list[tuple[int, _Links]] = []
    if one_mode == "arcs":
        for li, s in enumerate(names):
            for r in schema.relations:
                if r.one_mode and r.source == s and r.name not in drawn:
                    lk, dr = _links_of(sp.triu(r.matrix, k=1).tocsr() if _sym(r.matrix) else r.matrix, r.name,
                                       r.signed, max_links)
                    dropped += dr
                    arcs.append((li, lk))
                    drawn.add(r.name)
    missing = [r.name for r in schema.relations
               if r.name not in drawn and (r.source in names or r.target in names)
               and not (r.one_mode and one_mode == "none")]
    k = len(names)
    n_max = max(lay.n for lay in lay_objs)
    lab_pt = _text_w([_short(t, 22) for lay in (lay_objs[0], lay_objs[-1]) for t in lay.labels], 8.0)
    size, sp_pt = _layer_figure(n_max, k, orientation, lab_pt, 0.0,
                                0.24 if orientation == "vertical" else 0.3,
                                gap_in=1.9 if orientation == "vertical" else 1.4)
    room_pt = None
    if figsize is not None:  # element spacing and gap width from the given figure
        along = figsize[1] - 0.95 if orientation == "vertical" else figsize[0] - 1.6
        sp_pt = 72.0 * max(along, 0.3) / max(n_max - 1, 1)
    if orientation == "vertical":
        fs_l = max(min(8.5, 0.72 * sp_pt), _style.MIN_FONT)
        outer = [_short(t, 22) for lay in (lay_objs[0], lay_objs[-1]) for t in lay.labels]
        on = labels is True or (labels == "auto" and 0.72 * sp_pt >= _style.MIN_FONT)
        side = _text_w(outer, fs_l) / 72 + 0.2 if on else 0.15
        room_pt = 72.0 * max((figsize or size)[0] - 2 * side - 0.1, 0.5) / max(k - 1, 1)
    fig, ax = plt.subplots(figsize=figsize or size, layout="constrained")
    res = _draw_layers(ax, lay_objs, gaps, th, orientation=orientation, spacing_pt=sp_pt, weights=weights,
                       highlight="crossings" if show_crossings else None, labels=labels, arcs=arcs,
                       gap_notes=show_crossings, note_room_pt=room_pt)
    arc_counts: list[tuple[str, float]] = []
    if show_crossings and arcs:
        from ..metrics import crossings

        for li, lk in arcs:
            r = schema.relation(lk.name)
            c = crossings(r.matrix, orders[r.source], orders[r.source], r.signed)
            arc_counts.append((r.name, c))
            span = float(max(lay.n for lay in lay_objs) - 1)
            x, y = _xy(span if orientation == "horizontal" else span, float(li), orientation)
            txt = f"{_short(r.name, 18)}: {_fmt(c)} crossings"
            fs_a = 7.5
            if orientation == "vertical" and room_pt is not None:
                if _text_w([txt], 7.5) > 0.95 * room_pt:
                    txt = f"{_fmt(c)} crossings"
                fs_a = max(_style.MIN_FONT, min(7.5, 0.95 * room_pt / max(_text_w([txt], 1.0), 1e-9)))
            ax.annotate(txt, (x, y),
                        xytext=(0, -12) if orientation == "vertical" else (14, 0), textcoords="offset points",
                        ha="center" if orientation == "vertical" else "left",
                        va="top" if orientation == "vertical" else "center", fontsize=fs_a,
                        color=th.colour(2))
    ttl = title if title is not None else f"Multipartite drawing: {k} layers, {len(drawn)} relations"
    pad = (max(46.0, res.get("notes_height", 0.0) + 8.0) if res.get("notes") != "none" else 24.0) \
        if show_crossings else 24.0
    ax.set_title(_wrap_title(ttl, (figsize or size)[0], 10.0) if ttl else ttl, loc="left", fontsize=10,
                 pad=pad)
    note = ["Each layer lists a set in its order (first at the "
            + ("top" if orientation == "vertical" else "left")
            + "); straight lines join neighbouring layers"]
    if show_crossings:
        mode = res.get("notes", "none")
        note.append("dots mark crossings" + (", the margin gives the crossings of every relation"
                                             if mode.startswith("full") else
                                             ", the margin gives the crossings of every gap" if mode != "none"
                                             else ""))
        counts: dict[str, Any] = {}
        for info_list in res["gaps"]:
            for i in info_list:
                counts.setdefault(i["name"], i["count"])
        for nm, c in arc_counts:
            counts.setdefault(nm, c)
        if counts:
            note.append("crossings: " + ", ".join(f"{nm} {_fmt(c) if c is not None else 'many'}"
                                                  for nm, c in counts.items()))
    if arcs:
        note.append("arcs beside a layer: one-mode relations (crossings by the one-mode count)")
    if ids:
        note.append("node colour: cell")
    if missing:
        note.append("not drawn (their sets are not neighbouring layers): " + ", ".join(missing))
    if dropped:
        note.append(f"{dropped:,} of the weakest links omitted")
    _caption(fig, "; ".join(note) + ".", th)
    return fig


def _sym(m: Any) -> bool:
    d = sp.csr_matrix(m)
    return bool(d.shape[0] == d.shape[1] and abs(d - d.T).sum() < 1e-12)


# ===================================================================== alluvial
@_themed
def alluvial(
    orders_by_time: Any,
    labels: Sequence[str] | None = None,
    highlight: Sequence[Any] | int | None = None,
    *,
    names: Sequence[str] | None = None,
    groups: Sequence[Any] | None = None,
    weights: Sequence[float] | None = None,
    title: str | None = None,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    theme: Any = None,
) -> Any:
    """Rank flows across periods: every element is a band from its rank in one period to the next.

    Each period is a column of boxes, one per element in its order (first at
    the top); a band joins an element's boxes in consecutive periods, so a
    stable order gives straight bands and a reordering shows as bands that
    cross.  Elements may enter or leave when the orders are given as lists
    of labels.  The margin gives the number of swapped pairs between
    consecutive periods.

    Parameters
    ----------
    orders_by_time : list or dict of sequences
        One order per period: element indices (with ``labels``) or element
        labels (elements may differ between periods); a dict gives the
        period names.
    labels : sequence of str, optional
        Element names when the orders hold indices.
    highlight : int or sequence, optional
        Elements drawn in colour (labels or indices), or the number of
        elements with the largest rank changes; default all coloured by
        ``groups`` or by their first rank.
    names : sequence of str, optional
        Period names (override the dict keys).
    groups : sequence, optional
        Group of every element (indices mode) for the band colours.
    weights : sequence of float, optional
        Element weights: box height and band width.
    title : str, optional
        Axes title.
    ax : matplotlib Axes, optional
        Draw into this axes instead of a new figure.
    figsize : (float, float), optional
        Figure size in inches (new figure only); the label font follows the
        box height (at least 5 points; below that only highlighted elements
        are named).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    matplotlib.figure.Figure
    """
    from matplotlib.patches import Polygon, Rectangle

    th: Theme = theme
    if isinstance(orders_by_time, Mapping):
        cols = [str(k) for k in orders_by_time]
        seqs = list(orders_by_time.values())
    else:
        seqs = list(orders_by_time)
        cols = [f"{t + 1}" for t in range(len(seqs))]
    if names is not None:
        cols = [str(x) for x in names]
    if not seqs:
        raise ValueError("give at least one order")
    as_labels = any(isinstance(x, str) for x in np.asarray(seqs[0], dtype=object).ravel()[:1])
    if as_labels:
        per = [[str(x) for x in s] for s in seqs]
        allkeys = list(dict.fromkeys(x for s in per for x in s))
    else:
        lab = [str(x) for x in labels] if labels is not None else [str(i) for i in range(len(seqs[0]))]
        per = [[lab[int(i)] for i in s] for s in seqs]
        allkeys = list(lab)
    T = len(per)
    key_w = {k_: 1.0 for k_ in allkeys}
    if weights is not None:
        wv = np.asarray(weights, float)
        wv = wv / max(float(wv.max()), 1e-12)
        for k_, w in zip(allkeys, wv):
            key_w[k_] = 0.25 + 0.75 * float(w)
    rank = [{k_: i for i, k_ in enumerate(s)} for s in per]
    n_max = max(len(s) for s in per)
    gap = 0.18
    ypos: list[dict[str, tuple[float, float]]] = []
    for s in per:
        y, d = 0.0, {}
        for k_ in s:
            h = key_w[k_]
            d[k_] = (y, y + h)
            y += h + gap
        ypos.append(d)
    change = {k_: max((rank[t][k_] for t in range(T) if k_ in rank[t]), default=0)
              - min((rank[t][k_] for t in range(T) if k_ in rank[t]), default=0) for k_ in allkeys}
    if isinstance(highlight, (int, np.integer)):
        hl = set(sorted(allkeys, key=lambda k_: -change[k_])[: int(highlight)])
        hl = {k_ for k_ in hl if change[k_] > 0}
    elif highlight is not None:
        hl = set()
        for x in highlight:
            hl.add(allkeys[int(x)] if not isinstance(x, str) and not as_labels else str(x))
    else:
        hl = None
    gcode: dict[Any, int] = {}
    colour: dict[str, str] = {}
    for i, k_ in enumerate(allkeys):
        if hl is not None:
            colour[k_] = (th.colour(sorted(hl).index(k_) % 6) if k_ in hl
                          else _style.mix(th.muted, "#FFFFFF", 0.55))
        elif groups is not None and not as_labels:
            g = list(groups)[i]
            colour[k_] = th.colour(gcode.setdefault(g, len(gcode)) % len(th.categorical))
        elif len(allkeys) <= len(th.categorical) - 1:
            colour[k_] = th.colour(i)
        else:
            first_t = next(t for t in range(T) if k_ in rank[t])
            frac = rank[first_t][k_] / max(len(per[first_t]) - 1, 1)
            stops = (th.categorical[0], th.categorical[2], th.categorical[4])
            colour[k_] = _style.to_hex(_style._ramp(stops, np.asarray(frac)))
    height = float(np.clip(0.2 * n_max + 1.2, 2.6, 9.0))
    lab_in = max(len(_short(k_, 18)) for k_ in allkeys) * 0.58 * 7.5 / 72 + 0.15
    fig, ax, created = _new_axes(ax, figsize, (1.35 * max(T - 1, 1) + 2 * lab_in + 0.9, height))
    has_title = title is None or bool(title)
    wa, ha_in = _area(fig, ax, created, 0.0, 0.3 if has_title else 0.05)
    ymax0 = max(max(v[1] for v in d.values()) for d in ypos if d)
    unit_pt = 72.0 * ha_in / (ymax0 + 1.8)  # one box height (weight 1) in points
    fs_fit = float(min(8.0, 0.82 * (1.0 + gap) * unit_pt))
    show_all = fs_fit >= _style.MIN_FONT
    fs = max(fs_fit, _style.MIN_FONT)
    chars = max(4, min(18, int(0.28 * 72 * wa / (0.58 * fs))))
    lab_w = max(len(_short(k_, chars)) for k_ in allkeys) * 0.58 * fs / 72 + 0.1
    col_pt = 72.0 * max(wa - 2 * lab_w, 0.4) / max(T, 1)
    bw = 0.12
    xs = np.linspace(0, 1, 24)
    smooth = 3 * xs ** 2 - 2 * xs ** 3
    for t in range(T - 1):
        for k_ in per[t]:
            if k_ not in ypos[t + 1]:
                continue
            (a0, a1), (b0, b1) = ypos[t][k_], ypos[t + 1][k_]
            xx = t + bw / 2 + xs * (1 - bw)
            top = a0 + (b0 - a0) * smooth
            bot = a1 + (b1 - a1) * smooth
            emph = hl is None or k_ in hl
            poly = np.column_stack([np.r_[xx, xx[::-1]], np.r_[top, bot[::-1]]])
            ax.add_patch(Polygon(poly, closed=True, fc=colour[k_], ec="none", alpha=0.55 if emph else 0.35,
                                 zorder=3 if emph else 1))
    for t in range(T):
        for k_ in per[t]:
            y0, y1 = ypos[t][k_]
            emph = hl is None or k_ in hl
            ax.add_patch(Rectangle((t - bw / 2, y0), bw, y1 - y0, fc=colour[k_] if emph else th.grid,
                                   ec="white", lw=0.5, zorder=4))
        for k_ in per[t]:
            enters = t == 0 or k_ not in rank[t - 1]
            leaves = t == T - 1 or k_ not in rank[t + 1]
            if not (enters or leaves):
                continue
            y0, y1 = ypos[t][k_]
            emph = hl is None or k_ in hl
            if not show_all and not (hl is not None and k_ in hl):
                continue
            left = enters and (t < T - 1 or T == 1)
            ax.text(t + (-bw / 2 - 0.03 if left else bw / 2 + 0.03), (y0 + y1) / 2, _short(k_, chars),
                    ha="right" if left else "left", va="center", fontsize=fs,
                    color=th.ink if emph else th.muted,
                    fontweight="bold" if (hl is not None and k_ in hl) else "normal", zorder=6)
    ymax = max(max(v[1] for v in d.values()) for d in ypos if d)
    fs_cols = min((_fit_size(c, 0.95 * col_pt, 8.5, 6.0, bold=True) or 6.0) for c in cols)
    for t in range(T):
        txt_c, fs_c = _fit_label(cols[t], 0.95 * col_pt, fs_cols, _style.MIN_FONT, bold=True)
        if txt_c:
            ax.text(t, -0.35, txt_c, ha="center", va="bottom", fontsize=fs_c, fontweight="bold",
                    color=th.brand)
    from ..metrics import kendall_distance

    for t in range(T - 1):
        common = [k_ for k_ in per[t] if k_ in rank[t + 1]]
        if len(common) < 2:
            continue
        o1 = np.arange(len(common))
        o2 = np.argsort([rank[t + 1][k_] for k_ in common], kind="stable")
        n_pairs = len(common) * (len(common) - 1) / 2
        swaps = int(round(kendall_distance(o1, o2) * n_pairs))
        txt_s = f"{swaps} swap{'s' if swaps != 1 else ''}"
        fs_s = _fit_size(txt_s, 0.9 * col_pt, 7.5) or _style.MIN_FONT
        ax.text(t + 0.5, ymax + 0.25, txt_s, ha="center", va="top", fontsize=fs_s, color=th.muted)
    ax.set_xlim(-0.5, T - 0.5)
    ax.set_ylim(ymax + 0.9, -0.9)
    ax.axis("off")
    head = title if title is not None else f"Rank flows over {T} periods (first at the top)"
    ax.set_title(_fit_title(head, float(fig.get_figwidth()) * 0.95 - lab_w, 10.0), loc="left", fontsize=10)
    note = "Boxes: elements in the order of each period; bands join an element across periods, crossing " \
           "bands " \
           "are rank swaps; the margin counts swapped pairs between periods"
    if weights is not None:
        note += "; box height follows the element weight"
    if hl:
        note += "; coloured: " + ("the elements with the largest rank changes" if isinstance(highlight, int)
                                  else "highlighted elements")
    if not show_all:
        note += "; boxes too thin to name" + (", only highlighted elements are labelled" if hl
                                              else " are not labelled")
    _caption(fig, note + ".", th)
    return fig
