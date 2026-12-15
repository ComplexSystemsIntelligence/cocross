"""Ordering building blocks: barycentre and median updates, spectral start, coarsening.

The update of one set is the minimiser of the quadratic placement energy

    E(x) = sum_m lambda_m sum_{(i,j) in R_m} w_ij (x_i - x_j)^2

in the coordinates of that set with every other set fixed, i.e. the weighted
mean (barycentre) of the scaled positions of its neighbours; the result is
then turned back into ranks.  Negative (repulsive) links pull towards the
mirror position ``1 - x_j``.  Relations are balanced so that every active
relation brings the same total mass (``relation_weighting="equal_mass"``).

For big sets :func:`coarsen` merges runs of consecutive elements into groups
(one multilevel step) and :func:`expand_orders` maps a coarse order back;
``CoCross(multilevel=...)`` uses both.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Mapping

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from ._orders import rank_sort, scaled_positions

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = [
    "relation_scale",
    "set_pull",
    "barycenter_update",
    "median_update",
    "spectral_orders",
    "spectral_coordinates",
    "random_orders",
    "sweep_schedule",
    "coarsen",
    "expand_orders",
]


def relation_scale(relation: "Relation", schema: "Schema", how: str = "equal_mass") -> float:
    """Multiplier that balances relations of different size.

    ``"equal_mass"`` divides by the mean absolute link weight per element so
    each relation pulls about as hard as any other; ``"inverse_size"`` is the
    1/N weighting of Pigler et al. (2016, doi:10.12700/aph.13.2.2016.2.12);
    ``"none"`` keeps raw weights.

    Parameters
    ----------
    relation : Relation
        The relation to scale.
    schema : Schema
        The schema.
    how : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        The balancing rule.

    Returns
    -------
    float
        Factor applied to the link weights of the relation.
    """
    if how == "none":
        return 1.0
    m = relation.matrix
    if how == "inverse_size":
        n = schema.sets[relation.target].n if not relation.one_mode else schema.sets[relation.source].n
        return 1.0 / max(n, 1)
    tot = float(np.abs(m.data).sum())
    if tot <= 0:
        return 0.0
    n_el = m.shape[0] + (0 if relation.one_mode else m.shape[1])
    return n_el / tot


def set_pull(
    schema: "Schema",
    name: str,
    x: Mapping[str, np.ndarray],
    relation_weighting: str = "equal_mass",
    use_median: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Weighted pull on every element of a set from its neighbours.

    Parameters
    ----------
    schema : Schema
        The schema.
    name : str
        The set whose elements are pulled.
    x : dict of str to ndarray
        Scaled position (in ``[0, 1]``) of every element of every set.
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced (see :func:`relation_scale`).
    use_median : bool, default False
        Accepted for compatibility; not used.

    Returns
    -------
    num : ndarray
        Sum of weight times neighbour position (barycentre numerator).
    den : ndarray
        Sum of absolute weights (barycentre denominator).
    """
    n = schema.sets[name].n
    num = np.zeros(n)
    den = np.zeros(n)
    for rel, side in schema.incident(name):
        lam = rel.strength * relation_scale(rel, schema, relation_weighting)
        if lam <= 0:
            continue
        m = rel.matrix
        sides = ("row", "col") if side == "both" else (side,)
        for sd in sides:
            if sd == "row":
                mm, other = m, x[rel.target]
            else:
                mm, other = m.T.tocsr(), x[rel.source]
            if rel.signed:
                pos = mm.copy()
                pos.data = np.clip(pos.data, 0, None)
                neg = mm.copy()
                neg.data = np.clip(-neg.data, 0, None)
                num += lam * (pos @ other + neg @ (1.0 - other))
                den += lam * (np.asarray(pos.sum(axis=1)).ravel() + np.asarray(neg.sum(axis=1)).ravel())
            else:
                num += lam * (mm @ other)
                den += lam * np.asarray(abs(mm).sum(axis=1)).ravel()
    return num, den


def barycenter_update(
    schema: "Schema",
    name: str,
    orders: Mapping[str, np.ndarray],
    relation_weighting: str = "equal_mass",
    damping: float = 0.0,
) -> np.ndarray:
    """New order of one set from the weighted barycentres of its neighbours.

    Elements without active links keep their place.  An anchor adds its
    target position with its strength; ``damping`` mixes in the current
    position (useful on cyclic schemas).

    Parameters
    ----------
    schema : Schema
        The schema.
    name : str
        The set to reorder.
    orders : dict of str to ndarray
        Order of every set (element indices first to last).
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced (see :func:`relation_scale`).
    damping : float, default 0.0
        Weight of the current position in the update.

    Returns
    -------
    ndarray of int
        The new order (element indices first to last).
    """
    x = {k: scaled_positions(v) for k, v in orders.items()}
    cur = x[name]
    num, den = set_pull(schema, name, x, relation_weighting)
    a = schema.anchors.get(name)
    if a is not None and not a.fixed and a.strength > 0:
        # strength is relative to the average pull of the set
        mu = a.strength * (float(den.mean()) if den.size and den.mean() > 0 else 1.0)
        num = num + mu * a.positions
        den = den + mu
    with np.errstate(invalid="ignore", divide="ignore"):
        bary = np.where(den > 0, num / np.where(den > 0, den, 1.0), cur)
    if damping > 0:
        bary = (1.0 - damping) * bary + damping * cur
    return rank_sort(bary, cur)


def median_update(
    schema: "Schema",
    name: str,
    orders: Mapping[str, np.ndarray],
    relation_weighting: str = "equal_mass",
) -> np.ndarray:
    """New order of one set from the weighted medians of neighbour positions.

    Robust to a few stray links (the median heuristic of Eades and Wormald
    1994, doi:10.1007/bf01187020, with link weights).  Signed links use
    mirrored positions.

    Parameters
    ----------
    schema : Schema
        The schema.
    name : str
        The set to reorder.
    orders : dict of str to ndarray
        Order of every set (element indices first to last).
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced (see :func:`relation_scale`).

    Returns
    -------
    ndarray of int
        The new order (element indices first to last).
    """
    x = {k: scaled_positions(v) for k, v in orders.items()}
    n = schema.sets[name].n
    rows_l, vals_l, wts_l = [], [], []
    for rel, side in schema.incident(name):
        lam = rel.strength * relation_scale(rel, schema, relation_weighting)
        if lam <= 0:
            continue
        sides = ("row", "col") if side == "both" else (side,)
        for sd in sides:
            mm = rel.matrix.tocoo() if sd == "row" else rel.matrix.T.tocoo()
            other = x[rel.target] if sd == "row" else x[rel.source]
            v = other[mm.col]
            if rel.signed:
                v = np.where(mm.data < 0, 1.0 - v, v)
            rows_l.append(mm.row)
            vals_l.append(v)
            wts_l.append(lam * np.abs(mm.data))
    med = x[name].copy()
    if rows_l:
        r = np.concatenate(rows_l)
        v = np.concatenate(vals_l)
        w = np.concatenate(wts_l)
        keep = w > 0
        r, v, w = r[keep], v[keep], w[keep]
        o = np.lexsort((v, r))
        r, v, w = r[o], v[o], w[o]
        cw = np.cumsum(w)
        tot = np.bincount(r, weights=w, minlength=n)
        before = np.concatenate(([0.0], np.cumsum(tot)))[:n]
        has = tot > 0
        idx = np.searchsorted(cw, before[has] + 0.5 * tot[has])
        med[has] = v[np.minimum(idx, len(v) - 1)]
    a = schema.anchors.get(name)
    if a is not None and not a.fixed and a.strength > 0:
        med = (med + a.strength * a.positions) / (1.0 + a.strength)
    return rank_sort(med, x[name])


def spectral_coordinates(
    schema: "Schema", relation_weighting: str = "equal_mass", seed: int = 0
) -> dict[str, np.ndarray]:
    """Spectral coordinate of every element: the joint Fiedler vector, set by set.

    The values behind :func:`spectral_orders` (which sorts them): every element of every set
    is a vertex of one graph, every active relation adds its balanced absolute weights as
    edges, and the second eigenvector of the normalised Laplacian (``D^{-1/2} A D^{-1/2}``
    rescaled by ``D^{-1/2}``) gives a coordinate in ``[0, 1)``. Connected components are
    laid side by side (the integer part of the value is the component's rank) and isolated
    elements go last.

    Parameters
    ----------
    schema : Schema
        The schema.
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced (see :func:`relation_scale`).
    seed : int, default 0
        Seed of the eigensolver start vector.

    Returns
    -------
    dict of str to ndarray
        The coordinate of every element of every set (element order).

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("a", "b", np.eye(3) + np.eye(3, k=1))
    >>> c = spectral_coordinates(s)
    >>> sorted(c), len(c["a"])
    (['a', 'b'], 3)
    """
    names = list(schema.sets)
    off = {}
    k = 0
    for nm in names:
        off[nm] = k
        k += schema.sets[nm].n
    rows, cols, vals = [], [], []
    for rel in schema.relations:
        lam = rel.strength * relation_scale(rel, schema, relation_weighting)
        if lam <= 0:
            continue
        m = rel.matrix.tocoo()
        r = m.row + off[rel.source]
        c = m.col + off[rel.target]
        v = lam * np.abs(m.data)
        rows += [r, c]
        cols += [c, r]
        vals += [v, v]
    if not vals or k < 3:
        return {nm: np.arange(schema.sets[nm].n, dtype=float) for nm in names}
    a = sp.coo_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(k, k)
    ).tocsr()
    a = sp.csr_matrix(a - sp.diags(a.diagonal()))
    a.eliminate_zeros()
    f = _component_fiedler(a, seed)
    return {nm: np.asarray(f[off[nm] : off[nm] + schema.sets[nm].n], float) for nm in names}


def spectral_orders(
    schema: "Schema", relation_weighting: str = "equal_mass", seed: int = 0
) -> dict[str, np.ndarray]:
    """Joint spectral start: the Fiedler vector of the whole schema graph.

    All elements of all sets become vertices of one graph; every active
    relation adds its (absolute, balanced) weights as edges.  The second
    eigenvector of the normalised Laplacian is the continuous relaxation of
    the placement energy, and sorting it set by set gives the start orders.
    Every connected component gets its own Fiedler vector and the components
    are laid side by side (largest first); isolated elements go last.

    Parameters
    ----------
    schema : Schema
        The schema.
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced (see :func:`relation_scale`).
    seed : int, default 0
        Seed of the eigensolver start vector.

    Returns
    -------
    dict of str to ndarray
        Start order of every set.
    """
    names = list(schema.sets)
    off = {}
    k = 0
    for nm in names:
        off[nm] = k
        k += schema.sets[nm].n
    rows, cols, vals = [], [], []
    for rel in schema.relations:
        lam = rel.strength * relation_scale(rel, schema, relation_weighting)
        if lam <= 0:
            continue
        m = rel.matrix.tocoo()
        r = m.row + off[rel.source]
        c = m.col + off[rel.target]
        v = lam * np.abs(m.data)
        rows += [r, c]
        cols += [c, r]
        vals += [v, v]
    out: dict[str, np.ndarray] = {}
    if not vals or k < 3:
        return {nm: np.arange(schema.sets[nm].n) for nm in names}
    a = sp.coo_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(k, k)
    ).tocsr()
    a = sp.csr_matrix(a - sp.diags(a.diagonal()))
    a.eliminate_zeros()
    f = _component_fiedler(a, seed)
    for nm in names:
        seg = f[off[nm] : off[nm] + schema.sets[nm].n]
        out[nm] = np.argsort(seg, kind="stable")
    return out


def _fiedler(a: sp.csr_matrix, seed: int) -> np.ndarray:
    """Fiedler vector (scaled to [0, 1)) of one connected graph."""
    k = a.shape[0]
    if k <= 2:
        return np.arange(k, dtype=float) / max(k, 1)
    d = np.asarray(a.sum(axis=1)).ravel()
    d_safe = np.where(d > 0, d, 1.0)
    dinv = sp.diags(1.0 / np.sqrt(d_safe))
    s_mat = dinv @ a @ dinv
    try:
        if k <= 400:
            w, v = np.linalg.eigh(s_mat.toarray())
            f = v[:, np.argsort(w)[-2]]
        else:
            rng = np.random.default_rng(seed)
            w, v = spla.eigsh(s_mat, k=2, which="LA", v0=rng.standard_normal(k), tol=1e-6, maxiter=5000)
            f = v[:, np.argsort(w)[0]]
        f = f / np.sqrt(d_safe)
    except Exception:  # pragma: no cover - numerical fallback
        f = np.arange(k, dtype=float)
    lo, hi = float(f.min()), float(f.max())
    if hi - lo <= 0:
        return np.zeros(k)
    return 0.999 * (f - lo) / (hi - lo)


def _component_fiedler(a: sp.csr_matrix, seed: int) -> np.ndarray:
    """Spectral coordinate per connected component, components side by side.

    The value of a vertex is ``component rank + Fiedler coordinate``, so the
    elements of every component stay together; isolated vertices go last.
    """
    from scipy.sparse.csgraph import connected_components

    k = a.shape[0]
    n_comp, lab = connected_components(a, directed=False)
    deg = np.asarray((a != 0).sum(axis=1)).ravel()
    sizes = np.bincount(lab, minlength=n_comp)
    big_first = np.argsort(-sizes, kind="stable")
    rank = np.empty(n_comp)
    rank[big_first] = np.arange(n_comp)
    f = np.empty(k)
    order = np.argsort(lab, kind="stable")
    bounds = np.concatenate(([0], np.cumsum(np.bincount(lab, minlength=n_comp))))
    for c in range(n_comp):
        idx = order[bounds[c] : bounds[c + 1]]
        if len(idx) == 1 and deg[idx[0]] == 0:
            f[idx] = n_comp + 1.0
            continue
        f[idx] = rank[c] + _fiedler(a[idx][:, idx], seed)
    return f


def coarsen(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    max_size: int = 1000,
) -> tuple["Schema", dict[str, np.ndarray]]:
    """Merge consecutive elements of big sets into groups (one multilevel step).

    Every set with more than ``max_size`` elements is cut along its current
    order into ``ceil(n / g)`` runs of ``g`` elements; relations are summed
    over the groups (``G_s^T W G_t``) and anchors averaged.

    Parameters
    ----------
    schema : Schema
    orders : dict of str to ndarray
        Orders along which runs are formed (e.g. the spectral start).
    max_size : int, default 1000
        Largest size of a coarse set.

    Returns
    -------
    coarse : Schema
        The coarse schema (same set and relation names).
    groups : dict of str to ndarray
        Group index of every fine element.
    """
    from dataclasses import replace

    from .schema import Anchor, EntitySet, Schema

    groups: dict[str, np.ndarray] = {}
    member: dict[str, sp.csr_matrix] = {}
    coarse = Schema()
    for nm, es in schema.sets.items():
        n = es.n
        o = np.asarray(orders[nm], int)
        g = int(np.ceil(n / max_size)) if n > max_size else 1
        grp = np.empty(n, dtype=int)
        grp[o] = np.arange(n) // g
        n_c = int(grp.max()) + 1 if n else 0
        groups[nm] = grp
        member[nm] = sp.csr_matrix((np.ones(n), (np.arange(n), grp)), shape=(n, n_c))
        lab = [es.labels[i] for i in o] if g == 1 else [f"{nm}<{i}>" for i in range(n_c)]
        w = None
        if es.weights is not None:
            w = member[nm].T @ es.weights
        coarse.sets[nm] = EntitySet(nm, list(lab), w)
    for r in schema.relations:
        m = sp.csr_matrix(member[r.source].T @ r.matrix @ member[r.target])
        m.eliminate_zeros()
        coarse.relations.append(replace(r, matrix=m, mask=None))
    for nm, a in schema.anchors.items():
        cnt = np.asarray(member[nm].sum(axis=0)).ravel()
        pos = (member[nm].T @ a.positions) / np.where(cnt > 0, cnt, 1.0)
        coarse.anchors[nm] = Anchor(pos, a.strength, a.fixed)
    return coarse, groups


def expand_orders(
    coarse_orders: Mapping[str, np.ndarray],
    groups: Mapping[str, np.ndarray],
    fine_orders: Mapping[str, np.ndarray],
) -> dict[str, np.ndarray]:
    """Fine orders from coarse ones: groups in coarse order, members in fine order.

    Parameters
    ----------
    coarse_orders : dict of str to ndarray
        Order of the groups of every set.
    groups : dict of str to ndarray
        Group index of every element.
    fine_orders : dict of str to ndarray
        Order of the elements, used within each group.

    Returns
    -------
    dict of str to ndarray
        Order of the elements of every set.
    """
    out = {}
    for nm, grp in groups.items():
        gpos = np.empty(len(coarse_orders[nm]), dtype=int)
        gpos[np.asarray(coarse_orders[nm], int)] = np.arange(len(coarse_orders[nm]))
        fpos = np.empty(len(grp), dtype=int)
        fpos[np.asarray(fine_orders[nm], int)] = np.arange(len(grp))
        out[nm] = np.lexsort((fpos, gpos[grp]))
    return out


def random_orders(schema: "Schema", rng: np.random.Generator) -> dict[str, np.ndarray]:
    """A random permutation of every set.

    Parameters
    ----------
    schema : Schema
        The schema.
    rng : numpy.random.Generator
        Source of randomness.

    Returns
    -------
    dict of str to ndarray
    """
    return {nm: rng.permutation(s.n) for nm, s in schema.sets.items()}


def sweep_schedule(schema: "Schema") -> list[str]:
    """Order in which sets are updated within one sweep.

    Breadth-first from the most connected set, then back again (a forward
    and a backward sweep, as in the Sugiyama framework).  Fixed anchors and
    sets without active links are skipped.

    Parameters
    ----------
    schema : Schema
        The schema.

    Returns
    -------
    list of str
        Set names in update order (a set may appear twice).
    """
    active = [nm for nm in schema.sets if schema.incident(nm)]
    if not active:
        return []
    deg = {nm: sum(r.strength for r, _ in schema.incident(nm)) for nm in active}
    start = max(active, key=lambda s: (deg[s], -list(schema.sets).index(s)))
    seen = [start]
    i = 0
    while i < len(seen):
        for nb in schema.neighbours(seen[i]):
            if nb not in seen and nb in active:
                seen.append(nb)
        i += 1
    for nm in active:
        if nm not in seen:
            seen.append(nm)
    seen = [s for s in seen if not (s in schema.anchors and schema.anchors[s].fixed)]
    back = seen[-2::-1] if len(seen) > 1 else []
    return seen + back
