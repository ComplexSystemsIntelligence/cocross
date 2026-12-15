"""Local search that polishes the orders found by the sweeps.

One set is improved at a time while every other set keeps its order.  For a
set ``S`` and a two-mode relation in which ``S`` is drawn on a layer whose
positions are not mirrored, the crossings between the links of two elements
``u`` and ``v`` depend only on which of them comes first, so the relation
adds ``c_uv`` (the crossings when ``u`` precedes ``v``) to a pairwise cost
matrix ``C``; this is the linear-ordering view of one-sided crossing
minimisation.  With ``C`` an adjacent exchange changes the objective by
``C[v, u] - C[u, v]`` and moving an element to every other slot (sifting,
Matuszewski, Schoenfeld and Molitor 1999, doi:10.1007/3-540-46648-7_22) is one
cumulative sum.

Relations that are not pairwise in ``S`` -- one-mode relations (rows and
columns move together) and signed relations whose mirrored side is ``S`` --
are evaluated exactly for every tried move: for an unsigned one-mode relation
only the crossings of the links touching the moved element change; otherwise
the relation is recounted.  A move is taken only when it lowers the objective,
so the local search never makes the result worse.

Two options change what is searched.  ``groups`` restricts every element to
the run of its group (cell), so cells that are runs stay runs.
``objective="max"`` is a local min-max refinement: it lowers the largest
per-element crossing count (:func:`element_crossings`), letting the total
grow by at most ``tolerance``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Mapping

import numpy as np
import scipy.sparse as sp

from ._orders import order_to_pos
from .metrics import crossings, expected_crossings, total_objective

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = ["refine_orders", "pairwise_cost", "sift_order", "adjacent_exchange", "element_crossings"]

_TOL = 1e-12


def _factor(rel: "Relation", normalized: bool) -> float:
    lam = rel.strength
    if lam <= 0:
        return 0.0
    if normalized:
        e = expected_crossings(rel.matrix)
        return lam / e if e > 0 else 0.0
    return lam


def _is_pairwise(rel: "Relation", side: str) -> bool:
    if side == "both":
        return False
    if side == "col" and rel.signed and rel.matrix.nnz and rel.matrix.data.min() < 0:
        return False
    return True


def pairwise_cost(
    matrix: object,
    other_order: np.ndarray,
    signed: bool = False,
) -> np.ndarray:
    """Pairwise crossing matrix of the rows of ``matrix`` against fixed columns.

    ``C[u, v]`` is the weighted number of crossings between the links of rows
    ``u`` and ``v`` when ``u`` is placed before ``v``.  Negative links of a
    signed relation are drawn to the mirrored column.

    Parameters
    ----------
    matrix : array-like or sparse, shape (n, k)
        Free layer on the rows.
    other_order : array of int
        Order of the fixed columns.
    signed : bool, default False

    Returns
    -------
    ndarray of shape (n, n)
    """
    m = sp.coo_matrix(matrix)
    n, k = m.shape
    pc = order_to_pos(np.asarray(other_order, int))
    keep = m.data != 0
    r, c, d = m.row[keep], m.col[keep], m.data[keep]
    q = pc[c].copy()
    if signed:
        neg = d < 0
        q[neg] = k - 1 - q[neg]
    drawn = sp.csr_matrix((np.abs(d), (r, q)), shape=(n, k))
    dense = drawn.toarray()
    prefix = np.cumsum(dense, axis=1)
    prefix -= dense
    del dense
    return np.asarray(drawn @ prefix.T)


def adjacent_exchange(order: np.ndarray, cost: np.ndarray, max_rounds: int = 50) -> tuple[np.ndarray, float]:
    """Odd-even adjacent exchange on a pairwise cost matrix.

    Swaps neighbours ``u, v`` whenever ``cost[v, u] < cost[u, v]``, in
    alternating odd and even passes until no swap helps.

    Parameters
    ----------
    order : array of int
        Start order.
    cost : ndarray of shape (n, n)
        ``cost[u, v]``: cost of putting ``u`` before ``v``.
    max_rounds : int, default 50
        Maximum number of odd-even rounds.

    Returns
    -------
    order : ndarray
        Improved order.
    gain : float
        Decrease of ``sum_{u before v} cost[u, v]`` (non-negative).
    """
    o = np.asarray(order, int).copy()
    n = len(o)
    gain = 0.0
    if n < 2:
        return o, 0.0
    for _ in range(max_rounds):
        changed = False
        for start in (0, 1):
            idx = np.arange(start, n - 1, 2)
            if not len(idx):
                continue
            a, b = o[idx], o[idx + 1]
            delta = cost[b, a] - cost[a, b]
            sw = delta < -_TOL
            if sw.any():
                i = idx[sw]
                o[i], o[i + 1] = b[sw], a[sw]
                gain -= float(delta[sw].sum())
                changed = True
        if not changed:
            break
    return o, gain


def _slot_costs(rest: np.ndarray, u: int, cost: np.ndarray) -> np.ndarray:
    """Cost of the pairs involving ``u`` for every insertion slot in ``rest``."""
    before = np.concatenate(([0.0], np.cumsum(cost[rest, u])))
    after_all = cost[u, rest]
    after = np.concatenate((np.cumsum(after_all[::-1])[::-1], [0.0]))
    return before + after


def _run_bounds(order: np.ndarray, p: int, groups: np.ndarray) -> tuple[int, int]:
    """First and last position of the run of equal group labels around position ``p``."""
    g = groups[order[p]]
    lo = p
    while lo > 0 and groups[order[lo - 1]] == g:
        lo -= 1
    hi = p
    while hi < len(order) - 1 and groups[order[hi + 1]] == g:
        hi += 1
    return lo, hi


def sift_order(
    order: np.ndarray, cost: np.ndarray, max_rounds: int = 10, groups: np.ndarray | None = None
) -> tuple[np.ndarray, float]:
    """Sifting on a pairwise cost matrix: move each element to its best slot.

    Parameters
    ----------
    order : array of int
        Start order.
    cost : ndarray of shape (n, n)
        ``cost[u, v]``: cost of putting ``u`` before ``v``.
    max_rounds : int, default 10
        Maximum number of passes over all elements.
    groups : array of int, optional
        Group label of every element; an element then moves only inside the
        run of its own group around it, so groups that are runs stay runs.

    Returns
    -------
    order : ndarray
        Improved order.
    gain : float
        Decrease of ``sum_{u before v} cost[u, v]`` (non-negative).
    """
    o = list(np.asarray(order, int))
    n = len(o)
    total_gain = 0.0
    if n < 2:
        return np.asarray(o, int), 0.0
    grp = None if groups is None else np.asarray(groups)
    for _ in range(max_rounds):
        gain_round = 0.0
        for u in list(o):
            p = o.index(u)
            rest = np.asarray(o[:p] + o[p + 1 :], int)
            f = _slot_costs(rest, u, cost)
            if grp is not None:
                lo, hi = _run_bounds(np.asarray(o, int), p, grp)
                f = f.copy()
                f[:lo] = np.inf
                f[hi + 1:] = np.inf
            t = int(np.argmin(f))
            if f[t] < f[p] - _TOL:
                gain_round += float(f[p] - f[t])
                o = list(rest[:t]) + [u] + list(rest[t:])
        total_gain += gain_round
        if gain_round <= _TOL:
            break
    return np.asarray(o, int), total_gain


# --------------------------------------------------------------------------- exact deltas
class _OneModeTerm:
    """An unsigned one-mode relation: exact adjacent-swap deltas in O(deg_u deg_v).

    Swapping neighbours ``u`` and ``v`` flips only the comparisons between
    ``u`` and ``v``.  A pair of links changes its crossing status exactly when
    one of its two comparisons (row ends or column ends) is ``u`` against
    ``v`` and the other is not.
    """

    def __init__(self, rel: "Relation", factor: float) -> None:
        m = abs(sp.csr_matrix(rel.matrix, dtype=float))
        m.eliminate_zeros()
        self.csr = m
        self.csc = m.tocsc()
        self.factor = factor

    @staticmethod
    def _pairs(pos: np.ndarray, b: np.ndarray, wb: np.ndarray, d: np.ndarray, wd: np.ndarray, u: int, v: int):
        if not len(b) or not len(d):
            return 0.0
        sgn = np.sign(pos[d][None, :] - pos[b][:, None])
        excl = ((b[:, None] == u) & (d[None, :] == v)) | ((b[:, None] == v) & (d[None, :] == u))
        sgn[excl] = 0.0
        return float(wb @ sgn @ wd)

    def swap_delta(self, pos: np.ndarray, u: int, v: int) -> float:
        """Change of the weighted crossings when ``u`` (just before ``v``) and ``v`` swap."""
        r, c = self.csr, self.csc
        d1 = self._pairs(
            pos,
            r.indices[r.indptr[u] : r.indptr[u + 1]],
            r.data[r.indptr[u] : r.indptr[u + 1]],
            r.indices[r.indptr[v] : r.indptr[v + 1]],
            r.data[r.indptr[v] : r.indptr[v + 1]],
            u,
            v,
        )
        d2 = self._pairs(
            pos,
            c.indices[c.indptr[u] : c.indptr[u + 1]],
            c.data[c.indptr[u] : c.indptr[u + 1]],
            c.indices[c.indptr[v] : c.indptr[v + 1]],
            c.data[c.indptr[v] : c.indptr[v + 1]],
            u,
            v,
        )
        return self.factor * (d1 + d2)


class _RecountTerm:
    """A relation recounted for every tried move (mirrored signed sides)."""

    def __init__(self, rel: "Relation", factor: float, name: str) -> None:
        self.rel = rel
        self.factor = factor
        self.name = name

    def value(self, orders: Mapping[str, np.ndarray]) -> float:
        r = self.rel
        return self.factor * crossings(r.matrix, orders[r.source], orders[r.target], r.signed)

    def delta(self, orders: Mapping[str, np.ndarray], new_order: np.ndarray) -> float:
        trial = dict(orders)
        trial[self.name] = new_order
        return self.value(trial) - self.value(orders)


def _walk_deltas(
    order: np.ndarray,
    p: int,
    cost: np.ndarray,
    local: list[_OneModeTerm],
    window: int,
    groups: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact cost change of moving the element at ``p`` to nearby slots.

    Returns the slots (indices into the order without the element) and the
    deltas, from walking the element left and right one swap at a time.
    With ``groups`` the walk stays inside the run of the element's group.
    """
    u = int(order[p])
    n = len(order)
    pos = order_to_pos(order).astype(float)
    if groups is not None:
        lo, hi = _run_bounds(np.asarray(order, int), p, np.asarray(groups))
        window = min(window, max(p - lo, hi - p))
    else:
        lo, hi = 0, n - 1
    slots, deltas = [p], [0.0]
    acc = 0.0
    pl = pos.copy()
    for t in range(p - 1, max(p - window, lo) - 1, -1):
        w = int(order[t])
        acc += float(cost[u, w] - cost[w, u]) + sum(term.swap_delta(pl, w, u) for term in local)
        pl[u], pl[w] = pl[w], pl[u]
        slots.append(t)
        deltas.append(acc)
    acc = 0.0
    pr = pos.copy()
    for t in range(p + 1, min(p + window, hi) + 1):
        w = int(order[t])
        acc += float(cost[w, u] - cost[u, w]) + sum(term.swap_delta(pr, u, w) for term in local)
        pr[u], pr[w] = pr[w], pr[u]
        slots.append(t)
        deltas.append(acc)
    return np.asarray(slots), np.asarray(deltas)


def _refine_set(
    schema: "Schema",
    name: str,
    orders: dict[str, np.ndarray],
    method: str,
    normalized: bool,
    max_rounds: int,
    max_size: int,
    budget: int,
    groups: np.ndarray | None = None,
) -> float:
    n = schema.sets[name].n
    if n < 2:
        return 0.0
    cost = None
    local: list[_OneModeTerm] = []
    recount: list[_RecountTerm] = []
    for rel, side in schema.incident(name):
        f = _factor(rel, normalized)
        if f <= 0:
            continue
        if _is_pairwise(rel, side):
            other = rel.target if side == "row" else rel.source
            if n > max_size or n * schema.sets[other].n > 20_000_000:
                return 0.0
            mat = rel.matrix if side == "row" else rel.matrix.T
            c = pairwise_cost(mat, orders[other], rel.signed and side == "row")
            cost = f * c if cost is None else cost + f * c
        elif side == "both" and not (rel.signed and rel.matrix.nnz and rel.matrix.data.min() < 0):
            local.append(_OneModeTerm(rel, f))
        else:
            recount.append(_RecountTerm(rel, f, name))
    if cost is None and not local and not recount:
        return 0.0
    if n > max_size and (local or recount):
        return 0.0
    if cost is None:
        cost = np.zeros((n, n))
    if not local and not recount:
        if method == "sifting":
            new, gain = sift_order(orders[name], cost, max_rounds, groups)
        else:
            if groups is not None:  # neighbours of different groups never swap
                cost = np.where(groups[:, None] == groups[None, :], cost, 0.0)
            new, gain = adjacent_exchange(orders[name], cost, 10 * max_rounds)
        orders[name] = new
        return gain
    # mixed: pairwise part from the cost matrix, one-mode parts by exact swap
    # deltas, mirrored parts recounted for the best candidates only
    gain_total = 0.0
    evals = 0
    window = n if n <= 200 else max(20, 40000 // n)
    for _ in range(max_rounds):
        gain_round = 0.0
        if method == "sifting":
            for u in list(orders[name]):
                if evals >= budget:
                    break
                o = orders[name]
                p = int(np.flatnonzero(o == u)[0])
                slots, deltas = _walk_deltas(o, p, cost, local, window, groups)
                evals += len(slots) * max(len(local), 1)
                cand = np.argsort(deltas, kind="stable")[: 3 if recount else 1]
                best_t, best_d = p, -_TOL
                rest = np.delete(o, p)
                for ci in cand:
                    t, dlt = int(slots[ci]), float(deltas[ci])
                    if t == p:
                        continue
                    new = np.insert(rest, t, u)
                    if recount:
                        dlt += sum(e.delta(orders, new) for e in recount)
                        evals += 1
                    if dlt < best_d:
                        best_t, best_d = t, dlt
                if best_t != p:
                    orders[name] = np.insert(rest, best_t, u)
                    gain_round -= best_d
        else:
            pos = order_to_pos(orders[name]).astype(float)
            for k in range(n - 1):
                if evals >= budget:
                    break
                o = orders[name]
                u, v = int(o[k]), int(o[k + 1])
                if groups is not None and groups[u] != groups[v]:
                    continue
                dlt = float(cost[v, u] - cost[u, v]) + sum(t.swap_delta(pos, u, v) for t in local)
                evals += 1
                if recount:
                    new = o.copy()
                    new[k], new[k + 1] = v, u
                    dlt += sum(e.delta(orders, new) for e in recount)
                if dlt < -_TOL:
                    o = o.copy()
                    o[k], o[k + 1] = v, u
                    orders[name] = o
                    pos[u], pos[v] = pos[v], pos[u]
                    gain_round -= dlt
        gain_total += gain_round
        if gain_round <= _TOL or evals >= budget:
            break
    return gain_total


# --------------------------------------------------------------------------- min-max
def _link_crossings(rel: "Relation", orders: Mapping[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Weighted crossings of the links of every row element and every column element."""
    from .metrics import per_element_crossings

    return per_element_crossings(rel.matrix, np.asarray(orders[rel.source], int),
                                 np.asarray(orders[rel.target], int), signed=rel.signed)


def element_crossings(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    normalized: bool = False,
    sets: list[str] | None = None,
) -> dict[str, np.ndarray]:
    """Crossings carried by every element: the weighted crossings of its links.

    For element ``u`` of a set, the count is the sum over the active
    relations of the set of ``lambda_m`` times the weight of the crossings
    in which a link of ``u`` takes part (a crossing of the links ``(a, b)``
    and ``(c, d)`` costs ``w_ab w_cd`` and is counted once for each of
    ``a``, ``b``, ``c`` and ``d``).  Summed over one side of a two-mode
    relation the counts give twice its crossings.  In a one-mode relation an
    element is counted on its row side and on its column side.

    Parameters
    ----------
    schema : Schema
    orders : dict of str to ndarray
        Order of every set.
    normalized : bool, default False
        Divide every relation by its expected crossings (the scale of the
        normalised objective).
    sets : list of str, optional
        Sets to report; all by default.

    Returns
    -------
    dict of str to ndarray
        Count per element (indexed by element) of every reported set.

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("a", "b", np.array([[0, 1], [1, 0]]))
    >>> element_crossings(s, {"a": np.arange(2), "b": np.arange(2)})["a"].tolist()
    [1.0, 1.0]
    """
    names = list(schema.sets) if sets is None else list(sets)
    out = {nm: np.zeros(schema.sets[nm].n) for nm in names}
    for rel in schema.relations:
        f = _factor(rel, normalized)
        if f <= 0 or (rel.source not in out and rel.target not in out):
            continue
        rc, cc = _link_crossings(rel, orders)
        if rel.one_mode:
            if rel.source in out:
                out[rel.source] += f * (rc + cc)
            continue
        if rel.source in out:
            out[rel.source] += f * rc
        if rel.target in out:
            out[rel.target] += f * cc
    return out


def _set_cost(
    schema: "Schema", name: str, orders: Mapping[str, np.ndarray], normalized: bool
) -> np.ndarray | None:
    """Pairwise cost matrix of a set when all its relations are pairwise, else None."""
    cost = None
    for rel, side in schema.incident(name):
        f = _factor(rel, normalized)
        if f <= 0:
            continue
        if not _is_pairwise(rel, side):
            return None
        other = rel.target if side == "row" else rel.source
        mat = rel.matrix if side == "row" else rel.matrix.T
        c = f * pairwise_cost(mat, orders[other], rel.signed and side == "row")
        cost = c if cost is None else cost + c
    return cost


def _minmax(
    schema: "Schema",
    start: dict[str, np.ndarray],
    free: list[str],
    normalized: bool,
    tolerance: float,
    groups: Mapping[str, np.ndarray],
    max_size: int,
    budget: int,
    n_candidates: int = 8,
) -> dict[str, np.ndarray]:
    """Lower the largest per-element crossing count by single-element moves."""
    free = [nm for nm in free if 1 < schema.sets[nm].n <= max_size]
    work = {k: v.copy() for k, v in start.items()}
    if not free:
        return work

    def state(o: Mapping[str, np.ndarray]) -> tuple[dict[str, np.ndarray], tuple[float, int, float]]:
        cnt = element_crossings(schema, o, normalized, sets=free)
        allc = np.concatenate([cnt[nm] for nm in free])
        top = float(allc.max()) if allc.size else 0.0
        n_top = int((allc >= top - 1e-9 * max(1.0, abs(top))).sum())
        return cnt, (top, n_top, total_objective(schema, o, normalized=normalized))

    counts, cur = state(work)
    limit = cur[2] * (1.0 + float(tolerance)) + 1e-12 * max(1.0, abs(cur[2]))
    evals = 0

    def slots_for(
        nm: str, v: int, o: np.ndarray, cost: np.ndarray | None, side: tuple[int, int] | None
    ) -> list[int]:
        """Candidate slots (indices into the order without ``v``)."""
        p = int(np.flatnonzero(o == v)[0])
        lo, hi = (0, len(o) - 1)
        g = groups.get(nm)
        if g is not None:
            lo, hi = _run_bounds(o, p, np.asarray(g))
        if side is not None:
            lo, hi = max(lo, side[0]), min(hi, side[1])
        if lo > hi:
            return []
        rest = np.delete(o, p)
        if cost is not None:
            f = _slot_costs(rest, v, cost)
            cand = np.arange(lo, hi + 1)
            pick = cand[np.argsort(f[lo:hi + 1], kind="stable")[:3]]
        else:  # no pairwise costs (one-mode or mirrored relations): a spread of slots
            near = [p - 2, p - 1, p + 1, p + 2]
            spread = np.arange(lo, hi + 1) if hi - lo <= 40 else np.linspace(lo, hi, 12).round()
            pick = np.unique(np.clip(np.r_[spread, near], lo, hi).astype(int))
        return [int(t) for t in pick if int(t) != p]

    while evals < budget:
        nm_w = max(free, key=lambda nm: float(counts[nm].max()))
        u = int(np.argmax(counts[nm_w]))
        o_w = work[nm_w]
        cost_w = _set_cost(schema, nm_w, work, normalized)
        pu = int(np.flatnonzero(o_w == u)[0])
        moves: list[tuple[str, int, int]] = [(nm_w, u, t) for t in slots_for(nm_w, u, o_w, cost_w, None)]
        # elements of the same set whose links cross the links of u: move them across u
        if cost_w is not None:
            pair = np.where(order_to_pos(o_w) < pu, cost_w[:, u], cost_w[u, :])
            pair[u] = 0.0
            for v in np.argsort(-pair, kind="stable")[:n_candidates]:
                if pair[v] <= 0:
                    break
                pv = int(np.flatnonzero(o_w == v)[0])
                # slots of v on the other side of u (indices into the order without v)
                side = (pu, len(o_w) - 1) if pv < pu else (0, pu)
                moves += [(nm_w, int(v), t) for t in slots_for(nm_w, int(v), o_w, cost_w, side)]
        # neighbours of u in the linked sets (and in its own set, one-mode): sift them
        for rel, sd in schema.incident(nm_w):
            if _factor(rel, normalized) <= 0:
                continue
            if sd == "both":
                mm = abs(sp.csr_matrix(rel.matrix, dtype=float))
                row = (mm + mm.T).tocsr()[u]
                nbr = row.indices[np.argsort(-row.data, kind="stable")][:n_candidates]
                for b in nbr:
                    pb = int(np.flatnonzero(o_w == b)[0])
                    near_u = (pu + 1, pu + 1) if pb > pu else (pu - 1, pu - 1)
                    moves += [(nm_w, int(b), t) for t in slots_for(nm_w, int(b), o_w, cost_w, near_u)]
                continue
            other = rel.target if sd == "row" else rel.source
            if other not in free:
                continue
            row = (rel.matrix if sd == "row" else rel.matrix.T.tocsr())[u]
            nbr = row.indices[np.argsort(-np.abs(row.data), kind="stable")][:n_candidates]
            cost_o = _set_cost(schema, other, work, normalized)
            for b in nbr:
                moves += [(other, int(b), t) for t in slots_for(other, int(b), work[other], cost_o, None)]
        best = None
        for nm, v, t in moves:
            o = work[nm]
            p = int(np.flatnonzero(o == v)[0])
            trial = dict(work)
            trial[nm] = np.insert(np.delete(o, p), t, v)
            cnt, st = state(trial)
            evals += 1
            if st[2] > limit:
                continue
            better = st[0] < cur[0] - 1e-12 * max(1.0, abs(cur[0])) or (
                st[0] <= cur[0] + 1e-12 * max(1.0, abs(cur[0])) and st[1] < cur[1])
            if better and (best is None or st < best[1]):
                best = (trial, st, cnt)
            if evals >= budget:
                break
        if best is None:
            break
        work, cur, counts = best[0], best[1], best[2]
    return work


def refine_orders(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    method: str = "adjacent",
    normalized: bool = True,
    max_rounds: int = 10,
    sets: list[str] | None = None,
    include_anchored: bool = False,
    max_size: int = 3000,
    budget: int = 20000,
    *,
    objective: str = "sum",
    tolerance: float = 0.02,
    groups: Mapping[str, np.ndarray] | None = None,
) -> dict[str, np.ndarray]:
    """Polish orders by local search on the crossings.

    Parameters
    ----------
    schema : Schema
    orders : dict of str to ndarray
        Start orders (not modified).
    method : {"adjacent", "sifting"}, default "adjacent"
        Adjacent exchange of neighbours, or sifting (move every element to
        its best slot).  Ignored with ``objective="max"``, which always
        uses single-element moves.
    normalized : bool, default True
        Minimise the sum of crossing ratios (as ``CoCross(objective=
        "normalized")``) or of raw weighted crossings.
    max_rounds : int, default 10
        Rounds over all sets (and passes within a set).
    sets : list of str, optional
        Sets to refine; all free sets by default.  Fixed anchors are never
        moved.
    include_anchored : bool, default False
        Also refine sets with a soft anchor (the crossing objective ignores
        the anchor, so this may move them away from their target).
    max_size : int, default 3000
        Sets with more elements are left alone (use the multilevel option
        for big data).
    budget : int, default 20000
        Maximum number of exact move evaluations per set and round for
        relations that are not pairwise (one-mode, mirrored), and in total
        for ``objective="max"``.
    objective : {"sum", "max"}, default "sum"
        ``"sum"`` lowers the total crossing objective.  ``"max"`` is the
        local min-max refinement: it lowers the largest per-element
        crossing count (:func:`element_crossings`) of the refined sets.  The
        worst element is treated first: it is sifted to its best slots, the
        elements of its set whose links cross its links are moved to the
        other side of it, and its neighbours in the linked sets are sifted;
        the move giving the smallest largest count (then the fewest
        elements at that count, then the smallest total) is taken, as long
        as the total objective stays within ``tolerance`` of the start.
    tolerance : float, default 0.02
        Largest relative increase of the total objective allowed by
        ``objective="max"`` (0.02 = 2 %).
    groups : dict of str to ndarray, optional
        Group (cell) label of every element per set; an element then moves
        only inside the run of its group, so cells that are runs stay runs.

    Returns
    -------
    dict of str to ndarray
        Refined orders.  With ``"sum"`` the objective is never higher than
        at the start; with ``"max"`` the largest per-element count is never
        higher and the total grows by at most ``tolerance``.

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("a", "b", np.eye(4))
    >>> out = refine_orders(s, {"a": np.array([1, 0, 2, 3]), "b": np.arange(4)})
    >>> out["a"].tolist()
    [0, 1, 2, 3]
    """
    if method not in ("adjacent", "sifting"):
        raise ValueError("method must be 'adjacent' or 'sifting'")
    if objective not in ("sum", "max"):
        raise ValueError("objective must be 'sum' or 'max'")
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")
    start = {k: np.asarray(v, int).copy() for k, v in orders.items()}
    work = {k: v.copy() for k, v in start.items()}
    names = list(schema.sets) if sets is None else list(sets)
    grp = {} if groups is None else {k: np.asarray(v, int) for k, v in groups.items()}
    free = []
    for nm in names:
        a = schema.anchors.get(nm)
        if a is not None and (a.fixed or (not include_anchored and a.strength > 0)):
            continue
        if schema.incident(nm):
            free.append(nm)
    if objective == "max":
        return _minmax(schema, start, free, normalized, tolerance, grp, max_size, budget)
    for _ in range(max(int(max_rounds), 1)):
        gain = 0.0
        for nm in free:
            gain += _refine_set(
                schema, nm, work, method, normalized, max_rounds, max_size, budget, grp.get(nm)
            )
        if gain <= _TOL:
            break
    before = total_objective(schema, start, normalized=normalized)
    after = total_objective(schema, work, normalized=normalized)
    return work if after <= before + 1e-9 * max(1.0, abs(before)) else start
