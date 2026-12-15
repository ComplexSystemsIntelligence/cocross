"""Decision problems as linked tables, and crossings as decision conflicts.

Most multi-criteria decision methods already work with linked matrices: the
decision matrix (alternatives x criteria), stakeholder weights, the levels of
an AHP hierarchy, the blocks of an ANP supermatrix, the houses of quality of
QFD and the influence matrix of DEMATEL.  The builders here turn each into a
:class:`~cocross.Schema` that :class:`~cocross.CoCross` can order.

The analysis functions read crossings as conflicts.  Drawn as polylines over
the criterion axes (parallel coordinates), two alternatives cross between two
criteria exactly when the criteria rank them in opposite directions, so the
crossing count of a criterion pair is a trade-off count
(:func:`conflict_matrix`).  PROMETHEE II net flows (Brans and Vincke 1985,
doi:10.1287/mnsc.31.6.647)
are, with the usual criterion, the row-sum heuristic of the linear ordering
problem whose optimum is the crossing-optimal (weighted Kemeny) ranking of
the alternatives; :func:`promethee_vs_crossing` compares the two.
:func:`preference_matrix` and :func:`promethee_flows` offer the six
preference function types of Brans and Vincke, :func:`ahp_priorities` the
eigenvector and geometric-mean priorities with Saaty's
:func:`consistency_ratio`, and :func:`topsis` the closeness to the ideal of
Hwang and Yoon (1981).

Conventions: ``performance`` is always the decision matrix of shape
``(n_alternatives, n_criteria)``, larger is better unless ``maximise`` says
otherwise for a criterion.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd

from .rank import kemeny_exact, kemeny_refine, kendall_tau_distance, linear_ordering_cost
from .schema import Schema

__all__ = [
    "decision_chain",
    "ahp_priorities",
    "consistency_ratio",
    "RANDOM_INDEX",
    "ahp_tree",
    "ahp_global_priorities",
    "anp_supermatrix",
    "anp_limit_priorities",
    "qfd_houses",
    "qfd_propagate",
    "dematel",
    "preference_matrix",
    "promethee_flows",
    "PREFERENCE_FUNCTIONS",
    "topsis",
    "PrometheeComparison",
    "promethee_vs_crossing",
    "conflict_matrix",
    "conflict_index",
    "axis_order",
    "trade_off_pairs",
]


# ---------------------------------------------------------------- helpers
def _frame(
    x: Any, rows: Sequence[str] | None, cols: Sequence[str] | None, rdef: str, cdef: str
) -> pd.DataFrame:
    if isinstance(x, pd.DataFrame):
        df = x.astype(float).copy()
        if rows is not None:
            df.index = list(rows)
        if cols is not None:
            df.columns = list(cols)
    else:
        a = np.asarray(x, float)
        if a.ndim == 1:
            a = a[None, :]
        r = list(rows) if rows is not None else [f"{rdef}{i}" for i in range(a.shape[0])]
        c = list(cols) if cols is not None else [f"{cdef}{j}" for j in range(a.shape[1])]
        df = pd.DataFrame(a, index=r, columns=c)
    df.index = [str(v) for v in df.index]
    df.columns = [str(v) for v in df.columns]
    return df


def _mat(x: Any) -> Any:
    """Keep DataFrames and sparse matrices (labels, sparsity); make anything else an array."""
    import scipy.sparse as sp

    if isinstance(x, pd.DataFrame) or sp.issparse(x):
        return x
    return np.asarray(x, float)


def _oriented_performance(performance: Any, maximise: Any = None) -> pd.DataFrame:
    df = _frame(performance, None, None, "a", "c")
    if maximise is not None:
        mx = np.broadcast_to(np.asarray(maximise, bool), (df.shape[1],))
        df = df.copy()
        df.loc[:, ~mx] = -df.loc[:, ~mx]
    return df


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    lo, hi = df.min(axis=0), df.max(axis=0)
    span = (hi - lo).replace(0, 1.0)
    return (df - lo) / span


def _weights(weights: Any, m: int) -> np.ndarray:
    w = np.ones(m) if weights is None else np.asarray(weights, float).ravel()
    if len(w) != m:
        raise ValueError("one weight per criterion is needed")
    if (w < 0).any() or w.sum() <= 0:
        raise ValueError("weights must be non-negative and not all zero")
    return w / w.sum()


# --------------------------------------------------------------- builders
def decision_chain(
    stakeholder_weights: Any,
    performance: Any,
    stakeholders: Sequence[str] | None = None,
    criteria: Sequence[str] | None = None,
    alternatives: Sequence[str] | None = None,
    maximise: Any = None,
    normalise: bool = True,
    names: tuple[str, str, str] = ("stakeholder", "criterion", "alternative"),
) -> Schema:
    """A stakeholder - criterion - alternative chain.

    Parameters
    ----------
    stakeholder_weights : array-like of shape (n_stakeholders, n_criteria)
        Weight every stakeholder (decision maker, group) gives every criterion.
    performance : array-like of shape (n_alternatives, n_criteria)
        The decision matrix.
    stakeholders, criteria, alternatives : sequence of str, optional
        Element names (DataFrame labels are used when given).
    maximise : bool or sequence of bool, optional
        Benefit (True) or cost (False) criteria; costs are reversed.
    normalise : bool, default True
        Rescale every criterion to ``[0, 1]`` (min-max), so that a link
        weight is the alternative's relative performance.
    names : tuple of str
        Set names.

    Returns
    -------
    Schema
        Relations ``"weights"`` (stakeholder x criterion) and
        ``"performance"`` (criterion x alternative).
    """
    perf = _oriented_performance(performance, maximise)
    if alternatives is not None:
        perf.index = list(alternatives)
    if criteria is not None:
        perf.columns = list(criteria)
    if normalise:
        perf = _normalise_columns(perf)
    sw = _frame(stakeholder_weights, stakeholders, list(perf.columns), "s", "c")
    if sw.shape[1] != perf.shape[1]:
        raise ValueError("stakeholder weights and performance differ in the number of criteria")
    s_n, c_n, a_n = names
    s = Schema()
    s.add_set(s_n, list(sw.index))
    s.add_set(c_n, list(perf.columns))
    s.add_set(a_n, list(perf.index))
    s.add_relation(s_n, c_n, sw.to_numpy(), name="weights")
    s.add_relation(c_n, a_n, perf.to_numpy().T, name="performance")
    return s


#: Saaty's random consistency index by matrix size (Saaty 1990, doi:10.1016/0377-2217(90)90057-i);
#: sizes above 10 use 1.51.
RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def _pairwise(pairwise: Any) -> np.ndarray:
    a = pairwise.to_numpy(float) if isinstance(pairwise, pd.DataFrame) else np.asarray(pairwise, float)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError("a square pairwise comparison matrix is needed")
    return a


def consistency_ratio(pairwise: Any) -> float:
    """Saaty's consistency ratio of a pairwise comparison matrix.

    The principal eigenvalue ``lambda_max`` of a positive reciprocal matrix
    is at least ``n`` and equals ``n`` exactly when the judgements are
    consistent (``a_ij a_jk = a_ik``).  The consistency index is
    ``CI = (lambda_max - n) / (n - 1)`` and the ratio divides it by the
    random index ``RI(n)``, the mean ``CI`` of random reciprocal matrices
    (:data:`RANDOM_INDEX`, Saaty's table; 1.51 above ten items).  Saaty's
    rule of thumb accepts ``CR <= 0.1``.

    Parameters
    ----------
    pairwise : array-like of shape (n, n)
        Reciprocal matrix, ``a_ij`` = how many times ``i`` is preferred to ``j``.

    Returns
    -------
    float
        The consistency ratio (0 for ``n <= 2``, which is always consistent).

    References
    ----------
    Saaty, T. L. (1977). A scaling method for priorities in hierarchical
    structures. *J. Mathematical Psychology* 15(3), 234-281.
    doi:10.1016/0022-2496(77)90033-5

    Saaty, T. L. (1990). How to make a decision: the analytic hierarchy
    process. *European J. Operational Research*. doi:10.1016/0377-2217(90)90057-i

    Examples
    --------
    One inconsistent judgement: A is 2 times B, B is 2 times C, but A only 2
    times C.  ``lambda_max = 3.054``, ``CI = 0.027``, ``CR = 0.027 / 0.58``.

    >>> round(consistency_ratio([[1, 2, 2], [1/2, 1, 2], [1/2, 1/2, 1]]), 3)
    0.046
    >>> consistency_ratio([[1, 2, 4], [1/2, 1, 2], [1/4, 1/2, 1]]) < 1e-12
    True
    """
    a = _pairwise(pairwise)
    n = a.shape[0]
    if n <= 2:
        return 0.0
    lam = float(np.max(np.linalg.eigvals(a).real))
    ci = (lam - n) / (n - 1)
    return float(max(ci, 0.0) / RANDOM_INDEX.get(n, 1.51))


def ahp_priorities(pairwise: Any, method: str = "eigen") -> tuple[np.ndarray, float]:
    """Priorities and consistency ratio of an AHP pairwise comparison matrix.

    ``"eigen"`` (Saaty) takes the principal right eigenvector of the matrix;
    ``"geometric"`` takes the geometric mean of every row (the logarithmic
    least-squares solution of Crawford and Williams 1985,
    doi:10.1016/0022-2496(85)90002-1).  Both are scaled to sum to one and coincide for a
    consistent matrix.  The consistency ratio is Saaty's
    (:func:`consistency_ratio`), a property of the matrix, whichever
    priorities are used.

    Parameters
    ----------
    pairwise : array-like of shape (n, n)
        Reciprocal matrix, ``a_ij`` = how many times ``i`` is preferred to ``j``.
    method : {"eigen", "geometric"}, default "eigen"

    Returns
    -------
    priorities : ndarray of shape (n,)
        Summing to one.
    consistency_ratio : float
        Saaty's CR (0 for ``n <= 2``).

    Examples
    --------
    >>> a = [[1, 3, 5], [1/3, 1, 3], [1/5, 1/3, 1]]
    >>> w, cr = ahp_priorities(a, method="geometric")
    >>> w.round(3).tolist(), round(cr, 3)
    ([0.637, 0.258, 0.105], 0.033)
    """
    a = _pairwise(pairwise)
    if method == "eigen":
        vals, vecs = np.linalg.eig(a)
        k = int(np.argmax(vals.real))
        v = np.abs(vecs[:, k].real)
    elif method == "geometric":
        if (a <= 0).any():
            raise ValueError("geometric priorities need positive comparisons")
        v = np.exp(np.log(a).mean(axis=1))
    else:
        raise ValueError("method must be 'eigen' or 'geometric'")
    return v / v.sum(), consistency_ratio(a)


def ahp_tree(
    levels: Sequence[Any],
    names: Sequence[str] | None = None,
    labels: Mapping[str, Sequence[str]] | None = None,
) -> Schema:
    """An AHP hierarchy as a chain of local priority matrices.

    Parameters
    ----------
    levels : sequence of array-like
        Local priorities level by level: ``levels[0]`` is goal x criteria
        (shape ``(1, n_1)``), ``levels[1]`` criteria x sub-criteria, ...,
        the last one ... x alternatives.  Row ``i`` of a level holds the
        priorities of the next level's elements under element ``i``.
    names : sequence of str, optional
        Set names, one more than the levels; default ``goal``,
        ``criterion``, ``subcriterion``, ..., ``alternative``.
    labels : dict of str to sequence of str, optional
        Element names per set.

    Returns
    -------
    Schema
        A chain (a tree when drawn per parent).
    """
    mats = [np.atleast_2d(np.asarray(x, float)) for x in levels]
    for a, b in zip(mats[:-1], mats[1:]):
        if a.shape[1] != b.shape[0]:
            raise ValueError("consecutive levels do not fit")
    k = len(mats)
    if names is None:
        mid = ["criterion"] + [f"subcriterion{i}" if k > 3 else "subcriterion" for i in range(1, k - 1)]
        names = ["goal"] + mid[: k - 1] + ["alternative"]
    names = list(names)
    if len(names) != k + 1:
        raise ValueError("give one name per set (levels + 1)")
    s = Schema()
    sizes = [mats[0].shape[0]] + [m.shape[1] for m in mats]
    for nm, n in zip(names, sizes):
        lab = None if labels is None else labels.get(nm)
        s.add_set(nm, labels=lab, n=n)
    for i, m in enumerate(mats):
        s.add_relation(names[i], names[i + 1], m, name=f"{names[i]}-{names[i + 1]}")
    return s


def ahp_global_priorities(levels: Sequence[Any]) -> np.ndarray:
    """Global priorities of the last level: the product of the local levels.

    Parameters
    ----------
    levels : sequence of array-like
        As in :func:`ahp_tree`.

    Returns
    -------
    ndarray
        Priorities of the last level (rows of the first level summed).
    """
    out = np.atleast_2d(np.asarray(levels[0], float))
    for m in levels[1:]:
        out = out @ np.atleast_2d(np.asarray(m, float))
    return out.sum(axis=0)


def anp_supermatrix(
    clusters: Mapping[str, Any],
    blocks: Mapping[tuple[str, str], Any],
    context: Sequence[tuple[str, str]] = (),
) -> Schema:
    """An ANP network: one set per cluster, one relation per supermatrix block.

    Parameters
    ----------
    clusters : dict of str to sequence of str or int
        Element names (or the number of elements) of every cluster.
    blocks : dict of (str, str) to array-like
        ``blocks[(a, b)]`` has shape ``(n_a, n_b)``: the influence between
        the elements of cluster ``a`` and of cluster ``b`` (in the ANP
        supermatrix this is the block of rows ``a`` and columns ``b``).
        ``(a, a)`` gives an inner-dependence (one-mode) relation.  Feedback
        makes the schema a cycle or a general graph.
    context : sequence of (str, str)
        Blocks to add with the ``"context"`` role (weaker pull).

    Returns
    -------
    Schema
    """
    s = Schema()
    for nm, lab in clusters.items():
        if isinstance(lab, (int, np.integer)):
            s.add_set(nm, n=int(lab))
        else:
            s.add_set(nm, list(lab))
    for (a, b), m in blocks.items():
        role = "context" if (a, b) in set(map(tuple, context)) else "core"
        s.add_relation(a, b, _mat(m), name=f"{a}->{b}", role=role)
    return s


def anp_limit_priorities(
    clusters: Mapping[str, Any],
    blocks: Mapping[tuple[str, str], Any],
    cluster_weights: Mapping[tuple[str, str], float] | None = None,
    max_power: int = 1000,
    tol: float = 1e-12,
) -> dict[str, np.ndarray]:
    """Limit priorities of an ANP supermatrix (Cesaro mean of its powers).

    Parameters
    ----------
    clusters, blocks
        As in :func:`anp_supermatrix`; ``blocks[(a, b)]`` is the supermatrix
        block of rows ``a`` and columns ``b``.
    cluster_weights : dict of (str, str) to float, optional
        Weights of the blocks; by default every column is simply normalised.
    max_power : int, default 1000
    tol : float, default 1e-12

    Returns
    -------
    dict of str to ndarray
        Priorities of every cluster's elements (normalised within the cluster).
    """
    names = list(clusters)
    size = {nm: (int(v) if isinstance(v, (int, np.integer)) else len(v)) for nm, v in clusters.items()}
    off = np.cumsum([0] + [size[nm] for nm in names])
    idx = {nm: (off[i], off[i + 1]) for i, nm in enumerate(names)}
    n = int(off[-1])
    w = np.zeros((n, n))
    for (a, b), m in blocks.items():
        cw = 1.0 if cluster_weights is None else float(cluster_weights.get((a, b), 1.0))
        ra, rb = idx[a], idx[b]
        w[ra[0]:ra[1], rb[0]:rb[1]] = cw * np.abs(np.asarray(m, float))
    cs = w.sum(axis=0)
    w = np.where(cs > 0, w / np.where(cs > 0, cs, 1.0), 0.0)
    x = np.full(n, 1.0 / n)
    acc = np.zeros(n)
    prev = None
    for t in range(1, max_power + 1):
        x = w @ x
        if x.sum() > 0:
            x = x / x.sum()
        acc += x
        mean = acc / t
        if prev is not None and np.abs(mean - prev).max() < tol:
            break
        prev = mean
    mean = acc / max(t, 1)
    out = {}
    for nm in names:
        v = mean[idx[nm][0]:idx[nm][1]]
        out[nm] = v / v.sum() if v.sum() > 0 else v
    return out


def qfd_houses(
    matrices: Sequence[Any],
    roof: Any = None,
    names: Sequence[str] | None = None,
    roof_set: str | None = None,
    roof_coupling: float = 0.5,
) -> Schema:
    """The houses of quality of QFD as a chain with a signed roof.

    Parameters
    ----------
    matrices : sequence of array-like
        Relationship matrices of the houses: needs x characteristics,
        characteristics x parts, parts x processes, processes x operations
        (any number of houses; DataFrames give labels).
    roof : array-like of shape (n, n), optional
        The signed correlation roof (positive: synergy, negative: conflict).
    names : sequence of str, optional
        Set names; default ``need``, ``characteristic``, ``part``,
        ``process``, ``operation``.
    roof_set : str, optional
        The set the roof belongs to; default the second set
        (characteristics).
    roof_coupling : float, default 0.5
        Strength of the roof as a context relation.

    Returns
    -------
    Schema
        A chain ``house1``, ``house2``, ... and the one-mode signed ``roof``.
    """
    default = ["need", "characteristic", "part", "process", "operation"]
    k = len(matrices)
    names = list(names) if names is not None else (default + [f"level{i}" for i in range(5, k + 1)])[: k + 1]
    if len(names) != k + 1:
        raise ValueError("give one set name per level (houses + 1)")
    s = Schema()
    for i, m in enumerate(matrices):
        s.add_relation(names[i], names[i + 1], _mat(m), name=f"house{i + 1}")
    if roof is not None:
        rs = roof_set or names[1]
        r = np.asarray(roof, float)
        r = 0.5 * (r + r.T)
        np.fill_diagonal(r, 0.0)
        s.add_relation(rs, rs, r, name="roof", role="context", coupling=roof_coupling, signed=True)
    return s


def qfd_propagate(importance: Sequence[float], matrices: Sequence[Any]) -> list[np.ndarray]:
    """Carry the importance of the needs through the houses.

    Parameters
    ----------
    importance : sequence of float
        Importance of the needs.
    matrices : sequence of array-like
        As in :func:`qfd_houses`.

    Returns
    -------
    list of ndarray
        Normalised importance of every level (first = the needs); usable as
        anchors (``schema.anchor(name, target=-importance)``).
    """
    v = np.asarray(importance, float)
    out = [v / v.sum()]
    for m in matrices:
        v = v @ np.abs(np.asarray(m, float))
        out.append(v / v.sum() if v.sum() > 0 else v)
    return out


def dematel(
    direct: Any,
    labels: Sequence[str] | None = None,
    name: str = "factor",
    threshold: float | str | None = None,
) -> tuple[Schema, pd.DataFrame]:
    """DEMATEL total relations as a one-mode schema.

    The direct influence matrix ``A`` is scaled by the larger of its largest
    row and column sums, ``X = A / s``; the total relation matrix is
    ``T = X (I - X)^-1``; ``D`` and ``R`` are its row and column sums.
    ``D + R`` (prominence) and ``D - R`` (relation: causes positive, effects
    negative) are returned with the schema.

    Parameters
    ----------
    direct : array-like of shape (n, n)
        Direct influence of factor ``i`` on factor ``j``.
    labels : sequence of str, optional
    name : str, default "factor"
        Set name.
    threshold : float or "mean", optional
        Drop the total relations below it (``"mean"``: the mean of ``T``).

    Returns
    -------
    schema : Schema
        One set, one one-mode relation ``"total"``.
    table : pandas.DataFrame
        ``D``, ``R``, ``D+R``, ``D-R`` and ``group`` (cause / effect) per factor.
    """
    a = np.asarray(direct, float)
    n = a.shape[0]
    if a.shape != (n, n):
        raise ValueError("a square direct influence matrix is needed")
    if labels is not None:
        lab = list(labels)
    elif isinstance(direct, pd.DataFrame):
        lab = [str(x) for x in direct.index]
    else:
        lab = [f"{name}{i}" for i in range(n)]
    sc = max(a.sum(axis=1).max(), a.sum(axis=0).max())
    x = a / sc if sc > 0 else a
    t = x @ np.linalg.inv(np.eye(n) - x)
    d, r = t.sum(axis=1), t.sum(axis=0)
    tt = t.copy()
    if threshold is not None:
        thr = t.mean() if threshold == "mean" else float(threshold)
        tt[tt < thr] = 0.0
    np.fill_diagonal(tt, 0.0)
    s = Schema()
    s.add_set(name, lab)
    s.add_relation(name, name, tt, name="total")
    tab = pd.DataFrame({"D": d, "R": r, "D+R": d + r, "D-R": d - r}, index=lab)
    tab["group"] = np.where(tab["D-R"] > 0, "cause", "effect")
    return s, tab


# --------------------------------------------------------------- PROMETHEE
PREFERENCE_FUNCTIONS = ("usual", "u-shape", "v-shape", "level", "linear", "gaussian")


def _preference(d: np.ndarray, kind: str, q: float, p: float, s: float) -> np.ndarray:
    """Preference degree in [0, 1] of a difference ``d`` (one criterion)."""
    if kind == "usual":
        return (d > 0).astype(float)
    if kind == "u-shape":
        return (d > q).astype(float)
    if kind == "v-shape":
        return np.clip(d / p, 0.0, 1.0)
    if kind == "level":
        return np.where(d > p, 1.0, np.where(d > q, 0.5, 0.0))
    if kind == "linear":
        return np.clip((d - q) / (p - q), 0.0, 1.0)
    # gaussian
    return np.where(d > 0, 1.0 - np.exp(-(d**2) / (2.0 * s**2)), 0.0)


def preference_matrix(
    performance: Any,
    weights: Any = None,
    preference: str | Sequence[str] = "usual",
    q: Any = None,
    p: Any = None,
    maximise: Any = None,
    s: Any = None,
) -> np.ndarray:
    """Aggregated PROMETHEE preference ``pi[i, j]`` of alternative ``i`` over ``j``.

    For every criterion ``k`` the difference ``d = g_k(i) - g_k(j)`` is turned
    into a preference degree ``P_k(d)`` in ``[0, 1]`` by one of the six
    generalised criteria of Brans and Vincke (1985, doi:10.1287/mnsc.31.6.647)
    (all are 0 for ``d <= 0``):

    ``"usual"``
        1 for any ``d > 0``;
    ``"u-shape"`` (quasi-criterion)
        1 when ``d > q``, else 0;
    ``"v-shape"`` (linear preference)
        ``d / p`` up to ``p``, then 1;
    ``"level"``
        0 up to ``q``, 1/2 between ``q`` and ``p``, 1 above ``p``;
    ``"linear"`` (V-shape with indifference)
        0 up to ``q``, ``(d - q) / (p - q)`` between, 1 above ``p``;
    ``"gaussian"``
        ``1 - exp(-d**2 / (2 s**2))``.

    ``pi[i, j] = sum_k w_k P_k(g_k(i) - g_k(j))``.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    weights : array-like of shape (n_criteria,), optional
        Normalised to sum one; equal when omitted.
    preference : str or sequence of str, default "usual"
        One of the six types, or one type per criterion.
    q, p, s : float or array-like of shape (n_criteria,), optional
        Indifference threshold (default 0), preference threshold (default 1)
        and Gaussian spread (default ``(q + p) / 2``), in the units of each
        criterion.  ``"v-shape"`` needs ``p > 0``, ``"level"`` and
        ``"linear"`` need ``p > q``, ``"gaussian"`` needs ``s > 0``.
    maximise : bool or sequence of bool, optional

    Returns
    -------
    ndarray of shape (n, n)

    Examples
    --------
    Two alternatives and one criterion with difference 0.6: the usual
    criterion gives 1, the V-shape with ``p = 1`` gives 0.6, the level
    criterion with ``q = 0.5`` and ``p = 1`` gives 1/2.

    >>> g = [[1.6], [1.0]]
    >>> [round(float(preference_matrix(g, preference=t, q=0.5, p=1.0)[0, 1]), 6)
    ...  for t in ("usual", "v-shape", "level")]
    [1.0, 0.6, 0.5]
    """
    g = _oriented_performance(performance, maximise).to_numpy()
    n, m = g.shape
    w = _weights(weights, m)
    kinds = [preference] * m if isinstance(preference, str) else list(preference)
    if len(kinds) != m:
        raise ValueError("give one preference type, or one per criterion")
    bad = [k for k in kinds if k not in PREFERENCE_FUNCTIONS]
    if bad:
        raise ValueError(f"preference must be one of {PREFERENCE_FUNCTIONS}")
    qq = np.broadcast_to(np.asarray(0.0 if q is None else q, float), (m,))
    pp = np.broadcast_to(np.asarray(1.0 if p is None else p, float), (m,))
    ss = np.broadcast_to(np.asarray(0.5 * (qq + pp) if s is None else s, float), (m,))
    d = g[:, None, :] - g[None, :, :]  # d[i, j, k] = g_k(i) - g_k(j)
    pk = np.empty_like(d)
    for k, kind in enumerate(kinds):
        if kind in ("linear", "level") and pp[k] <= qq[k]:
            raise ValueError(f"the {kind} criterion needs p > q")
        if kind == "v-shape" and pp[k] <= 0:
            raise ValueError("the v-shape criterion needs p > 0")
        if kind == "gaussian" and ss[k] <= 0:
            raise ValueError("the gaussian criterion needs s > 0")
        pk[:, :, k] = _preference(d[:, :, k], kind, float(qq[k]), float(pp[k]), float(ss[k]))
    return pk @ w


def promethee_flows(
    performance: Any,
    weights: Any = None,
    preference: str | Sequence[str] = "usual",
    q: Any = None,
    p: Any = None,
    maximise: Any = None,
    s: Any = None,
) -> pd.DataFrame:
    """PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647).

    ``phi_plus(i)`` is the mean preference of ``i`` over the others,
    ``phi_minus(i)`` the mean preference of the others over ``i``, and the
    net flow ``phi = phi_plus - phi_minus`` ranks the alternatives.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    weights, preference, q, p, maximise, s
        As in :func:`preference_matrix` (six preference function types).

    Returns
    -------
    pandas.DataFrame
        ``phi_plus``, ``phi_minus``, ``phi`` (net flow) and ``rank``
        (1 = best) per alternative.

    Examples
    --------
    >>> promethee_flows([[3, 1], [2, 2], [1, 3]])["rank"].tolist()
    [1, 1, 1]
    >>> promethee_flows([[3, 1], [2, 2], [1, 3]], weights=[2, 1], preference="v-shape", p=2)["rank"].tolist()
    [1, 2, 3]
    """
    perf = _oriented_performance(performance, None)
    pi = preference_matrix(performance, weights, preference, q, p, maximise, s)
    n = pi.shape[0]
    plus = pi.sum(axis=1) / max(n - 1, 1)
    minus = pi.sum(axis=0) / max(n - 1, 1)
    phi = plus - minus
    out = pd.DataFrame({"phi_plus": plus, "phi_minus": minus, "phi": phi}, index=perf.index)
    out["rank"] = pd.Series(-np.round(phi, 12), index=out.index).rank(method="min").astype(int)
    return out


def topsis(performance: Any, weights: Any = None, maximise: Any = None) -> pd.DataFrame:
    """TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981).

    Each criterion column is divided by its Euclidean norm (vector
    normalisation, ``r_ij = x_ij / sqrt(sum_i x_ij**2)``) and multiplied by
    its weight.  The ideal alternative takes the best value of every column
    (largest for a benefit criterion, smallest for a cost criterion), the
    anti-ideal the worst.  ``d_plus`` and ``d_minus`` are the Euclidean
    distances to them and the closeness ``d_minus / (d_plus + d_minus)`` is
    1 for the ideal and 0 for the anti-ideal; higher is better.

    Parameters
    ----------
    performance : array-like or DataFrame of shape (n_alternatives, n_criteria)
        The decision matrix (raw values; costs are not to be negated).
    weights : array-like of shape (n_criteria,), optional
        Normalised to sum one; equal when omitted.
    maximise : bool or sequence of bool, optional
        Benefit (True, default) or cost (False) criteria.

    Returns
    -------
    pandas.DataFrame
        ``d_plus``, ``d_minus``, ``closeness`` and ``rank`` (1 = best) per
        alternative.

    References
    ----------
    Hwang, C.-L. and Yoon, K. (1981). *Multiple Attribute Decision Making:
    Methods and Applications.* Lecture Notes in Economics and Mathematical
    Systems 186, Springer. doi:10.1007/978-3-642-48318-9

    Examples
    --------
    Two benefit criteria with equal weight.  After normalisation and
    weighting, ``b`` = (0.401, 0.436) is best on both, so it is the ideal;
    the anti-ideal is (0.134, 0.109).  ``a`` lies 0.345 from the ideal and
    0.109 from the anti-ideal, closeness 0.109 / 0.454 = 0.240.

    >>> t = topsis([[1, 2], [3, 4], [2, 1]])
    >>> t["closeness"].round(3).tolist(), t["rank"].tolist()
    ([0.24, 1.0, 0.274], [3, 1, 2])
    """
    df = _frame(performance, None, None, "a", "c")
    x = df.to_numpy(float)
    n, m = x.shape
    w = _weights(weights, m)
    mx = np.ones(m, bool) if maximise is None else np.broadcast_to(np.asarray(maximise, bool), (m,))
    norm = np.sqrt((x**2).sum(axis=0))
    v = w * np.where(norm > 0, x / np.where(norm > 0, norm, 1.0), 0.0)
    ideal = np.where(mx, v.max(axis=0), v.min(axis=0))
    anti = np.where(mx, v.min(axis=0), v.max(axis=0))
    dp = np.sqrt(((v - ideal) ** 2).sum(axis=1))
    dm = np.sqrt(((v - anti) ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        cl = np.where(dp + dm > 0, dm / np.where(dp + dm > 0, dp + dm, 1.0), 0.0)
    out = pd.DataFrame({"d_plus": dp, "d_minus": dm, "closeness": cl}, index=df.index)
    out["rank"] = pd.Series(-np.round(cl, 12), index=out.index).rank(method="min").astype(int)
    return out


@dataclass
class PrometheeComparison:
    """PROMETHEE II net-flow ranking against the crossing-optimal ranking.

    Attributes
    ----------
    net_flow_order : ndarray of int
        Alternatives by decreasing net flow.
    crossing_order : ndarray of int
        Order minimising the weighted number of disagreeing criteria
        (exact for small problems, local optimum otherwise).
    kendall_distance : float
        Pairs ranked differently by the two orders.
    net_flow_cost, crossing_cost : float
        Linear ordering cost ``sum_{i before j} c_ij`` of the two orders.
    cost : ndarray of shape (n, n)
        ``c_ij``: weight of the criteria preferring ``j`` over ``i``.
    net_preference : ndarray of shape (n, n)
        ``a_ij = c_ij - c_ji``; sorting by its row sums gives the net flows.
    exact : bool
        Whether the crossing order is proven optimal.
    labels : list of str
        Alternative names.
    """

    net_flow_order: np.ndarray
    crossing_order: np.ndarray
    kendall_distance: float
    net_flow_cost: float
    crossing_cost: float
    cost: np.ndarray
    net_preference: np.ndarray
    exact: bool
    labels: list[str]

    def __repr__(self) -> str:
        return (
            f"PrometheeComparison(n={len(self.labels)}, kendall_distance={self.kendall_distance:g}, "
            f"net_flow_cost={self.net_flow_cost:.4f}, crossing_cost={self.crossing_cost:.4f}, "
            f"exact={self.exact})"
        )

    def table(self) -> pd.DataFrame:
        """Ranks of every alternative under both orders.

        Returns
        -------
        pandas.DataFrame
            Columns ``net_flow_rank`` and ``crossing_rank``, indexed by label.
        """
        n = len(self.labels)
        r1 = np.empty(n, int)
        r1[self.net_flow_order] = np.arange(1, n + 1)
        r2 = np.empty(n, int)
        r2[self.crossing_order] = np.arange(1, n + 1)
        return pd.DataFrame({"net_flow_rank": r1, "crossing_rank": r2}, index=self.labels)


def promethee_vs_crossing(
    performance: Any,
    weights: Any = None,
    maximise: Any = None,
    exact_max_n: int = 10,
) -> PrometheeComparison:
    """Compare the PROMETHEE II ranking with the crossing-optimal ranking.

    With the usual criterion, ``c_ij = sum_k w_k [g_k(j) > g_k(i)]`` is the
    weight of the criteria that disagree with putting ``i`` before ``j``,
    i.e. the crossings between the consensus axis and the criterion axes
    that the pair ``(i, j)`` causes.  The crossing-optimal ranking solves
    the linear ordering problem with cost ``c``.  The net flow satisfies
    ``phi_i = -(1 / (n - 1)) sum_j a_ij`` with ``a_ij = c_ij - c_ji``, so the
    PROMETHEE II ranking is the row-sum heuristic of that problem.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    weights : array-like of shape (n_criteria,), optional
    maximise : bool or sequence of bool, optional
    exact_max_n : int, default 10
        Solve exactly (dynamic programming over subsets) up to this size;
        otherwise insertion local search from the net-flow order.

    Returns
    -------
    PrometheeComparison
    """
    perf = _oriented_performance(performance, maximise)
    pi = preference_matrix(perf.to_numpy(), weights, "usual")
    cost = pi.T.copy()  # c_ij = pi(j, i)
    a = cost - cost.T
    n = len(cost)
    flows = (pi.sum(1) - pi.sum(0)) / max(n - 1, 1)
    nf = np.lexsort((np.arange(n), -np.round(flows, 12)))
    if n <= exact_max_n:
        co = kemeny_exact(cost, max_n=exact_max_n)
        exact = True
    else:
        co = kemeny_refine(nf, cost)
        exact = False
    return PrometheeComparison(
        net_flow_order=nf,
        crossing_order=co,
        kendall_distance=kendall_tau_distance(nf, co),
        net_flow_cost=linear_ordering_cost(nf, cost),
        crossing_cost=linear_ordering_cost(co, cost),
        cost=cost,
        net_preference=a,
        exact=exact,
        labels=list(perf.index),
    )


# ----------------------------------------------------------------- conflict
def _sign_stack(g: np.ndarray) -> np.ndarray:
    n, m = g.shape
    iu = np.triu_indices(n, 1)
    return np.sign(g[iu[0], :] - g[iu[1], :])  # (pairs, m)


def conflict_matrix(
    performance: Any,
    maximise: Any = None,
    normalized: bool = False,
) -> pd.DataFrame:
    """Crossings between every pair of criterion axes.

    Entry ``(k, l)`` is the number of alternative pairs that criteria ``k``
    and ``l`` rank in opposite directions (discordant pairs); drawn as
    parallel coordinates these are the crossings between the two axes.
    Ties on either criterion are not conflicts.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    maximise : bool or sequence of bool, optional
        Cost criteria are reversed first.
    normalized : bool, default False
        Divide by the number of alternative pairs.

    Returns
    -------
    pandas.DataFrame of shape (n_criteria, n_criteria)
    """
    perf = _oriented_performance(performance, maximise)
    g = perf.to_numpy()
    n = g.shape[0]
    s = _sign_stack(g)
    both = np.abs(s).T @ np.abs(s)
    agree = s.T @ s
    disc = (both - agree) / 2.0
    if normalized and n > 1:
        disc = disc / (n * (n - 1) / 2)
    return pd.DataFrame(disc, index=perf.columns, columns=perf.columns)


def conflict_index(performance: Any, weights: Any = None, maximise: Any = None) -> float:
    """Normalised conflict of a decision problem.

    The weighted crossings of all criterion pairs divided by their
    expectation when the criteria ranked the alternatives independently at
    random: 0 when all criteria agree, about 1 for unrelated criteria, above
    1 for systematically opposed criteria.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    weights : array-like of shape (n_criteria,), optional
    maximise : bool or sequence of bool, optional

    Returns
    -------
    float
    """
    perf = _oriented_performance(performance, maximise)
    g = perf.to_numpy()
    n, m = g.shape
    if n < 2 or m < 2:
        return 0.0
    w = _weights(weights, m)
    s = _sign_stack(g)
    nz = np.abs(s)
    disc = (nz.T @ nz - s.T @ s) / 2.0
    pairs = n * (n - 1) / 2
    untied = nz.sum(axis=0)
    expected = 0.5 * np.outer(untied, untied) / pairs
    ww = np.outer(w, w)
    iu = np.triu_indices(m, 1)
    den = float((ww * expected)[iu].sum())
    return float((ww * disc)[iu].sum() / den) if den > 0 else 0.0


def axis_order(
    conflict: Any,
    exact_max_n: int = 12,
) -> tuple[np.ndarray, float]:
    """Order of the criterion axes with the fewest crossings between neighbours.

    In parallel coordinates only adjacent axes are compared, so the best axis
    order is a shortest Hamiltonian path through the conflict matrix: it
    puts criteria that agree next to each other and shows every trade-off
    between neighbours only once.

    Parameters
    ----------
    conflict : array-like or DataFrame of shape (m, m)
        Symmetric conflict (crossing) matrix with a zero diagonal, e.g. from
        :func:`conflict_matrix`; anything else is read as a decision matrix
        of shape ``(n_alternatives, m)`` and its conflict matrix is used.
    exact_max_n : int, default 12
        Held-Karp dynamic programme up to this size; nearest-neighbour starts
        with 2-opt improvement above it.

    Returns
    -------
    order : ndarray of int
        Axis (criterion) order.
    crossings : float
        Sum of the conflicts of adjacent axes.
    """
    c = conflict.to_numpy(float) if isinstance(conflict, pd.DataFrame) else np.asarray(conflict, float)
    square = c.ndim == 2 and c.shape[0] == c.shape[1]
    if not (square and np.allclose(c, c.T) and np.allclose(np.diag(c), 0.0)):
        c = conflict_matrix(conflict).to_numpy()
    c = 0.5 * (c + c.T)
    m = c.shape[0]
    if m <= 2:
        o = np.arange(m)
        return o, float(sum(c[o[i], o[i + 1]] for i in range(m - 1)))
    if m <= exact_max_n:
        full = 1 << m
        dp = np.full((full, m), np.inf)
        par = np.full((full, m), -1, dtype=int)
        for v in range(m):
            dp[1 << v, v] = 0.0
        for s in range(full):
            row = dp[s]
            if not np.isfinite(row).any():
                continue
            for v in np.nonzero(np.isfinite(row))[0]:
                for u in range(m):
                    if s & (1 << u):
                        continue
                    t = s | (1 << u)
                    val = row[v] + c[v, u]
                    if val < dp[t, u]:
                        dp[t, u] = val
                        par[t, u] = v
        last = int(np.argmin(dp[full - 1]))
        path = []
        s = full - 1
        v = last
        while v >= 0:
            path.append(v)
            pv = par[s, v]
            s &= ~(1 << v)
            v = int(pv)
        o = np.asarray(path[::-1], int)
    else:
        best_o, best_v = None, np.inf
        for start in range(m):
            o_l = [start]
            left = set(range(m)) - {start}
            while left:
                nxt = min(left, key=lambda u: c[o_l[-1], u])
                o_l.append(nxt)
                left.remove(nxt)
            improved = True
            while improved:
                improved = False
                for i in range(0, m - 1):
                    for j in range(i + 1, m):
                        cand = o_l[:i] + o_l[i:j + 1][::-1] + o_l[j + 1:]
                        if _path_len(cand, c) < _path_len(o_l, c) - 1e-12:
                            o_l, improved = cand, True
            v = _path_len(o_l, c)
            if v < best_v:
                best_o, best_v = o_l, v
        o = np.asarray(best_o, int)
    return o, _path_len(list(o), c)


def _path_len(o: Sequence[int], c: np.ndarray) -> float:
    return float(sum(c[o[i], o[i + 1]] for i in range(len(o) - 1)))


def trade_off_pairs(
    performance: Any,
    weights: Any = None,
    maximise: Any = None,
    top: int | None = 10,
) -> pd.DataFrame:
    """Alternative pairs in the strongest trade-off.

    For a pair ``(a, b)`` the criteria favouring ``a`` and those favouring
    ``b`` are weighed; the trade-off strength is the smaller of the two
    (0 when one dominates the other).  A strong pair is one whose polylines
    cross between heavy criteria.

    Parameters
    ----------
    performance : array-like of shape (n_alternatives, n_criteria)
    weights : array-like of shape (n_criteria,), optional
    maximise : bool or sequence of bool, optional
    top : int or None, default 10
        Number of pairs returned (all non-dominated pairs with None).

    Returns
    -------
    pandas.DataFrame
        ``a``, ``b`` (names), ``a_better``, ``b_better`` (criterion weight
        favouring each), ``strength``, ``crossings`` (criterion pairs on
        which the two cross) and ``criteria_a`` / ``criteria_b``.
    """
    perf = _oriented_performance(performance, maximise)
    g = perf.to_numpy()
    n, m = g.shape
    w = _weights(weights, m)
    names = list(perf.index)
    crit = list(perf.columns)
    rows = []
    for i in range(n):
        for j in range(i + 1, n):
            d = np.sign(g[i] - g[j])
            ab, bb = float(w[d > 0].sum()), float(w[d < 0].sum())
            if min(ab, bb) <= 0:
                continue
            rows.append((names[i], names[j], ab, bb, min(ab, bb), int((d > 0).sum() * (d < 0).sum()),
                         ", ".join(c for c, x in zip(crit, d) if x > 0),
                         ", ".join(c for c, x in zip(crit, d) if x < 0)))
    df = pd.DataFrame(rows, columns=["a", "b", "a_better", "b_better", "strength", "crossings",
                                     "criteria_a", "criteria_b"])
    df = df.sort_values(["strength", "crossings"], ascending=False, kind="stable").reset_index(drop=True)
    return df if top is None else df.head(int(top))
