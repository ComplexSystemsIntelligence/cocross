"""Orders over time: stable fits of a sequence and incremental placement.

:func:`fit_sequence` fits one schema per period.  From the second period on,
every set that also existed before is softly anchored to its previous order
(matched by element labels), so the orders change only where the data ask
for it: the temporal crossings (pairs of elements that swap between periods)
are traded against the crossings within the period.  :func:`temporal_drift`
measures the change as the normalised Kendall distance between consecutive
orders, and :func:`insert_elements` places new elements at their barycentres
in a fitted order without refitting (live dashboards).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from ._orders import order_to_pos, scaled_positions
from .metrics import kendall_distance, relation_crossings
from .order import relation_scale

if TYPE_CHECKING:  # pragma: no cover
    from .estimator import CoCross
    from .schema import Schema

__all__ = ["fit_sequence", "temporal_drift", "temporal_crossings", "insert_elements"]


def _previous_target(prev_labels: list[str], prev_order: np.ndarray, labels: list[str]) -> np.ndarray | None:
    """Target scaled positions of the current elements from the previous order."""
    pos = scaled_positions(prev_order)
    where = {lab: pos[i] for i, lab in enumerate(prev_labels)}
    common = [lab in where for lab in labels]
    if not any(common):
        return None
    return np.array([where.get(lab, 0.5) for lab in labels])


def fit_sequence(
    schemas: Sequence["Schema"],
    temporal_coupling: float = 0.5,
    coupling: float | None = None,
    sets: Sequence[str] | None = None,
    **cocross_kw: Any,
) -> list["CoCross"]:
    """Fit a sequence of schemas with orders that stay stable over time.

    Parameters
    ----------
    schemas : list of Schema
        One schema per period; sets are matched by name and elements by label.
    temporal_coupling : float, default 0.5
        Strength of the soft anchor to the previous period's order (relative
        to the average pull of the set; 0 fits every period alone).  New
        elements get a neutral middle target.
    coupling : float, optional
        Alias of ``temporal_coupling``.
    sets : list of str, optional
        Sets to stabilise (all shared sets by default).  Sets with a user
        anchor keep it.
    **cocross_kw
        Passed to :class:`~cocross.CoCross`.

    Returns
    -------
    list of CoCross
        One fitted model per period.

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> ss = []
    >>> for t in range(3):
    ...     s = Schema()
    ...     _ = s.add_relation("a", "b", np.eye(5) + 0.1 * t)
    ...     ss.append(s)
    >>> models = fit_sequence(ss, temporal_coupling=1.0, random_state=0)
    >>> len(models)
    3
    """
    from .estimator import CoCross

    mu = float(temporal_coupling if coupling is None else coupling)
    models: list[CoCross] = []
    prev = None
    for schema in schemas:
        s = schema
        init: dict[str, np.ndarray] | None = None
        if prev is not None and mu > 0:
            s = schema.copy()
            init = {}
            for nm, es in schema.sets.items():
                if sets is not None and nm not in sets:
                    continue
                if nm not in prev.schema_.sets or nm in schema.anchors:
                    continue
                target = _previous_target(prev.schema_.sets[nm].labels, prev.orders_[nm], es.labels)
                if target is None:
                    continue
                s.anchor(nm, target=target, strength=mu)
                init[nm] = np.argsort(target, kind="stable")
        kw = dict(cocross_kw)
        if init:
            kw["init"] = init
        m = CoCross(**kw).fit(s)
        if s is not schema:
            m.schema_ = schema  # report against the user's schema
        models.append(m)
        prev = m
    return models


def _as_orders(item: Any) -> tuple[dict[str, np.ndarray], dict[str, list[str]] | None]:
    if hasattr(item, "orders_"):
        return item.orders_, {k: v.labels for k, v in item.schema_.sets.items()}
    return item, None


def temporal_drift(
    orders_list: Sequence[Any],
    set_name: str | None = None,
    undirected: bool = False,
) -> np.ndarray | dict[str, np.ndarray]:
    """Normalised Kendall distance between consecutive orders.

    Parameters
    ----------
    orders_list : list of dict or list of fitted CoCross
        Orders per period.  With fitted models the elements are matched by
        label and only elements present in both periods count; with plain
        dicts the sets must keep their size.
    set_name : str, optional
        One set; all sets present everywhere by default.
    undirected : bool, default False
        Ignore a reversal.

    Returns
    -------
    ndarray of shape (T - 1,), or dict of str to such arrays
    """
    items = [_as_orders(x) for x in orders_list]
    if set_name is None:
        names = [k for k in items[0][0] if all(k in o for o, _ in items)] if items else []
        return {k: np.asarray(temporal_drift(orders_list, k, undirected)) for k in names}
    out = []
    for (o1, l1), (o2, l2) in zip(items[:-1], items[1:]):
        a, b = np.asarray(o1[set_name], int), np.asarray(o2[set_name], int)
        if l1 is not None and l2 is not None:
            lab1, lab2 = l1[set_name], l2[set_name]
            common = sorted(set(lab1) & set(lab2))
            if len(common) < 2:
                out.append(0.0)
                continue
            idx = {lab: k for k, lab in enumerate(common)}
            a = np.array([idx[lab1[i]] for i in a if lab1[i] in idx])
            b = np.array([idx[lab2[i]] for i in b if lab2[i] in idx])
        out.append(kendall_distance(a, b, undirected))
    return np.asarray(out)


def temporal_crossings(order1: np.ndarray, order2: np.ndarray) -> int:
    """Number of element pairs that swap between two orders (unnormalised Kendall).

    Parameters
    ----------
    order1, order2 : array of int
        Two orders of the same elements.

    Returns
    -------
    int
    """
    n = len(order1)
    return int(round(kendall_distance(order1, order2) * n * (n - 1) / 2))


def insert_elements(
    model: "CoCross",
    set_name: str,
    rows: Mapping[str, Any],
    labels: Sequence[str] | None = None,
    inplace: bool = False,
) -> np.ndarray:
    """Place new elements of a set at their barycentres without refitting.

    Parameters
    ----------
    model : CoCross
        A fitted model.
    set_name : str
        The set that grows.
    rows : dict of str to array-like
        For each relation (by name) touching the set, the links of the new
        elements as rows: shape ``(k, n_other)`` (for a one-mode relation
        ``n_other`` is the old size of the set).
    labels : list of str, optional
        Labels of the new elements.
    inplace : bool, default False
        Also extend ``model.schema_`` (a new schema object with the new rows
        and zero columns where needed), ``model.orders_``, ``positions_`` and
        the crossing attributes.

    Returns
    -------
    ndarray of int
        The new order of the set; the new elements have indices
        ``n_old .. n_old + k - 1``.  Elements without links go last.
    """
    schema = model.schema_
    n_old = schema.sets[set_name].n
    mats = {
        name: sp.csr_matrix(np.asarray(m, float) if not sp.issparse(m) else m) for name, m in rows.items()
    }
    ks = {m.shape[0] for m in mats.values()}
    if len(ks) != 1:
        raise ValueError("all row blocks must have the same number of new elements")
    k = ks.pop()
    x = {nm: scaled_positions(o) for nm, o in model.orders_.items()}
    num = np.zeros(k)
    den = np.zeros(k)
    for name, m in mats.items():
        rel = schema.relation(name)
        if set_name not in (rel.source, rel.target):
            raise ValueError(f"relation {name!r} does not touch {set_name!r}")
        other = rel.target if rel.source == set_name else rel.source
        if m.shape[1] != schema.sets[other].n:
            raise ValueError(f"rows for {name!r} need {schema.sets[other].n} columns")
        lam = max(rel.strength, 1e-12) * relation_scale(rel, schema, model.relation_weighting)
        pos, neg = m.copy(), m.copy()
        pos.data = np.clip(pos.data, 0, None)
        neg.data = np.clip(-neg.data, 0, None)
        num += lam * (pos @ x[other] + neg @ (1.0 - x[other]))
        den += lam * np.asarray(pos.sum(axis=1) + neg.sum(axis=1)).ravel()
    bary = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.inf)
    cur = x[set_name]
    old = np.asarray(model.orders_[set_name], int)
    slots = np.searchsorted(cur[old], bary, side="right")
    seq: list[int] = []
    by_slot: dict[int, list[int]] = {}
    for j in np.argsort(bary, kind="stable"):
        by_slot.setdefault(int(slots[j]), []).append(n_old + int(j))
    for p in range(n_old + 1):
        seq.extend(by_slot.get(p, []))
        if p < n_old:
            seq.append(int(old[p]))
    new_order = np.asarray(seq, int)
    if inplace:
        _extend_model(model, set_name, mats, labels, k, new_order)
    return new_order


def _extend_model(
    model: "CoCross",
    set_name: str,
    mats: Mapping[str, sp.csr_matrix],
    labels: Sequence[str] | None,
    k: int,
    new_order: np.ndarray,
) -> None:
    from dataclasses import replace

    from .schema import EntitySet

    schema = model.schema_
    es = schema.sets[set_name]
    n_old = es.n
    lab = list(es.labels) + (
        list(labels) if labels is not None else [f"{set_name}[{n_old + i}]" for i in range(k)]
    )
    w = None if es.weights is None else np.concatenate([es.weights, np.ones(k)])
    s = schema.copy()
    s.sets[set_name] = EntitySet(set_name, lab, w)
    rels = []
    for r in schema.relations:
        m = r.matrix
        add = mats.get(r.name)
        if r.one_mode and r.source == set_name:
            top = sp.hstack([m, sp.csr_matrix((n_old, k))])
            blk = add if add is not None else sp.csr_matrix((k, n_old))
            bottom = sp.hstack([blk, sp.csr_matrix((k, k))])
            m = sp.vstack([top, bottom]).tocsr()
        elif r.source == set_name:
            m = sp.vstack([m, add if add is not None else sp.csr_matrix((k, m.shape[1]))]).tocsr()
        elif r.target == set_name:
            m = sp.hstack([m, (add.T if add is not None else sp.csr_matrix((m.shape[0], k)))]).tocsr()
        else:
            rels.append(r)
            continue
        mask = None
        rels.append(replace(r, matrix=sp.csr_matrix(m), mask=mask))
    s.relations = rels
    if set_name in s.anchors:
        a = s.anchors[set_name]
        s.anchors[set_name] = replace(a, positions=np.concatenate([a.positions, np.full(k, 0.5)]))
    model.schema_ = s
    model.orders_ = {**model.orders_, set_name: new_order}
    model.positions_ = {kk: order_to_pos(v) for kk, v in model.orders_.items()}
    model.crossings_ = {r.name: relation_crossings(r, model.orders_) for r in s.relations}
    model.crossing_ratios_ = {
        r.name: relation_crossings(r, model.orders_, normalized=True) for r in s.relations
    }
