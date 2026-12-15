"""Crossing counts and the quality measures of an ordering.

Crossings are counted as a weighted inversion number.  The links are sorted
by row position (and by column position within a row); two links cross when
the earlier one ends in a later column.  The weighted inversions of the column
sequence are summed by a vectorised bottom-up merge: at every level the left
half of each block pair is already sorted, so one ``searchsorted`` and one
cumulative sum give, for every element of the right half, the weight of the
larger left elements.  The cost is O(E log^2 E) array work, about 0.1 s for
1e5 links and 1 s for 1e6.  Two links crossing cost the product of their
weights by default; ``pair="min"``, ``"max"`` or ``"unit"`` charge the smaller
weight, the larger weight or 1 instead (the ``min`` and ``max`` rules need a
divide-and-conquer over the weight ranks, about 20 merge passes, a few
seconds for 1e5 links).  For a signed relation a negative link is drawn to the
mirror position of its column, so that a repulsive link is "satisfied" when
its ends are far apart.  :func:`per_element_crossings` splits the total over
the rows and columns, and :func:`bond_energy` is the measure of effectiveness
of McCormick, Schweitzer and White (1972).

Besides crossings the module offers pattern measures that judge what the eye
sees: :func:`q_measure`, :func:`grouping_efficacy`, :func:`morans_i`,
:func:`bandwidth`, :func:`anti_robinson_events`, :func:`msr` and the order
comparisons :func:`kendall_distance` and :func:`stability`.  Three further
crossing mechanisms extend the two-layer count: expected crossings of
uncertain links (:func:`probabilistic_crossings`), crossings of n-ary records
drawn as polylines (:func:`hyperedge_crossings`) and of walks through a chain
(:func:`path_crossings`).
"""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, Any, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from ._orders import order_to_pos

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = [
    "crossings",
    "crossings_bruteforce",
    "weighted_inversions",
    "expected_crossings",
    "crossing_ratio",
    "per_element_crossings",
    "bond_energy",
    "PAIR_RULES",
    "relation_crossings",
    "total_objective",
    "anchor_cost",
    "probabilistic_crossings",
    "hyperedge_crossings",
    "path_crossings",
    "q_measure",
    "grouping_efficacy",
    "morans_i",
    "bandwidth",
    "anti_robinson_events",
    "msr",
    "kendall_distance",
    "stability",
]


# --------------------------------------------------------------------------- counting
def weighted_inversions(values: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Weighted number of inversions of a sequence.

    Sums ``w[i] * w[j]`` over all pairs ``i < j`` with ``values[i] > values[j]``
    by a vectorised bottom-up merge (no Python loop over elements).

    Parameters
    ----------
    values : array of int
        The sequence (non-negative integers, e.g. positions).
    weights : array of float, optional
        Element weights; unit weights when omitted.

    Returns
    -------
    float
        The weighted inversion count.

    Examples
    --------
    >>> weighted_inversions(np.array([2, 0, 1]))
    2.0
    """
    c = np.asarray(values, dtype=np.int64)
    m = len(c)
    if m < 2:
        return 0.0
    w = np.ones(m) if weights is None else np.asarray(weights, dtype=float)
    c = c - c.min()
    big = int(c.max()) + 2
    idx = np.arange(m)
    total = 0.0
    width = 1
    while width < m:
        block = idx // width
        pair = block >> 1
        right = (block & 1).astype(bool)
        key = pair * big + c
        left = ~right
        lk = key[left]
        cum = np.concatenate(([0.0], np.cumsum(w[left])))
        rk = key[right]
        if rk.size:
            lo = np.searchsorted(lk, rk, side="right")
            hi = np.searchsorted(lk, (pair[right] + 1) * big, side="left")
            total += float(np.dot(w[right], cum[hi] - cum[lo]))
        o = np.argsort(key, kind="stable")
        c, w = c[o], w[o]
        width *= 2
    return total


PAIR_RULES = ("product", "min", "max", "unit")


def _check_pair(pair: str) -> None:
    if pair not in PAIR_RULES:
        raise ValueError(f"pair must be one of {PAIR_RULES}")


def _partner_sums(values: np.ndarray, weights: np.ndarray, chunk: int | None = None) -> np.ndarray:
    """Summed weights of the inversion partners of every element.

    For element ``e`` of the sequence and every weight channel ``k`` returns
    ``sum w[f, k]`` over the elements ``f`` that form an inversion with ``e``
    (``f`` before ``e`` with a larger value, or after it with a smaller one).
    Same bottom-up merge as :func:`weighted_inversions`; the sequence is padded
    to a power of two with weightless sentinels so that every level is a
    reshape, and the partner sums travel with the elements.  ``chunk`` (a
    power of two) promises that inversions occur only inside aligned runs of
    that length, so the merge stops there.
    """
    c = np.asarray(values, dtype=np.int64)
    m = len(c)
    w = np.asarray(weights, dtype=float).reshape(m, -1)
    k = w.shape[1]
    if m < 2:
        return np.zeros((m, k))
    c = c - c.min()
    big = int(c.max()) + 2
    size = 1 << int(np.ceil(np.log2(m)))
    c = np.concatenate((c, np.full(size - m, big - 1, dtype=np.int64)))
    w = np.concatenate((w, np.zeros((size - m, k))))
    ids = np.arange(size)
    acc = np.zeros((size, k))
    zero = np.zeros((1, k))
    stop = size if chunk is None else min(size, int(chunk))
    width = 1
    while width < stop:
        n_pairs = size // (2 * width)
        pair = np.repeat(np.arange(n_pairs, dtype=np.int64), width)
        cv = c.reshape(n_pairs, 2, width)
        key_l = pair * big + cv[:, 0, :].ravel()
        key_r = pair * big + cv[:, 1, :].ravel()
        wv = w.reshape(n_pairs, 2, width, k)
        cum_l = np.concatenate((zero, np.cumsum(wv[:, 0].reshape(-1, k), axis=0)))
        cum_r = np.concatenate((zero, np.cumsum(wv[:, 1].reshape(-1, k), axis=0)))
        accv = acc.reshape(n_pairs, 2, width, k)
        # right elements: partners in the left half with a larger value
        lo = np.searchsorted(key_l, key_r, side="right")
        hi = (pair + 1) * width
        accv[:, 1] += (cum_l[hi] - cum_l[lo]).reshape(n_pairs, width, k)
        # left elements: partners in the right half with a smaller value
        lo = pair * width
        hi = np.searchsorted(key_r, key_l, side="left")
        accv[:, 0] += (cum_r[hi] - cum_r[lo]).reshape(n_pairs, width, k)
        o = np.argsort(np.repeat(np.arange(n_pairs, dtype=np.int64), 2 * width) * big + c, kind="stable")
        c, w, ids, acc = c[o], w[o], ids[o], acc[o]
        width *= 2
    out = np.empty((size, k))
    out[ids] = acc
    return out[:m]


def _link_crossing_sums(rows: np.ndarray, cols: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Per link: number of links crossing it and their summed weight (two columns)."""
    idx = np.lexsort((cols, rows))
    p = _partner_sums(cols[idx], np.column_stack((np.ones(len(idx)), weights[idx])))
    out = np.empty_like(p)
    out[idx] = p
    return out


def _min_pair(rows: np.ndarray, cols: np.ndarray, w: np.ndarray, per_link: bool) -> tuple[float, np.ndarray]:
    """``sum min(w_e, w_f)`` over crossing pairs, and optionally its share per link.

    A divide and conquer over the weight ranks (CDQ): at level ``l`` the links
    fall into groups of ``2**(l + 1)`` consecutive ranks, the lighter half of a
    group against its heavier half; a crossing between a light link ``e`` and
    a heavy link ``f`` costs ``w_e``.  Every crossing pair meets at exactly one
    level (the highest bit where the two ranks differ), and every level is one
    merge pass, so the cost is O(E log^3 E) array work.  With few distinct
    weights the threshold form ``sum_k (u_k - u_{k-1}) C(w >= u_k)`` is used.
    """
    m = len(w)
    link = np.zeros(m)
    if m < 2:
        return 0.0, link
    levels_u = np.unique(w)
    if not per_link and len(levels_u) <= 8:
        tot, prev = 0.0, 0.0
        for val in levels_u:
            keep = w >= val
            r, c = rows[keep], cols[keep]
            idx = np.lexsort((c, r))
            tot += (float(val) - prev) * weighted_inversions(c[idx])
            prev = float(val)
        return tot, link
    rank = np.empty(m, dtype=np.int64)
    rank[np.argsort(w, kind="stable")] = np.arange(m)
    n_levels = int(np.ceil(np.log2(m)))
    span = int(cols.max()) + 1
    tot = 0.0
    for lev in range(n_levels):
        blk = rank >> (lev + 1)
        heavy = ((rank >> lev) & 1).astype(bool)
        idx = np.lexsort((cols, rows, blk))
        hv = heavy[idx]
        wi = w[idx]
        vals = blk[idx] * span + cols[idx]
        chan = np.column_stack((hv.astype(float), np.where(hv, 0.0, wi)))
        # groups are aligned runs of 2**(lev + 1) links: no inversion across them
        p = _partner_sums(vals, chan, chunk=1 << (lev + 1))
        light = ~hv
        tot += float(np.dot(wi[light], p[light, 0]))
        if per_link:
            link[idx] += np.where(light, wi * p[:, 0], p[:, 1])
    return tot, link


def _pair_total(rows: np.ndarray, cols: np.ndarray, w: np.ndarray, pair: str) -> float:
    """Crossing cost of the drawn links under a pair rule ``"min"`` or ``"max"``."""
    tot_min, _ = _min_pair(rows, cols, w, per_link=False)
    if pair == "min":
        return tot_min
    sums = _link_crossing_sums(rows, cols, w)
    return float(np.dot(w, sums[:, 0])) - tot_min


def _drawn_links(
    matrix: object,
    row_order: np.ndarray | None,
    col_order: np.ndarray | None,
    signed: bool,
    weighted: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Row position, drawn column position and weight of every link."""
    m = sp.coo_matrix(matrix)
    n_r, n_c = m.shape
    ro = np.arange(n_r) if row_order is None else np.asarray(row_order, int)
    co = np.arange(n_c) if col_order is None else np.asarray(col_order, int)
    if len(ro) != n_r or len(co) != n_c:
        raise ValueError("order lengths do not match the matrix shape")
    pr, pc = order_to_pos(ro), order_to_pos(co)
    keep = m.data != 0
    r, c, d = m.row[keep], m.col[keep], m.data[keep]
    rows = pr[r].astype(np.int64)
    cols = pc[c].astype(np.int64)
    if signed:
        neg = d < 0
        cols[neg] = n_c - 1 - cols[neg]
    w = np.abs(d).astype(float) if weighted else np.ones(len(d))
    return rows, cols, w, n_c


def crossings(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    signed: bool = False,
    weighted: bool = True,
    row_weights: np.ndarray | None = None,
    col_weights: np.ndarray | None = None,
    pair: str = "product",
) -> float:
    """Number (or weight) of crossings of a two-layer drawing.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        Link weights; zero means no link.
    row_order, col_order : array of int, optional
        Orders of the two layers (element indices first to last); identity
        when omitted.  For a one-mode relation pass the same order twice.
    signed : bool, default False
        Draw negative links to the mirror position of their column.
    weighted : bool, default True
        Two crossing links cost the product of their weights; with False
        every link counts 1.
    row_weights, col_weights : array of float, optional
        Element weights of the rows and columns (element-weighted crossings):
        link ``(i, j)`` then weighs ``w_ij * row_weights[i] * col_weights[j]``,
        so a crossing between links ``(a, b)`` and ``(c, d)`` costs
        ``w_ab w_cd r_a c_b r_c c_d``.  With weights on one side only this is
        link weight times the weight of its endpoint on that side.
    pair : {"product", "min", "max", "unit"}, default "product"
        Cost of one crossing of links with weights ``a`` and ``b``: ``a * b``,
        ``min(a, b)``, ``max(a, b)`` or 1 (``"unit"`` is the same as
        ``weighted=False``).  ``"min"`` charges a crossing by its weaker
        link, so one heavy link crossing many light ones costs little;
        ``"max"`` by its stronger link.  The product rule is the fastest; the
        other two take about 20 times longer (still a few seconds for 1e5
        links).

    Returns
    -------
    float
        The (weighted) crossing number.

    Examples
    --------
    >>> crossings(np.array([[0, 1], [1, 0]]))
    1.0
    >>> crossings(np.array([[0, 2], [3, 0]]), pair="min")
    2.0
    """
    _check_pair(pair)
    matrix = _element_scaled(matrix, row_weights, col_weights)
    use_w = weighted and pair != "unit"
    rows, cols, w, _ = _drawn_links(matrix, row_order, col_order, signed, use_w)
    if len(w) < 2:
        return 0.0
    if pair in ("min", "max") and use_w:
        return _pair_total(rows, cols, w, pair)
    idx = np.lexsort((cols, rows))
    return weighted_inversions(cols[idx], w[idx])


def _element_scaled(matrix: object, row_weights: np.ndarray | None, col_weights: np.ndarray | None) -> object:
    if row_weights is None and col_weights is None:
        return matrix
    m = sp.csr_matrix(matrix, dtype=float)
    if row_weights is not None:
        m = sp.diags(np.asarray(row_weights, float)) @ m
    if col_weights is not None:
        m = m @ sp.diags(np.asarray(col_weights, float))
    return sp.csr_matrix(m)


def crossings_bruteforce(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    signed: bool = False,
    weighted: bool = True,
    pair: str = "product",
) -> float:
    """Crossings by checking every pair of links (O(E^2), for tests).

    Same parameters and result as :func:`crossings`.
    """
    _check_pair(pair)
    use_w = weighted and pair != "unit"
    rows, cols, w, _ = _drawn_links(matrix, row_order, col_order, signed, use_w)
    if len(w) < 2:
        return 0.0
    dr = rows[:, None] - rows[None, :]
    dc = cols[:, None] - cols[None, :]
    x = (dr * dc) < 0
    if pair == "min":
        cost = np.minimum(w[:, None], w[None, :])
    elif pair == "max":
        cost = np.maximum(w[:, None], w[None, :])
    else:
        cost = w[:, None] * w[None, :]
    return float(0.5 * (cost * x).sum())


def _group_pair_sum(groups: np.ndarray, w: np.ndarray, pair: str) -> float:
    """``sum min(w_e, w_f)`` (or max) over the pairs of links in the same group."""
    if len(w) < 2:
        return 0.0
    o = np.lexsort((w, groups))
    g, ws = groups[o], w[o]
    start = np.concatenate(([True], g[1:] != g[:-1]))
    first = np.maximum.accumulate(np.where(start, np.arange(len(g)), 0))
    k = np.arange(len(g)) - first  # rank within the group, lightest first
    if pair == "max":
        return float(np.dot(ws, k))
    size = np.bincount(np.cumsum(start) - 1)[np.cumsum(start) - 1]
    return float(np.dot(ws, size - 1 - k))


def expected_crossings(matrix: object, weighted: bool = True, pair: str = "product") -> float:
    """Expected crossing weight when both layers are ordered at random.

    Two links that share no end cross with probability one half, so the
    expectation is half the cost of the disjoint pairs.  For the product rule
    this is ``(S**2 - sum r_i**2 - sum c_j**2 + sum w**2) / 4`` with ``S``
    the total weight, ``r`` and ``c`` the row and column sums; for ``"min"``
    and ``"max"`` the pair sums over all links, over links sharing a row and
    over links sharing a column are taken from the sorted weights.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        Link weights; zero means no link.
    weighted : bool, default True
        Weight a pair of links by the product of their weights; with False
        every link counts 1.
    pair : {"product", "min", "max", "unit"}, default "product"
        Cost of one crossing (see :func:`crossings`).

    Returns
    -------
    float
        The expected (weighted) crossing number under random orders.

    Examples
    --------
    >>> expected_crossings(np.eye(3))
    1.5
    """
    _check_pair(pair)
    m = sp.csr_matrix(matrix, dtype=float)
    m.eliminate_zeros()
    use_w = weighted and pair != "unit"
    m.data = np.abs(m.data) if use_w else np.ones_like(m.data)
    if pair in ("min", "max") and use_w:
        coo = m.tocoo()
        w = coo.data
        everything = _group_pair_sum(np.zeros(len(w), dtype=np.int64), w, pair)
        same_row = _group_pair_sum(coo.row.astype(np.int64), w, pair)
        same_col = _group_pair_sum(coo.col.astype(np.int64), w, pair)
        return float((everything - same_row - same_col) / 2.0)
    s = m.sum()
    r = np.asarray(m.sum(axis=1)).ravel()
    c = np.asarray(m.sum(axis=0)).ravel()
    q = float((m.data**2).sum())
    return float((s**2 - (r**2).sum() - (c**2).sum() + q) / 4.0)


def crossing_ratio(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    signed: bool = False,
    weighted: bool = True,
    row_weights: np.ndarray | None = None,
    col_weights: np.ndarray | None = None,
    pair: str = "product",
) -> float:
    """Crossings divided by their random-order expectation.

    Near 0 means a clean block or band structure, near 1 means no more
    structure than a random order shows.  Returns 0 when no crossing is
    possible.  ``row_weights`` and ``col_weights`` give element-weighted
    crossings (see :func:`crossings`); the expectation uses the same weights
    and the same ``pair`` rule.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        Link weights; zero means no link.
    row_order, col_order : array of int, optional
        Orders of the two layers; identity when omitted.
    signed : bool, default False
        Draw negative links to the mirror position of their column.
    weighted : bool, default True
        Two crossing links cost the product of their weights.
    row_weights, col_weights : array of float, optional
        Element weights of the rows and columns.
    pair : {"product", "min", "max", "unit"}, default "product"
        Cost of one crossing (see :func:`crossings`).

    Returns
    -------
    float
        Crossings over their random-order expectation; 0 when no crossing is
        possible.
    """
    matrix = _element_scaled(matrix, row_weights, col_weights)
    e = expected_crossings(matrix, weighted, pair=pair)
    if e <= 0:
        return 0.0
    return crossings(matrix, row_order, col_order, signed, weighted, pair=pair) / e


def per_element_crossings(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    *,
    signed: bool = False,
    weighted: bool = True,
    pair: str = "product",
) -> tuple[np.ndarray, np.ndarray]:
    """Crossings that the links of every row and every column take part in.

    A crossing involves two links, hence two rows and two columns; it is
    charged in full to each of them.  So ``row_counts[i]`` is the summed cost
    of the crossings on the links of row ``i``, and both arrays add up to
    twice :func:`crossings`.  The largest entries point at the elements that
    a local refinement should move first, and a view can shade elements by
    them.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        Link weights; zero means no link.
    row_order, col_order : array of int, optional
        Orders of the two layers; identity when omitted.  For a one-mode
        relation pass the same order twice; the crossings of element ``i``
        are then ``row_counts[i] + col_counts[i]`` (a crossing between a link
        leaving ``i`` and a link entering ``i`` is counted twice).
    signed : bool, default False
        Draw negative links to the mirror position of their column.
    weighted : bool, default True
        Use the link weights; with False every link counts 1.
    pair : {"product", "min", "max", "unit"}, default "product"
        Cost of one crossing (see :func:`crossings`).

    Returns
    -------
    row_counts : ndarray of shape (n_rows,)
    col_counts : ndarray of shape (n_cols,)
        Indexed by element (not by position).

    Examples
    --------
    >>> r, c = per_element_crossings(np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1]]))
    >>> r.tolist(), c.tolist()
    ([1.0, 1.0, 0.0], [1.0, 1.0, 0.0])
    """
    _check_pair(pair)
    m = sp.coo_matrix(matrix)
    n_r, n_c = m.shape
    keep = m.data != 0
    r_el, c_el = m.row[keep], m.col[keep]
    use_w = weighted and pair != "unit"
    rows, cols, w, _ = _drawn_links(matrix, row_order, col_order, signed, use_w)
    # _drawn_links keeps the coo order of the non-zero links, so link k is (r_el[k], c_el[k])
    if len(w) < 2:
        return np.zeros(n_r), np.zeros(n_c)
    sums = _link_crossing_sums(rows, cols, w)
    if pair == "product" or not use_w:
        per_link = w * sums[:, 1]
    else:
        _, mins = _min_pair(rows, cols, w, per_link=True)
        per_link = mins if pair == "min" else w * sums[:, 0] + sums[:, 1] - mins
    row_counts = np.bincount(r_el, weights=per_link, minlength=n_r).astype(float)
    col_counts = np.bincount(c_el, weights=per_link, minlength=n_c).astype(float)
    return row_counts, col_counts


def bond_energy(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
) -> float:
    """Measure of effectiveness (bond energy) of an ordered matrix.

    McCormick, Schweitzer and White (1972) score an arrangement by
    ``ME = 1/2 sum_ij a_ij (a_i,j-1 + a_i,j+1 + a_i-1,j + a_i+1,j)``, which is
    the sum of the products of horizontally and vertically adjacent entries
    (each adjacent pair once).  Large values mean that big entries sit next to
    big entries; the horizontal part depends only on the column order and the
    vertical part only on the row order.  The values are used as given; for
    a signed matrix pass ``abs(matrix)`` to get the classical measure.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        The matrix to score.
    row_order, col_order : array of int, optional
        Orders of the rows and columns; identity when omitted.

    Returns
    -------
    float
        The bond energy of the reordered matrix.

    References
    ----------
    McCormick, W. T., Schweitzer, P. J. and White, T. W. (1972). Problem
    decomposition and data reorganization by a clustering technique.
    *Operations Research* 20(5), 993-1009. doi:10.1287/opre.20.5.993

    Examples
    --------
    >>> bond_energy(np.array([[1, 1], [0, 1]]))
    2.0
    """
    shape = matrix.shape if sp.issparse(matrix) else np.shape(np.asarray(matrix))  # type: ignore[attr-defined]
    n_r, n_c = int(shape[0]), int(shape[1])
    ro = np.arange(n_r) if row_order is None else np.asarray(row_order, int)
    co = np.arange(n_c) if col_order is None else np.asarray(col_order, int)
    if len(ro) != n_r or len(co) != n_c:
        raise ValueError("order lengths do not match the matrix shape")
    if sp.issparse(matrix):
        a = sp.csr_matrix(matrix, dtype=float)[ro][:, co]
        h = float(a[:, :-1].multiply(a[:, 1:]).sum()) if n_c > 1 else 0.0
        v = float(a[:-1].multiply(a[1:]).sum()) if n_r > 1 else 0.0
        return h + v
    d = _dense(matrix)[ro][:, co]
    return float((d[:, :-1] * d[:, 1:]).sum() + (d[:-1] * d[1:]).sum())


def relation_crossings(
    relation: "Relation",
    orders: Mapping[str, np.ndarray],
    normalized: bool = False,
) -> float:
    """Crossings of one relation under a dict of orders.

    Parameters
    ----------
    relation : Relation
        The relation.
    orders : dict of str to ndarray
        Order of every set (element indices first to last).
    normalized : bool, default False
        Return the crossing ratio instead of the weighted crossings.

    Returns
    -------
    float
    """
    ro = orders[relation.source]
    co = orders[relation.target]
    if normalized:
        return crossing_ratio(relation.matrix, ro, co, relation.signed)
    return crossings(relation.matrix, ro, co, relation.signed)


def total_objective(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    normalized: bool = True,
    include: str = "active",
    element_weights: bool = False,
) -> float:
    """Weighted sum of relation crossings, the quantity CoCross minimises.

    Parameters
    ----------
    schema : Schema
    orders : dict of str to ndarray
    normalized : bool, default True
        Use crossing ratios so relations of different size compare.
    include : {"active", "all"}
        ``"active"`` skips supplementary relations.
    element_weights : bool, default False
        Element-weighted crossings: every link ``(i, j)`` weighs
        ``w_ij v_i u_j`` with the set weights normalised to mean 1 (as
        ``CoCross(element_weights=True)`` minimises).

    Returns
    -------
    float
        Sum over the included relations of their strength times their
        crossings (or crossing ratio).
    """
    if element_weights and any(st.weights is not None for st in schema.sets.values()):
        from .weights import apply_element_weights

        schema = apply_element_weights(schema, normalize=True)
    tot = 0.0
    for r in schema.relations:
        lam = (
            r.strength if include == "active" else max(r.strength, 1.0 if r.role == "supplementary" else 0.0)
        )
        if lam <= 0:
            continue
        tot += lam * relation_crossings(r, orders, normalized)
    return float(tot)


def probabilistic_crossings(
    probabilities: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    weights: object | None = None,
    signed: bool = False,
) -> float:
    """Expected crossings when every link exists only with a probability.

    Links appear independently, link ``e`` with probability ``p_e``; two links
    cross at cost ``w_e w_f``, so the expectation is the crossing number of
    the matrix ``P * W`` (``E[X_e X_f] = p_e p_f`` for distinct links).

    Parameters
    ----------
    probabilities : array-like or sparse
        Link probabilities in ``[0, 1]``.
    row_order, col_order : array of int, optional
    weights : array-like or sparse, optional
        Link weights (ones when omitted); signs are used when ``signed``.
    signed : bool, default False

    Returns
    -------
    float
        The expected (weighted) crossing number.
    """
    p = sp.csr_matrix(probabilities, dtype=float)
    if p.nnz and (p.data.min() < 0 or p.data.max() > 1):
        raise ValueError("probabilities must lie in [0, 1]")
    m = p if weights is None else sp.csr_matrix(p.multiply(sp.csr_matrix(weights, dtype=float)))
    return crossings(m, row_order, col_order, signed=signed)


def hyperedge_crossings(
    records: Any,
    orders: Mapping[str, np.ndarray],
    axes: Sequence[str] | None = None,
    weight: str | None = None,
    per_gap: bool = False,
) -> float | dict[tuple[str, str], float]:
    """Crossings of n-ary records drawn as polylines across ordered axes.

    Every record (a row of a table such as case - activity - resource) is a
    polyline through one element of every axis, as in categorical parallel
    coordinates.  Two polylines cross between two neighbouring axes when they
    swap order there; the total is the sum over the gaps.  Between axes ``k``
    and ``k + 1`` this equals the weighted crossing number of the
    contingency table of the two columns, because records with the same pair
    of elements never cross and the weight of two crossing records is the
    product of their weights.

    Parameters
    ----------
    records : pandas.DataFrame
        One row per record; the axis columns hold element indices
        ``0 .. n - 1`` of the axis set (integers).
    orders : dict of str to ndarray
        Order of every axis (keyed by column name).
    axes : list of str, optional
        Axis sequence; the keys of ``orders`` present in ``records`` by default.
    weight : str, optional
        Column of record weights.
    per_gap : bool, default False
        Return the crossings of every gap instead of the total.

    Returns
    -------
    float or dict of (str, str) to float
    """
    frame = records
    cols = list(axes) if axes is not None else [k for k in orders if k in frame.columns]
    w = np.ones(len(frame)) if weight is None else np.asarray(frame[weight], float)
    out: dict[tuple[str, str], float] = {}
    for a, b in zip(cols[:-1], cols[1:]):
        ra = np.asarray(frame[a], int)
        rb = np.asarray(frame[b], int)
        na, nb = len(orders[a]), len(orders[b])
        table = sp.coo_matrix((w, (ra, rb)), shape=(na, nb)).tocsr()
        out[(a, b)] = crossings(table, orders[a], orders[b])
    return out if per_gap else float(sum(out.values()))


def path_crossings(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    path: Sequence[str],
    max_paths: int = 2_000_000,
) -> float:
    """Crossings of the paths that run through a chain of sets (storyline view).

    Joining the relations along ``path`` (e.g. ``["A", "B", "C"]``) gives every
    walk ``a - b - c`` with weight ``w_ab * w_bc``; the walks are polylines and
    their crossings are counted gap by gap as in :func:`hyperedge_crossings`.
    Unlike the sum of the relation crossings, a heavy walk that crosses many
    others costs more on every gap it passes through.

    Parameters
    ----------
    schema : Schema
    orders : dict of str to ndarray
    path : list of str
        Consecutive sets; each neighbouring pair must be linked by a relation.
    max_paths : int, default 2000000
        Refuse when the number of walks is larger.

    Returns
    -------
    float
        The weighted crossings of the walks.
    """
    import pandas as pd

    from .context import _oriented  # local import: context depends on metrics

    if len(path) < 2:
        return 0.0
    coo = _oriented(schema, path[0], path[1], None).tocoo()
    frame = pd.DataFrame({path[0]: coo.row, path[1]: coo.col, "_w": np.abs(coo.data)})
    for a, b in zip(path[1:-1], path[2:]):
        m = _oriented(schema, a, b, None).tocoo()
        nxt = pd.DataFrame({a: m.row, b: m.col, "_w2": np.abs(m.data)})
        frame = frame.merge(nxt, on=a)
        if len(frame) > max_paths:
            raise ValueError(f"more than {max_paths} paths; use a shorter path")
        frame["_w"] = frame["_w"] * frame.pop("_w2")
    return float(hyperedge_crossings(frame, orders, list(path), weight="_w"))  # type: ignore[arg-type]


def anchor_cost(schema: "Schema", orders: Mapping[str, np.ndarray], normalized: bool = True) -> float:
    """Penalty of the soft anchors: how far each anchored set is from its target.

    For every soft anchor the cost is ``strength * 2 * d``, with ``d`` the
    normalised Kendall distance between the order and the target order (so a
    random order costs about ``strength``, like a crossing ratio of 1).  With
    ``normalized=False`` it is scaled by the expected crossings of the set's
    active relations.  Fixed anchors cost nothing (they are never moved).

    Parameters
    ----------
    schema : Schema
        The schema.
    orders : dict of str to ndarray
        Order of every set (element indices first to last).
    normalized : bool, default True
        Keep the cost on the crossing-ratio scale.

    Returns
    -------
    float
        Total cost of the soft anchors.
    """
    tot = 0.0
    for nm, a in schema.anchors.items():
        if a.fixed or a.strength <= 0 or nm not in orders:
            continue
        target = np.argsort(a.positions, kind="stable")
        c = a.strength * 2.0 * kendall_distance(orders[nm], target)
        if not normalized:
            c *= sum(r.strength * expected_crossings(r.matrix) for r, _ in schema.incident(nm))
        tot += c
    return float(tot)


# --------------------------------------------------------------------------- patterns
def _dense(matrix: object) -> np.ndarray:
    if sp.issparse(matrix):
        return np.asarray(matrix.toarray(), dtype=float)  # type: ignore[attr-defined]
    return np.nan_to_num(np.asarray(matrix, dtype=float))


def _grid_mean_abs(gx: np.ndarray, gy: np.ndarray) -> float:
    """Mean of ``|x - y|`` over all pairs of two grids."""
    gy = np.sort(gy)
    cum = np.concatenate(([0.0], np.cumsum(gy)))
    k = np.searchsorted(gy, gx, side="right")
    below = gx * k - cum[k]
    above = (cum[-1] - cum[k]) - gx * (len(gy) - k)
    return float((below + above).sum() / (len(gx) * len(gy)))


def _adjacent_coherence(a: np.ndarray) -> tuple[float, float]:
    """Mean cosine similarity of consecutive rows, and of all row pairs."""
    norms = np.linalg.norm(a, axis=1)
    ok = norms > 0
    b = a[ok] / norms[ok, None]
    if len(b) < 2:
        return 0.0, 0.0
    adj = float(np.mean(np.sum(b[:-1] * b[1:], axis=1)))
    s = b.sum(axis=0)
    n = len(b)
    allpairs = float((s @ s - n) / (n * (n - 1)))
    return adj, allpairs


def q_measure(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
    alpha: float = 0.5,
) -> float:
    """Block-diagonality of an ordered matrix (after Pigler et al. 2016, doi:10.12700/aph.13.2.2016.2.12).

    The measure combines two scores, each 0 for a random order and 1 for a
    perfect pattern:

    * *diagonal concentration* ``D = 1 - d / d_rand``, where ``d`` is the
      weighted mean distance ``|x_i - y_j|`` of the links from the diagonal
      (positions scaled to ``(k + 0.5) / n``) and ``d_rand`` is its
      expectation under random orders;
    * *neighbour coherence* ``H = (h - h_rand) / (1 - h_rand)``, where ``h`` is
      the mean cosine similarity of consecutive rows and of consecutive
      columns, and ``h_rand`` the mean over all pairs (what a random order
      gives).

    ``q = alpha * D + (1 - alpha) * H``.  Absolute weights are used.

    Parameters
    ----------
    matrix : array-like or sparse matrix
    row_order, col_order : array of int, optional
        Orders (identity when omitted).
    alpha : float, default 0.5
        Weight of the diagonal component.

    Returns
    -------
    float
        At most 1; about 0 for a random order; negative when worse than random.
    """
    a = np.abs(_dense(matrix))
    n_r, n_c = a.shape
    ro = np.arange(n_r) if row_order is None else np.asarray(row_order, int)
    co = np.arange(n_c) if col_order is None else np.asarray(col_order, int)
    a = a[ro][:, co]
    tot = a.sum()
    if tot <= 0:
        return 0.0
    gx = (np.arange(n_r) + 0.5) / n_r
    gy = (np.arange(n_c) + 0.5) / n_c
    d = float((a * np.abs(gx[:, None] - gy[None, :])).sum() / tot)
    d_rand = _grid_mean_abs(gx, gy)
    diag = 1.0 - d / d_rand if d_rand > 0 else 0.0
    hr, hr0 = _adjacent_coherence(a)
    hc, hc0 = _adjacent_coherence(a.T)
    h, h0 = 0.5 * (hr + hc), 0.5 * (hr0 + hc0)
    coh = (h - h0) / (1.0 - h0) if h0 < 1 - 1e-12 else 0.0
    return float(alpha * diag + (1.0 - alpha) * coh)


def grouping_efficacy(
    matrix: object,
    row_labels: Sequence[int] | np.ndarray,
    col_labels: Sequence[int] | np.ndarray,
    weighted: bool = False,
) -> float:
    """Grouping efficacy of a cell assignment (Kumar and Chandrasekharan 1990).

    Source: doi:10.1080/00207549008942706.

    ``GE = (e - e_out) / (e + e_void)`` with ``e`` the number of links (ones),
    ``e_out`` the exceptional links outside the diagonal blocks and ``e_void``
    the empty entries inside the blocks.  A block is the set of entries whose
    row and column carry the same cell label.

    Parameters
    ----------
    matrix : array-like or sparse matrix
        Incidence (any non-zero is a one) or weights.
    row_labels, col_labels : array of int
        Cell of every row and every column (negative means "no cell").
    weighted : bool, default False
        Count link weights instead of ones; a void then costs the mean link
        weight.

    Returns
    -------
    float
        In ``[0, 1]``; 1 for perfect blocks without voids or exceptions.
    """
    a = np.abs(_dense(matrix))
    rl = np.asarray(row_labels)
    cl = np.asarray(col_labels)
    inside = (rl[:, None] == cl[None, :]) & (rl[:, None] >= 0)
    ones = a > 0
    if weighted:
        e = float(a.sum())
        e_out = float(a[~inside].sum())
        unit = e / max(int(ones.sum()), 1)
        e_void = float((inside & ~ones).sum()) * unit
    else:
        e = float(ones.sum())
        e_out = float((ones & ~inside).sum())
        e_void = float((inside & ~ones).sum())
    den = e + e_void
    return float((e - e_out) / den) if den > 0 else 0.0


def morans_i(
    matrix: object,
    row_order: np.ndarray | None = None,
    col_order: np.ndarray | None = None,
) -> float:
    """Moran's I of the ordered matrix on its grid (rook neighbours).

    Spatial autocorrelation of the entries: high when similar values sit next
    to each other (blocks), about ``-1 / (N - 1)`` for a random arrangement.

    ``I = (N / W) * sum_{p~q} (z_p z_q) / sum_p z_p^2`` with ``z`` the entries
    minus their mean, ``p~q`` the ordered pairs of horizontally or vertically
    adjacent cells and ``W`` their number.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        The matrix to score.
    row_order, col_order : array of int, optional
        Orders of the rows and columns; identity when omitted.

    Returns
    -------
    float
        Moran's I of the reordered matrix.
    """
    a = _dense(matrix)
    n_r, n_c = a.shape
    ro = np.arange(n_r) if row_order is None else np.asarray(row_order, int)
    co = np.arange(n_c) if col_order is None else np.asarray(col_order, int)
    z = a[ro][:, co]
    z = z - z.mean()
    den = float((z**2).sum())
    w = 2 * (n_r * (n_c - 1) + (n_r - 1) * n_c)
    if den <= 0 or w == 0:
        return 0.0
    num = 2.0 * (float((z[:, :-1] * z[:, 1:]).sum()) + float((z[:-1] * z[1:]).sum()))
    return float(z.size / w * num / den)


def bandwidth(matrix: object, order: np.ndarray | None = None, kind: str = "max") -> float:
    """Bandwidth (or mean band) of a one-mode matrix in an order.

    Parameters
    ----------
    matrix : array-like or sparse, square
    order : array of int, optional
    kind : {"max", "mean"}, default "max"
        The largest ``|pos(i) - pos(j)|`` over off-diagonal links, or its
        weighted mean (a profile-like score).

    Returns
    -------
    float
        The bandwidth (``kind="max"``) or mean band (``kind="mean"``).
    """
    m = sp.coo_matrix(matrix)
    if m.shape[0] != m.shape[1]:
        raise ValueError("bandwidth needs a square (one-mode) matrix")
    o = np.arange(m.shape[0]) if order is None else np.asarray(order, int)
    p = order_to_pos(o)
    keep = (m.data != 0) & (m.row != m.col)
    if not keep.any():
        return 0.0
    dist = np.abs(p[m.row[keep]] - p[m.col[keep]]).astype(float)
    if kind == "mean":
        w = np.abs(m.data[keep])
        return float((w * dist).sum() / w.sum())
    return float(dist.max())


def anti_robinson_events(matrix: object, order: np.ndarray | None = None, similarity: bool = True) -> int:
    """Number of anti-Robinson events of a symmetric matrix in an order.

    For a similarity matrix ``S`` an event is a triple ``i < j < k`` (in the
    order) with ``S[i, k] > S[i, j]`` or ``S[i, k] > S[j, k]``: the values do
    not fall off away from the diagonal.  For a dissimilarity the inequalities
    flip.  O(n^3); intended for n of a few hundred.

    Parameters
    ----------
    matrix : array-like or sparse, square
        Symmetric similarity or dissimilarity matrix.
    order : array of int, optional
        Order of the elements; identity when omitted.
    similarity : bool, default True
        Whether ``matrix`` holds similarities (False: dissimilarities).

    Returns
    -------
    int
    """
    a = _dense(matrix)
    o = np.arange(a.shape[0]) if order is None else np.asarray(order, int)
    s = a[o][:, o] if similarity else -a[o][:, o]
    n = len(s)
    count = 0
    for j in range(1, n - 1):
        i = np.arange(j)[:, None]
        k = np.arange(j + 1, n)[None, :]
        sik = s[i, k]
        count += int(((sik > s[i, j]) | (sik > s[j, k])).sum())
    return count


def msr(matrix: object, rows: Sequence[int] | None = None, cols: Sequence[int] | None = None) -> float:
    """Mean squared residue of a (sub)matrix (Cheng and Church 2000, ISMB, PMID 10977070).

    ``H = mean((a_ij - a_iJ - a_Ij + a_IJ)^2)`` with row, column and overall
    means of the submatrix; 0 for a perfectly additive (coherent) cell.

    Parameters
    ----------
    matrix : array-like or sparse
    rows, cols : sequence of int, optional
        The cell; the whole matrix when omitted.

    Returns
    -------
    float
        The mean squared residue ``H``.
    """
    a = _dense(matrix)
    if rows is not None:
        a = a[np.asarray(rows, int)]
    if cols is not None:
        a = a[:, np.asarray(cols, int)]
    if a.size == 0:
        return 0.0
    res = a - a.mean(axis=1, keepdims=True) - a.mean(axis=0, keepdims=True) + a.mean()
    return float((res**2).mean())


# --------------------------------------------------------------------------- order distances
def kendall_distance(order1: np.ndarray, order2: np.ndarray, undirected: bool = False) -> float:
    """Normalised Kendall distance of two orders of the same elements.

    The share of element pairs that the two orders put in opposite order: 0
    for equal orders, 1 for reversed ones.

    Parameters
    ----------
    order1, order2 : array of int
        Orders (element indices first to last).
    undirected : bool, default False
        Treat an order and its reverse as equal (seriation has no
        direction): returns ``min(d, 1 - d)``.

    Returns
    -------
    float
        The distance, in ``[0, 1]`` (``[0, 0.5]`` when ``undirected``).

    Examples
    --------
    >>> kendall_distance(np.array([0, 1, 2]), np.array([2, 1, 0]))
    1.0
    """
    o1 = np.asarray(order1, int)
    o2 = np.asarray(order2, int)
    n = len(o1)
    if len(o2) != n:
        raise ValueError("orders differ in length")
    if n < 2:
        return 0.0
    p2 = order_to_pos(o2)
    d = weighted_inversions(p2[o1]) / (n * (n - 1) / 2)
    return float(min(d, 1.0 - d)) if undirected else float(d)


def stability(orders_list: Sequence[object], undirected: bool = False) -> float | dict[str, float]:
    """Agreement of several orders: one minus their mean pairwise Kendall distance.

    Parameters
    ----------
    orders_list : list of arrays, or list of dicts of str to arrays
        Orders from restarts, resamples or periods.  With dicts the result
        is given per set.
    undirected : bool, default False
        Ignore the direction of the orders.

    Returns
    -------
    float or dict of str to float
        1 when all orders agree.
    """
    items: list = list(orders_list)
    if items and isinstance(items[0], Mapping):
        if len(items) < 2:
            return {k: 1.0 for k in items[0]}
        return {k: _stability_one([o[k] for o in items], undirected) for k in items[0]}
    return _stability_one(items, undirected)


def _stability_one(orders: list, undirected: bool) -> float:
    if len(orders) < 2:
        return 1.0
    d = [kendall_distance(a, b, undirected) for a, b in combinations(orders, 2)]
    return float(1.0 - np.mean(d))
