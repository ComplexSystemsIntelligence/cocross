"""Orders read as rankings: direction, Kemeny consensus, intervals and leagues.

A seriation order has no direction (its reverse is as good), a ranking has
one.  :func:`oriented` gives an order the direction of a reference score.
Crossing minimisation against a fixed layer is a linear ordering problem: if
``C[i, j]`` is the cost of putting ``i`` before ``j``, the best order
minimises the sum of ``C[i, j]`` over the pairs in that order.  With the
rankings of several voters as the fixed layer this is Kemeny's consensus
(:func:`consensus`), which :func:`kemeny_refine` improves by insertion moves
from a Borda start.  :func:`rank_intervals` resamples the link weights and
refits :class:`~cocross.CoCross` to give every element a rank interval,
:func:`leagues` reads cells as leagues, :func:`serialrank` ranks from pairwise
comparisons (Fogel, d'Aspremont and Vojnovic, NIPS 2014) and :func:`srd` compares
rankings by the sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009).
:func:`aggregate` combines the rankings of several judges by Borda, Copeland,
median rank, the Markov chain MC4, Kemeny or SerialRank, and
:func:`compare_aggregations` puts the methods side by side.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable, Mapping, NamedTuple, Sequence

import numpy as np
import numpy.typing as npt
import pandas as pd
import scipy.sparse as sp
from scipy.stats import rankdata, spearmanr

from ._orders import order_to_pos

if TYPE_CHECKING:  # pragma: no cover
    from .cells import Cells
    from .schema import Schema

__all__ = [
    "oriented",
    "crossing_matrix",
    "linear_ordering_cost",
    "kemeny_refine",
    "kemeny_exact",
    "consensus",
    "rank_intervals",
    "leagues",
    "serialrank",
    "srd",
    "srd_random",
    "kendall_tau_distance",
    "aggregate",
    "compare_aggregations",
    "Aggregation",
    "AGGREGATION_METHODS",
]


# --------------------------------------------------------------------- basics
def _as_order(order: Any) -> np.ndarray:
    o = np.asarray(order, dtype=int).ravel()
    if len(np.unique(o)) != len(o) or (len(o) and (o.min() < 0 or o.max() >= len(o))):
        raise ValueError("an order must be a permutation of 0..n-1")
    return o


def kendall_tau_distance(order_a: npt.ArrayLike, order_b: npt.ArrayLike, normalized: bool = False) -> float:
    """Number of element pairs that two orders put in opposite sequence.

    It equals the number of crossings when the two orders are drawn as two
    layers and every element is joined to itself.

    Parameters
    ----------
    order_a, order_b : sequence of int
        Two orders of the same elements (element indices, first to last).
    normalized : bool, default False
        Divide by the number of pairs, ``n (n - 1) / 2``.

    Returns
    -------
    float
        The Kendall tau distance (0 for equal orders).

    Examples
    --------
    >>> kendall_tau_distance([0, 1, 2], [2, 1, 0])
    3.0
    """
    a, b = _as_order(order_a), _as_order(order_b)
    if len(a) != len(b):
        raise ValueError("orders differ in length")
    n = len(a)
    if n < 2:
        return 0.0
    seq = order_to_pos(b)[a]  # position in b of the elements in a's sequence
    disc = float(_inversions(seq))
    return disc / (n * (n - 1) / 2) if normalized else disc


def _inversions(seq: np.ndarray) -> int:
    """Number of inversions of an integer sequence (merge sort, O(n log n))."""
    arr = np.asarray(seq).copy()
    n = len(arr)
    count = 0
    width = 1
    buf = np.empty_like(arr)
    while width < n:
        for lo in range(0, n, 2 * width):
            mid = min(lo + width, n)
            hi = min(lo + 2 * width, n)
            if mid >= hi:
                buf[lo:hi] = arr[lo:hi]
                continue
            left, right = arr[lo:mid], arr[mid:hi]
            # for every element of right: number of elements of left greater than it
            count += int((len(left) - np.searchsorted(left, right, side="right")).sum())
            buf[lo:hi] = np.sort(arr[lo:hi], kind="mergesort")
        arr, buf = buf, arr
        width *= 2
    return count


def oriented(
    order: npt.ArrayLike,
    reference: npt.ArrayLike | None = None,
    reference_order: npt.ArrayLike | None = None,
    descending: bool = True,
) -> np.ndarray:
    """Give a direction-free order the direction of a reference.

    Parameters
    ----------
    order : sequence of int
        An order (element indices, first to last).
    reference : sequence of float, optional
        A score per element (an ideal alternative, a target variable, an
        anchor).  With ``descending=True`` the order is turned so that high
        scores come first.
    reference_order : sequence of int, optional
        A reference order instead of scores; the result runs in its direction.
    descending : bool, default True
        Put high reference scores first (a ranking); False puts them last.

    Returns
    -------
    ndarray of int
        ``order`` or its reverse, whichever agrees better (Spearman
        correlation) with the reference.

    Examples
    --------
    >>> oriented([0, 1, 2], reference=[1.0, 2.0, 3.0]).tolist()
    [2, 1, 0]
    """
    o = _as_order(order)
    n = len(o)
    if reference_order is not None:
        ref_pos = order_to_pos(_as_order(reference_order)).astype(float)
        score = -ref_pos  # earlier in the reference = higher
        descending = True
    elif reference is not None:
        score = np.asarray(reference, float)
        if len(score) != n:
            raise ValueError("reference length differs from the order")
    else:
        raise ValueError("give reference or reference_order")
    if n < 2 or np.ptp(score) == 0:
        return o.copy()
    pos = order_to_pos(o).astype(float)
    rho = spearmanr(pos, score).statistic
    if not np.isfinite(rho):
        return o.copy()
    # descending: high score should have small position -> negative correlation wanted
    want_negative = descending
    if (rho > 0 and want_negative) or (rho < 0 and not want_negative):
        return o[::-1].copy()
    return o.copy()


# ------------------------------------------------------------ linear ordering
def crossing_matrix(matrix: Any, fixed_order: npt.ArrayLike | None = None) -> np.ndarray:
    """Pairwise crossing costs of the free layer against a fixed layer.

    ``C[i, j]`` is the weighted number of crossings between the links of
    row ``i`` and the links of row ``j`` when ``i`` is placed before ``j``
    and the columns stay in ``fixed_order``.  Minimising the sum of
    ``C[i, j]`` over the pairs of an order of the rows is the linear
    ordering form of one-sided crossing minimisation.

    Parameters
    ----------
    matrix : array-like or sparse matrix of shape (n_free, n_fixed)
        Link weights; rows are the free layer.  Absolute values are used.
    fixed_order : sequence of int, optional
        Order of the columns; identity when omitted.

    Returns
    -------
    ndarray of shape (n_free, n_free)
        The cost matrix (zero diagonal).
    """
    w = np.abs(sp.csr_matrix(matrix, dtype=float).toarray()) if sp.issparse(matrix) else np.abs(
        np.asarray(matrix, float))
    try:  # the core version (cocross.exact) when present: same convention
        from .exact import crossing_matrix as _core_cm

        fo = np.arange(w.shape[1]) if fixed_order is None else _as_order(fixed_order)
        return np.asarray(_core_cm(w, fo), float)
    except ImportError:  # pragma: no cover - core module absent
        pass
    if fixed_order is not None:
        w = w[:, _as_order(fixed_order)]
    excl = np.cumsum(w, axis=1) - w  # weight of the columns strictly before each column
    # links of i at column p cross links of j at columns q < p
    c = w @ excl.T
    np.fill_diagonal(c, 0.0)
    return c


def linear_ordering_cost(order: npt.ArrayLike, cost: Any) -> float:
    """Sum of ``cost[i, j]`` over the pairs with ``i`` before ``j``.

    Parameters
    ----------
    order : sequence of int
    cost : array-like of shape (n, n)

    Returns
    -------
    float
    """
    o = _as_order(order)
    c = np.asarray(cost, float)[np.ix_(o, o)]
    return float(np.triu(c, 1).sum())


def kemeny_refine(order: npt.ArrayLike, cost: Any, max_rounds: int = 50) -> np.ndarray:
    """Insertion local search for the linear ordering problem.

    Every element in turn is taken out and put back at the position that
    minimises the total cost; rounds repeat until no move improves.

    Parameters
    ----------
    order : sequence of int
        Start order.
    cost : array-like of shape (n, n)
        ``cost[i, j]`` is the cost of placing ``i`` before ``j``.
    max_rounds : int, default 50
        Maximum number of passes over all elements.

    Returns
    -------
    ndarray of int
        A locally optimal order (no single insertion improves it).
    """
    o = list(_as_order(order))
    c = np.asarray(cost, float)
    n = len(o)
    if n < 2:
        return np.asarray(o, int)
    for _ in range(max_rounds):
        improved = False
        for x in list(o):
            p = o.index(x)
            rest = np.asarray(o[:p] + o[p + 1:], int)
            # cost of inserting x at slot t: sum_{s<t} c[rest_s, x] + sum_{s>=t} c[x, rest_s]
            before = np.concatenate(([0.0], np.cumsum(c[rest, x])))
            after = np.concatenate((np.cumsum(c[x, rest][::-1])[::-1], [0.0]))
            tot = before + after
            t = int(np.argmin(tot))
            if tot[t] < tot[p] - 1e-12:
                o = list(rest[:t]) + [x] + list(rest[t:])
                improved = True
        if not improved:
            break
    return np.asarray(o, int)


def kemeny_exact(cost: Any, max_n: int = 14) -> np.ndarray:
    """Exact linear ordering by dynamic programming over subsets.

    Parameters
    ----------
    cost : array-like of shape (n, n)
        ``cost[i, j]`` is the cost of placing ``i`` before ``j``.
    max_n : int, default 14
        Refuse larger problems (the work grows as ``2**n * n``).

    Returns
    -------
    ndarray of int
        An optimal order.
    """
    c = np.asarray(cost, float)
    n = c.shape[0]
    if n > max_n:
        raise ValueError(f"exact linear ordering is limited to n <= {max_n}")
    if n < 2:
        return np.arange(n)
    full = (1 << n) - 1
    best = np.full(1 << n, np.inf)
    choice = np.full(1 << n, -1, dtype=int)
    best[0] = 0.0
    # cost of appending x after the set S: sum_{i in S} c[i, x]
    bits = np.array([[(s >> i) & 1 for i in range(n)] for s in range(1 << n)], dtype=float)
    add = bits @ c  # add[S, x] = sum_{i in S} c[i, x]
    for s in range(1 << n):
        if not np.isfinite(best[s]) or s == full:
            continue
        for x in range(n):
            if s & (1 << x):
                continue
            t = s | (1 << x)
            v = best[s] + add[s, x]
            if v < best[t]:
                best[t] = v
                choice[t] = x
    out = []
    s = full
    while s:
        x = choice[s]
        out.append(x)
        s &= ~(1 << x)
    return np.asarray(out[::-1], int)


def _positions_matrix(orders: Sequence[npt.ArrayLike]) -> np.ndarray:
    ords = [_as_order(o) for o in orders]
    if not ords:
        raise ValueError("give at least one order")
    n = len(ords[0])
    if any(len(o) != n for o in ords):
        raise ValueError("orders differ in length")
    return np.vstack([order_to_pos(o) for o in ords]).astype(float)


def consensus(
    orders: Sequence[npt.ArrayLike],
    weights: npt.ArrayLike | None = None,
    method: str = "kemeny",
    exact_max_n: int = 9,
) -> np.ndarray:
    """Consensus of several orders of the same elements.

    Parameters
    ----------
    orders : sequence of sequences of int
        Orders (element indices, first to last), e.g. one per voter, period
        or bootstrap run.
    weights : sequence of float, optional
        Weight of every order; equal when omitted.
    method : {"kemeny", "borda"}, default "kemeny"
        ``"borda"`` sorts by weighted mean position; ``"kemeny"`` starts from
        Borda and minimises the weighted number of disagreeing pairs
        (insertion local search, exact by dynamic programming when
        ``n <= exact_max_n``).
    exact_max_n : int, default 9
        Largest ``n`` solved exactly by :func:`kemeny_exact`.

    Returns
    -------
    ndarray of int
        The consensus order.

    Examples
    --------
    >>> consensus([[0, 1, 2], [0, 2, 1], [0, 1, 2]]).tolist()
    [0, 1, 2]
    """
    pos = _positions_matrix(orders)
    m, n = pos.shape
    w = np.ones(m) if weights is None else np.asarray(weights, float)
    if len(w) != m:
        raise ValueError("one weight per order is needed")
    borda = np.argsort(w @ pos / w.sum(), kind="stable")
    if method == "borda":
        return borda
    if method != "kemeny":
        raise ValueError("method must be 'kemeny' or 'borda'")
    # cost[i, j] = weight of the orders that put j before i
    cost = np.zeros((n, n))
    for k in range(m):
        p = pos[k]
        cost += w[k] * (p[None, :] < p[:, None])
    if n <= exact_max_n:
        return kemeny_exact(cost, max_n=exact_max_n)
    return kemeny_refine(borda, cost)


# ------------------------------------------------------------------ intervals
def _resample(schema: "Schema", how: str, scale: float, rng: np.random.Generator) -> "Schema":
    s = schema.copy()
    rels = []
    for r in schema.relations:
        m = r.matrix.tocoo(copy=True)
        if how == "bootstrap":
            # Poisson bootstrap of the links: every link is drawn k ~ Poisson(1) times
            m.data = m.data * rng.poisson(1.0, size=len(m.data))
        else:
            m.data = m.data * rng.lognormal(0.0, scale, size=len(m.data))
        mm = m.tocsr()
        mm.eliminate_zeros()
        rels.append(type(r)(**{**r.__dict__, "matrix": mm}))
    s.relations = rels
    return s


def rank_intervals(
    schema: "Schema",
    set_name: str,
    n_boot: int = 50,
    noise: str = "multiplicative",
    scale: float = 0.2,
    percentiles: tuple[float, float] = (5.0, 95.0),
    reference: npt.ArrayLike | None = None,
    random_state: int | None = None,
    **cocross_kw: Any,
) -> pd.DataFrame:
    """Rank intervals of the elements of one set under resampled weights.

    The schema is fitted once; then the link weights are perturbed
    ``n_boot`` times, CoCross is refitted, every refitted order is turned to
    the direction of the reference (or of the baseline order) and the ranks
    are collected.

    Parameters
    ----------
    schema : Schema
    set_name : str
        The set to rank.
    n_boot : int, default 50
        Number of resamples.
    noise : {"multiplicative", "bootstrap", "interval", "fuzzy"}, default "multiplicative"
        Log-normal multiplicative noise of log-standard deviation ``scale``
        on every link, a bootstrap of the links, or (through
        :func:`cocross.weights.sample_weights`) interval or fuzzy weights.
    scale : float, default 0.2
        Spread of the multiplicative noise.
    percentiles : tuple of float, default (5, 95)
        Lower and upper rank percentiles.
    reference : sequence of float, optional
        Scores giving the direction (high first); default the baseline order.
    random_state : int or None
    **cocross_kw
        Passed to :class:`~cocross.CoCross` (default ``n_init=2``).

    Returns
    -------
    pandas.DataFrame
        One row per element (in baseline rank order) with columns
        ``label``, ``rank`` (baseline, 1 = first), ``median``, ``lower``,
        ``upper``, ``mean`` and ``width``.  ``attrs["stability"]`` is one
        minus the mean normalised Kendall distance of the resampled orders
        to the baseline.
    """
    from .estimator import CoCross

    rng = np.random.default_rng(random_state)
    kw: dict[str, Any] = {"n_init": 2, "random_state": int(rng.integers(1 << 31))}
    kw.update(cocross_kw)
    base = CoCross(**kw).fit(schema).orders_[set_name]
    if reference is not None:
        base = oriented(base, reference=reference)
    n = len(base)
    ranks = np.empty((n_boot, n))
    dist = np.empty(n_boot)
    samples = None
    how = {"multiplicative": "lognormal"}.get(noise, noise)
    try:  # the core helper (cocross.weights) when present
        from .weights import sample_weights

        samples = list(sample_weights(schema, n=n_boot, scale=scale, how=how, rng=rng))
    except ImportError:  # pragma: no cover - helper absent
        samples = None
    if samples is not None and (len(samples) != n_boot or not all(hasattr(x, "relations") for x in samples)):
        samples = None  # pragma: no cover
    if samples is None and how not in ("lognormal", "bootstrap"):
        raise ValueError("noise must be 'multiplicative' or 'bootstrap'")  # pragma: no cover
    for b in range(n_boot):
        sb = samples[b] if samples is not None else _resample(schema, how, scale, rng)
        kw["random_state"] = int(rng.integers(1 << 31))
        o = CoCross(**kw).fit(sb).orders_[set_name]
        o = oriented(o, reference_order=base) if reference is None else oriented(o, reference=reference)
        ranks[b] = order_to_pos(o) + 1
        dist[b] = kendall_tau_distance(o, base, normalized=True)
    labels = schema.sets[set_name].labels
    lo, hi = np.percentile(ranks, percentiles, axis=0)
    df = pd.DataFrame(
        {
            "label": labels,
            "rank": order_to_pos(base) + 1,
            "median": np.median(ranks, axis=0),
            "lower": lo,
            "upper": hi,
            "mean": ranks.mean(axis=0),
        }
    )
    df["width"] = df["upper"] - df["lower"]
    df = df.iloc[base].reset_index().rename(columns={"index": "element"})
    df.attrs["stability"] = float(1.0 - dist.mean()) if n_boot else 1.0
    return df


# -------------------------------------------------------------------- leagues
def leagues(cells: "Cells", model: Any = None, reference: npt.ArrayLike | None = None) -> pd.DataFrame:
    """Read the cells of an order as leagues and the order within as rank.

    Parameters
    ----------
    cells : Cells
        Result of :func:`cocross.cells.segment` on the ranked set.
    model : CoCross or dict of orders, optional
        Source of the order; default the order stored in ``cells``.
    reference : sequence of float, optional
        Scores giving the direction (high first); the league order and the
        ranks follow it.

    Returns
    -------
    pandas.DataFrame
        One row per element in ranking order with ``element``, ``label``,
        ``league`` (1 = top), ``rank_in_league`` and ``rank``.
    """
    on = cells.on
    if model is None:
        order = np.asarray(cells.order, int)
    elif isinstance(model, Mapping):
        order = np.asarray(model[on], int)
    else:
        order = np.asarray(model.orders_[on], int)
    if reference is not None:
        order = oriented(order, reference=reference)
    lab = np.asarray(cells.labels[on], int)
    seq = lab[order]
    # leagues numbered by first appearance along the (oriented) order
    first: dict[int, int] = {}
    for k in seq:
        if k not in first:
            first[int(k)] = len(first)
    league = np.array([first[int(k)] + 1 for k in seq])
    within = np.zeros(len(order), int)
    count: dict[int, int] = {}
    for t, g in enumerate(league):
        count[g] = count.get(g, 0) + 1
        within[t] = count[g]
    labels = cells.set_labels.get(on) if getattr(cells, "set_labels", None) else None
    return pd.DataFrame(
        {
            "element": order,
            "label": [labels[i] for i in order] if labels else [str(i) for i in order],
            "league": league,
            "rank_in_league": within,
            "rank": np.arange(1, len(order) + 1),
        }
    )


# ----------------------------------------------------------------- SerialRank
def serialrank(pairwise: Any, return_scores: bool = False) -> Any:
    """Ranking from pairwise comparisons by spectral seriation (SerialRank).

    Following Fogel, d'Aspremont and Vojnovic (NIPS 2014), the comparisons
    ``C[i, j] = +1`` (``i`` beats ``j``), ``-1`` (``j`` beats ``i``) or ``0``
    (tie or missing) give the similarity ``S = (n 1 1^T + C C^T) / 2``,
    the number of agreeing comparisons of two items with all others.  The
    Fiedler vector of the Laplacian of ``S`` orders the items.

    Parameters
    ----------
    pairwise : array-like of shape (n, n)
        Either a comparison matrix with entries in ``{-1, 0, 1}``, an AHP
        reciprocal matrix (``a_ij > 1`` means ``i`` preferred) or any
        non-negative win matrix; ``sign(P - P^T)`` is used.  NaN means
        missing.
    return_scores : bool, default False
        Also return the Fiedler vector (oriented so that high is better).

    Returns
    -------
    order : ndarray of int
        Items from best to worst.
    scores : ndarray, optional
        The oriented Fiedler vector.
    """
    p = np.asarray(pairwise, float)
    if p.ndim != 2 or p.shape[0] != p.shape[1]:
        raise ValueError("a square matrix of comparisons is needed")
    p = np.nan_to_num(p, nan=0.0)
    n = p.shape[0]
    if n < 3:
        wins = np.sign(p - p.T).sum(axis=1)
        order = np.argsort(-wins, kind="stable")
        return (order, wins.astype(float)) if return_scores else order
    pos_ahp = (p > 0).all() and np.allclose(p * p.T, 1.0)
    if pos_ahp:
        c = np.sign(np.log(p))
    else:
        c = np.sign(p - p.T)
    np.fill_diagonal(c, 0.0)
    order, f = _serial_scores(c)
    return (order, f) if return_scores else order


def _serial_scores(c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """SerialRank order and oriented Fiedler vector of a comparison matrix in [-1, 1]."""
    n = c.shape[0]
    s = 0.5 * (n * np.ones((n, n)) + c @ c.T)
    lap = np.diag(s.sum(axis=1)) - s
    vals, vecs = np.linalg.eigh(lap)
    f = vecs[:, 1]
    wins = c.sum(axis=1)
    if np.corrcoef(f, wins)[0, 1] < 0:
        f = -f
    return np.lexsort((-wins, -f)), f


# ------------------------------------------------------------------------ SRD
def srd(
    scores_or_orders: Any,
    reference: Any = "mean",
    from_orders: bool | None = None,
    names: Sequence[str] | None = None,
    n_random: int = 0,
    random_state: int | None = None,
) -> pd.DataFrame:
    """Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009).

    Every method (column) ranks the objects (rows); ties get average ranks.
    The SRD of a method is the sum over objects of the absolute difference
    between its rank and the rank by the reference; it is normalised by the
    largest possible value (the reversed ranking) to 0-100.

    Parameters
    ----------
    scores_or_orders : array-like of shape (n_objects, n_methods), DataFrame or list of orders
        Scores per object and method, or a list of orders (element indices,
        first to last; position 1 is the best).
    reference : {"mean", "median", "max", "min"} or array-like of shape (n_objects,), default "mean"
        The reference ranking: a row statistic of the scores (the usual
        consensus choice) or given scores.  For orders the row statistic is
        taken over positions.
    from_orders : bool, optional
        Treat the input as a list of orders; guessed when omitted (a list of
        permutations).
    names : sequence of str, optional
        Method names; defaults to the DataFrame columns or ``m0, m1, ...``.
    n_random : int, default 0
        With a positive value, also compare every SRD with the SRDs of
        ``n_random`` random rankings (the CRRN validation of Héberger and
        Kollar-Hunek): column ``p_random`` is the share of random rankings
        at least as close to the reference.
    random_state : int or None

    Returns
    -------
    pandas.DataFrame
        Indexed by method, with ``srd`` and ``srd_normalized`` (0-100)
        (and ``p_random``), sorted by ``srd``.
    """
    if isinstance(scores_or_orders, pd.DataFrame):
        x = scores_or_orders.to_numpy(float)
        names = list(map(str, scores_or_orders.columns)) if names is None else list(names)
        orders_in = False
    else:
        if from_orders is None:
            from_orders = isinstance(scores_or_orders, (list, tuple)) and all(
                np.array_equal(np.sort(np.asarray(o)), np.arange(len(o))) for o in scores_or_orders
            )
        if from_orders:
            x = _positions_matrix(scores_or_orders).T  # objects x methods, position (0 = best)
            orders_in = True
        else:
            x = np.asarray(scores_or_orders, float)
            orders_in = False
    if x.ndim == 1:
        x = x[:, None]
    n, m = x.shape
    names = [f"m{j}" for j in range(m)] if names is None else list(names)
    if isinstance(reference, str):
        fns: dict[str, Callable[..., Any]] = {
            "mean": np.mean, "median": np.median, "max": np.max, "min": np.min,
        }
        fn = fns[reference]
        ref = fn(x, axis=1)
    else:
        ref = np.asarray(reference, float)
        if len(ref) != n:
            raise ValueError("reference length differs from the number of objects")
    ranks = np.column_stack([rankdata(x[:, j], method="average") for j in range(m)])
    ref_rank = rankdata(ref, method="average")
    d = np.abs(ranks - ref_rank[:, None]).sum(axis=0)
    srd_max = (n * n) / 2.0 if n % 2 == 0 else (n * n - 1) / 2.0
    out = pd.DataFrame({"srd": d, "srd_normalized": 100.0 * d / srd_max if srd_max > 0 else 0.0}, index=names)
    out.index.name = "method"
    out.attrs["from_orders"] = orders_in
    if n_random > 0:
        rnd = srd_random(n, n_random, random_state=random_state, reference=ref_rank)
        out["p_random"] = [(float((rnd <= v + 1e-12).sum()) + 1.0) / (len(rnd) + 1.0)
                           for v in out["srd_normalized"]]
    return out.sort_values("srd", kind="stable")


def srd_random(
    n: int,
    n_random: int = 10000,
    random_state: int | None = None,
    reference: npt.ArrayLike | None = None,
) -> np.ndarray:
    """Normalised SRD values (0-100) of random rankings of ``n`` objects.

    Parameters
    ----------
    n : int
        Number of objects.
    n_random : int, default 10000
        Number of random rankings.
    random_state : int or None
    reference : sequence of float, optional
        Reference ranks (ties allowed); default ``1..n``.

    Returns
    -------
    ndarray of shape (n_random,)
        The distribution against which an observed SRD is judged.
    """
    rng = np.random.default_rng(random_state)
    ref = np.arange(1, n + 1, dtype=float) if reference is None else np.asarray(reference, float)
    perms = np.argsort(rng.random((int(n_random), n)), axis=1) + 1.0
    d = np.abs(perms - ref[None, :]).sum(axis=1)
    srd_max = (n * n) / 2.0 if n % 2 == 0 else (n * n - 1) / 2.0
    return 100.0 * d / srd_max if srd_max > 0 else np.zeros(int(n_random))


# ---------------------------------------------------------- rank aggregation
AGGREGATION_METHODS = ("borda", "copeland", "median", "mc4", "kemeny", "serialrank")


class Aggregation(NamedTuple):
    """Result of :func:`aggregate`.

    Attributes
    ----------
    order : ndarray of int
        Items from best to worst.
    scores : ndarray of float
        Score of every item (indexed by item); higher is better.
    """

    order: np.ndarray
    scores: np.ndarray


class _Judgements(NamedTuple):
    points: np.ndarray  # judges x items, Borda points (n - 1 for the best, ties averaged)
    pref: np.ndarray  # items x items, weighted share of judges strictly preferring i to j
    weights: np.ndarray  # normalised to sum one
    names: list[str]
    beats: np.ndarray  # judges x items x items, 1 where judge k strictly prefers i to j


def _judgements(rankings: Any, weights: Any, from_orders: bool | None) -> _Judgements:
    names: list[str] | None = None
    if isinstance(rankings, pd.DataFrame):
        x = rankings.to_numpy(float)
        names = [str(v) for v in rankings.index]
        from_orders = False if from_orders is None else from_orders
    elif from_orders is None:
        from_orders = isinstance(rankings, (list, tuple)) and len(rankings) > 0 and all(
            np.ndim(o) == 1 and np.array_equal(np.sort(np.asarray(o)), np.arange(len(o))) for o in rankings)
        x = None
    else:
        x = None
    if from_orders:
        pos = _positions_matrix(list(rankings) if not isinstance(rankings, np.ndarray) else list(rankings))
        n = pos.shape[1]
        score = (n - 1) - pos  # higher is better
    else:
        score = np.asarray(rankings, float) if x is None else x
        if score.ndim == 1:
            score = score[None, :]
        if score.ndim != 2:
            raise ValueError("give a list of orders or a judges x items score matrix")
        if np.isnan(score).any():
            raise ValueError("scores must not contain NaN")
    m, n = score.shape
    w = np.ones(m) if weights is None else np.asarray(weights, float).ravel()
    if len(w) != m:
        raise ValueError("one weight per judge is needed")
    if (w < 0).any() or w.sum() <= 0:
        raise ValueError("weights must be non-negative and not all zero")
    w = w / w.sum()
    beats = (score[:, :, None] > score[:, None, :]).astype(float)
    pref = np.einsum("k,kij->ij", w, beats)
    points = np.vstack([rankdata(row, method="average") - 1.0 for row in score])
    return _Judgements(points, pref, w, names or [f"judge_{k}" for k in range(m)], beats)


def _sorted(scores: np.ndarray, tie: np.ndarray) -> np.ndarray:
    """Items by decreasing score, ties by decreasing ``tie`` and then by index."""
    n = len(scores)
    return np.lexsort((np.arange(n), -np.round(tie, 12), -np.round(scores, 12)))


def _weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    o = np.argsort(values, kind="stable")
    cw = np.cumsum(weights[o])
    return float(values[o][int(np.searchsorted(cw, 0.5 * cw[-1] - 1e-12))])


def _mc4(pref: np.ndarray, damping: float) -> np.ndarray:
    n = pref.shape[0]
    move = (pref.T > pref + 1e-12).astype(float)  # move[i, j]: a majority prefers j to i
    np.fill_diagonal(move, 0.0)
    t = move / n
    t[np.diag_indices(n)] = 1.0 - t.sum(axis=1)
    t = (1.0 - damping) * t + damping / n
    vals, vecs = np.linalg.eig(t.T)
    v = np.abs(vecs[:, int(np.argmin(np.abs(vals - 1.0)))].real)
    return v / v.sum()


def aggregate(
    rankings: Any,
    method: str = "borda",
    weights: npt.ArrayLike | None = None,
    *,
    from_orders: bool | None = None,
    damping: float = 0.05,
    exact_max_n: int = 12,
) -> Aggregation:
    """Aggregate the rankings of several judges into one ranking.

    Every judge ranks the same ``n`` items, by an order (best first) or by
    scores (higher is better, ties allowed).  The *Borda points* of an item
    for a judge are the number of items it beats plus half the items it
    ties with (``n - 1`` for the best of a strict order).  ``P[i, j]`` is the
    weighted share of judges that strictly prefer ``i`` to ``j``.

    ``"borda"``
        score = weighted mean Borda points.
    ``"copeland"``
        score = number of items that ``i`` beats in the weighted pairwise
        majority (``P[i, j] > P[j, i]``) minus the number that beat it
        (Copeland's method; Saari and Merlin 1996, doi:10.1007/bf01212012).
    ``"median"``
        score = ``n - 1`` minus the weighted median position (0 = first).
    ``"mc4"``
        the Markov chain MC4 of Dwork, Kumar, Naor and Sivakumar (2001,
        doi:10.1145/371920.372165): from item ``i`` pick an item ``j``
        uniformly; move to ``j`` when a majority of the judges that separate
        the two prefer ``j``, else stay.  The score is the stationary
        probability.  A uniform jump with probability ``damping`` (as in
        PageRank) makes the chain ergodic, so every item gets a positive
        score.
    ``"kemeny"``
        the order minimising the weighted number of judge-pair
        disagreements (the Kemeny-Young consensus, Young and Levenglick
        1978, doi:10.1137/0135023): exact by dynamic programming over
        subsets up to ``exact_max_n`` items (:func:`kemeny_exact`), else
        insertion local search from Borda (:func:`kemeny_refine`); score =
        ``n - 1 - position``.
    ``"serialrank"``
        spectral seriation of the comparison matrix ``C = P - P^T``
        (Fogel, d'Aspremont and Vojnovic 2014, NeurIPS 27; :func:`serialrank`):
        the similarity ``(n + C C^T) / 2`` keeps the size of the majorities;
        score = the oriented Fiedler vector of its Laplacian.

    Ties in the score are broken by the Borda score, then by item index.

    Parameters
    ----------
    rankings : list of orders, array-like or DataFrame of shape (n_judges, n_items)
        Orders (item indices, best first) or a judges x items score matrix.
    method : {"borda", "copeland", "median", "mc4", "kemeny", "serialrank"}, default "borda"
    weights : array-like of shape (n_judges,), optional
        Weight of every judge; equal when omitted.
    from_orders : bool, optional
        Read ``rankings`` as orders; guessed when omitted (a list of
        permutations is read as orders, an array or DataFrame as scores).
    damping : float, default 0.05
        Probability of the uniform jump of MC4.
    exact_max_n : int, default 12
        Largest number of items solved exactly by ``"kemeny"``.

    Returns
    -------
    Aggregation
        ``order`` (best first) and ``scores`` (per item, higher is better).

    References
    ----------
    Dwork, C., Kumar, R., Naor, M. and Sivakumar, D. (2001). Rank aggregation
    methods for the Web. *Proceedings of the 10th International Conference on
    World Wide Web*. doi:10.1145/371920.372165

    Young, H. P. and Levenglick, A. (1978). A consistent extension of
    Condorcet's election principle. *SIAM J. Applied Mathematics*.
    doi:10.1137/0135023

    Saari, D. G. and Merlin, V. R. (1996). The Copeland method I.
    *Economic Theory*. doi:10.1007/bf01212012

    Examples
    --------
    Three judges rank four items.  Borda points are 3, 2, 1, 0 by position;
    item 0 collects 3 + 3 + 2 = 8 points, item 1 gets 2 + 1 + 3 = 6.

    >>> judges = [[0, 1, 2, 3], [0, 2, 1, 3], [1, 0, 3, 2]]
    >>> res = aggregate(judges, "borda")
    >>> res.order.tolist(), (3 * res.scores).round(6).tolist()
    ([0, 1, 2, 3], [8.0, 6.0, 3.0, 1.0])
    >>> aggregate(judges, "copeland").scores.tolist()
    [3.0, 1.0, -1.0, -3.0]
    >>> aggregate(judges, "kemeny").order.tolist()
    [0, 1, 2, 3]
    """
    if method not in AGGREGATION_METHODS:
        raise ValueError(f"method must be one of {AGGREGATION_METHODS}")
    if not 0.0 <= float(damping) < 1.0:
        raise ValueError("damping must be in [0, 1)")
    jd = _judgements(rankings, weights, from_orders)
    n = jd.pref.shape[0]
    borda = jd.weights @ jd.points
    if n < 2:
        return Aggregation(np.arange(n), borda.astype(float))
    if method == "borda":
        scores = borda
    elif method == "copeland":
        scores = np.sign(np.round(jd.pref - jd.pref.T, 12)).sum(axis=1)
    elif method == "median":
        pos = (n - 1) - jd.points
        scores = np.array([(n - 1) - _weighted_median(pos[:, i], jd.weights) for i in range(n)])
    elif method == "mc4":
        scores = _mc4(jd.pref, float(damping))
    elif method == "kemeny":
        cost = jd.pref.T.copy()  # cost[i, j]: share of judges preferring j, i.e. against i before j
        start = _sorted(borda, borda)
        order = kemeny_exact(cost, max_n=exact_max_n) if n <= exact_max_n else kemeny_refine(start, cost)
        scores = (n - 1.0) - order_to_pos(order)
        return Aggregation(np.asarray(order, int), scores.astype(float))
    else:  # serialrank
        c = jd.pref - jd.pref.T
        if n < 3:
            scores = c.sum(axis=1)
        else:
            _, scores = _serial_scores(c)
    scores = np.asarray(scores, float)
    return Aggregation(_sorted(scores, borda), scores)


def compare_aggregations(
    rankings: Any,
    methods: Sequence[str] | None = None,
    weights: npt.ArrayLike | None = None,
    *,
    from_orders: bool | None = None,
    damping: float = 0.05,
    exact_max_n: int = 12,
) -> pd.DataFrame:
    """Compare rank aggregation methods on the same judges.

    For every method the aggregated order is compared with every judge by
    the Kendall distance: the number of item pairs that the aggregate puts
    in one sequence while the judge strictly prefers the other (ties of the
    judge never count).  The Kemeny cost is the weighted sum of these
    distances (weights scaled to sum to the number of judges, so equal
    weights give the plain sum); the Kemeny order has the smallest one.

    Parameters
    ----------
    rankings : list of orders, array-like or DataFrame of shape (n_judges, n_items)
        As in :func:`aggregate`.
    methods : sequence of str, optional
        Methods to compare; all of :data:`AGGREGATION_METHODS` by default.
    weights : array-like of shape (n_judges,), optional
    from_orders : bool, optional
    damping : float, default 0.05
    exact_max_n : int, default 12
        As in :func:`aggregate`.

    Returns
    -------
    pandas.DataFrame
        One row per method: ``kemeny_cost``, ``kendall_mean`` (weighted mean
        distance to the judges), ``kendall_max`` (the worst judge), ``top``
        (the first item), ``to_kemeny`` (distance to the Kemeny order, when
        it is among the methods) and one column per judge.  ``attrs["orders"]``
        and ``attrs["scores"]`` hold the orders and scores per method.

    Examples
    --------
    >>> judges = [[0, 1, 2, 3], [0, 2, 1, 3], [1, 0, 3, 2]]
    >>> tab = compare_aggregations(judges, ["borda", "kemeny"])
    >>> tab.loc["kemeny", ["judge_0", "judge_1", "judge_2", "kemeny_cost"]].tolist()
    [0.0, 1.0, 2.0, 3.0]
    """
    meths = list(AGGREGATION_METHODS) if methods is None else list(methods)
    jd = _judgements(rankings, weights, from_orders)
    m = len(jd.weights)
    rows = []
    orders: dict[str, np.ndarray] = {}
    scores: dict[str, np.ndarray] = {}
    for meth in meths:
        res = aggregate(rankings, meth, weights, from_orders=from_orders, damping=damping,
                        exact_max_n=exact_max_n)
        orders[meth], scores[meth] = res.order, res.scores
        pos = order_to_pos(res.order)
        before = (pos[:, None] < pos[None, :]).astype(float)  # before[i, j]: i ahead of j
        dist = np.einsum("ij,kji->k", before, jd.beats)  # judge k prefers j to i although i is ahead
        rows.append((meth, float((jd.weights * m) @ dist), float(jd.weights @ dist), float(dist.max()),
                     int(res.order[0]), *dist.tolist()))
    cols = ["method", "kemeny_cost", "kendall_mean", "kendall_max", "top", *jd.names]
    out = pd.DataFrame(rows, columns=cols).set_index("method")
    if "kemeny" in orders:
        out.insert(4, "to_kemeny", [kendall_tau_distance(orders[k], orders["kemeny"]) for k in out.index])
    out.attrs["orders"] = orders
    out.attrs["scores"] = scores
    return out
