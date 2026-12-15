"""Ordering a single table: classical seriation and one-table crossing minimisation.

One two-mode table (rows and columns are different sets) or one one-mode table
(rows and columns are the same set and share one order) is reordered so that
its structure shows.  The methods fall into three families, and they optimise
different things:

* **Crossing minimisation** (``barycenter``, ``median``, ``greedy_insertion``,
  ``adjacent``, ``sifting``, ``exact``, ``anneal``) draws the table as a
  two-layer graph and reduces the weighted number of crossing links (the
  objective of the whole package, :func:`cocross.metrics.crossings`).
* **Spectral and correspondence methods** (``spectral``, ``ra``) relax the
  order to real coordinates: the Fiedler vector of a similarity graph
  (Atkins, Boman and Hendrickson 1998) or the first axis of correspondence
  analysis (reciprocal averaging, Hill 1973), and sort them.
* **Neighbour-similarity methods** (``roc``, ``bea``, ``olo``) put similar rows
  next to similar rows and similar columns next to similar columns: rank
  order clustering of the binary table (King 1980), the bond energy algorithm
  (McCormick, Schweitzer and White 1972) and optimal leaf ordering of a
  dendrogram (Bar-Joseph, Gifford and Jaakkola 2001).  They order the two
  sides separately, so they find blocks but not necessarily the alignment of
  the row blocks with the column blocks.

:func:`seriate` runs one method and returns a :class:`SeriationResult` (orders,
crossings, crossing ratio, time, history); :func:`one_sided` orders one side
against a fixed order of the other; :func:`compare` runs several methods on the
same table and returns a table of crossings, crossing ratio, bond energy,
Moran's I and time.  :data:`METHODS` lists the method names with a one-line
description.

Signed tables: the crossings are counted with the mirror rule of
:func:`cocross.metrics.crossings` when ``signed`` is true.  ``barycenter``,
``median``, ``adjacent`` and ``sifting`` follow the mirror rule;
``identity``, ``random``, ``degree``, ``spectral``, ``ra``, ``roc``, ``bea`` and
``olo`` order the absolute values; ``greedy_insertion``, ``exact`` and
``anneal`` refuse negative links when ``signed`` is true (their pairwise cost is
not defined for a mirrored free layer).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from itertools import permutations
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from ._orders import order_to_pos, rank_sort, scaled_positions
from .metrics import bond_energy, crossing_ratio, crossings, morans_i

__all__ = ["METHODS", "SeriationResult", "seriate", "one_sided", "compare"]

METHODS: dict[str, str] = {
    "identity": "keep the input order",
    "random": "a uniformly random permutation, the baseline every method must beat",
    "degree": "sort rows and columns by weighted degree, heaviest first",
    "barycenter": "alternate weighted barycentres of the other side, multi-start",
    "median": "alternate weighted medians of the other side (Eades and Wormald 1994)",
    "greedy_insertion": "insert elements one by one where they add the fewest crossings, alternating sides",
    "adjacent": "barycentre start, then swap neighbours while the crossings fall",
    "sifting": "barycentre start, then move every element to its best slot (Matuszewski et al. 1999)",
    "exact": "exact one-sided linear-ordering steps; the global optimum on tiny tables",
    "spectral": "Fiedler vectors of the row and column similarity graphs (Atkins et al. 1998)",
    "ra": "reciprocal averaging, the first correspondence-analysis axis (Hill 1973)",
    "roc": "rank order clustering of the binarised table (King 1980)",
    "bea": "bond energy algorithm, greedy placement maximising neighbour products (McCormick et al. 1972)",
    "olo": "average-linkage dendrograms with optimal leaf ordering (Bar-Joseph et al. 2001)",
    "anneal": "simulated annealing on the weighted crossings with swaps and insertions",
}

# methods whose result does not depend on the random state
_DETERMINISTIC = ("identity", "degree", "spectral", "ra", "roc", "olo")
_ONE_SIDED = (
    "identity",
    "random",
    "degree",
    "barycenter",
    "median",
    "greedy_insertion",
    "adjacent",
    "sifting",
    "exact",
    "anneal",
)
_TOL = 1e-9


def _better(new: float, old: float) -> bool:
    """``new`` is smaller than ``old`` by more than a relative tolerance."""
    if not np.isfinite(old):
        return bool(np.isfinite(new) or new < old)
    return bool(new < old - _TOL * max(1.0, abs(old)))


# --------------------------------------------------------------------------- result
@dataclass
class SeriationResult:
    """Orders of one table found by :func:`seriate`.

    Attributes
    ----------
    row_order, col_order : ndarray of int
        Element indices first to last; equal for a one-mode table.
    crossings : float
        Weighted crossings of the input table in these orders (product rule,
        absolute weights, mirror rule when the table is signed).  The
        ``weighting`` option changes what a method sees, never this count, so
        results with different weightings compare.
    crossing_ratio : float
        ``crossings`` over their expectation under random orders.
    method : str
        Name of the method.
    time : float
        Seconds spent ordering (the final counts excluded).
    history : list of float
        Objective per iteration where the method iterates: crossings of the
        weighted table per sweep (``barycenter``, ``median``,
        ``greedy_insertion``, ``roc``, ``exact``), per phase (``anneal``) or
        before and after the local search (``adjacent``, ``sifting``); empty
        otherwise.
    one_mode : bool
        Whether rows and columns share one order.
    info : dict
        Method details, e.g. ``"optimal"`` for ``exact``, ``"bond_energy"``
        for ``bea``, ``"start_crossings"`` for ``anneal``.
    row_labels, col_labels : list of str or None
        Labels in the found order when the input was a labelled table
        (pandas DataFrame).
    """

    row_order: np.ndarray
    col_order: np.ndarray
    crossings: float
    crossing_ratio: float
    method: str
    time: float
    history: list[float] = field(default_factory=list)
    one_mode: bool = False
    info: dict[str, Any] = field(default_factory=dict)
    row_labels: list[str] | None = None
    col_labels: list[str] | None = None

    def apply(self, matrix: Any) -> Any:
        """Return ``matrix`` with its rows and columns in the found orders.

        Parameters
        ----------
        matrix : array-like, sparse matrix or pandas.DataFrame
            A table of the same shape (the input or a related one).

        Returns
        -------
        Same kind as the input.
        """
        if hasattr(matrix, "iloc"):
            return matrix.iloc[self.row_order, self.col_order]
        if sp.issparse(matrix):
            return sp.csr_matrix(matrix)[self.row_order][:, self.col_order]
        return np.asarray(matrix)[np.ix_(self.row_order, self.col_order)]

    def __repr__(self) -> str:
        shape = (len(self.row_order), len(self.col_order))
        return (
            f"SeriationResult(method={self.method!r}, shape={shape}, crossings={self.crossings:.6g}, "
            f"crossing_ratio={self.crossing_ratio:.4f}, time={self.time:.3g}s)"
        )


# --------------------------------------------------------------------------- the working table
class _Table:
    """The (weighted) matrix a method sees, with cached derived matrices."""

    def __init__(self, a: sp.csr_matrix, signed: bool, one_mode: bool) -> None:
        self.a = a
        self.signed = signed
        self.one_mode = one_mode
        self.n_r, self.n_c = a.shape
        absm = abs(a).tocsr()
        absm.eliminate_zeros()
        self.abs = absm
        if signed:
            pos, neg = a.copy(), a.copy()
            pos.data = np.clip(pos.data, 0, None)
            neg.data = np.clip(-neg.data, 0, None)
            pos.eliminate_zeros()
            neg.eliminate_zeros()
            self.pos, self.neg = pos.tocsr(), neg.tocsr()
        else:
            self.pos, self.neg = absm, None
        self._dense: np.ndarray | None = None

    @property
    def dense_abs(self) -> np.ndarray:
        if self._dense is None:
            self._dense = np.asarray(self.abs.toarray(), dtype=float)
        return self._dense

    def cost(self, ro: np.ndarray, co: np.ndarray) -> float:
        return crossings(self.a, ro, ro if self.one_mode else co, signed=self.signed)

    def unsigned_only(self, method: str) -> None:
        if self.signed and self.neg is not None and self.neg.nnz:
            raise ValueError(
                f"method {method!r} is not available for signed tables with negative links; "
                "use 'barycenter', 'median', 'adjacent' or 'sifting'"
            )


class _Pull:
    """Barycentre and median updates of one side against the positions of the other."""

    def __init__(self, pos: sp.csr_matrix, neg: sp.csr_matrix | None) -> None:
        self.pos = sp.csr_matrix(pos)
        self.neg = None if neg is None or neg.nnz == 0 else sp.csr_matrix(neg)
        den = np.asarray(self.pos.sum(axis=1)).ravel()
        if self.neg is not None:
            den = den + np.asarray(self.neg.sum(axis=1)).ravel()
        self.den = den
        self.n = self.pos.shape[0]
        parts = [self.pos.tocoo()] + ([] if self.neg is None else [self.neg.tocoo()])
        self.row = np.concatenate([p.row for p in parts])
        self.col = np.concatenate([p.col for p in parts])
        self.w = np.concatenate([p.data for p in parts])
        self.flip = np.concatenate([np.full(p.nnz, k == 1) for k, p in enumerate(parts)])

    def barycenter(self, x: np.ndarray, cur: np.ndarray) -> np.ndarray:
        num = self.pos @ x
        if self.neg is not None:
            num = num + self.neg @ (1.0 - x)
        with np.errstate(invalid="ignore", divide="ignore"):
            bary = np.where(self.den > 0, num / np.where(self.den > 0, self.den, 1.0), cur)
        # round away floating-point noise so that equal barycentres keep the current order
        return rank_sort(np.round(bary, 12), cur)

    def median(self, x: np.ndarray, cur: np.ndarray) -> np.ndarray:
        med = cur.copy()
        if len(self.w):
            v = x[self.col]
            v = np.where(self.flip, 1.0 - v, v)
            o = np.lexsort((v, self.row))
            r, v, w = self.row[o], v[o], self.w[o]
            cw = np.cumsum(w)
            tot = np.bincount(r, weights=w, minlength=self.n)
            before = np.concatenate(([0.0], np.cumsum(tot)))[: self.n]
            has = tot > 0
            idx = np.searchsorted(cw, before[has] + 0.5 * tot[has] - 1e-12 * tot[has])
            med[has] = v[np.minimum(idx, len(v) - 1)]
        return rank_sort(np.round(med, 12), cur)


def _pulls(t: _Table) -> tuple[_Pull, _Pull]:
    """Pulls on the rows and on the columns (one-mode: one pull for both)."""
    neg = t.neg
    if t.one_mode:
        both = _Pull(t.pos + t.pos.T, None if neg is None else neg + neg.T)
        return both, both
    rows = _Pull(t.pos, neg)
    cols = _Pull(t.pos.T.tocsr(), None if neg is None else neg.T.tocsr())
    return rows, cols


# --------------------------------------------------------------------------- shared helpers
def _degree_order(t: _Table) -> tuple[np.ndarray, np.ndarray]:
    dr = np.asarray(t.abs.sum(axis=1)).ravel()
    dc = np.asarray(t.abs.sum(axis=0)).ravel()
    if t.one_mode:
        o = np.argsort(-(dr + dc), kind="stable")
        return o, o
    return np.argsort(-dr, kind="stable"), np.argsort(-dc, kind="stable")


def _pair_schema(t: _Table) -> Any:
    from .schema import Schema

    s = Schema()
    if t.one_mode:
        s.add_relation("rows", "rows", t.a, name="table", signed=t.signed)
    else:
        s.add_relation("rows", "cols", t.a, name="table", signed=t.signed)
    return s


def _random_start(t: _Table, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    ro = rng.permutation(t.n_r)
    return ro, (ro if t.one_mode else rng.permutation(t.n_c))


def _start(t: _Table, init: Any, rng: np.random.Generator, **kw: Any) -> tuple[np.ndarray, np.ndarray]:
    """Start orders: a named start, another method's result, or explicit orders."""
    if isinstance(init, (tuple, list)) and len(init) == 2 and not isinstance(init[0], str):
        ro = np.asarray(init[0], int)
        co = ro if t.one_mode else np.asarray(init[1], int)
        if len(ro) != t.n_r or len(co) != t.n_c:
            raise ValueError("init orders do not match the table shape")
        return ro, co
    if init == "identity":
        return np.arange(t.n_r), np.arange(t.n_c)
    if init == "random":
        return _random_start(t, rng)
    if init == "degree":
        return _degree_order(t)
    if init == "spectral":
        from .order import spectral_orders

        o = spectral_orders(_pair_schema(t), seed=int(rng.integers(1 << 31)))
        return (o["rows"], o["rows"]) if t.one_mode else (o["rows"], o["cols"])
    if init == "atkins":
        ro, co, _, _ = _m_spectral(t, rng)
        return ro, co
    if isinstance(init, str) and init in _DISPATCH and init not in ("adjacent", "sifting", "anneal"):
        ro, co, _, _ = _DISPATCH[init](t, rng, **kw)
        return ro, co
    raise ValueError(f"unknown init {init!r}")


def _orient_columns(a: sp.csr_matrix, ro: np.ndarray, co: np.ndarray, signed: bool = False) -> np.ndarray:
    """Reverse the column order when that gives fewer crossings."""
    if len(co) < 2:
        return co
    rev = co[::-1].copy()
    if crossings(a, ro, rev, signed=signed) < crossings(a, ro, co, signed=signed) - _TOL:
        return rev
    return co


def _components_two_mode(
    absm: sp.csr_matrix,
) -> tuple[list[tuple[np.ndarray, np.ndarray]], np.ndarray, np.ndarray]:
    """Connected components of the bipartite graph, largest first; isolated rows and columns."""
    from scipy.sparse.csgraph import connected_components

    n_r, n_c = absm.shape
    b = sp.bmat([[None, absm], [absm.T, None]], format="csr")
    _, lab = connected_components(b, directed=False)
    deg = np.asarray((b != 0).sum(axis=1)).ravel()
    comps = []
    for c in np.unique(lab):
        members = np.flatnonzero(lab == c)
        if len(members) == 1 and deg[members[0]] == 0:
            continue
        rows = members[members < n_r]
        cols = members[members >= n_r] - n_r
        comps.append((rows, cols))
    comps.sort(key=lambda rc: -(len(rc[0]) + len(rc[1])))
    iso_r = np.flatnonzero(deg[:n_r] == 0)
    iso_c = np.flatnonzero(deg[n_r:] == 0)
    return comps, iso_r, iso_c


def _components_one_mode(sym: sp.csr_matrix) -> tuple[list[np.ndarray], np.ndarray]:
    from scipy.sparse.csgraph import connected_components

    s = sp.csr_matrix(sym - sp.diags(sym.diagonal()))
    s.eliminate_zeros()
    _, lab = connected_components(s, directed=False)
    deg = np.asarray((s != 0).sum(axis=1)).ravel()
    comps = []
    for c in np.unique(lab):
        members = np.flatnonzero(lab == c)
        if len(members) == 1 and deg[members[0]] == 0:
            continue
        comps.append(members)
    comps.sort(key=lambda m: -len(m))
    return comps, np.flatnonzero(deg == 0)


def _fiedler_vector(s: Any) -> np.ndarray:
    """Fiedler vector of the (unnormalised) Laplacian ``D - S`` of a connected graph."""
    n = s.shape[0]
    if n <= 2:
        return np.arange(n, dtype=float)
    if n <= 2000:
        d = np.asarray(s.toarray() if sp.issparse(s) else s, dtype=float).copy()
        np.fill_diagonal(d, 0.0)
        lap = np.diag(d.sum(axis=1)) - d
        _, vec = np.linalg.eigh(lap)
        return np.asarray(vec[:, 1])
    import scipy.sparse.linalg as spla

    m = sp.csr_matrix(s, dtype=float)
    m = sp.csr_matrix(m - sp.diags(m.diagonal()))
    deg = np.asarray(m.sum(axis=1)).ravel()
    lap = sp.diags(deg) - m
    bound = 2.0 * float(deg.max()) + 1.0
    shifted = sp.identity(n) * bound - lap
    v0 = np.random.default_rng(0).standard_normal(n)
    w, vec = spla.eigsh(shifted, k=2, which="LA", v0=v0, tol=1e-8, maxiter=10000)
    return np.asarray(vec[:, np.argsort(w)[0]])


def _spectral_sort(s: Any, score: np.ndarray | None = None) -> np.ndarray:
    """Spectral order of a similarity graph with ties resolved recursively.

    The vertices are sorted by the Fiedler vector; a run of equal entries
    (relative tolerance 1e-8) is ordered by the same procedure on its own
    similarity block, as Atkins, Boman and Hendrickson (1998) do, and turned
    so that the members most similar to the vertices before the run come
    first.  A disconnected graph is split into components, ordered by
    ``score`` (largest first) or by size.  Graphs with more than 2000
    vertices are sorted by the Fiedler vector only.
    """
    from scipy.sparse.csgraph import connected_components

    n = s.shape[0]
    if n <= 2:
        return np.arange(n) if score is None or n < 2 or score[0] >= score[1] else np.arange(n)[::-1]
    if n > 2000:
        return np.argsort(_fiedler_vector(s), kind="stable")
    d = np.asarray(s.toarray() if sp.issparse(s) else s, dtype=float).copy()
    np.fill_diagonal(d, 0.0)
    n_comp, lab = connected_components(sp.csr_matrix(d), directed=False)
    if n_comp > 1:
        comps = [np.flatnonzero(lab == c) for c in range(n_comp)]
        key = [-(float(score[c].mean()) if score is not None else len(c)) for c in comps]
        parts = []
        for k in np.argsort(key, kind="stable"):
            c = comps[k]
            parts.append(c[_spectral_sort(d[np.ix_(c, c)], None if score is None else score[c])])
        return np.concatenate(parts)
    f = _fiedler_vector(d)
    f = f / max(float(np.abs(f).max()), 1e-300)
    order = np.argsort(f, kind="stable")
    groups = np.split(order, np.flatnonzero(np.diff(f[order]) > 1e-8) + 1)
    if len(groups) == 1:  # no information left (e.g. equal similarities everywhere)
        return order if score is None else np.argsort(-score, kind="stable")
    out = []
    for k, g in enumerate(groups):
        if len(g) >= 2:
            before = np.concatenate(groups[:k]) if k else np.array([], dtype=int)
            after = np.concatenate(groups[k + 1 :]) if k + 1 < len(groups) else np.array([], dtype=int)
            pull = d[np.ix_(g, before)].sum(axis=1) - d[np.ix_(g, after)].sum(axis=1)
            if score is not None:
                pull = pull + 1e-9 * score[g]
            perm = _spectral_sort(d[np.ix_(g, g)], pull)
            pos = np.arange(len(g))
            if float(pos @ pull[perm]) > float(pos[::-1] @ pull[perm]):
                perm = perm[::-1]  # members pulled towards the earlier runs go first
            g = g[perm]
        out.append(g)
    return np.concatenate(out)


def _by_components(
    t: _Table,
    solve_two: Callable[[sp.csr_matrix], tuple[np.ndarray, np.ndarray]],
    solve_one: Callable[[sp.csr_matrix], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    """Order every connected component on its own and lay the components side by side.

    Components are placed in the same sequence on both sides (largest
    first), so links of different components never cross; isolated elements
    go last.
    """
    if t.one_mode:
        sym = (t.abs + t.abs.T).tocsr()
        comps, iso = _components_one_mode(sym)
        parts = [m[solve_one(sym[m][:, m])] for m in comps]
        o = np.concatenate(parts + [iso]).astype(int) if parts else np.arange(t.n_r)
        return o, o
    comps2, iso_r, iso_c = _components_two_mode(t.abs)
    rparts, cparts = [], []
    for rows, cols in comps2:
        rl, cl = solve_two(t.abs[rows][:, cols])
        rparts.append(rows[rl])
        cparts.append(cols[cl])
    ro = np.concatenate(rparts + [iso_r]).astype(int)
    co = np.concatenate(cparts + [iso_c]).astype(int)
    return ro, co


# --------------------------------------------------------------------------- linear ordering helpers
def _popcount(n: int) -> np.ndarray:
    m = np.arange(1 << n)
    pc = np.zeros(1 << n, dtype=np.int64)
    for b in range(n):
        pc += (m >> b) & 1
    return pc


def _lop_dp(cost: np.ndarray) -> tuple[np.ndarray, float]:
    """Exact linear ordering by dynamic programming over subsets (n <= 16)."""
    c = np.asarray(cost, float)
    n = len(c)
    if n < 2:
        return np.arange(n), 0.0
    size = 1 << n
    g = np.zeros((size, n))  # g[S, v] = sum_{u in S} c[u, v]
    for b in range(n):
        g[1 << b : 1 << (b + 1)] = g[: 1 << b] + c[b]
    f = np.full(size, np.inf)
    f[0] = 0.0
    last = np.zeros(size, dtype=np.int64)
    pc = _popcount(n)
    masks_all = np.arange(size)
    for k in range(1, n + 1):
        masks = masks_all[pc == k]
        best = np.full(len(masks), np.inf)
        arg = np.zeros(len(masks), dtype=np.int64)
        for v in range(n):
            has = ((masks >> v) & 1).astype(bool)
            prev = masks[has] ^ (1 << v)
            cand = f[prev] + g[prev, v]
            idx = np.flatnonzero(has)
            better = cand < best[idx]
            best[idx[better]] = cand[better]
            arg[idx[better]] = v
        f[masks] = best
        last[masks] = arg
    order = []
    mask = size - 1
    while mask:
        v = int(last[mask])
        order.append(v)
        mask ^= 1 << v
    return np.asarray(order[::-1], dtype=int), float(f[size - 1])


def _solve_lop(cost: np.ndarray, time_limit: float | None) -> tuple[np.ndarray, float, bool]:
    if len(cost) <= 14:
        o, v = _lop_dp(cost)
        return o, v, True
    from .exact import solve_lop

    return solve_lop(cost, time_limit)


def _slot_costs(rest: np.ndarray, u: int, cost: np.ndarray) -> np.ndarray:
    """Cost of the pairs of ``u`` with the placed elements, for every insertion slot."""
    before = np.concatenate(([0.0], np.cumsum(cost[rest, u])))
    after = np.concatenate((np.cumsum(cost[u, rest][::-1])[::-1], [0.0]))
    return before + after


def _greedy_insert(cost: np.ndarray, sequence: np.ndarray) -> np.ndarray:
    order: list[int] = []
    for u in sequence:
        if order:
            f = _slot_costs(np.asarray(order, int), int(u), cost)
            order.insert(int(np.argmin(f)), int(u))
        else:
            order.append(int(u))
    return np.asarray(order, int)


def _free_cost(t: _Table, fixed: np.ndarray, side: str) -> np.ndarray:
    """Pairwise crossing matrix of the free side (one-mode: rows and columns together)."""
    from .exact import crossing_matrix

    if t.one_mode:
        return crossing_matrix(t.abs, fixed, "row") + crossing_matrix(t.abs, fixed, "col")
    return crossing_matrix(t.a if t.signed else t.abs, fixed, side, t.signed and side == "row")


# --------------------------------------------------------------------------- methods
_MethodOut = tuple[np.ndarray, np.ndarray, list[float], dict[str, Any]]


def _m_identity(t: _Table, rng: np.random.Generator, **_: Any) -> _MethodOut:
    return np.arange(t.n_r), np.arange(t.n_c), [], {}


def _m_random(t: _Table, rng: np.random.Generator, **_: Any) -> _MethodOut:
    ro, co = _random_start(t, rng)
    return ro, co, [], {}


def _m_degree(t: _Table, rng: np.random.Generator, **_: Any) -> _MethodOut:
    ro, co = _degree_order(t)
    return ro, co, [], {}


def _sweeps(
    t: _Table,
    ro: np.ndarray,
    co: np.ndarray,
    use_median: bool,
    max_iter: int,
    patience: int,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    rows, cols = _pulls(t)
    best_r, best_c = ro.copy(), co.copy()
    best = t.cost(ro, co)
    hist = [best]
    stall = 0
    for _ in range(max_iter):
        old_r, old_c = ro, co
        if t.one_mode:
            x = scaled_positions(ro)
            ro = rows.median(x, x) if use_median else rows.barycenter(x, x)
            co = ro
        else:
            xc, xr = scaled_positions(co), scaled_positions(ro)
            ro = rows.median(xc, xr) if use_median else rows.barycenter(xc, xr)
            xr = scaled_positions(ro)
            co = cols.median(xr, xc) if use_median else cols.barycenter(xr, xc)
        c = t.cost(ro, co)
        hist.append(c)
        if _better(c, best):
            best, best_r, best_c, stall = c, ro.copy(), co.copy(), 0
        else:
            stall += 1
        if stall >= patience or (np.array_equal(ro, old_r) and np.array_equal(co, old_c)):
            break
    return best_r, best_c, hist


def _m_sweep(
    t: _Table,
    rng: np.random.Generator,
    use_median: bool,
    n_init: int = 8,
    max_iter: int = 50,
    init: Any = "spectral",
    patience: int = 3,
) -> _MethodOut:
    best: tuple[np.ndarray, np.ndarray, list[float]] | None = None
    best_cost = np.inf
    for run in range(max(int(n_init), 1)):
        ro, co = _start(t, init, rng) if run == 0 else _random_start(t, rng)
        r, c, hist = _sweeps(t, ro, co, use_median, max(int(max_iter), 1), patience)
        cost = min(hist)
        if _better(cost, best_cost):
            best, best_cost = (r, c, hist), cost
    assert best is not None
    return best[0], best[1], best[2], {"start": init if isinstance(init, str) else "given"}


def _m_barycenter(t: _Table, rng: np.random.Generator, **kw: Any) -> _MethodOut:
    """Alternating weighted barycentre (see :func:`seriate`)."""
    return _m_sweep(t, rng, False, **kw)


def _m_median(t: _Table, rng: np.random.Generator, **kw: Any) -> _MethodOut:
    """Alternating weighted median (see :func:`seriate`)."""
    return _m_sweep(t, rng, True, **kw)


def _m_greedy(
    t: _Table,
    rng: np.random.Generator,
    n_init: int = 8,
    max_iter: int = 50,
    init: Any = "degree",
    patience: int = 2,
) -> _MethodOut:
    t.unsigned_only("greedy_insertion")
    seq_r, seq_c = _degree_order(t)
    best: tuple[np.ndarray, np.ndarray, list[float]] | None = None
    best_cost = np.inf
    for run in range(max(int(n_init), 1)):
        if run == 0:
            ro, co = _start(t, init, rng)
            sr, sc = seq_r, seq_c
        else:
            ro, co = _random_start(t, rng)
            sr, sc = rng.permutation(t.n_r), rng.permutation(t.n_c)
        run_best, br, bc = t.cost(ro, co), ro.copy(), co.copy()
        hist = [run_best]
        stall = 0
        for _ in range(max(int(max_iter), 1)):
            if t.one_mode:
                ro = _greedy_insert(_free_cost(t, ro, "row"), sr)
                co = ro
            else:
                ro = _greedy_insert(_free_cost(t, co, "row"), sr)
                co = _greedy_insert(_free_cost(t, ro, "col"), sc)
            c = t.cost(ro, co)
            hist.append(c)
            if _better(c, run_best):
                run_best, br, bc, stall = c, ro.copy(), co.copy(), 0
            else:
                stall += 1
                if stall >= patience:
                    break
        if _better(run_best, best_cost):
            best, best_cost = (br, bc, hist), run_best
    assert best is not None
    return best[0], best[1], best[2], {}


def _m_local(
    t: _Table,
    rng: np.random.Generator,
    how: str,
    n_init: int = 8,
    max_iter: int = 50,
    init: Any = "barycenter",
    max_rounds: int = 10,
    budget: int = 20000,
) -> _MethodOut:
    from .refine import refine_orders

    if isinstance(init, str) and init in ("barycenter", "median"):
        ro, co, _, _ = _DISPATCH[init](t, rng, n_init=n_init, max_iter=max_iter)
    else:
        ro, co = _start(t, init, rng)
    before = t.cost(ro, co)
    s = _pair_schema(t)
    orders = {"rows": ro} if t.one_mode else {"rows": ro, "cols": co}
    out = refine_orders(s, orders, method=how, normalized=False, max_rounds=max_rounds, budget=budget)
    ro = out["rows"]
    co = ro if t.one_mode else out["cols"]
    after = t.cost(ro, co)
    if after > before + _TOL * max(1.0, before):  # pragma: no cover - refine never worsens
        ro, co, after = orders["rows"], orders.get("cols", orders["rows"]), before
    return ro, co, [before, after], {"start_crossings": before}


def _m_adjacent(t: _Table, rng: np.random.Generator, **kw: Any) -> _MethodOut:
    return _m_local(t, rng, "adjacent", **kw)


def _m_sifting(t: _Table, rng: np.random.Generator, **kw: Any) -> _MethodOut:
    return _m_local(t, rng, "sifting", **kw)


def _exact_one_mode(t: _Table, max_brute: int) -> _MethodOut:
    n = t.n_r
    if n > max_brute:
        raise ValueError(f"exact one-mode ordering is brute force and limited to {max_brute} elements")
    coo = t.abs.tocoo()
    r, c, w = coo.row, coo.col, coo.data
    if n < 2 or len(w) < 2:
        return np.arange(n), np.arange(n), [], {"optimal": True}
    e, f = np.triu_indices(len(w), 1)
    pw = w[e] * w[f]
    perms = np.array([p for p in permutations(range(n)) if p[0] < p[-1]], dtype=int)
    best_v, best_p = np.inf, perms[0]
    for start in range(0, len(perms), 2000):
        block = perms[start : start + 2000]
        pos = np.empty_like(block)
        pos[np.arange(len(block))[:, None], block] = np.arange(n)
        cross = (pos[:, r[e]] - pos[:, r[f]]) * (pos[:, c[e]] - pos[:, c[f]]) < 0
        vals = cross @ pw
        k = int(np.argmin(vals))
        if vals[k] < best_v - _TOL:
            best_v, best_p = float(vals[k]), block[k]
    return best_p, best_p, [best_v], {"optimal": True, "searched": int(len(perms))}


def _exact_two_sided_brute(
    a: np.ndarray, start: tuple[np.ndarray, np.ndarray], time_limit: float | None
) -> tuple[np.ndarray, np.ndarray, float, bool, int]:
    """Global optimum for a table whose rows are the small side (k <= 8).

    Every permutation of the rows (one of each reversed pair) gets the lower
    bound ``sum_{u<v} min(C_uv, C_vu)`` of the best column order; the
    columns are solved exactly only for the permutations whose bound beats
    the best value found so far.
    """
    k, n = a.shape
    ro, co = start
    from .exact import crossing_matrix, order_cost

    best = order_cost(co, crossing_matrix(a, ro, "col"))
    if k < 2:
        return np.arange(k), co, best, True, 0
    perms = np.array([p for p in permutations(range(k)) if p[0] < p[-1]], dtype=int)
    lbs = np.empty(len(perms))
    iu = np.triu_indices(n, 1)
    for s0 in range(0, len(perms), 1024):
        block = perms[s0 : s0 + 1024]
        pos = np.empty_like(block)
        pos[np.arange(len(block))[:, None], block] = np.arange(k)
        g = (pos[:, :, None] > pos[:, None, :]).astype(float)
        cmat = np.einsum("au,pab,bv->puv", a, g, a, optimize=True)
        lbs[s0 : s0 + len(block)] = np.minimum(cmat, cmat.transpose(0, 2, 1))[:, iu[0], iu[1]].sum(axis=1)
    optimal = True
    solved = 0
    for idx in np.argsort(lbs, kind="stable"):
        if lbs[idx] >= best - _TOL * max(1.0, best):
            break
        p = perms[idx]
        cost = crossing_matrix(a, p, "col")
        o, v, ok = _solve_lop(cost, time_limit)
        solved += 1
        optimal = optimal and ok
        if _better(v, best):
            best, ro, co = v, p.copy(), o
    return ro, co, float(best), optimal, solved


def _m_exact(
    t: _Table,
    rng: np.random.Generator,
    n_init: int = 8,
    max_iter: int = 50,
    max_brute: int = 8,
    max_partner: int = 24,
    max_size: int = 60,
    time_limit: float | None = 60.0,
) -> _MethodOut:
    from .exact import crossing_matrix

    t.unsigned_only("exact")
    if t.one_mode:
        return _exact_one_mode(t, max_brute)
    small, big = min(t.n_r, t.n_c), max(t.n_r, t.n_c)
    if big > max_size:
        raise ValueError(
            f"exact needs both sides to have at most {max_size} elements (got {t.n_r} x {t.n_c}); "
            "use 'sifting' or 'anneal' for larger tables"
        )
    a = t.dense_abs
    ro, co, _, _ = _m_sweep(t, rng, False, n_init=n_init, max_iter=max_iter)
    best = t.cost(ro, co)
    hist = [best]
    optimal = True
    # alternate exact one-sided steps: never worse than the current orders
    for _ in range(max(int(max_iter), 1)):
        new_r, _, ok1 = _solve_lop(crossing_matrix(a, co, "row"), time_limit)
        new_c, _, ok2 = _solve_lop(crossing_matrix(a, new_r, "col"), time_limit)
        optimal = optimal and ok1 and ok2
        c = t.cost(new_r, new_c)
        hist.append(c)
        if _better(c, best):
            best, ro, co = c, new_r, new_c
        else:
            break
    info: dict[str, Any] = {"optimal": False, "mode": "alternating"}
    if small <= max_brute and big <= max_partner:
        if t.n_r <= t.n_c:
            r2, c2, v, ok, solved = _exact_two_sided_brute(a, (ro, co), time_limit)
        else:
            c2, r2, v, ok, solved = _exact_two_sided_brute(a.T, (co, ro), time_limit)
        ro, co = r2, c2
        hist.append(v)
        info = {"optimal": bool(ok), "mode": "global", "lops_solved": solved}
    else:
        # every one-sided step was solved to optimality (a local optimum of the alternation)
        info["one_sided_optimal"] = bool(optimal)
    return ro, co, hist, info


def _m_spectral(t: _Table, rng: np.random.Generator, **_: Any) -> _MethodOut:
    def two(sub: sp.csr_matrix) -> tuple[np.ndarray, np.ndarray]:
        rl = _spectral_sort(sub @ sub.T)
        cl = _spectral_sort(sub.T @ sub)
        return rl, _orient_columns(sub, rl, cl)

    def one(sym: sp.csr_matrix) -> np.ndarray:
        return _spectral_sort(sym)

    ro, co = _by_components(t, two, one)
    return ro, co, [], {}


def _ca_scores(sub: sp.csr_matrix) -> tuple[np.ndarray, np.ndarray]:
    """First correspondence-analysis axis of a connected non-negative table."""
    n_r, n_c = sub.shape
    if min(n_r, n_c) < 2:
        return np.zeros(n_r), np.zeros(n_c)
    p = sub / sub.sum()
    r = np.asarray(p.sum(axis=1)).ravel()
    c = np.asarray(p.sum(axis=0)).ravel()
    s0 = sp.diags(1.0 / np.sqrt(r)) @ sp.csr_matrix(p) @ sp.diags(1.0 / np.sqrt(c))
    if min(n_r, n_c) <= 2000:
        u, _, vt = np.linalg.svd(s0.toarray(), full_matrices=False)
        x, y = u[:, 1], vt[1]
    else:
        import scipy.sparse.linalg as spla

        u, sv, vt = spla.svds(s0, k=2, random_state=0)
        k = int(np.argsort(sv)[0])
        x, y = u[:, k], vt[k]
    return x / np.sqrt(r), y / np.sqrt(c)


def _m_ra(t: _Table, rng: np.random.Generator, **_: Any) -> _MethodOut:
    def two(sub: sp.csr_matrix) -> tuple[np.ndarray, np.ndarray]:
        x, y = _ca_scores(sub)
        return np.argsort(x, kind="stable"), np.argsort(y, kind="stable")

    def one(sym: sp.csr_matrix) -> np.ndarray:
        x, _ = _ca_scores(sym)
        return np.argsort(x, kind="stable")

    ro, co = _by_components(t, two, one)
    return ro, co, [], {}


def _roc_sort(b: np.ndarray, cur: np.ndarray, other: np.ndarray) -> np.ndarray:
    """Rows of ``b`` (in order ``cur``) sorted by their binary words over ``other``, largest first."""
    words = b[np.ix_(cur, other)]
    keys = [np.arange(len(cur))] + [-words[:, j] for j in range(len(other) - 1, -1, -1)]
    return cur[np.lexsort(keys)]


def _m_roc(t: _Table, rng: np.random.Generator, max_iter: int = 50, **_: Any) -> _MethodOut:
    b = (t.dense_abs > 0).astype(np.int8)
    ro, co = np.arange(t.n_r), np.arange(t.n_c)
    hist: list[float] = []
    best, best_r, best_c = np.inf, ro, co
    converged = False
    for _ in range(max(int(max_iter), 1)):
        if t.one_mode:
            new_r = _roc_sort(b, ro, ro)
            new_r = _roc_sort(b.T, new_r, new_r)
            new_c = new_r
        else:
            new_r = _roc_sort(b, ro, co)
            new_c = _roc_sort(b.T, co, new_r)
        c = t.cost(new_r, new_c)
        hist.append(c)
        if _better(c, best):
            best, best_r, best_c = c, new_r, new_c
        if np.array_equal(new_r, ro) and np.array_equal(new_c, co):
            converged = True
            break
        ro, co = new_r, new_c
    if not t.one_mode:  # King's algorithm returns its fixed point
        best_r, best_c = ro, co
    return best_r, best_c, hist, {"converged": converged}


def _bea_order(bond: np.ndarray, start: int) -> np.ndarray:
    """McCormick's greedy placement: insert the element and slot of largest bond gain."""
    n = len(bond)
    if n <= 2:
        return np.arange(n)
    bp = np.zeros((n + 1, n + 1))
    bp[:n, :n] = bond
    placed = [int(start)]
    remaining = np.array([i for i in range(n) if i != start], dtype=int)
    while len(remaining):
        left = np.asarray([n] + placed)
        right = np.asarray(placed + [n])
        gain = bp[np.ix_(remaining, left)] + bp[np.ix_(remaining, right)] - bp[left, right][None, :]
        i, slot = divmod(int(np.argmax(gain)), len(left))
        placed.insert(slot, int(remaining[i]))
        remaining = np.delete(remaining, i)
    return np.asarray(placed, int)


def _chain_bond(bond: np.ndarray, order: np.ndarray) -> float:
    return float(bond[order[:-1], order[1:]].sum()) if len(order) > 1 else 0.0


def _bea_side(bond: np.ndarray, starts: Sequence[int]) -> np.ndarray:
    best_o, best_v = np.arange(len(bond)), -np.inf
    for s in starts:
        o = _bea_order(bond, s)
        v = _chain_bond(bond, o)
        if _better(-v, -best_v):
            best_o, best_v = o, v
    return best_o


def _m_bea(t: _Table, rng: np.random.Generator, n_init: int = 8, **_: Any) -> _MethodOut:
    a = t.dense_abs

    def starts(n: int) -> list[int]:
        extra = rng.permutation(n)[: max(int(n_init), 1) - 1] if n > 1 else np.array([], int)
        return [0] + [int(s) for s in extra if s != 0]

    if t.one_mode:
        bond = a @ a.T + a.T @ a
        ro = _bea_side(bond, starts(t.n_r))
        co = ro
    else:
        ro = _bea_side(a @ a.T, starts(t.n_r))
        co = _orient_columns(t.abs, ro, _bea_side(a.T @ a, starts(t.n_c)))
    return ro, co, [], {"bond_energy": bond_energy(a, ro, co)}


def _olo_side(x: np.ndarray, metric: str, linkage_method: str) -> np.ndarray:
    from scipy.cluster.hierarchy import leaves_list, linkage, optimal_leaf_ordering
    from scipy.spatial.distance import pdist

    n = len(x)
    if n < 3:
        return np.arange(n)
    d = pdist(x, metric=metric)
    if not np.all(np.isfinite(d)):
        fin = d[np.isfinite(d)]
        d = np.where(np.isfinite(d), d, float(fin.max()) if fin.size else 1.0)
    z = linkage(d, method=linkage_method)
    z = optimal_leaf_ordering(z, d)
    return np.asarray(leaves_list(z), dtype=int)


def _m_olo(
    t: _Table,
    rng: np.random.Generator,
    metric: str = "cosine",
    linkage_method: str = "average",
    **_: Any,
) -> _MethodOut:
    a = t.dense_abs
    if t.one_mode:
        ro = _olo_side(np.hstack((a, a.T)), metric, linkage_method)
        return ro, ro, [], {}
    ro = _olo_side(a, metric, linkage_method)
    co = _orient_columns(t.abs, ro, _olo_side(a.T, metric, linkage_method))
    return ro, co, [], {}


# ----------------------------------------------------------------- simulated annealing
def _lop_move(order: np.ndarray, d: np.ndarray, p: int, q: int) -> float:
    """Change of ``sum_{u before v} C[u, v]`` when the element at ``p`` moves to ``q``.

    ``d = C.T - C``: moving ``u`` past ``w`` to the right changes the cost by
    ``C[w, u] - C[u, w] = d[u, w]``.
    """
    u = order[p]
    if q > p:
        return float(d[u, order[p + 1 : q + 1]].sum())
    return -float(d[u, order[q:p]].sum())


def _apply_move(order: np.ndarray, p: int, q: int) -> np.ndarray:
    u = order[p]
    if q > p:
        order[p:q] = order[p + 1 : q + 1]
    else:
        order[q + 1 : p + 1] = order[q:p]
    order[q] = u
    return order


def _propose(n: int, rng: np.random.Generator, window: int) -> tuple[int, int]:
    if rng.random() < 0.5 or n < 3:
        p = int(rng.integers(n - 1))
        return p, p + 1
    p = int(rng.integers(n))
    step = int(rng.integers(1, max(min(window, n - 1), 1) + 1))
    q = p + step if rng.random() < 0.5 else p - step
    q = min(max(q, 0), n - 1)
    return (p, q) if q != p else (p, (p + 1) % n if p + 1 < n else p - 1)


def _anneal_phase(
    order: np.ndarray,
    cost: np.ndarray,
    temps: np.ndarray,
    rng: np.random.Generator,
    window: int,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Annealing on one side; returns (current order, best order, best gain <= 0)."""
    order = order.copy()
    n = len(order)
    best_o, best_gain, cur = order.copy(), 0.0, 0.0
    if n < 2:
        return order, best_o, 0.0
    d = cost.T - cost
    for temp in temps:
        p, q = _propose(n, rng, window)
        delta = _lop_move(order, d, p, q)
        if delta <= 0 or rng.random() < np.exp(-delta / temp):
            _apply_move(order, p, q)
            cur += delta
            if cur < best_gain - 1e-12:
                best_gain = cur
                best_o = order.copy()
    return order, best_o, best_gain


class _OneModeSwap:
    """Exact change of the one-mode crossings when two neighbours swap."""

    def __init__(self, absm: sp.csr_matrix) -> None:
        self.csr = absm.tocsr()
        self.csc = absm.tocsc()

    @staticmethod
    def _part(
        pos: np.ndarray, b: np.ndarray, wb: np.ndarray, dd: np.ndarray, wd: np.ndarray, u: int, v: int
    ) -> float:
        if not len(b) or not len(dd):
            return 0.0
        sgn = np.sign(pos[dd][None, :] - pos[b][:, None])
        sgn[((b[:, None] == u) & (dd[None, :] == v)) | ((b[:, None] == v) & (dd[None, :] == u))] = 0.0
        return float(wb @ sgn @ wd)

    def delta(self, pos: np.ndarray, u: int, v: int) -> float:
        """``u`` stands just before ``v``; change when they swap."""
        r, c = self.csr, self.csc
        ru, rv = slice(r.indptr[u], r.indptr[u + 1]), slice(r.indptr[v], r.indptr[v + 1])
        cu, cv = slice(c.indptr[u], c.indptr[u + 1]), slice(c.indptr[v], c.indptr[v + 1])
        d1 = self._part(pos, r.indices[ru], r.data[ru], r.indices[rv], r.data[rv], u, v)
        d2 = self._part(pos, c.indices[cu], c.data[cu], c.indices[cv], c.data[cv], u, v)
        return d1 + d2


def _anneal_one_mode(
    t: _Table, ro: np.ndarray, temps: np.ndarray, rng: np.random.Generator, window: int
) -> tuple[np.ndarray, float]:
    sw = _OneModeSwap(t.abs)
    order = ro.copy()
    n = len(order)
    pos = order_to_pos(order).astype(float)
    best_o, best_gain, cur = order.copy(), 0.0, 0.0
    if n < 2:
        return best_o, 0.0
    for temp in temps:
        p = int(rng.integers(n - 1))
        steps = 1 if rng.random() < 0.5 else int(rng.integers(1, max(min(window, n - 1 - p), 1) + 1))
        # an insertion is a walk of adjacent swaps: the element at p moves right,
        # or the element at p + steps moves left
        ks = list(range(p, p + steps)) if rng.random() < 0.5 else list(range(p + steps - 1, p - 1, -1))
        delta = 0.0
        for k in ks:
            u, v = int(order[k]), int(order[k + 1])
            delta += sw.delta(pos, u, v)
            order[k], order[k + 1] = v, u
            pos[u], pos[v] = pos[v], pos[u]
        if delta <= 0 or rng.random() < np.exp(-delta / temp):
            cur += delta
            if cur < best_gain - 1e-12:
                best_gain, best_o = cur, order.copy()
        else:
            for k in reversed(ks):
                u, v = int(order[k]), int(order[k + 1])
                order[k], order[k + 1] = v, u
                pos[u], pos[v] = pos[v], pos[u]
    return best_o, best_gain


def _initial_temperature(
    cost_r: np.ndarray, order: np.ndarray, rng: np.random.Generator, window: int
) -> float:
    d = cost_r.T - cost_r
    n = len(order)
    ups = []
    for _ in range(200):
        if n < 2:
            break
        p, q = _propose(n, rng, window)
        delta = _lop_move(order, d, p, q)
        if delta > 0:
            ups.append(delta)
    return float(np.median(ups)) / np.log(2.0) if ups else 1.0


def _m_anneal(
    t: _Table,
    rng: np.random.Generator,
    n_init: int = 8,
    max_iter: int = 50,
    init: Any = "barycenter",
    n_steps: int = 20000,
    t_start: float | None = None,
    t_ratio: float = 1e-3,
    phases: int = 20,
    window: int = 10,
) -> _MethodOut:
    t.unsigned_only("anneal")
    if isinstance(init, str) and init in ("barycenter", "median"):
        ro, co, _, _ = _DISPATCH[init](t, rng, n_init=n_init, max_iter=max_iter)
    else:
        ro, co = _start(t, init, rng)
    start_cost = t.cost(ro, co)
    best_r, best_c, best = ro.copy(), co.copy(), start_cost
    hist = [start_cost]
    n_steps = max(int(n_steps), 1)
    if t.one_mode:
        if t_start is None:
            c0 = _free_cost(t, ro, "row")
            t_start = _initial_temperature(c0, ro, rng, window)
        temps = t_start * t_ratio ** (np.arange(n_steps) / max(n_steps - 1, 1))
        o, _ = _anneal_one_mode(t, ro, temps, rng, window)
        c = t.cost(o, o)
        hist.append(c)
        if _better(c, best):
            best_r, best_c, best = o, o, c
        return best_r, best_c, hist, {"start_crossings": start_cost}
    phases = max(int(phases), 2)
    per = max(n_steps // phases, 1)
    if t_start is None:
        t_start = max(
            _initial_temperature(_free_cost(t, co, "row"), ro, rng, window),
            _initial_temperature(_free_cost(t, ro, "col"), co, rng, window),
        )
    temps_all = t_start * t_ratio ** (np.arange(per * phases) / max(per * phases - 1, 1))
    cur_cost = start_cost
    for ph in range(phases):
        temps = temps_all[ph * per : (ph + 1) * per]
        side = "row" if ph % 2 == 0 else "col"
        if side == "row":
            cmat = _free_cost(t, co, "row")
            cur_o, best_o, gain = _anneal_phase(ro, cmat, temps, rng, window)
            if _better(cur_cost + gain, best):
                best_r, best_c, best = best_o, co.copy(), cur_cost + gain
            cur_cost += float(_lop_move_total(cur_o, ro, cmat))
            ro = cur_o
        else:
            cmat = _free_cost(t, ro, "col")
            cur_o, best_o, gain = _anneal_phase(co, cmat, temps, rng, window)
            if _better(cur_cost + gain, best):
                best_r, best_c, best = ro.copy(), best_o, cur_cost + gain
            cur_cost += float(_lop_move_total(cur_o, co, cmat))
            co = cur_o
        hist.append(cur_cost)
    final = t.cost(best_r, best_c)
    if final > start_cost + _TOL * max(1.0, start_cost):  # pragma: no cover - bookkeeping guard
        best_r, best_c, final = ro, co, start_cost
    return best_r, best_c, hist, {"start_crossings": start_cost, "t_start": float(t_start)}


def _lop_move_total(new: np.ndarray, old: np.ndarray, cost: np.ndarray) -> float:
    from .exact import order_cost

    return order_cost(new, cost) - order_cost(old, cost)


_DISPATCH: dict[str, Callable[..., _MethodOut]] = {
    "identity": _m_identity,
    "random": _m_random,
    "degree": _m_degree,
    "barycenter": _m_barycenter,
    "median": _m_median,
    "greedy_insertion": _m_greedy,
    "adjacent": _m_adjacent,
    "sifting": _m_sifting,
    "exact": _m_exact,
    "spectral": _m_spectral,
    "ra": _m_ra,
    "roc": _m_roc,
    "bea": _m_bea,
    "olo": _m_olo,
    "anneal": _m_anneal,
}


# --------------------------------------------------------------------------- input handling
def _as_input(matrix: Any) -> tuple[sp.csr_matrix, list[str] | None, list[str] | None]:
    rows = cols = None
    if hasattr(matrix, "iloc") and hasattr(matrix, "columns"):
        rows = [str(x) for x in matrix.index]
        cols = [str(x) for x in matrix.columns]
        matrix = matrix.to_numpy(dtype=float)
    if sp.issparse(matrix):
        a = sp.csr_matrix(matrix, dtype=float, copy=True)
    else:
        arr = np.asarray(matrix, dtype=float)
        if arr.ndim != 2:
            raise ValueError("the table must be two-dimensional")
        a = sp.csr_matrix(np.nan_to_num(arr, nan=0.0))
    a.eliminate_zeros()
    return a, rows, cols


def _is_symmetric(a: sp.csr_matrix) -> bool:
    if a.shape[0] != a.shape[1]:
        return False
    d = abs(a - a.T)
    scale = float(abs(a).max()) if a.nnz else 0.0
    return bool(d.nnz == 0 or float(d.max()) <= 1e-12 * max(scale, 1.0))


def _prepare(
    matrix: Any, one_mode: bool | None, weighting: str | None, signed: bool | None
) -> tuple[sp.csr_matrix, _Table, bool, list[str] | None, list[str] | None]:
    a, rows, cols = _as_input(matrix)
    om = _is_symmetric(a) if one_mode is None else bool(one_mode)
    if om and a.shape[0] != a.shape[1]:
        raise ValueError("a one-mode table must be square")
    signed_in = bool(a.nnz and a.data.min() < 0) if signed is None else bool(signed)
    work = a
    if weighting not in (None, "none"):
        from .weights import transform_matrix

        work = sp.csr_matrix(transform_matrix(a, str(weighting)))
        work.eliminate_zeros()
    signed_work = signed_in and bool(work.nnz and work.data.min() < 0)
    return a, _Table(work, signed_work, om), signed_in, rows, cols


# --------------------------------------------------------------------------- public API
def seriate(
    matrix: Any,
    method: str = "barycenter",
    *,
    one_mode: bool | None = None,
    weighting: str | None = None,
    signed: bool | None = None,
    n_init: int = 8,
    max_iter: int = 50,
    random_state: int | None = None,
    **method_kw: Any,
) -> SeriationResult:
    """Order the rows and columns of one table.

    Parameters
    ----------
    matrix : array-like, sparse matrix or pandas.DataFrame of shape (n_rows, n_cols)
        Link weights; zero means no link.  A DataFrame gives labels.
    method : str, default "barycenter"
        One of :data:`METHODS`:

        ``"identity"``, ``"random"``
            The input order and a random permutation (baselines).
        ``"degree"``
            Rows and columns by decreasing weighted degree.
        ``"barycenter"``
            Minimises crossings heuristically: every row moves to the weighted
            mean position of its columns, then every column to the mean of its
            rows, until the crossings stop falling (``patience`` sweeps);
            ``n_init`` starts, the first from ``init`` (default the joint
            spectral start of :func:`cocross.order.spectral_orders`), the
            others random.  The two-layer step of the Sugiyama framework; see
            Jünger and Mutzel (1997) for its quality against the optimum.
        ``"median"``
            As ``barycenter`` with weighted medians, which ignore a few stray
            links (Eades and Wormald 1994).
        ``"greedy_insertion"``
            Minimises crossings: rebuilds one side at a time by inserting its
            elements (heaviest first) at the slot that adds the fewest
            crossings against the fixed other side, and alternates sides
            (heuristic compared in Jünger and Mutzel 1997).
        ``"adjacent"``, ``"sifting"``
            Minimise crossings by local search from the ``barycenter`` result
            (``init``): swap neighbours, or move every element to its best
            slot (Matuszewski, Schönfeld and Molitor 1999); wraps
            :func:`cocross.refine.refine_orders`.  Never worse than the start.
        ``"exact"``
            Minimises crossings exactly where it can: one side is solved as a
            linear ordering problem (Jünger and Mutzel 1997) by dynamic
            programming or :func:`cocross.exact.solve_lop`, alternating sides
            until no step helps.  When the smaller side has at most
            ``max_brute`` (8) elements and the larger at most ``max_partner``
            (24), the global two-sided optimum is found by enumerating the
            smaller side with a lower bound.  One-mode tables: brute force up
            to 8 elements.  Raises ``ValueError`` when a side exceeds
            ``max_size`` (60).  ``res.info["optimal"]`` says whether the global
            optimum was proved.
        ``"spectral"``
            Atkins, Boman and Hendrickson (1998): rows sorted by the Fiedler
            vector of the Laplacian of the row similarity ``|A| |A|^T``,
            columns by that of ``|A|^T |A|`` (one-mode: of ``|A| + |A|^T``);
            this recovers a consecutive-ones (banded) or Robinson order
            exactly when one exists.  Done per connected component, the
            column direction chosen to agree with the rows.
        ``"ra"``
            Reciprocal averaging (Hill 1973): rows and columns sorted by the
            first non-trivial correspondence-analysis axis of ``|A|``, per
            connected component; rows sit at the weighted mean of their
            columns' scores and vice versa.
        ``"roc"``
            Rank order clustering (King 1980) of the binary pattern: rows
            are sorted by their 0/1 words read across the current column
            order (largest first), then columns down the rows, until
            nothing moves.  Maximises the top-left concentration of ones.
        ``"bea"``
            Bond energy algorithm (McCormick, Schweitzer and White 1972):
            maximises the bond energy :func:`cocross.metrics.bond_energy` by
            placing one column at a time at the slot of largest gain, rows
            likewise; ``n_init`` start elements.
        ``"olo"``
            Average-linkage dendrograms of the rows and of the columns
            (``metric``, default cosine distance of the absolute profiles;
            Euclidean distance would group sparse rows by their degree rather
            than by their neighbours) with the leaf order that
            maximises the similarity of neighbours (Bar-Joseph, Gifford and
            Jaakkola 2001; :func:`scipy.cluster.hierarchy.optimal_leaf_ordering`).
        ``"anneal"``
            Simulated annealing on the weighted crossings from the
            ``barycenter`` result: adjacent swaps and insertions within
            ``window`` slots, sides alternating in ``phases``, geometric
            cooling over ``n_steps`` moves from ``t_start`` (by default the
            median uphill move is accepted with probability one half) down to
            ``t_ratio * t_start``.  Returns the best orders visited, so never
            worse than its start (Kirkpatrick, Gelatt and Vecchi 1983).

        ``bea`` and ``olo`` order the two sides independently; the column
        order is reversed when that gives fewer crossings (their own
        criteria do not change under the reversal).
    one_mode : bool, optional
        Rows and columns are the same set and share one order.  By default
        true exactly when the table is square and symmetric.
    weighting : str, optional
        A transform of :func:`cocross.weights.transform_matrix` (``"log1p"``,
        ``"sqrt"``, ``"rank"``, ``"binary"``, ``"row"``, ``"col"``,
        ``"chi2"``, ``"residual"``) applied before ordering.  The reported
        crossings are always those of the input table.
    signed : bool, optional
        Use the mirror rule for negative links; by default true when the
        table has negative entries.
    n_init : int, default 8
        Starts of the multi-start methods (``barycenter``, ``median``,
        ``greedy_insertion``, ``bea`` and the starts of ``adjacent``,
        ``sifting``, ``exact``, ``anneal``).
    max_iter : int, default 50
        Maximum number of sweeps or iterations.
    random_state : int or None
        Seed of the random starts and moves.
    **method_kw
        Method options: ``init`` (start: ``"spectral"`` for the joint
        normalised-Laplacian start of :func:`cocross.order.spectral_orders`,
        ``"atkins"`` for the result of the ``spectral`` method,
        ``"identity"``, ``"random"``, ``"degree"``, another method name such
        as ``"ra"``, or a pair of orders),
        ``patience``; ``max_rounds`` and ``budget`` (``adjacent``,
        ``sifting``); ``max_brute``, ``max_partner``, ``max_size``,
        ``time_limit`` (``exact``); ``metric``, ``linkage_method`` (``olo``);
        ``n_steps``, ``t_start``, ``t_ratio``, ``phases``, ``window``
        (``anneal``).

    Returns
    -------
    SeriationResult

    References
    ----------
    King, J. R. (1980). Machine-component grouping in production flow
    analysis: an approach using a rank order clustering algorithm.
    *International Journal of Production Research* 18(2), 213-232.
    doi:10.1080/00207548008919662

    McCormick, W. T., Schweitzer, P. J. and White, T. W. (1972). Problem
    decomposition and data reorganization by a clustering technique.
    *Operations Research* 20(5), 993-1009. doi:10.1287/opre.20.5.993

    Atkins, J. E., Boman, E. G. and Hendrickson, B. (1998). A spectral
    algorithm for seriation and the consecutive ones problem. *SIAM Journal
    on Computing* 28(1), 297-310. doi:10.1137/s0097539795285771

    Hill, M. O. (1973). Reciprocal averaging: an eigenvector method of
    ordination. *Journal of Ecology* 61(1), 237-249. doi:10.2307/2258931

    Bar-Joseph, Z., Gifford, D. K. and Jaakkola, T. S. (2001). Fast optimal
    leaf ordering for hierarchical clustering. *Bioinformatics* 17(suppl. 1),
    S22-S29. doi:10.1093/bioinformatics/17.suppl_1.s22

    Eades, P. and Wormald, N. C. (1994). Edge crossings in drawings of
    bipartite graphs. *Algorithmica* 11(4), 379-403. doi:10.1007/bf01187020

    Jünger, M. and Mutzel, P. (1997). 2-layer straightline crossing
    minimization: performance of exact and heuristic algorithms. *Journal of
    Graph Algorithms and Applications* 1(1), 1-25. doi:10.7155/jgaa.00001

    Matuszewski, C., Schönfeld, R. and Molitor, P. (1999). Using sifting for
    k-layer straightline crossing minimization. *Graph Drawing (GD'99)*,
    LNCS 1731, 217-224. doi:10.1007/3-540-46648-7_22

    Kirkpatrick, S., Gelatt, C. D. and Vecchi, M. P. (1983). Optimization by
    simulated annealing. *Science* 220(4598), 671-680.
    doi:10.1126/science.220.4598.671

    Examples
    --------
    >>> import numpy as np
    >>> a = np.array([[0, 1, 1], [1, 0, 0], [0, 1, 1]])
    >>> res = seriate(a, "exact")
    >>> res.crossings  # the 2 x 2 biclique of rows 0, 2 and columns 1, 2 must cross once
    1.0
    >>> res.info["optimal"]
    True
    """
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}; choose from {sorted(METHODS)}")
    if int(n_init) < 1 or int(max_iter) < 1:
        raise ValueError("n_init and max_iter must be at least 1")
    a, t, signed_in, rows, cols = _prepare(matrix, one_mode, weighting, signed)
    rng = np.random.default_rng(random_state)
    kw = dict(method_kw)
    if method not in ("identity", "random", "degree", "spectral", "ra", "olo"):
        kw.setdefault("n_init", n_init)
        kw.setdefault("max_iter", max_iter)
    t0 = time.perf_counter()
    ro, co, hist, info = _DISPATCH[method](t, rng, **kw)
    elapsed = time.perf_counter() - t0
    ro = np.asarray(ro, dtype=int)
    co = ro.copy() if t.one_mode else np.asarray(co, dtype=int)
    cr = crossings(a, ro, co, signed=signed_in)
    ratio = crossing_ratio(a, ro, co, signed=signed_in)
    return SeriationResult(
        row_order=ro,
        col_order=co,
        crossings=float(cr),
        crossing_ratio=float(ratio),
        method=method,
        time=float(elapsed),
        history=[float(h) for h in hist],
        one_mode=t.one_mode,
        info=info,
        row_labels=None if rows is None else [rows[i] for i in ro],
        col_labels=None if cols is None else [cols[i] for i in co],
    )


def one_sided(
    matrix: Any,
    fixed_order: Sequence[int] | np.ndarray,
    method: str = "barycenter",
    *,
    side: str = "row",
    weighting: str | None = None,
    signed: bool = False,
    random_state: int | None = None,
    **method_kw: Any,
) -> np.ndarray:
    """Order one side of a table while the other side keeps a fixed order.

    This is the one-sided crossing minimisation problem, the building block
    of every sweep: with the columns fixed (``side="row"``) the crossings
    between two rows depend only on which of them comes first, so the
    problem is a linear ordering problem (Jünger and Mutzel 1997).

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_rows, n_cols)
        Link weights.
    fixed_order : array of int
        Order of the fixed side (the columns when ``side="row"``).
    method : str, default "barycenter"
        ``"identity"``, ``"random"``, ``"degree"``, ``"barycenter"`` (weighted
        mean position of the neighbours), ``"median"`` (weighted median;
        Eades and Wormald 1994), ``"greedy_insertion"`` (insert elements,
        heaviest first, at the slot of fewest crossings), ``"adjacent"`` and
        ``"sifting"`` (barycentre, then adjacent exchange or sifting on the
        crossing matrix; Matuszewski et al. 1999), ``"exact"`` (the optimum,
        :func:`cocross.exact.one_sided_exact`) or ``"anneal"`` (barycentre,
        then simulated annealing on the crossing matrix with ``n_steps``,
        ``window``, ``t_ratio``).
    side : {"row", "col"}, default "row"
        The free side.
    weighting : str, optional
        Transform of :func:`cocross.weights.transform_matrix` applied first.
    signed : bool, default False
        Mirror rule for negative links.
    random_state : int or None
        Seed (``random`` and ``anneal``).
    **method_kw
        ``time_limit`` for ``exact``; ``n_steps``, ``window``, ``t_ratio``
        for ``anneal``.

    Returns
    -------
    ndarray of int
        Order of the free side.

    References
    ----------
    Jünger, M. and Mutzel, P. (1997). 2-layer straightline crossing
    minimization: performance of exact and heuristic algorithms. *Journal of
    Graph Algorithms and Applications* 1(1), 1-25. doi:10.7155/jgaa.00001

    Examples
    --------
    >>> import numpy as np
    >>> one_sided(np.array([[0, 1], [1, 0]]), [0, 1], "exact").tolist()
    [1, 0]
    """
    if method not in _ONE_SIDED:
        raise ValueError(f"method {method!r} has no one-sided form; choose from {list(_ONE_SIDED)}")
    if side not in ("row", "col"):
        raise ValueError("side must be 'row' or 'col'")
    a, _, _ = _as_input(matrix)
    if weighting not in (None, "none"):
        from .weights import transform_matrix

        a = sp.csr_matrix(transform_matrix(a, str(weighting)))
    fixed = np.asarray(fixed_order, dtype=int)
    free_mat = a if side == "row" else a.T.tocsr()
    if len(fixed) != free_mat.shape[1]:
        raise ValueError("fixed_order does not match the fixed side")
    n = free_mat.shape[0]
    rng = np.random.default_rng(random_state)
    if method == "identity":
        return np.arange(n)
    if method == "random":
        return rng.permutation(n)
    if method == "degree":
        return np.argsort(-np.asarray(abs(free_mat).sum(axis=1)).ravel(), kind="stable")
    sgn = bool(signed and a.nnz and a.data.min() < 0)
    if sgn:
        pos, neg = free_mat.copy(), free_mat.copy()
        pos.data = np.clip(pos.data, 0, None)
        neg.data = np.clip(-neg.data, 0, None)
        pull = _Pull(pos, neg)
    else:
        pull = _Pull(abs(free_mat), None)
    x = scaled_positions(fixed)
    cur = np.arange(n, dtype=float)
    if method == "median":
        return pull.median(x, cur)
    bary = pull.barycenter(x, cur)
    if method == "barycenter":
        return bary
    from .exact import crossing_matrix, one_sided_exact

    mat = a if sgn else abs(a)
    if method == "exact":
        res = one_sided_exact(mat, fixed, side, sgn, time_limit=method_kw.get("time_limit", 60.0))
        return np.asarray(res[0], dtype=int)
    cost = crossing_matrix(mat, fixed, side, sgn)
    if method == "greedy_insertion":
        seq = np.argsort(-np.asarray(abs(free_mat).sum(axis=1)).ravel(), kind="stable")
        return _greedy_insert(cost, seq)
    from .refine import adjacent_exchange, sift_order

    if method == "adjacent":
        return adjacent_exchange(bary, cost, 500)[0]
    if method == "sifting":
        return sift_order(bary, cost, 50)[0]
    # anneal
    window = int(method_kw.get("window", 10))
    n_steps = max(int(method_kw.get("n_steps", 20000)), 1)
    t0 = method_kw.get("t_start") or _initial_temperature(cost, bary, rng, window)
    temps = t0 * float(method_kw.get("t_ratio", 1e-3)) ** (np.arange(n_steps) / max(n_steps - 1, 1))
    _, best_o, _ = _anneal_phase(bary, cost, temps, rng, window)
    return best_o


def compare(
    matrix: Any,
    methods: Sequence[str] | Mapping[str, Mapping[str, Any]] | None = None,
    *,
    one_mode: bool | None = None,
    n_repeats: int = 3,
    random_state: int | None = 0,
    weighting: str | None = None,
    signed: bool | None = None,
) -> Any:
    """Run several seriation methods on one table and tabulate their quality.

    Parameters
    ----------
    matrix : array-like, sparse matrix or pandas.DataFrame
        The table.
    methods : list of str or dict, optional
        Method names (all of :data:`METHODS` by default), or a dict from a row
        label to keyword arguments of :func:`seriate` (including ``method``),
        e.g. ``{"barycenter (log1p)": {"method": "barycenter", "weighting":
        "log1p"}}``.
    one_mode : bool, optional
        See :func:`seriate`.
    n_repeats : int, default 3
        Runs per method with seeds ``random_state + r``; deterministic methods
        (``identity``, ``degree``, ``spectral``, ``ra``, ``roc``, ``olo``) run
        once.
    random_state : int or None, default 0
        Base seed.
    weighting : str, optional
        Default weighting of every method (see :func:`seriate`).
    signed : bool, optional
        See :func:`seriate`.

    Returns
    -------
    pandas.DataFrame
        One row per method: ``crossings`` and ``ratio`` (mean over the runs;
        always counted on the input table), ``bond_energy`` (of the absolute
        input), ``morans_i``, ``time_s`` (mean seconds), ``runs`` and ``note``
        (why a method gave no result, e.g. ``exact`` on a large table).

    Examples
    --------
    >>> import numpy as np
    >>> a = np.kron(np.eye(2), np.ones((2, 3)))[[0, 2, 1, 3]]
    >>> tab = compare(a, ["identity", "barycenter"], n_repeats=1)
    >>> float(tab.loc["identity", "crossings"]), float(tab.loc["barycenter", "crossings"])
    (15.0, 6.0)
    """
    import pandas as pd

    spec: dict[str, dict[str, Any]]
    if methods is None:
        spec = {m: {"method": m} for m in METHODS}
    elif isinstance(methods, Mapping):
        spec = {str(k): dict(v) for k, v in methods.items()}
        for k, v in spec.items():
            v.setdefault("method", k)
    else:
        spec = {str(m): {"method": str(m)} for m in methods}
    a, _, _ = _as_input(matrix)
    absm = abs(a)
    rows = []
    for label, kw in spec.items():
        kw = dict(kw)
        kw.setdefault("one_mode", one_mode)
        kw.setdefault("weighting", weighting)
        kw.setdefault("signed", signed)
        meth = kw["method"]
        reps = 1 if meth in _DETERMINISTIC else max(int(n_repeats), 1)
        vals: list[tuple[float, float, float, float, float]] = []
        note = ""
        for r in range(reps):
            seed = None if random_state is None else int(random_state) + r
            try:
                res = seriate(a, random_state=seed, **kw)
            except ValueError as err:
                note = str(err)
                break
            vals.append(
                (
                    res.crossings,
                    res.crossing_ratio,
                    bond_energy(absm, res.row_order, res.col_order),
                    morans_i(a, res.row_order, res.col_order),
                    res.time,
                )
            )
        if vals:
            m = np.mean(np.asarray(vals), axis=0)
            rows.append([label, *m.tolist(), len(vals), note])
        else:
            rows.append([label, np.nan, np.nan, np.nan, np.nan, np.nan, 0, note])
    out = pd.DataFrame(
        rows, columns=["method", "crossings", "ratio", "bond_energy", "morans_i", "time_s", "runs", "note"]
    )
    return out.set_index("method")
