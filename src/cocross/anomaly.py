"""Crossing-based anomaly scores and a test for the presence of structure.

Every link of an ordered relation crosses some other links.  Removing link
``e`` removes exactly the crossings it takes part in, so its *crossing
contribution* ``w_e * sum_f w_f [e and f cross]`` is the drop of the total
crossing weight without it.  :func:`link_scores` gives it for every link at
once from a summed-area table of the link weights in position space (two
quadrant sums per link), and divides it by its expectation under random
orders.  Links with a large contribution run against the block structure:
unusual routes, exceptions or errors.

:func:`structure_test` asks whether a relation has block structure at all:
the crossing ratio after co-ordering is compared with its distribution when
the entries of every row are shuffled (a permutation test that keeps the
row sums).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Mapping

import numpy as np
import pandas as pd
import scipy.sparse as sp

from ._orders import order_to_pos

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = ["link_crossings", "link_scores", "element_scores", "StructureTest", "structure_test"]


def link_crossings(
    matrix: Any,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    signed: bool = False,
    weighted: bool = True,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Crossing weight of every link of a two-layer drawing.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
    row_order, col_order : array of int, optional
        Orders of the two layers; identity when omitted.
    signed : bool, default False
        Draw negative links to the mirror position of their column, as in
        :func:`cocross.metrics.crossings`.
    weighted : bool, default True
        Weight crossings by the product of the link weights.

    Returns
    -------
    rows, cols : ndarray of int
        Element indices of the links.
    weights : ndarray
        Link weights (as stored, signed).
    contribution : ndarray
        Crossing weight of every link; their sum is twice the total.
    """
    m = sp.coo_matrix(matrix, dtype=float)
    keep = m.data != 0
    r, c, d = m.row[keep], m.col[keep], m.data[keep]
    n_r, n_c = m.shape
    ro = np.arange(n_r) if row_order is None else np.asarray(row_order, int)
    co = np.arange(n_c) if col_order is None else np.asarray(col_order, int)
    pr, pc = order_to_pos(ro)[r], order_to_pos(co)[c].copy()
    if signed:
        neg = d < 0
        pc[neg] = n_c - 1 - pc[neg]
    w = np.abs(d) if weighted else np.ones(len(d))
    if len(w) == 0:
        return r, c, d, np.zeros(0)
    if n_r * n_c <= 25_000_000:
        grid = np.zeros((n_r, n_c))
        np.add.at(grid, (pr, pc), w)
        sat = np.zeros((n_r + 1, n_c + 1))
        sat[1:, 1:] = grid.cumsum(0).cumsum(1)
        # rows strictly above, columns strictly right + rows strictly below, columns strictly left
        above_right = sat[pr, n_c] - sat[pr, pc + 1]
        below_left = sat[n_r, pc] - sat[pr + 1, pc]
        other = above_right + below_left
    else:  # pragma: no cover - very large layers: sort-based fallback
        other = _quadrants_sorted(pr, pc, w)
    return r, c, d, w * other


def _quadrants_sorted(pr: np.ndarray, pc: np.ndarray, w: np.ndarray) -> np.ndarray:  # pragma: no cover
    """Quadrant sums by a Fenwick sweep (for layers too large for a dense table)."""
    n_c = int(pc.max()) + 1
    idx = np.lexsort((pc, pr))
    out = np.zeros(len(w))
    tree = np.zeros(n_c + 1)

    def query(i: int) -> float:
        s = 0.0
        while i > 0:
            s += tree[i]
            i -= i & -i
        return s

    def add(i: int, v: float) -> None:
        while i <= n_c:
            tree[i] += v
            i += i & -i

    # pass 1: earlier rows with larger column
    tot = 0.0
    k = 0
    while k < len(idx):
        g = k
        while g < len(idx) and pr[idx[g]] == pr[idx[k]]:
            g += 1
        for t in idx[k:g]:
            out[t] += tot - query(pc[t] + 1)
        for t in idx[k:g]:
            add(pc[t] + 1, w[t])
            tot += w[t]
        k = g
    # pass 2: later rows with smaller column
    tree[:] = 0.0
    k = len(idx) - 1
    while k >= 0:
        g = k
        while g >= 0 and pr[idx[g]] == pr[idx[k]]:
            g -= 1
        for t in idx[g + 1:k + 1]:
            out[t] += query(pc[t])
        for t in idx[g + 1:k + 1]:
            add(pc[t] + 1, w[t])
        k = g
    return out


def link_scores(
    schema: "Schema",
    orders: Any,
    relation: str | None = None,
    weighted: bool = True,
    sort: bool = True,
) -> pd.DataFrame:
    """Crossing contribution of every link of the relations of a schema.

    Parameters
    ----------
    schema : Schema
    orders : CoCross or dict of str to ndarray
        A fitted model or the orders of the sets.
    relation : str, optional
        Only this relation; default all.
    weighted : bool, default True
    sort : bool, default True
        Sort by ``ratio`` (descending).

    Returns
    -------
    pandas.DataFrame
        One row per link: ``relation``, ``source``, ``target`` (element
        indices), ``source_label``, ``target_label``, ``weight``,
        ``crossings`` (the drop of the total crossing weight without the
        link), ``expected`` (its mean under random orders: half the weight
        of the links sharing no end with it, times its own weight) and
        ``ratio`` (``crossings / expected``).
    """
    ords: Mapping[str, np.ndarray] = orders.orders_ if hasattr(orders, "orders_") else orders
    rels = schema.relations if relation is None else [schema.relation(relation)]
    frames = []
    for r in rels:
        frames.append(_relation_scores(schema, r, ords, weighted))
    cols = ["relation", "source", "target", "source_label", "target_label", "weight", "crossings",
            "expected", "ratio"]
    if not frames:
        return pd.DataFrame(columns=cols)
    df = pd.concat(frames, ignore_index=True)
    if sort:
        df = df.sort_values(["ratio", "crossings"], ascending=False, kind="stable").reset_index(drop=True)
    return df[cols]


def _relation_scores(
    schema: "Schema", r: "Relation", ords: Mapping[str, np.ndarray], weighted: bool
) -> pd.DataFrame:
    n_s, n_t = r.matrix.shape
    ro = np.asarray(ords.get(r.source, np.arange(n_s)), int)
    co = np.asarray(ords.get(r.target, np.arange(n_t)), int)
    i, j, d, contrib = link_crossings(r.matrix, ro, co, r.signed, weighted)
    w = np.abs(d) if weighted else np.ones(len(d))
    tot = w.sum()
    rs = np.bincount(i, weights=w, minlength=n_s)
    cs = np.bincount(j, weights=w, minlength=n_t)
    disjoint = tot - rs[i] - cs[j] + w
    expected = 0.5 * w * disjoint
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = np.where(expected > 0, contrib / np.where(expected > 0, expected, 1.0), 0.0)
    ls, lt = schema.sets[r.source].labels, schema.sets[r.target].labels
    return pd.DataFrame(
        {
            "relation": r.name,
            "source": i,
            "target": j,
            "source_label": [ls[k] for k in i],
            "target_label": [lt[k] for k in j],
            "weight": d,
            "crossings": contrib,
            "expected": expected,
            "ratio": ratio,
        }
    )


def element_scores(
    schema: "Schema",
    orders: Any,
    set_name: str,
    relation: str | None = None,
    weighted: bool = True,
) -> pd.DataFrame:
    """Crossing load of every element of one set (how tangled it is).

    The crossing contributions of the links of an element are summed and
    compared with their random-order expectation; an element with a high
    ratio sits in the wrong place for its links, or does not belong to any
    block.

    Parameters
    ----------
    schema : Schema
    orders : CoCross or dict of str to ndarray
    set_name : str
    relation : str, optional
        Only this relation; default every relation touching the set.
    weighted : bool, default True

    Returns
    -------
    pandas.DataFrame
        One row per element: ``element``, ``label``, ``crossings``,
        ``expected``, ``ratio``, sorted by ``ratio`` (descending).
    """
    df = link_scores(schema, orders, relation=relation, weighted=weighted, sort=False)
    n = schema.sets[set_name].n
    cr = np.zeros(n)
    ex = np.zeros(n)
    for r in schema.relations:
        if relation is not None and r.name != relation:
            continue
        sub = df[df["relation"] == r.name]
        for side in ("source", "target"):
            if getattr(r, side) == set_name:
                idx = sub[side].to_numpy(int)
                cr += np.bincount(idx, weights=sub["crossings"].to_numpy(float), minlength=n)
                ex += np.bincount(idx, weights=sub["expected"].to_numpy(float), minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = np.where(ex > 0, cr / np.where(ex > 0, ex, 1.0), 0.0)
    out = pd.DataFrame({"element": np.arange(n), "label": schema.sets[set_name].labels, "crossings": cr,
                        "expected": ex, "ratio": ratio})
    return out.sort_values(["ratio", "crossings"], ascending=False, kind="stable").reset_index(drop=True)


@dataclass
class StructureTest:
    """Result of :func:`structure_test`.

    Attributes
    ----------
    statistic : float
        Crossing ratio of the co-ordered observed matrix.
    null : ndarray
        Crossing ratios of the co-ordered row-shuffled matrices.
    p_value : float
        ``(1 + #{null <= statistic}) / (1 + n_perm)``; small means more
        structure than chance.
    z : float
        ``(mean(null) - statistic) / std(null)``.
    effect : float
        ``statistic / mean(null)``: below 1 means fewer crossings than the
        best order of structureless data reaches.
    """

    statistic: float
    null: np.ndarray
    p_value: float
    z: float
    effect: float

    def __repr__(self) -> str:
        return (
            f"StructureTest(statistic={self.statistic:.4f}, p_value={self.p_value:.4f}, z={self.z:.2f}, "
            f"effect={self.effect:.3f}, n_perm={len(self.null)})"
        )


def _ratio_after_fit(mat: np.ndarray, one_mode: bool, signed: bool, kw: dict[str, Any]) -> float:
    from .estimator import CoCross
    from .schema import Schema

    s = Schema()
    if one_mode:
        s.add_relation("x", "x", mat, name="r", signed=signed)
    else:
        s.add_relation("rows", "cols", mat, name="r", signed=signed)
    m = CoCross(**kw).fit(s)
    return float(m.crossing_ratios_["r"])


def structure_test(
    matrix_or_relation: Any,
    n_perm: int = 199,
    random_state: int | None = None,
    **cocross_kw: Any,
) -> StructureTest:
    """Permutation test of block structure through the crossing ratio.

    The matrix is co-ordered and its crossing ratio (crossings over their
    random-order expectation) recorded.  Under the null hypothesis the
    entries of every row are exchangeable, so the entries of each row are
    shuffled independently (row sums and the weight distribution are kept),
    the shuffled matrix is co-ordered the same way, and its ratio recorded.
    The p-value is the share of shuffled ratios at or below the observed one.

    Parameters
    ----------
    matrix_or_relation : array-like, sparse matrix, DataFrame or Relation
        The relation to test; a one-mode relation keeps rows and columns in
        one order (its rows are shuffled off the diagonal).
    n_perm : int, default 199
        Number of shuffles.
    random_state : int or None
    **cocross_kw
        Passed to :class:`~cocross.CoCross` (default ``n_init=2``,
        ``max_iter=15``).

    Returns
    -------
    StructureTest
    """
    one_mode = False
    signed = False
    if hasattr(matrix_or_relation, "matrix") and hasattr(matrix_or_relation, "one_mode"):
        one_mode = bool(matrix_or_relation.one_mode)
        signed = bool(matrix_or_relation.signed)
        mat = matrix_or_relation.matrix.toarray()
    elif sp.issparse(matrix_or_relation):
        mat = matrix_or_relation.toarray().astype(float)
    else:
        mat = np.nan_to_num(np.asarray(matrix_or_relation, float))
    rng = np.random.default_rng(random_state)
    kw: dict[str, Any] = {"n_init": 2, "max_iter": 15}
    kw.update(cocross_kw)
    kw["random_state"] = int(rng.integers(1 << 31))
    stat = _ratio_after_fit(mat, one_mode, signed, kw)
    null = np.empty(int(n_perm))
    n = mat.shape[0]
    for b in range(int(n_perm)):
        x = mat.copy()
        for i in range(n):
            if one_mode:
                idx = np.delete(np.arange(n), i)
                x[i, idx] = x[i, idx][rng.permutation(n - 1)]
            else:
                x[i] = x[i][rng.permutation(x.shape[1])]
        kw["random_state"] = int(rng.integers(1 << 31))
        null[b] = _ratio_after_fit(x, one_mode, signed, kw)
    p = (1.0 + float((null <= stat).sum())) / (1.0 + len(null))
    sd = float(null.std(ddof=1)) if len(null) > 1 else 0.0
    mu = float(null.mean()) if len(null) else float("nan")
    z = (mu - stat) / sd if sd > 0 else float("inf") if mu > stat else 0.0
    effect = stat / mu if mu and np.isfinite(mu) and mu > 0 else float("nan")
    return StructureTest(float(stat), null, float(p), float(z), float(effect))
