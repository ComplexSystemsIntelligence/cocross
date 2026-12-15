"""Context: local orders, relation tension and derived relations.

A set shared by several relations gets one order in :class:`~cocross.CoCross`.
:func:`contextual_orders` relaxes that: every relation receives its own
*local* order of each of its sets, tied to a *consensus* order by a coupling
strength in ``[0, 1]``.  With coupling 0 every relation is ordered alone,
with coupling 1 all relations share the consensus; in between each local
order is a compromise (a generalisation of the coupled orders of van
Beusekom et al. 2024, doi:10.1109/pacificvis60374.2024.00028, from one shared
dimension to any schema).  The distance
of a local order from the consensus shows which relation "bends" the common
picture most.

:func:`tension` gives each relation's share of the total normalised crossings
relative to its share of the weight: above 1 the relation is strained by the
others.  :func:`derived_relation` composes a chain ``A-B-C`` into an ``A-C``
relation (the fourth-corner idea of ecology), added as a supplementary view by
:func:`add_derived` unless asked otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Mapping

import numpy as np
import scipy.sparse as sp

from ._orders import scaled_positions
from .metrics import kendall_distance, relation_crossings

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = [
    "ContextualOrders",
    "contextual_orders",
    "tension",
    "derived_relation",
    "add_derived",
    "balance_weights",
    "records_schema",
]


@dataclass
class ContextualOrders:
    """Result of :func:`contextual_orders`.

    Attributes
    ----------
    consensus : dict of str to ndarray
        Shared order of every set.
    local : dict of str to dict of str to ndarray
        ``local[relation][set]``: the order of a set as seen by one relation.
    bending : dict of str to dict of str to float
        Normalised Kendall distance of each local order from the consensus.
    crossing_ratios : dict of str to float
        Crossing ratio of every relation under its local orders.
    coupling : float
    """

    consensus: dict[str, np.ndarray]
    local: dict[str, dict[str, np.ndarray]]
    bending: dict[str, dict[str, float]]
    crossing_ratios: dict[str, float]
    coupling: float
    meta: dict[str, Any] = field(default_factory=dict)


def _single(schema: "Schema", rel: "Relation") -> "Schema":
    from .schema import Schema

    s = Schema()
    for nm in dict.fromkeys((rel.source, rel.target)):  # ordered: reproducible sweeps
        s.sets[nm] = schema.sets[nm]
    s.relations = [replace(rel, role="core", coupling=1.0, weight=1.0)]
    return s


def contextual_orders(
    schema: "Schema",
    coupling: float = 0.5,
    n_iter: int = 2,
    consensus: Mapping[str, np.ndarray] | None = None,
    **cocross_kw: Any,
) -> ContextualOrders:
    """Per-relation local orders tied to a consensus order.

    Parameters
    ----------
    schema : Schema
    coupling : float in [0, 1], default 0.5
        0: every relation ordered alone; 1: one shared order.  The local fit
        of a relation anchors each of its sets to the consensus with strength
        ``coupling / (1 - coupling)`` (a fixed anchor at 1).
    n_iter : int, default 2
        Alternations: local orders, then the consensus as the strength
        weighted mean position (Borda) of the local orders.
    consensus : dict, optional
        Start consensus; by default a :class:`~cocross.CoCross` fit.
    **cocross_kw
        Passed to every :class:`~cocross.CoCross` (e.g. ``random_state``).

    Returns
    -------
    ContextualOrders
    """
    from .estimator import CoCross

    if not 0 <= coupling <= 1:
        raise ValueError("coupling must be in [0, 1]")
    kw = {"n_init": 4, **cocross_kw}
    if consensus is None:
        cons = dict(CoCross(**kw).fit(schema).orders_)
    else:
        cons = {k: np.asarray(v, int) for k, v in consensus.items()}
    active = [r for r in schema.relations if r.strength > 0]
    local: dict[str, dict[str, np.ndarray]] = {}
    for _ in range(max(int(n_iter), 1)):
        for rel in active:
            sub = _single(schema, rel)
            for nm in sub.sets:
                if coupling >= 1:
                    sub.anchor(nm, order=cons[nm], fixed=True)
                elif coupling > 0:
                    sub.anchor(nm, order=cons[nm], strength=coupling / (1.0 - coupling))
            init = {nm: cons[nm] for nm in sub.sets}
            m = CoCross(**{**kw, "init": init}).fit(sub)
            local[rel.name] = {nm: m.orders_[nm] for nm in sub.sets}
        # consensus: strength-weighted mean scaled position over local orders
        for nm in schema.sets:
            num = np.zeros(schema.sets[nm].n)
            den = 0.0
            for rel in active:
                if nm in local.get(rel.name, {}):
                    num += rel.strength * scaled_positions(local[rel.name][nm])
                    den += rel.strength
            if den > 0:
                cons[nm] = np.lexsort((scaled_positions(cons[nm]), num / den))
    bending = {r: {nm: kendall_distance(o, cons[nm]) for nm, o in sets.items()} for r, sets in local.items()}
    ratios = {}
    for rel in active:
        orders = {**cons, **local[rel.name]}
        ratios[rel.name] = relation_crossings(rel, orders, normalized=True)
    return ContextualOrders(cons, local, bending, ratios, float(coupling))


def tension(schema: "Schema", orders: Mapping[str, np.ndarray], normalized: bool = True) -> dict[str, float]:
    """Each relation's share of the crossings relative to its share of weight.

    ``tension_r = ratio_r / (sum_s lambda_s ratio_s / sum_s lambda_s)`` over the
    active relations, with ``ratio`` the crossing ratio (or raw crossings when
    ``normalized=False``) and ``lambda`` the strength.  1 is an average share;
    above 1 the relation is strained by the others.  Supplementary relations
    are compared with the same active mean.

    Parameters
    ----------
    schema : Schema
        The schema whose relations are compared.
    orders : dict of str to ndarray
        Order of every set.
    normalized : bool, default True
        Compare crossing ratios; with False, raw weighted crossings.

    Returns
    -------
    dict of str to float
    """
    vals = {r.name: relation_crossings(r, orders, normalized) for r in schema.relations}
    lam = {r.name: r.strength for r in schema.relations}
    tot_l = sum(v for v in lam.values() if v > 0)
    if tot_l <= 0:
        return {k: 0.0 for k in vals}
    mean = sum(lam[k] * vals[k] for k in vals if lam[k] > 0) / tot_l
    if mean <= 0:
        return {k: 0.0 if v <= 0 else float("inf") for k, v in vals.items()}
    return {k: float(v / mean) for k, v in vals.items()}


def _oriented(schema: "Schema", a: str, b: str, name: str | None) -> sp.csr_matrix:
    for r in schema.relations:
        if name is not None and r.name != name:
            continue
        if r.source == a and r.target == b:
            return sp.csr_matrix(r.matrix)
        if r.source == b and r.target == a:
            return sp.csr_matrix(r.matrix.T)
    raise KeyError(f"no relation between {a!r} and {b!r}")


def derived_relation(
    schema: "Schema",
    a: str,
    b: str,
    c: str,
    first: str | None = None,
    second: str | None = None,
    normalize: str = "none",
) -> sp.csr_matrix:
    """Compose a chain ``A-B-C`` into an ``A-C`` matrix: ``W_AC = W_AB @ W_BC``.

    Parameters
    ----------
    schema : Schema
    a, b, c : str
        Set names; relations ``a-b`` and ``b-c`` may be stored either way round.
    first, second : str, optional
        Names of the relations to use when several link the same sets.
    normalize : {"none", "row", "mean"}, default "none"
        ``"row"`` divides ``W_AB`` by its absolute row sums first (an average
        over the middle set), ``"mean"`` divides by the size of ``b``.

    Returns
    -------
    scipy.sparse.csr_matrix of shape (n_a, n_c)
    """
    ab = _oriented(schema, a, b, first)
    bc = _oriented(schema, b, c, second)
    if normalize == "row":
        rs = np.asarray(abs(ab).sum(axis=1)).ravel()
        ab = sp.diags(1.0 / np.where(rs > 0, rs, 1.0)) @ ab
    elif normalize == "mean":
        ab = ab / max(schema.sets[b].n, 1)
    elif normalize != "none":
        raise ValueError("normalize must be 'none', 'row' or 'mean'")
    out = sp.csr_matrix(ab @ bc)
    out.eliminate_zeros()
    return out


def add_derived(
    schema: "Schema",
    a: str,
    b: str,
    c: str,
    name: str | None = None,
    role: str = "supplementary",
    first: str | None = None,
    second: str | None = None,
    normalize: str = "none",
    **kwargs: Any,
) -> "Relation":
    """Add the derived ``A-C`` relation of a chain ``A-B-C`` to the schema.

    By default it is supplementary: it is shown and measured, not fitted.
    Give ``role="core"`` or ``"context"`` when the indirect structure should
    also be clean.  Extra keywords go to :meth:`Schema.add_relation`.

    Parameters
    ----------
    schema : Schema
        The schema to extend (changed in place).
    a, b, c : str
        Set names of the chain ``a-b-c``.
    name : str, optional
        Name of the new relation; defaults to ``"a-c via b"``.
    role : {"core", "context", "supplementary"}, default "supplementary"
        Role of the new relation.
    first, second : str, optional
        Names of the relations to use when several link the same sets.
    normalize : {"none", "row", "mean"}, default "none"
        See :func:`derived_relation`.
    **kwargs
        Passed to :meth:`Schema.add_relation`.

    Returns
    -------
    Relation
    """
    mat = derived_relation(schema, a, b, c, first, second, normalize)
    rel = schema.add_relation(a, c, mat, name=name or f"{a}-{c} via {b}", role=role, **kwargs)
    rel.meta["derived_from"] = (a, b, c)
    return rel


def balance_weights(
    schema: "Schema",
    n_iter: int = 3,
    eta: float = 1.0,
    **cocross_kw: Any,
) -> "Schema":
    """Tune relation weights until every relation carries a similar tension.

    Each step fits :class:`~cocross.CoCross`, then multiplies the weight of
    every active relation by ``tension ** eta`` (strained relations pull
    harder next time) and rescales the weights to their original total.

    Parameters
    ----------
    schema : Schema
        The schema.
    n_iter : int, default 3
        Number of fit-and-reweight steps.
    eta : float, default 1.0
        Exponent of the tension in the update.
    **cocross_kw
        Passed to :class:`~cocross.CoCross`.

    Returns
    -------
    Schema
        A copy with new relation weights.
    """
    from .estimator import CoCross

    out = schema.copy()
    total = sum(r.weight for r in out.relations if r.strength > 0)
    for _ in range(max(int(n_iter), 1)):
        m = CoCross(**{"n_init": 4, **cocross_kw}).fit(out)
        t = tension(out, m.orders_)
        new = []
        for r in out.relations:
            if r.strength > 0 and np.isfinite(t[r.name]) and t[r.name] > 0:
                new.append(replace(r, weight=float(r.weight * t[r.name] ** eta)))
            else:
                new.append(r)
        s = sum(r.weight for r in new if r.strength > 0)
        out.relations = [
            replace(r, weight=r.weight * total / s) if r.strength > 0 and s > 0 else r for r in new
        ]
    return out


def records_schema(
    records: Any,
    axes: list[str],
    weight: str | None = None,
    cyclic: bool = False,
) -> tuple["Schema", Any]:
    """A chain schema from n-ary records (categorical parallel coordinates).

    Every axis column becomes a set (its distinct values, sorted, are the
    elements) and every pair of neighbouring axes a relation holding the
    contingency table of the records.  Fitting the schema orders the axes so
    that the record polylines cross little; the crossings of the fitted
    orders are :func:`cocross.metrics.hyperedge_crossings` of the codes.

    Parameters
    ----------
    records : pandas.DataFrame
        One row per record (event, case, transaction).
    axes : list of str
        Axis columns in drawing order.
    weight : str, optional
        Column of record weights.
    cyclic : bool, default False
        Also link the last axis to the first.

    Returns
    -------
    schema : Schema
    codes : pandas.DataFrame
        The axis columns as element indices (and the weight column).
    """
    import pandas as pd

    from .schema import Schema

    s = Schema()
    codes = pd.DataFrame(index=records.index)
    for ax in axes:
        cat = pd.Categorical(records[ax].astype(str))
        s.add_set(ax, labels=list(cat.categories))
        codes[ax] = cat.codes.astype(int)
    w = np.ones(len(records)) if weight is None else np.asarray(records[weight], float)
    if weight is not None:
        codes[weight] = w
    pairs = list(zip(axes[:-1], axes[1:]))
    if cyclic and len(axes) > 2:
        pairs.append((axes[-1], axes[0]))
    for a, b in pairs:
        m = sp.coo_matrix((w, (codes[a].to_numpy(), codes[b].to_numpy())), shape=(s.sets[a].n, s.sets[b].n))
        s.add_relation(a, b, m.tocsr(), name=f"{a}-{b}")
    return s, codes
