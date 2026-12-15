"""Exact one-sided crossing minimisation as a linear ordering problem.

With one layer fixed, the crossings between the links of two free elements
``i`` and ``j`` depend only on which of them comes first: ``c_ij`` when ``i``
precedes ``j`` and ``c_ji`` otherwise.  The best order of the free layer is
therefore the solution of a linear ordering problem (LOP; Jünger and Mutzel
1997, doi:10.7155/jgaa.00001)::

    min  sum_{i<j} c_ij x_ij + c_ji (1 - x_ij)
    s.t. 0 <= x_ij + x_jk - x_ik <= 1     for all i < j < k
         x_ij in {0, 1}

which :func:`scipy.optimize.milp` (HiGHS) solves to optimality for a few
dozen elements.  The same matrix ``C`` is the Kemeny tournament of the fixed
layer's "votes", which links crossing minimisation to rank aggregation.
"""

from __future__ import annotations

from itertools import combinations, permutations

import numpy as np
import scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, milp

from .refine import pairwise_cost

__all__ = ["crossing_matrix", "solve_lop", "one_sided_exact", "one_sided_bruteforce", "order_cost"]


def crossing_matrix(
    matrix: object, fixed_order: np.ndarray, side: str = "row", signed: bool = False
) -> np.ndarray:
    """Pairwise crossing matrix of the free layer.

    Parameters
    ----------
    matrix : array-like or sparse, shape (n_rows, n_cols)
        Link weights.
    fixed_order : array of int
        Order of the fixed layer (the columns when ``side="row"``).
    side : {"row", "col"}, default "row"
        Which layer is free.
    signed : bool, default False
        Draw negative links to the mirrored column (only with ``side="row"``,
        where the cost stays pairwise).

    Returns
    -------
    ndarray of shape (n_free, n_free)
        ``C[i, j]`` = weighted crossings between the links of ``i`` and ``j``
        when ``i`` precedes ``j``.

    Examples
    --------
    >>> crossing_matrix(np.array([[0, 1], [1, 0]]), np.array([0, 1]))
    array([[0., 1.],
           [0., 0.]])
    """
    if side not in ("row", "col"):
        raise ValueError("side must be 'row' or 'col'")
    m = sp.csr_matrix(matrix, dtype=float)
    if side == "col":
        if signed and m.nnz and m.data.min() < 0:
            raise ValueError("a mirrored (signed) free column layer is not a linear ordering problem")
        m = m.T.tocsr()
    return pairwise_cost(m, np.asarray(fixed_order, int), signed)


def order_cost(order: np.ndarray, cost: np.ndarray) -> float:
    """``sum_{u before v} cost[u, v]`` for an order.

    Parameters
    ----------
    order : array of int
        Element indices, first to last.
    cost : ndarray of shape (n, n)
        ``cost[u, v]``: cost of putting ``u`` before ``v``.

    Returns
    -------
    float
    """
    o = np.asarray(order, int)
    sub = cost[np.ix_(o, o)]
    return float(np.triu(sub, 1).sum())


def solve_lop(cost: np.ndarray, time_limit: float | None = 60.0) -> tuple[np.ndarray, float, bool]:
    """Solve a linear ordering problem exactly with :func:`scipy.optimize.milp`.

    Parameters
    ----------
    cost : ndarray of shape (n, n)
        ``cost[i, j]`` is paid when ``i`` precedes ``j``.
    time_limit : float or None, default 60
        Seconds for the solver; the best order found so far is returned when
        it stops early.

    Returns
    -------
    order : ndarray of int
    value : float
        ``sum_{i before j} cost[i, j]`` of the returned order.
    optimal : bool
        Whether the solver proved optimality.
    """
    c = np.asarray(cost, float)
    n = len(c)
    if n < 2:
        return np.arange(n), 0.0, True
    pairs = list(combinations(range(n), 2))
    index = {p: k for k, p in enumerate(pairs)}
    obj = np.array([c[i, j] - c[j, i] for i, j in pairs])
    const = float(sum(c[j, i] for i, j in pairs))
    rows, cols, vals = [], [], []
    r = 0
    for i, j, k in combinations(range(n), 3):
        rows += [r, r, r]
        cols += [index[(i, j)], index[(j, k)], index[(i, k)]]
        vals += [1.0, 1.0, -1.0]
        r += 1
    constraints = []
    if r:
        a = sp.csr_matrix((vals, (rows, cols)), shape=(r, len(pairs)))
        constraints.append(LinearConstraint(a, np.zeros(r), np.ones(r)))
    options = {} if time_limit is None else {"time_limit": float(time_limit)}
    res = milp(
        obj, constraints=constraints, integrality=np.ones(len(pairs)), bounds=Bounds(0, 1), options=options
    )
    if res.x is None:  # pragma: no cover - solver gave nothing; fall back to Borda-like order
        score = c.sum(axis=1) - c.sum(axis=0)
        order = np.argsort(score, kind="stable")
        return order, order_cost(order, c), False
    x = np.round(res.x).astype(int)
    before = np.zeros(n)  # number of elements preceding each element
    for (i, j), v in zip(pairs, x):
        if v:
            before[j] += 1
        else:
            before[i] += 1
    order = np.argsort(before, kind="stable")
    value = order_cost(order, c)
    optimal = bool(res.status == 0)
    if optimal and abs(value - (const + float(obj @ x))) > 1e-6 * max(1.0, abs(value)):  # pragma: no cover
        optimal = False
    return order, value, optimal


def one_sided_exact(
    matrix: object,
    fixed_order: np.ndarray,
    side: str = "row",
    signed: bool = False,
    time_limit: float | None = 60.0,
    return_status: bool = False,
) -> tuple[np.ndarray, float] | tuple[np.ndarray, float, bool]:
    """Optimal order of the free layer for a fixed order of the other layer.

    Parameters
    ----------
    matrix : array-like or sparse
    fixed_order : array of int
        Order of the fixed layer.
    side : {"row", "col"}, default "row"
        The free layer.
    signed : bool, default False
        Mirror negative links (``side="row"`` only).
    time_limit : float or None, default 60
        Solver time limit in seconds; practical up to about 25-40 free elements.
    return_status : bool, default False
        Also return whether optimality was proved.

    Returns
    -------
    order : ndarray of int
        Order of the free layer.
    value : float
        Its weighted crossing number.
    optimal : bool
        Only with ``return_status=True``.

    Examples
    --------
    >>> M = np.array([[0, 1], [1, 0]])
    >>> one_sided_exact(M, np.array([0, 1]))
    (array([1, 0]), 0.0)
    """
    c = crossing_matrix(matrix, fixed_order, side, signed)
    order, value, optimal = solve_lop(c, time_limit)
    if return_status:
        return order, value, optimal
    return order, value


def one_sided_bruteforce(
    matrix: object, fixed_order: np.ndarray, side: str = "row", signed: bool = False
) -> tuple[np.ndarray, float]:
    """Optimal free-layer order by trying every permutation (n <= 9; for tests).

    Parameters
    ----------
    matrix : array-like or sparse
        Link weights.
    fixed_order : array of int
        Order of the fixed layer.
    side : {"row", "col"}, default "row"
        The free layer.
    signed : bool, default False
        Mirror negative links.

    Returns
    -------
    order : ndarray of int
        Optimal order of the free layer.
    cost : float
        Its crossings.
    """
    c = crossing_matrix(matrix, fixed_order, side, signed)
    n = len(c)
    if n > 9:
        raise ValueError("brute force is limited to 9 elements")
    best, best_v = np.arange(n), np.inf
    for p in permutations(range(n)):
        v = order_cost(np.asarray(p), c)
        if v < best_v - 1e-12:
            best, best_v = np.asarray(p), v
    return best, float(best_v)
