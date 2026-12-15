"""Generators with planted structure and flagship instances.

Every function returns ``(schema, truth)``: a :class:`~cocross.Schema` ready
for :class:`~cocross.CoCross` and a dictionary with what was planted, so a
fitted order can be checked against it.  The common keys of ``truth`` are

``"labels"``
    block label of every element, per set (``dict[str, ndarray]``);
``"orders"``
    a planted order per set (element indices, first to last) under which
    every relation shows its blocks;
``"cells"``
    the planted blocks as lists of element indices, per set;
``"params"``
    the arguments of the call.

The generators (:func:`make_star`, :func:`make_chain`, :func:`make_cycle`,
:func:`make_dsm`, :func:`make_signed`, :func:`make_temporal`,
:func:`make_overlapping`, :func:`make_cell_formation`) plant aligned blocks:
block ``b`` of one set is linked to block ``b`` of every neighbouring set.  A
link inside a block appears with probability ``density``, a link outside with
probability ``noise``.  Weights are binary, counts (Poisson) or log-normal;
links inside a block are heavier than noise links.  With ``shuffle=True``
(the default) the elements are presented in a random order, which is what an
ordering method has to undo.

The flagship instances are synthetic but shaped like real cases:
:func:`tool_assignment` (flexible manufacturing, product families sharing
tool kits, a tool-magazine capacity), :func:`traceability_qfd` (a
systems-engineering V-model with a QFD house of quality and its roof, an
electric bicycle), :func:`university_ranking` (a bibliometric ranking with
indicators, fields, periods and stakeholder weights) and
:func:`flavour_network_synthetic` (recipes, ingredients and flavour
compounds); :func:`make_ocel_log` writes a small object-centric event log
for :func:`cocross.io.from_ocel`.  Every function is deterministic for a given ``random_state``.

Three small real or shipped data sets return a :class:`~cocross.Schema`
whose ``meta`` names the source: :func:`davis_southern_women` (women x
events), :func:`les_miserables` (co-appearance of characters, one-mode) and
:func:`product_knowledge_graph` (an RDF graph in Turtle shipped with the
package).  :func:`bipartite_pattern` draws the classical kinds of bipartite
graphs (blocks, nested, banded, staircase, checkerboard, ...) as a single
matrix, :func:`make_multipartite` plants aligned blocks on any schema graph
and :func:`supplier_timeline` gives a sequence of supplier x part tables with
slow drift and one structural break.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd

from ._orders import order_to_pos
from .schema import Schema

__all__ = [
    "make_star",
    "make_chain",
    "make_cycle",
    "make_dsm",
    "make_signed",
    "make_temporal",
    "make_overlapping",
    "make_cell_formation",
    "tool_assignment",
    "traceability_qfd",
    "university_ranking",
    "flavour_network_synthetic",
    "make_ocel_log",
    "order_agreement",
    "block_contiguity",
    "davis_southern_women",
    "les_miserables",
    "product_knowledge_graph",
    "bipartite_pattern",
    "make_multipartite",
    "supplier_timeline",
    "PATTERN_KINDS",
]

WEIGHT_TYPES = ("binary", "counts", "lognormal")


# ----------------------------------------------------------------- helpers
def _sizes(n: int, k: int) -> list[int]:
    """Split ``n`` into ``k`` near-equal parts."""
    if k < 1 or n < k:
        raise ValueError(f"cannot split {n} elements into {k} blocks")
    return [n // k + (1 if i < n % k else 0) for i in range(k)]


def _permutation(n: int, rng: np.random.Generator, shuffle: bool) -> np.ndarray:
    return rng.permutation(n) if shuffle else np.arange(n)


def _draw_weights(n: int, inside: bool, rng: np.random.Generator, weights: str) -> np.ndarray:
    if weights == "binary":
        return np.ones(n)
    if weights == "counts":
        return 1.0 + rng.poisson(3.0 if inside else 0.5, size=n)
    if weights == "lognormal":
        return rng.lognormal(1.0 if inside else 0.0, 0.5, size=n)
    raise ValueError(f"weights must be one of {WEIGHT_TYPES}")


def _block_matrix(
    za: np.ndarray,
    zb: np.ndarray,
    rng: np.random.Generator,
    density: float,
    noise: float,
    weights: str,
    mapping: np.ndarray | None = None,
) -> np.ndarray:
    """Planted block matrix: block ``a`` of the rows meets block
    ``mapping[a]`` of the columns."""
    target = za if mapping is None else mapping[za]
    same = target[:, None] == zb[None, :]
    links = rng.random(same.shape) < np.where(same, density, noise)
    out = np.zeros(same.shape)
    inside = links & same
    outside = links & ~same
    out[inside] = _draw_weights(int(inside.sum()), True, rng, weights)
    out[outside] = _draw_weights(int(outside.sum()), False, rng, weights)
    # every element keeps at least one link inside its block
    for i in np.flatnonzero(~(out != 0).any(axis=1)):
        cand = np.flatnonzero(same[i])
        if len(cand):
            out[i, rng.choice(cand)] = _draw_weights(1, True, rng, weights)[0]
    for j in np.flatnonzero(~(out != 0).any(axis=0)):
        cand = np.flatnonzero(same[:, j])
        if len(cand):
            out[rng.choice(cand), j] = _draw_weights(1, True, rng, weights)[0]
    return out


def _planted_set(n: int, k: int, rng: np.random.Generator, shuffle: bool) -> tuple[np.ndarray, np.ndarray]:
    """Block labels in presentation order and the planted order."""
    z0 = np.repeat(np.arange(k), _sizes(n, k))
    perm = _permutation(n, rng, shuffle)
    return z0[perm], np.argsort(perm, kind="stable")


def _cells(z: np.ndarray, order: np.ndarray) -> list[np.ndarray]:
    pos = order_to_pos(order)
    out = []
    for b in np.unique(z[z >= 0]):
        idx = np.flatnonzero(z == b)
        out.append(idx[np.argsort(pos[idx], kind="stable")])
    return out


def _check(density: float, noise: float, weights: str) -> None:
    if not 0 <= noise <= 1 or not 0 < density <= 1:
        raise ValueError("density must be in (0, 1] and noise in [0, 1]")
    if weights not in WEIGHT_TYPES:
        raise ValueError(f"weights must be one of {WEIGHT_TYPES}")


def _letters(k: int) -> list[str]:
    return [chr(ord("A") + i) if i < 26 else f"S{i}" for i in range(k)]


def _planted_schema(
    sizes: dict[str, int],
    edges: Sequence[tuple[str, str]],
    n_blocks: int,
    density: float,
    noise: float,
    weights: str,
    shuffle: bool,
    rng: np.random.Generator,
    mappings: dict[int, np.ndarray] | None = None,
) -> tuple[Schema, dict[str, Any]]:
    _check(density, noise, weights)
    labels, orders = {}, {}
    s = Schema()
    for name, n in sizes.items():
        z, order = _planted_set(n, n_blocks, rng, shuffle)
        labels[name], orders[name] = z, order
        s.add_set(name, [f"{name}_{i}" for i in range(n)])
    for e, (a, b) in enumerate(edges):
        m = None if mappings is None else mappings.get(e)
        s.add_relation(
            a, b, _block_matrix(labels[a], labels[b], rng, density, noise, weights, m), name=f"{a}-{b}"
        )
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k: _cells(labels[k], orders[k]) for k in labels},
        "n_blocks": n_blocks,
    }
    return s, truth


def order_agreement(found: np.ndarray, planted: np.ndarray) -> float:
    """Agreement of two orders, direction-free: the absolute Kendall rank
    correlation of the positions.

    Parameters
    ----------
    found, planted : ndarray of int
        Orders (element indices, first to last).

    Returns
    -------
    float
        In ``[0, 1]``; 1 when one order is the other or its reversal.

    Examples
    --------
    >>> import numpy as np
    >>> order_agreement(np.array([2, 1, 0]), np.array([0, 1, 2]))
    1.0
    """
    from scipy.stats import kendalltau

    pf = order_to_pos(np.asarray(found, int))
    pp = order_to_pos(np.asarray(planted, int))
    tau = kendalltau(pf, pp).statistic
    return float(abs(tau)) if np.isfinite(tau) else 0.0


def block_contiguity(order: np.ndarray, labels: np.ndarray) -> float:
    """How contiguous the planted blocks are along an order.

    The score is ``(k - 1) / c``, where ``k`` is the number of blocks and
    ``c`` the number of label changes between neighbours of the order.  It
    is 1 when every block is one run, whatever the sequence of the blocks,
    and it falls as misplaced elements split the runs.  Elements with a
    negative label (buses, orphans) are skipped.

    Parameters
    ----------
    order : ndarray of int
        Element indices, first to last.
    labels : ndarray of int
        Planted block label of every element.

    Returns
    -------
    float
        In ``(0, 1]``.

    Examples
    --------
    >>> import numpy as np
    >>> block_contiguity(np.array([0, 2, 1, 3]), np.array([0, 1, 0, 1]))
    1.0
    """
    z = np.asarray(labels)[np.asarray(order, int)]
    z = z[z >= 0]
    k = len(np.unique(z))
    changes = int(np.sum(z[1:] != z[:-1]))
    return 1.0 if changes == 0 else (k - 1) / changes


# -------------------------------------------------------------- generators
def make_star(
    n_centre: int = 60,
    leaf_sizes: Sequence[int] = (30, 20, 25),
    n_blocks: int = 4,
    density: float = 0.6,
    noise: float = 0.05,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] | None = None,
) -> tuple[Schema, dict[str, Any]]:
    """A star schema: one central set linked to several attribute sets.

    This is the case of Pigler et al. (2016, doi:10.12700/aph.13.2.2016.2.12):
    objects described by several categorical attributes.  Every set is cut
    into ``n_blocks`` aligned blocks.

    Parameters
    ----------
    n_centre : int, default 60
        Size of the central set.
    leaf_sizes : sequence of int, default (30, 20, 25)
        Sizes of the attribute sets (one relation each).
    n_blocks : int, default 4
        Number of planted blocks.
    density : float, default 0.6
        Probability of a link inside a block.
    noise : float, default 0.05
        Probability of a link outside the blocks.
    weights : {"binary", "counts", "lognormal"}, default "binary"
        Link weights.
    shuffle : bool, default True
        Present the elements in a random order.
    random_state : int, optional
        Seed.
    names : sequence of str, optional
        Set names, the centre first; default ``"object"``, ``"attr1"``, ...

    Returns
    -------
    schema : Schema
    truth : dict
        ``labels``, ``orders``, ``cells``, ``n_blocks``, ``params``.

    Examples
    --------
    >>> s, truth = make_star(40, (20, 10), random_state=0)
    >>> s.kind(), truth["n_blocks"]
    ('star', 4)
    """
    rng = np.random.default_rng(random_state)
    names = (
        list(names) if names is not None else ["object"] + [f"attr{i + 1}" for i in range(len(leaf_sizes))]
    )
    if len(names) != len(leaf_sizes) + 1:
        raise ValueError("names must hold the centre and one name per leaf")
    sizes = {names[0]: int(n_centre)} | {nm: int(n) for nm, n in zip(names[1:], leaf_sizes)}
    s, truth = _planted_schema(
        sizes, [(names[0], nm) for nm in names[1:]], n_blocks, density, noise, weights, shuffle, rng
    )
    truth["params"] = dict(
        n_centre=n_centre,
        leaf_sizes=tuple(leaf_sizes),
        n_blocks=n_blocks,
        density=density,
        noise=noise,
        weights=weights,
        shuffle=shuffle,
        random_state=random_state,
    )
    return s, truth


def make_chain(
    sizes: Sequence[int] = (40, 50, 30, 40),
    n_blocks: int = 4,
    density: float = 0.6,
    noise: float = 0.05,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] | None = None,
) -> tuple[Schema, dict[str, Any]]:
    """A chain schema ``A - B - C - ...`` with aligned blocks.

    A chain is the shape of a bill of materials (product, module, part,
    material) or of traceability (requirement, function, component, test).

    Parameters
    ----------
    sizes : sequence of int, default (40, 50, 30, 40)
        Set sizes along the chain.
    n_blocks : int, default 4
    density, noise : float
        Link probabilities inside and outside the blocks.
    weights : {"binary", "counts", "lognormal"}, default "binary"
    shuffle : bool, default True
    random_state : int, optional
    names : sequence of str, optional
        Set names; default ``"A"``, ``"B"``, ...

    Returns
    -------
    schema : Schema
    truth : dict

    Examples
    --------
    >>> s, truth = make_chain((10, 12, 8, 6), n_blocks=2, random_state=1)
    >>> s.kind()
    'chain'
    """
    if len(sizes) < 2:
        raise ValueError("a chain needs at least two sets")
    rng = np.random.default_rng(random_state)
    names = list(names) if names is not None else _letters(len(sizes))
    sz = {nm: int(n) for nm, n in zip(names, sizes)}
    s, truth = _planted_schema(
        sz, list(zip(names[:-1], names[1:])), n_blocks, density, noise, weights, shuffle, rng
    )
    truth["params"] = dict(
        sizes=tuple(sizes),
        n_blocks=n_blocks,
        density=density,
        noise=noise,
        weights=weights,
        shuffle=shuffle,
        random_state=random_state,
    )
    return s, truth


def make_cycle(
    sizes: Sequence[int] = (30, 40, 30, 40),
    n_blocks: int = 4,
    density: float = 0.6,
    noise: float = 0.05,
    weights: str = "binary",
    twist: bool = False,
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] | None = None,
) -> tuple[Schema, dict[str, Any]]:
    """A cyclic schema whose last relation links back to the first set.

    With ``twist=True`` the closing relation links block ``b`` to block
    ``k - 1 - b``: the blocks still exist, but no set of orders makes every
    relation block diagonal at once (a frustrated cycle).  The best one can
    do is to let one relation show an anti-diagonal.

    Parameters
    ----------
    sizes : sequence of int, default (30, 40, 30, 40)
        At least three sets.
    n_blocks : int, default 4
    density, noise : float
    weights : {"binary", "counts", "lognormal"}, default "binary"
    twist : bool, default False
        Reverse the block mapping of the closing relation.
    shuffle : bool, default True
    random_state : int, optional
    names : sequence of str, optional

    Returns
    -------
    schema : Schema
    truth : dict
        Also ``"frustrated"`` (the value of ``twist``).

    Examples
    --------
    >>> s, truth = make_cycle((10, 10, 10), n_blocks=2, random_state=0)
    >>> s.kind()
    'cycle'
    """
    if len(sizes) < 3:
        raise ValueError("a cycle needs at least three sets")
    rng = np.random.default_rng(random_state)
    names = list(names) if names is not None else _letters(len(sizes))
    sz = {nm: int(n) for nm, n in zip(names, sizes)}
    edges = list(zip(names, names[1:] + names[:1]))
    mappings = {len(edges) - 1: np.arange(n_blocks)[::-1].copy()} if twist else None
    s, truth = _planted_schema(sz, edges, n_blocks, density, noise, weights, shuffle, rng, mappings)
    truth["frustrated"] = bool(twist)
    truth["params"] = dict(
        sizes=tuple(sizes),
        n_blocks=n_blocks,
        density=density,
        noise=noise,
        weights=weights,
        twist=twist,
        shuffle=shuffle,
        random_state=random_state,
    )
    return s, truth


def make_dsm(
    n: int = 40,
    n_blocks: int = 4,
    density: float = 0.5,
    noise: float = 0.03,
    buses: int = 2,
    symmetric: bool = True,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    name: str = "component",
) -> tuple[Schema, dict[str, Any]]:
    """A design structure matrix (one-mode relation) with modules and buses.

    Components are grouped into ``n_blocks`` modules with dense internal
    interfaces.  A *bus* component (wiring harness, data bus, frame) is
    linked to most components of every module; buses get the block label
    ``n_blocks`` and are planted at the end of the order.

    Parameters
    ----------
    n : int, default 40
        Number of components, buses included.
    n_blocks : int, default 4
        Number of modules.
    density, noise : float
        Interface probabilities inside and outside the modules.
    buses : int, default 2
        Number of bus components.
    symmetric : bool, default True
        Undirected interfaces; otherwise directed (information flow).
    weights : {"binary", "counts", "lognormal"}, default "binary"
    shuffle : bool, default True
    random_state : int, optional
    name : str, default "component"
        Name of the set; the relation is ``name + "-" + name``.

    Returns
    -------
    schema : Schema
    truth : dict
        Also ``"buses"`` (indices of the bus components).

    Examples
    --------
    >>> s, truth = make_dsm(20, 3, buses=1, random_state=0)
    >>> s.relations[0].one_mode
    True
    """
    _check(density, noise, weights)
    if buses < 0 or buses >= n - n_blocks:
        raise ValueError("buses must be in [0, n - n_blocks)")
    rng = np.random.default_rng(random_state)
    z0 = np.concatenate(
        [np.repeat(np.arange(n_blocks), _sizes(n - buses, n_blocks)), np.full(buses, n_blocks)]
    )
    perm = _permutation(n, rng, shuffle)
    z, order = z0[perm], np.argsort(perm, kind="stable")
    m = _block_matrix(z, z, rng, density, noise, weights)
    bus = z == n_blocks
    hit = rng.random((n, n)) < 0.8
    bus_links = (bus[:, None] | bus[None, :]) & hit
    m[bus_links & (m == 0)] = _draw_weights(int((bus_links & (m == 0)).sum()), True, rng, weights)
    if symmetric:
        m = np.triu(m, 1)
        m = m + m.T
    np.fill_diagonal(m, 0.0)
    s = Schema()
    s.add_set(name, [f"{name}_{i}" for i in range(n)])
    s.add_relation(name, name, m, name=f"{name}-{name}")
    truth = {
        "labels": {name: z},
        "orders": {name: order},
        "cells": {name: _cells(np.where(bus, -1, z), order)},
        "buses": np.flatnonzero(bus),
        "n_blocks": n_blocks,
        "params": dict(
            n=n,
            n_blocks=n_blocks,
            density=density,
            noise=noise,
            buses=buses,
            symmetric=symmetric,
            weights=weights,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return s, truth


def make_signed(
    n_rows: int = 40,
    n_cols: int = 30,
    n_blocks: int = 3,
    density: float = 0.5,
    noise: float = 0.03,
    negative: float = 0.6,
    one_mode: bool = False,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] = ("row", "col"),
) -> tuple[Schema, dict[str, Any]]:
    """A signed relation: attraction inside the blocks, repulsion between
    opposite blocks.

    Row block ``b`` has positive links to column block ``b`` and negative
    links to the opposite block ``k - 1 - b``.  Under the mirror rule of
    cocross a negative link pulls an element to the mirrored position of
    its partner, so both kinds of links agree with the planted order.

    Parameters
    ----------
    n_rows, n_cols : int
        Set sizes (``n_cols`` is ignored when ``one_mode``).
    n_blocks : int, default 3
    density, noise : float
        Probabilities of positive links inside and of noise links outside
        the blocks; noise links get a random sign.
    negative : float, default 0.6
        Probability of a negative link between opposite blocks, relative to
        ``density``.
    one_mode : bool, default False
        A symmetric one-mode relation (a QFD roof, SDG interactions).
    weights : {"binary", "counts", "lognormal"}, default "binary"
        Magnitudes of the links.
    shuffle : bool, default True
    random_state : int, optional
    names : (str, str), default ("row", "col")
        Set names; only the first is used when ``one_mode``.

    Returns
    -------
    schema : Schema
    truth : dict
        Also ``"n_negative"`` (number of negative entries).

    Examples
    --------
    >>> s, truth = make_signed(20, 15, random_state=0)
    >>> s.relations[0].signed
    True
    """
    _check(density, noise, weights)
    rng = np.random.default_rng(random_state)
    za, oa = _planted_set(n_rows, n_blocks, rng, shuffle)
    if one_mode:
        zb, ob = za, oa
    else:
        zb, ob = _planted_set(n_cols, n_blocks, rng, shuffle)
    m = _block_matrix(za, zb, rng, density, noise, weights)
    outside = (m != 0) & (za[:, None] != zb[None, :])
    m[outside] *= rng.choice([-1.0, 1.0], size=int(outside.sum()))
    opposite = (n_blocks - 1 - za)[:, None] == zb[None, :]
    opposite &= za[:, None] != zb[None, :]
    neg = opposite & (rng.random(m.shape) < density * negative)
    m[neg] = -_draw_weights(int(neg.sum()), True, rng, weights)
    s = Schema()
    if one_mode:
        m = np.triu(m, 1)
        m = m + m.T
        s.add_set(names[0], [f"{names[0]}_{i}" for i in range(n_rows)])
        s.add_relation(names[0], names[0], m, name=f"{names[0]}-{names[0]}", signed=True)
        labels, orders = {names[0]: za}, {names[0]: oa}
    else:
        s.add_set(names[0], [f"{names[0]}_{i}" for i in range(n_rows)])
        s.add_set(names[1], [f"{names[1]}_{i}" for i in range(n_cols)])
        s.add_relation(names[0], names[1], m, name=f"{names[0]}-{names[1]}", signed=True)
        labels, orders = {names[0]: za, names[1]: zb}, {names[0]: oa, names[1]: ob}
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k: _cells(labels[k], orders[k]) for k in labels},
        "n_blocks": n_blocks,
        "n_negative": int((m < 0).sum()),
        "params": dict(
            n_rows=n_rows,
            n_cols=n_cols,
            n_blocks=n_blocks,
            density=density,
            noise=noise,
            negative=negative,
            one_mode=one_mode,
            weights=weights,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return s, truth


def make_temporal(
    n_periods: int = 5,
    n_rows: int = 50,
    n_cols: int = 30,
    n_blocks: int = 4,
    drift: float = 0.1,
    density: float = 0.6,
    noise: float = 0.05,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] = ("unit", "feature"),
) -> tuple[list[Schema], dict[str, Any]]:
    """A sequence of schemas whose row blocks drift over time.

    The same rows and columns appear in every period.  From one period to
    the next a share ``drift`` of the rows moves to a neighbouring block, so
    a good sequence of orders changes a little, not completely.

    Parameters
    ----------
    n_periods : int, default 5
    n_rows, n_cols : int
        Set sizes.
    n_blocks : int, default 4
    drift : float, default 0.1
        Share of rows that change block between consecutive periods.
    density, noise : float
    weights : {"binary", "counts", "lognormal"}, default "binary"
    shuffle : bool, default True
        One random presentation order, the same in every period.
    random_state : int, optional
    names : (str, str), default ("unit", "feature")

    Returns
    -------
    schemas : list of Schema
        One pair schema per period.
    truth : dict
        ``labels`` and ``orders`` are lists with one dict per period;
        ``moved`` lists the rows that changed block at every step.

    Examples
    --------
    >>> schemas, truth = make_temporal(3, 20, 10, 2, random_state=0)
    >>> len(schemas), len(truth["moved"])
    (3, 2)
    """
    _check(density, noise, weights)
    if not 0 <= drift <= 1:
        raise ValueError("drift must be in [0, 1]")
    rng = np.random.default_rng(random_state)
    r_name, c_name = names
    zr0 = np.repeat(np.arange(n_blocks), _sizes(n_rows, n_blocks))
    zc0 = np.repeat(np.arange(n_blocks), _sizes(n_cols, n_blocks))
    pr, pc = _permutation(n_rows, rng, shuffle), _permutation(n_cols, rng, shuffle)
    zr, zc = zr0[pr], zc0[pc]
    oc = np.argsort(pc, kind="stable")
    base_rank = np.argsort(np.argsort(pr, kind="stable"), kind="stable")
    schemas, labels, orders, moved = [], [], [], []
    for t in range(n_periods):
        if t > 0:
            k = int(round(drift * n_rows))
            who = np.sort(rng.choice(n_rows, size=k, replace=False))
            step = rng.choice([-1, 1], size=k)
            step[zr[who] == 0] = 1
            step[zr[who] == n_blocks - 1] = -1
            zr = zr.copy()
            zr[who] = zr[who] + step
            moved.append(who)
        s = Schema()
        s.add_set(r_name, [f"{r_name}_{i}" for i in range(n_rows)])
        s.add_set(c_name, [f"{c_name}_{i}" for i in range(n_cols)])
        s.add_relation(
            r_name, c_name, _block_matrix(zr, zc, rng, density, noise, weights), name=f"{r_name}-{c_name}"
        )
        schemas.append(s)
        labels.append({r_name: zr.copy(), c_name: zc.copy()})
        orders.append({r_name: np.lexsort((base_rank, zr)), c_name: oc.copy()})
    truth = {
        "labels": labels,
        "orders": orders,
        "moved": moved,
        "n_blocks": n_blocks,
        "params": dict(
            n_periods=n_periods,
            n_rows=n_rows,
            n_cols=n_cols,
            n_blocks=n_blocks,
            drift=drift,
            density=density,
            noise=noise,
            weights=weights,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return schemas, truth


def make_overlapping(
    n_rows: int = 60,
    n_cols: int = 40,
    n_blocks: int = 4,
    overlap: float = 0.25,
    density: float = 0.7,
    noise: float = 0.03,
    weights: str = "binary",
    shuffle: bool = True,
    random_state: int | None = None,
    names: Sequence[str] = ("row", "col"),
) -> tuple[Schema, dict[str, Any]]:
    """Overlapping blocks: neighbouring blocks share some rows and columns.

    In the planted order every block is an interval of rows and of columns;
    consecutive intervals overlap by ``overlap`` times the block size, so
    the elements in an overlap belong to two blocks.  A row and a column are
    linked with probability ``density`` when they share a block.

    Parameters
    ----------
    n_rows, n_cols : int
    n_blocks : int, default 4
    overlap : float, default 0.25
        Overlap of consecutive blocks, as a share of the block size.
    density, noise : float
    weights : {"binary", "counts", "lognormal"}, default "binary"
    shuffle : bool, default True
    random_state : int, optional
    names : (str, str), default ("row", "col")

    Returns
    -------
    schema : Schema
    truth : dict
        ``blocks`` is a list of ``{set: indices}`` dicts (the format of
        :func:`cocross.io.from_blockclust`); ``membership`` holds a boolean
        matrix (elements x blocks) per set; ``labels`` holds the first
        block of every element.

    Examples
    --------
    >>> s, truth = make_overlapping(30, 20, 3, random_state=0)
    >>> len(truth["blocks"])
    3
    """
    _check(density, noise, weights)
    if not 0 <= overlap < 1:
        raise ValueError("overlap must be in [0, 1)")
    rng = np.random.default_rng(random_state)

    def intervals(n: int) -> np.ndarray:
        size = n / (n_blocks - (n_blocks - 1) * overlap)
        member = np.zeros((n, n_blocks), bool)
        for b in range(n_blocks):
            lo = int(round(b * size * (1 - overlap)))
            hi = int(round(lo + size))
            member[lo : min(hi, n), b] = True
        member[member.sum(axis=1) == 0, -1] = True
        return member

    mr0, mc0 = intervals(n_rows), intervals(n_cols)
    pr, pc = _permutation(n_rows, rng, shuffle), _permutation(n_cols, rng, shuffle)
    mr, mc = mr0[pr], mc0[pc]
    share = (mr.astype(int) @ mc.T.astype(int)) > 0
    links = rng.random(share.shape) < np.where(share, density, noise)
    m = np.zeros(share.shape)
    m[links & share] = _draw_weights(int((links & share).sum()), True, rng, weights)
    m[links & ~share] = _draw_weights(int((links & ~share).sum()), False, rng, weights)
    r_name, c_name = names
    s = Schema()
    s.add_set(r_name, [f"{r_name}_{i}" for i in range(n_rows)])
    s.add_set(c_name, [f"{c_name}_{i}" for i in range(n_cols)])
    s.add_relation(r_name, c_name, m, name=f"{r_name}-{c_name}")
    orders = {r_name: np.argsort(pr, kind="stable"), c_name: np.argsort(pc, kind="stable")}
    labels = {r_name: mr.argmax(axis=1), c_name: mc.argmax(axis=1)}
    blocks = [{r_name: np.flatnonzero(mr[:, b]), c_name: np.flatnonzero(mc[:, b])} for b in range(n_blocks)]
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k: _cells(labels[k], orders[k]) for k in labels},
        "blocks": blocks,
        "membership": {r_name: mr, c_name: mc},
        "n_blocks": n_blocks,
        "params": dict(
            n_rows=n_rows,
            n_cols=n_cols,
            n_blocks=n_blocks,
            overlap=overlap,
            density=density,
            noise=noise,
            weights=weights,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return s, truth


def make_cell_formation(
    n_machines: int = 20,
    n_parts: int = 40,
    n_cells: int = 4,
    voids: float = 0.2,
    exceptional: float = 0.04,
    n_operators: int = 0,
    shuffle: bool = True,
    random_state: int | None = None,
) -> tuple[Schema, dict[str, Any]]:
    """A machine-part incidence matrix for cell formation.

    The classical benchmark matrices of the cell formation literature (King
    1980, doi:10.1080/00207548008919662; the Goncalves-Resende collection)
    are not reproduced here: the package ships only data whose every entry can be guaranteed, so this
    generator plants an instance of the same kind instead.  Machines and
    parts are grouped into ``n_cells`` cells; inside a cell a part visits a
    machine unless the entry is a *void* (probability ``voids``); outside
    the cells a part visits a machine with probability ``exceptional``.
    With ``n_operators > 0`` a machine x operator qualification relation is
    added, making a star around the machines.

    Parameters
    ----------
    n_machines, n_parts : int
    n_cells : int, default 4
    voids : float, default 0.2
        Probability of a zero inside a cell.
    exceptional : float, default 0.04
        Probability of a one outside the cells.
    n_operators : int, default 0
    shuffle : bool, default True
    random_state : int, optional

    Returns
    -------
    schema : Schema
        Sets ``"machine"``, ``"part"`` (and ``"operator"``).
    truth : dict
        Also ``"exceptional"`` (list of (machine, part) pairs), ``"n_voids"``
        and ``"grouping_efficacy"`` of the planted cells,
        ``(e - e_out) / (e + e_void)``.

    Examples
    --------
    >>> s, truth = make_cell_formation(8, 12, 2, random_state=0)
    >>> 0 < truth["grouping_efficacy"] <= 1
    True
    """
    rng = np.random.default_rng(random_state)
    zm, om = _planted_set(n_machines, n_cells, rng, shuffle)
    zp, op = _planted_set(n_parts, n_cells, rng, shuffle)
    m = _block_matrix(zm, zp, rng, 1.0 - voids, exceptional, "binary")
    same = zm[:, None] == zp[None, :]
    e = int(m.sum())
    e_out = int((m[~same] > 0).sum())
    e_void = int((m[same] == 0).sum())
    s = Schema()
    s.add_set("machine", [f"M{i + 1}" for i in range(n_machines)])
    s.add_set("part", [f"P{i + 1}" for i in range(n_parts)])
    s.add_relation("machine", "part", m, name="routing")
    labels = {"machine": zm, "part": zp}
    orders = {"machine": om, "part": op}
    if n_operators:
        zo, oo = _planted_set(n_operators, n_cells, rng, shuffle)
        s.add_set("operator", [f"O{i + 1}" for i in range(n_operators)])
        s.add_relation(
            "machine", "operator", _block_matrix(zm, zo, rng, 0.7, 0.05, "binary"), name="qualification"
        )
        labels["operator"], orders["operator"] = zo, oo
    rows, cols = np.nonzero((m > 0) & ~same)
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k: _cells(labels[k], orders[k]) for k in labels},
        "n_blocks": n_cells,
        "exceptional": list(zip(rows.tolist(), cols.tolist())),
        "n_voids": e_void,
        "grouping_efficacy": (e - e_out) / (e + e_void),
        "params": dict(
            n_machines=n_machines,
            n_parts=n_parts,
            n_cells=n_cells,
            voids=voids,
            exceptional=exceptional,
            n_operators=n_operators,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return s, truth


# ------------------------------------------------------------- flagships
def tool_assignment(
    n_products: int = 60,
    n_tools: int = 120,
    n_machines: int = 6,
    magazine: int = 40,
    n_families: int | None = None,
    random_state: int | None = 0,
) -> tuple[Schema, dict[str, Any]]:
    """Products, cutting tools and machines of a flexible manufacturing cell.

    A synthetic instance in the style of the tool assignment problem of
    Darányi et al. (2023, doi:10.1016/j.cirpj.2023.02.002): products come in
    families that share a tool kit, a few common tools (standard drills, face mills) are used by most
    products, some special tools by one or two products only, and a product
    now and then borrows a tool from the kit of a neighbouring family.
    Tools fit the machines through their holder (two spindle interfaces);
    common tools fit every machine.  Every machine has a tool magazine of
    ``magazine`` pockets, so a group of products can share a machine only if
    the distinct tools it needs fit in the magazine.  Annual volumes are
    the element weights of the products.

    Parameters
    ----------
    n_products : int, default 60
    n_tools : int, default 120
    n_machines : int, default 6
    magazine : int, default 40
        Tool magazine capacity (pockets per machine).
    n_families : int, optional
        Number of product families; default ``round(n_products / 8)``.
    random_state : int, optional, default 0

    Returns
    -------
    schema : Schema
        Chain ``product - tool - machine``: relation ``"uses"`` (binary,
        product x tool, ``meta["capacity"] = magazine``) and ``"fits"``
        (binary, tool x machine, a context relation with coupling 0.1: the
        holders say where a tool can go, not which products belong
        together).  Product weights are annual volumes.
    truth : dict
        ``labels`` (family of products and tools, spindle type of machines;
        common tools get -1), ``orders``, ``cells`` (products per family),
        ``tool_kind`` (``"common"``, ``"kit"``, ``"special"``),
        ``volumes``, ``magazine``, ``family_tools`` (distinct tools needed
        by every family), ``machine_type``, ``params``.

    Examples
    --------
    >>> s, truth = tool_assignment(random_state=0)
    >>> s.relation("uses").matrix.shape
    (60, 120)
    """
    rng = np.random.default_rng(random_state)
    k = n_families or max(2, int(round(n_products / 8)))
    n_common = max(1, int(round(0.08 * n_tools)))
    n_special = int(round(0.12 * n_tools))
    n_kit = n_tools - n_common - n_special
    if n_kit < k:
        raise ValueError("too few tools for the number of families")
    n_types = 2 if n_machines >= 2 else 1
    # products by family, tools: kits by family, then specials, then commons
    zp0 = np.repeat(np.arange(k), _sizes(n_products, k))
    kit_fam = np.repeat(np.arange(k), _sizes(n_kit, k))
    use = np.zeros((n_products, n_tools))
    kit_idx = {f: np.flatnonzero(kit_fam == f) for f in range(k)}
    common = np.arange(n_kit + n_special, n_tools)
    for p in range(n_products):
        f = zp0[p]
        own = kit_idx[f]
        pick = rng.random(len(own)) < 0.7
        if pick.sum() < 3:
            pick[rng.choice(len(own), size=min(3, len(own)), replace=False)] = True
        use[p, own[pick]] = 1
        use[p, common[rng.random(len(common)) < 0.45]] = 1
        if rng.random() < 0.3:
            g = min(k - 1, max(0, f + rng.choice([-1, 1])))
            if g != f:
                use[p, rng.choice(kit_idx[g], size=min(2, len(kit_idx[g])), replace=False)] = 1
    special_fam = np.zeros(n_special, int)
    for t in range(n_special):
        owner = rng.integers(n_products)
        special_fam[t] = zp0[owner]
        use[owner, n_kit + t] = 1
        if rng.random() < 0.4:
            mates = np.flatnonzero(zp0 == zp0[owner])
            use[rng.choice(mates), n_kit + t] = 1
    tool_fam = np.concatenate([kit_fam, special_fam, np.full(n_common, -1)])
    kind = np.array(["kit"] * n_kit + ["special"] * n_special + ["common"] * n_common)
    # machines and holders
    mtype0 = np.repeat(np.arange(n_types), _sizes(n_machines, n_types))
    fam_type = np.arange(k) % n_types
    fits = np.zeros((n_tools, n_machines))
    for t in range(n_tools):
        if tool_fam[t] < 0:
            fits[t] = 1
            continue
        ty = fam_type[tool_fam[t]]
        fits[t, mtype0 == ty] = 1
        if rng.random() < 0.15:
            fits[t, rng.choice(np.flatnonzero(mtype0 != ty))] = 1
    fam_scale = rng.lognormal(0.0, 0.5, size=k)
    volumes = np.round(fam_scale[zp0] * rng.lognormal(np.log(1500), 0.7, size=n_products), -1) + 10
    # planted orders: products by family; tools by family with specials next to
    # their kit, common tools last; machines by spindle type
    planted_tool = np.lexsort((np.arange(n_tools), kind == "special", np.where(tool_fam < 0, k, tool_fam)))
    perm_p = rng.permutation(n_products)
    perm_t = rng.permutation(n_tools)
    perm_m = rng.permutation(n_machines)
    use_s = use[perm_p][:, perm_t]
    fits_s = fits[perm_t][:, perm_m]
    inv_t = np.argsort(perm_t)
    s = Schema()
    s.add_set("product", [f"P{i + 1:02d}" for i in range(n_products)], weights=volumes[perm_p])
    tool_names = []
    count = {"kit": 0, "special": 0, "common": 0}
    prefix = {"kit": "T", "special": "S", "common": "C"}
    for t in perm_t:
        count[kind[t]] += 1
        tool_names.append(f"{prefix[kind[t]]}{count[kind[t]]:03d}")
    s.add_set("tool", tool_names)
    hold = ["HSK-63", "HSK-100"]
    s.add_set(
        "machine",
        [f"M{i + 1} ({hold[mtype0[j]] if n_types == 2 else 'HSK-63'})" for i, j in enumerate(perm_m)],
    )
    r = s.add_relation("product", "tool", use_s, name="uses")
    r.meta["capacity"] = int(magazine)
    s.add_relation("tool", "machine", fits_s, name="fits", role="context", coupling=0.1)
    zp, zt, zm = zp0[perm_p], tool_fam[perm_t], mtype0[perm_m]
    orders = {
        "product": np.argsort(perm_p, kind="stable"),
        "tool": inv_t[planted_tool],
        "machine": np.argsort(perm_m, kind="stable"),
    }
    family_tools = [int((use[zp0 == f].sum(axis=0) > 0).sum()) for f in range(k)]
    truth = {
        "labels": {"product": zp, "tool": zt, "machine": zm},
        "orders": orders,
        "cells": {"product": _cells(zp, orders["product"])},
        "n_blocks": k,
        "tool_kind": kind[perm_t],
        "volumes": volumes[perm_p],
        "magazine": int(magazine),
        "family_tools": family_tools,
        "machine_type": zm,
        "params": dict(
            n_products=n_products,
            n_tools=n_tools,
            n_machines=n_machines,
            magazine=magazine,
            n_families=k,
            random_state=random_state,
        ),
    }
    return s, truth


_REQ = [
    ("R01 Range of 80 km", 0, 5),
    ("R02 Recharge within 4 h", 0, 3),
    ("R03 Assist up to 25 km/h", 1, 5),
    ("R04 Hill-climbing support", 1, 4),
    ("R05 Quiet motor", 1, 2),
    ("R06 Smooth assistance", 2, 4),
    ("R07 Clear status display", 2, 3),
    ("R08 Mass below 23 kg", 3, 4),
    ("R09 Rideable in heavy rain", 3, 3),
    ("R10 Reliable braking", 3, 5),
    ("R11 Theft protection", 3, 3),
    ("R12 Low maintenance", 1, 2),
]
_CHAR = [
    ("C01 Battery capacity", 0),
    ("C02 Charging power", 0),
    ("C03 Motor torque", 1),
    ("C04 Motor noise", 1),
    ("C05 Control response time", 2),
    ("C06 Display contrast", 2),
    ("C07 Total mass", 3),
    ("C08 Ingress protection", 3),
    ("C09 Braking distance", 3),
    ("C10 Service interval", 1),
    ("C11 Lock resistance", 3),
]
_QFD = {
    (0, 0): 9,
    (0, 6): 3,
    (1, 1): 9,
    (1, 0): 3,
    (2, 2): 3,
    (2, 4): 3,
    (2, 0): 1,
    (3, 2): 9,
    (3, 0): 3,
    (4, 3): 9,
    (4, 2): 3,
    (5, 4): 9,
    (5, 2): 3,
    (6, 5): 9,
    (7, 6): 9,
    (7, 0): 3,
    (8, 7): 9,
    (8, 9): 1,
    (9, 8): 9,
    (9, 6): 1,
    (10, 10): 9,
    (11, 9): 9,
    (11, 7): 3,
}
_ROOF = {
    (0, 6): -3,
    (2, 3): -3,
    (2, 6): -1,
    (0, 1): 1,
    (7, 9): 3,
    (7, 6): -1,
    (8, 6): 1,
    (10, 6): -1,
    (0, 2): -1,
    (4, 5): 1,
}
_FUNC = [
    ("F01 Store energy", 0),
    ("F02 Charge battery", 0),
    ("F03 Convert energy to torque", 1),
    ("F04 Transmit torque", 1),
    ("F05 Sense pedalling", 2),
    ("F06 Control assistance", 2),
    ("F07 Inform rider", 2),
    ("F08 Carry rider and loads", 3),
    ("F09 Decelerate", 3),
    ("F10 Secure bicycle", 3),
    ("F11 Seal against water", 3),
]
_ALLOC = {
    0: [0, 5],
    1: [1],
    2: [2, 5],
    3: [2, 3],
    4: [2],
    5: [4, 5],
    6: [6],
    7: [7],
    8: [10],
    9: [8],
    10: [9],
    11: [3, 10],
}
_COMP = [
    ("K01 Battery cells", 0),
    ("K02 Battery management", 0),
    ("K03 Charger", 0),
    ("K04 Charging port", 0),
    ("K05 Hub motor", 1),
    ("K06 Planetary gear", 1),
    ("K07 Chain and sprockets", 1),
    ("K08 Torque sensor", 2),
    ("K09 Speed sensor", 2),
    ("K10 Motor controller", 2),
    ("K11 Handlebar display", 2),
    ("K12 Wiring harness", 2),
    ("K13 Frame", 3),
    ("K14 Hydraulic brakes", 3),
    ("K15 Frame lock", 3),
    ("K16 Seals and gaskets", 3),
]
_REAL = {
    0: [0, 1],
    1: [2, 3, 1],
    2: [4, 9],
    3: [5, 6],
    4: [7, 8],
    5: [9, 1],
    6: [10, 11],
    7: [12],
    8: [13],
    9: [14],
    10: [15, 3],
}
_DSM = [
    (0, 1),
    (1, 3),
    (2, 3),
    (1, 9),
    (0, 12),
    (4, 5),
    (5, 6),
    (4, 12),
    (4, 9),
    (7, 9),
    (8, 9),
    (9, 10),
    (11, 10),
    (11, 9),
    (11, 7),
    (11, 8),
    (11, 1),
    (11, 3),
    (12, 13),
    (12, 14),
    (15, 0),
    (15, 9),
    (15, 3),
    (13, 12),
    (6, 12),
]
_TEST = [
    ("T01 Cell capacity test", [0]),
    ("T02 BMS protection test", [1]),
    ("T03 Charger efficiency test", [2, 3]),
    ("T04 Motor torque bench test", [4, 9]),
    ("T05 Gear endurance test", [5, 6]),
    ("T06 Torque sensor calibration", [7]),
    ("T07 Speed sensor calibration", [8]),
    ("T08 Controller software test", [9]),
    ("T09 Display readability test", [10]),
    ("T10 Harness continuity test", [11]),
    ("T11 Frame fatigue test", [12]),
    ("T12 Brake performance test", [13]),
    ("T13 Water spray test", [15, 3, 10]),
    ("T14 EMC test", [9, 11, 2]),
    ("T15 Kickstand load test", []),
]


def traceability_qfd(random_state: int | None = 0, shuffle: bool = True) -> tuple[Schema, dict[str, Any]]:
    """Systems-engineering traceability with a QFD house of quality.

    A small, hand-built V-model of an electric bicycle drive system, with
    four subsystems (energy, drive, control and display, structure and
    safety).  The chain *requirement - function - component - test*
    carries the allocation, the realisation and the verification; the
    house of quality links the requirements to engineering
    characteristics with the usual 9/3/1 strengths, and its roof is a
    signed one-mode relation on the characteristics (+3/+1 synergy, -1/-3
    conflict, such as battery capacity against total mass).  The
    components have an interface matrix (a design structure matrix) with
    the wiring harness as a bus.  Two defects are planted: the frame lock
    is not covered by any test, so requirement R11 is untested, and test
    T15 verifies a component that is no longer in the design.

    Parameters
    ----------
    random_state : int, optional, default 0
        Seed of the presentation order.
    shuffle : bool, default True
        Present the elements of every set in a random order.

    Returns
    -------
    schema : Schema
        Sets ``requirement`` (weights = customer importance 1-5),
        ``characteristic``, ``function``, ``component``, ``test``;
        relations ``qfd``, ``roof`` (signed, context), ``allocation``,
        ``realisation``, ``interfaces`` (one-mode) and ``verification``.
    truth : dict
        ``labels`` (subsystem of every element, -1 for the orphan test),
        ``orders`` (by subsystem), ``untested_requirements``,
        ``untested_components``, ``orphan_tests``, ``importance``,
        ``subsystems``, ``params``.

    Examples
    --------
    >>> s, truth = traceability_qfd()
    >>> truth["untested_requirements"]
    ['R11 Theft protection']
    """
    rng = np.random.default_rng(random_state)
    subsystems = ["energy", "drive", "control and display", "structure and safety"]
    n_r, n_c, n_f, n_k, n_t = len(_REQ), len(_CHAR), len(_FUNC), len(_COMP), len(_TEST)
    qfd = np.zeros((n_r, n_c))
    for (i, j), v in _QFD.items():
        qfd[i, j] = v
    roof = np.zeros((n_c, n_c))
    for (i, j), v in _ROOF.items():
        roof[i, j] = roof[j, i] = v
    alloc = np.zeros((n_r, n_f))
    for i, fs in _ALLOC.items():
        alloc[i, fs] = 1
    real = np.zeros((n_f, n_k))
    for i, ks in _REAL.items():
        real[i, ks] = 1
    dsm = np.zeros((n_k, n_k))
    for i, j in _DSM:
        dsm[i, j] = dsm[j, i] = 1
    ver = np.zeros((n_k, n_t))
    for t, (_, ks) in enumerate(_TEST):
        ver[ks, t] = 1
    z = {
        "requirement": np.array([g for _, g, _ in _REQ]),
        "characteristic": np.array([g for _, g in _CHAR]),
        "function": np.array([g for _, g in _FUNC]),
        "component": np.array([g for _, g in _COMP]),
    }
    test_sub = []
    for _, ks in _TEST:
        test_sub.append(int(np.bincount(z["component"][ks]).argmax()) if ks else -1)
    z["test"] = np.array(test_sub)
    names = {
        "requirement": [nm for nm, _, _ in _REQ],
        "characteristic": [nm for nm, _ in _CHAR],
        "function": [nm for nm, _ in _FUNC],
        "component": [nm for nm, _ in _COMP],
        "test": [nm for nm, _ in _TEST],
    }
    perm = {k: _permutation(len(v), rng, shuffle) for k, v in names.items()}
    importance = np.array([w for _, _, w in _REQ], float)

    def shuf(m: np.ndarray, a: str, b: str) -> pd.DataFrame:
        return pd.DataFrame(
            m[perm[a]][:, perm[b]],
            index=[names[a][i] for i in perm[a]],
            columns=[names[b][i] for i in perm[b]],
        )

    s = Schema()
    s.add_set(
        "requirement",
        [names["requirement"][i] for i in perm["requirement"]],
        weights=importance[perm["requirement"]],
    )
    for k in ("characteristic", "function", "component", "test"):
        s.add_set(k, [names[k][i] for i in perm[k]])
    s.add_relation("requirement", "characteristic", shuf(qfd, "requirement", "characteristic"), name="qfd")
    s.add_relation(
        "characteristic",
        "characteristic",
        shuf(roof, "characteristic", "characteristic"),
        name="roof",
        role="context",
        coupling=0.5,
        signed=True,
    )
    s.add_relation("requirement", "function", shuf(alloc, "requirement", "function"), name="allocation")
    s.add_relation("function", "component", shuf(real, "function", "component"), name="realisation")
    s.add_relation("component", "component", shuf(dsm, "component", "component"), name="interfaces")
    s.add_relation("component", "test", shuf(ver, "component", "test"), name="verification")
    labels = {k: z[k][perm[k]] for k in names}
    orders = {}
    for k in names:
        lab = labels[k]
        orig = np.argsort(perm[k], kind="stable")
        key = np.where(lab < 0, 99, lab)
        orders[k] = np.lexsort((order_to_pos(orig), key))
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k: _cells(labels[k], orders[k]) for k in labels},
        "n_blocks": 4,
        "subsystems": subsystems,
        "importance": importance[perm["requirement"]],
        "untested_requirements": ["R11 Theft protection"],
        "untested_components": ["K15 Frame lock"],
        "orphan_tests": ["T15 Kickstand load test"],
        "params": dict(random_state=random_state, shuffle=shuffle),
    }
    return s, truth


_INDICATORS = [
    "P",
    "P_top10",
    "P_top1",
    "PP_top10",
    "PP_top1",
    "PP_collab",
    "PP_int_collab",
    "PP_industry",
    "PP_OA",
]
_FIELDS = [
    "Biomedical and health sciences",
    "Life and earth sciences",
    "Mathematics and computer science",
    "Physical sciences and engineering",
    "Social sciences and humanities",
]
_PROFILES = {
    "comprehensive": [0.30, 0.20, 0.12, 0.23, 0.15],
    "technical": [0.06, 0.12, 0.27, 0.50, 0.05],
    "medical": [0.70, 0.15, 0.03, 0.07, 0.05],
    "social": [0.10, 0.10, 0.15, 0.10, 0.55],
}
_REGIONS = ["Western Europe", "Northern Europe", "Central and Eastern Europe", "North America", "East Asia"]
_STAKEHOLDERS = {
    "prospective student": [0.05, 0.05, 0.05, 0.25, 0.10, 0.05, 0.20, 0.05, 0.20],
    "research funder": [0.10, 0.15, 0.15, 0.20, 0.20, 0.05, 0.05, 0.00, 0.10],
    "industry partner": [0.10, 0.05, 0.05, 0.10, 0.05, 0.15, 0.10, 0.40, 0.00],
    "policy maker": [0.20, 0.10, 0.05, 0.10, 0.05, 0.10, 0.15, 0.10, 0.15],
}


def university_ranking(
    n_universities: int = 60,
    n_periods: int = 5,
    random_state: int | None = 0,
    size_weights: bool = False,
) -> tuple[Schema, dict[str, Any]]:
    """A synthetic bibliometric university ranking.

    The shape follows the CWTS Leiden Ranking: size-dependent indicators
    (``P``, ``P_top10``, ``P_top1``), size-independent impact
    (``PP_top10``, ``PP_top1``), collaboration (``PP_collab``,
    ``PP_int_collab``, ``PP_industry``) and open access (``PP_OA``), for
    five main fields and for overlapping four-year periods.  No value comes
    from the real ranking.  Every university has a profile (comprehensive,
    technical, medical, social), a region, a size and a latent impact that
    drifts slowly over the periods, so the indicators agree only in part:
    size against impact and industry against international collaboration
    are the built-in conflicts.

    Parameters
    ----------
    n_universities : int, default 60
    n_periods : int, default 5
    random_state : int, optional, default 0
    size_weights : bool, default False
        Give the universities their publication counts as element weights.
        Off by default: size is already an indicator of the performance
        table, and as an element weight it would let a few large
        universities decide the order of the indicators.

    Returns
    -------
    schema : Schema
        The latest period: ``performance`` (university x indicator,
        indicator values rescaled to ``[0, 1]`` by their rank), ``profile``
        (university x field, publication shares, context) and
        ``stakeholder weights`` (stakeholder x indicator, supplementary).
    truth : dict
        ``labels`` (profile of the universities, group of the indicators:
        0 size, 1 impact, 2 collaboration, 3 openness), ``orders``
        (universities by profile, then by impact; indicators by group),
        ``periods`` (names), ``schemas`` (one per period, performance and
        profile only), ``performance`` (raw values per period,
        DataFrames), ``by_field`` (latest period, one DataFrame of
        ``PP_top10`` and ``P`` per field), ``stakeholder_weights``
        (DataFrame), ``impact`` (latent impact per period), ``region``,
        ``profiles``, ``params``.

    Examples
    --------
    >>> s, truth = university_ranking(30, 3)
    >>> s.relation("performance").matrix.shape
    (30, 9)
    """
    rng = np.random.default_rng(random_state)
    n = n_universities
    prof_names = list(_PROFILES)
    prof = rng.choice(len(prof_names), size=n, p=[0.4, 0.25, 0.2, 0.15])
    region = rng.choice(len(_REGIONS), size=n)
    size = rng.lognormal(np.log(4000), 0.6, size=n) * np.where(prof == 0, 1.6, 1.0)
    impact = rng.normal(0.0, 1.0, size=n) + np.array([0.3, 0.2, -0.1, 0.0, 0.5])[region] - (region == 2) * 0.6
    shares = np.array([rng.dirichlet(60 * np.array(_PROFILES[prof_names[p]])) for p in prof])
    industry = rng.normal(0, 1, size=n) + 1.2 * (prof == 1) - 0.5 * (prof == 3)
    intl = rng.normal(0, 1, size=n) + np.array([0.3, 0.8, 1.0, -0.6, -0.8])[region] - 0.4 * (prof == 1)
    oa = rng.normal(0, 1, size=n) + np.array([0.8, 1.0, 0.2, -0.2, -0.6])[region]
    first = 2013
    periods = [f"{first + t}-{first + t + 3}" for t in range(n_periods)]
    labels_u = [f"U{i + 1:02d}" for i in range(n)]
    perf, schemas, impacts = {}, [], []
    stake = pd.DataFrame(_STAKEHOLDERS, index=_INDICATORS).T

    def rank01(x: np.ndarray) -> np.ndarray:
        return (np.argsort(np.argsort(x, kind="stable"), kind="stable") + 1) / len(x)

    for t, per in enumerate(periods):
        if t:
            impact = impact + rng.normal(0, 0.15, size=n)
            size = size * rng.lognormal(0.03, 0.05, size=n)
        impacts.append(impact.copy())
        p_tot = np.round(size)
        pp10 = np.clip(0.10 * np.exp(0.28 * impact + rng.normal(0, 0.05, n)), 0.02, 0.35)
        pp1 = np.clip(0.01 * np.exp(0.45 * impact + rng.normal(0, 0.08, n)), 0.001, 0.06)
        df = pd.DataFrame(
            {
                "P": p_tot,
                "P_top10": np.round(p_tot * pp10),
                "P_top1": np.round(p_tot * pp1),
                "PP_top10": pp10,
                "PP_top1": pp1,
                "PP_collab": np.clip(0.85 + 0.04 * rng.normal(0, 1, n) + 0.02 * intl, 0.6, 0.99),
                "PP_int_collab": np.clip(0.45 + 0.12 * intl + 0.03 * rng.normal(0, 1, n), 0.1, 0.9),
                "PP_industry": np.clip(0.04 + 0.025 * industry + 0.005 * rng.normal(0, 1, n), 0.002, 0.2),
                "PP_OA": np.clip(0.55 + 0.12 * oa + 0.03 * t + 0.03 * rng.normal(0, 1, n), 0.1, 0.98),
            },
            index=labels_u,
        )
        perf[per] = df
        st = Schema()
        st.add_set("university", labels_u, weights=p_tot if size_weights else None)
        st.add_set("indicator", _INDICATORS)
        st.add_set("field", _FIELDS)
        st.add_relation(
            "university",
            "indicator",
            np.column_stack([rank01(df[c].to_numpy()) for c in _INDICATORS]),
            name="performance",
        )
        st.add_relation("university", "field", shares, name="profile", role="context", coupling=0.5)
        schemas.append(st)
    s = schemas[-1].copy()
    s.add_set("stakeholder", list(stake.index))
    s.add_relation(
        "stakeholder", "indicator", stake.to_numpy(), name="stakeholder weights", role="supplementary"
    )
    last = perf[periods[-1]]
    by_field = {}
    for f, fname in enumerate(_FIELDS):
        fsize = last["P"].to_numpy() * shares[:, f]
        fimp = impact + rng.normal(0, 0.3, size=n) + 0.3 * (prof == np.array([2, 0, 1, 1, 3])[f])
        by_field[fname] = pd.DataFrame(
            {"P": np.round(fsize), "PP_top10": np.clip(0.10 * np.exp(0.28 * fimp), 0.01, 0.4)}, index=labels_u
        )
    groups = np.array([0, 0, 0, 1, 1, 2, 2, 2, 3])
    truth = {
        "labels": {"university": prof, "indicator": groups},
        "orders": {"university": np.lexsort((-impact, prof)), "indicator": np.arange(len(_INDICATORS))},
        "cells": {"university": [np.flatnonzero(prof == p) for p in range(len(prof_names))]},
        "n_blocks": len(prof_names),
        "periods": periods,
        "schemas": schemas,
        "performance": perf,
        "by_field": by_field,
        "stakeholder_weights": stake,
        "impact": impacts,
        "region": [_REGIONS[r] for r in region],
        "profiles": prof_names,
        "params": dict(
            n_universities=n_universities,
            n_periods=n_periods,
            random_state=random_state,
            size_weights=size_weights,
        ),
    }
    return s, truth


_CUISINES = {
    "North American": [
        "butter",
        "milk",
        "wheat",
        "vanilla",
        "cocoa",
        "egg",
        "brown sugar",
        "cinnamon",
        "peanut",
    ],
    "Southern European": [
        "tomato",
        "olive oil",
        "garlic",
        "basil",
        "parmesan",
        "oregano",
        "lemon",
        "anchovy",
    ],
    "East Asian": [
        "soy sauce",
        "ginger",
        "scallion",
        "sesame oil",
        "rice",
        "rice vinegar",
        "shiitake",
        "star anise",
    ],
    "Latin American": ["corn", "chili", "lime", "coriander leaf", "avocado", "cumin", "black bean", "onion"],
}
_COMPOUNDS = {
    "vanillin": ["vanilla", "cocoa", "brown sugar"],
    "diacetyl": ["butter", "milk", "parmesan"],
    "maltol": ["wheat", "cocoa", "brown sugar"],
    "pyrazines": ["cocoa", "peanut", "sesame oil", "corn", "wheat"],
    "cinnamaldehyde": ["cinnamon"],
    "eugenol": ["basil", "cinnamon", "star anise"],
    "linalool": ["basil", "coriander leaf", "lemon", "lime", "oregano"],
    "carvacrol": ["oregano"],
    "allyl sulfides": ["garlic", "onion", "scallion"],
    "limonene": ["lemon", "lime"],
    "glutamate": ["tomato", "parmesan", "soy sauce", "shiitake", "anchovy"],
    "gingerol": ["ginger"],
    "capsaicin": ["chili"],
    "anethole": ["star anise"],
    "cuminaldehyde": ["cumin"],
    "acetic acid": ["rice vinegar", "soy sauce"],
    "2-acetyl-1-pyrroline": ["rice", "corn", "wheat"],
    "hexanal": ["olive oil", "avocado", "black bean", "egg"],
}


def flavour_network_synthetic(
    n_recipes: int = 48, random_state: int | None = 0
) -> tuple[Schema, dict[str, Any]]:
    """Recipes, ingredients and flavour compounds: a teaching example.

    A small chain *recipe - ingredient - compound* in the spirit of the
    flavour network of Ahn et al. (2011, doi:10.1038/srep00196).  The recipes are synthetic: each
    is drawn mostly from the ingredient pool of one of four cuisines, with
    an occasional borrowed ingredient.  The ingredient-compound links are a
    simplified, illustrative selection of well-known key aroma compounds,
    not measured data.

    Parameters
    ----------
    n_recipes : int, default 48
    random_state : int, optional, default 0

    Returns
    -------
    schema : Schema
        Relations ``recipe-ingredient`` (binary) and
        ``ingredient-compound`` (binary).
    truth : dict
        ``labels`` (cuisine of recipes and ingredients), ``orders``,
        ``cells``, ``cuisines``, ``params``.

    Examples
    --------
    >>> s, truth = flavour_network_synthetic(random_state=0)
    >>> [r.name for r in s.relations]
    ['recipe-ingredient', 'ingredient-compound']
    """
    rng = np.random.default_rng(random_state)
    cuisines = list(_CUISINES)
    ingredients = [x for c in cuisines for x in _CUISINES[c]]
    z_ing = np.array([c for c, nm in enumerate(cuisines) for _ in _CUISINES[nm]])
    compounds = list(_COMPOUNDS)
    k = len(cuisines)
    z_rec = np.repeat(np.arange(k), _sizes(n_recipes, k))
    ri = np.zeros((n_recipes, len(ingredients)))
    for r in range(n_recipes):
        pool = np.flatnonzero(z_ing == z_rec[r])
        size = rng.integers(3, min(7, len(pool)) + 1)
        ri[r, rng.choice(pool, size=size, replace=False)] = 1
        if rng.random() < 0.35:
            ri[r, rng.choice(np.flatnonzero(z_ing != z_rec[r]))] = 1
    ic = np.zeros((len(ingredients), len(compounds)))
    for j, (_, ings) in enumerate(_COMPOUNDS.items()):
        for nm in ings:
            ic[ingredients.index(nm), j] = 1
    names = [f"{cuisines[c].split()[0][:5].lower()}-{i + 1:02d}" for i, c in enumerate(z_rec)]
    pr = rng.permutation(n_recipes)
    pi = rng.permutation(len(ingredients))
    pc = rng.permutation(len(compounds))
    s = Schema()
    s.add_set("recipe", [names[i] for i in pr])
    s.add_set("ingredient", [ingredients[i] for i in pi])
    s.add_set("compound", [compounds[i] for i in pc])
    s.add_relation("recipe", "ingredient", ri[pr][:, pi], name="recipe-ingredient")
    s.add_relation("ingredient", "compound", ic[pi][:, pc], name="ingredient-compound")
    z_comp = np.array([np.bincount(z_ing[ic[:, j] > 0], minlength=k).argmax() for j in range(len(compounds))])
    labels = {"recipe": z_rec[pr], "ingredient": z_ing[pi], "compound": z_comp[pc]}
    orders = {
        "recipe": np.argsort(pr, kind="stable"),
        "ingredient": np.argsort(pi, kind="stable"),
        "compound": np.argsort(pc, kind="stable")[np.lexsort((np.arange(len(pc)), z_comp))],
    }
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {k_: _cells(labels[k_], orders[k_]) for k_ in labels},
        "n_blocks": k,
        "cuisines": cuisines,
        "params": dict(n_recipes=n_recipes, random_state=random_state),
    }
    return s, truth


_SEGMENTS = ["office", "workshop", "garden"]
_CATEGORIES = {
    "office": ["paper", "toner", "stapler", "folder"],
    "workshop": ["drill bit", "glove", "screw set", "saw blade"],
    "garden": ["seed", "hose", "shears", "fertiliser"],
}
_VARIANTS = {
    "standard": ["place order", "confirm order", "pick item", "pack items", "send package", "pay order"],
    "express": ["place order", "pick item", "pack items", "send package", "pay order"],
    "problem": [
        "place order",
        "confirm order",
        "pick item",
        "pack items",
        "send package",
        "failed delivery",
        "send package",
        "payment reminder",
        "pay order",
    ],
}


def make_ocel_log(
    n_customers: int = 12,
    n_orders: int = 40,
    random_state: int | None = 0,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A small synthetic object-centric event log in OCEL 2.0 JSON form.

    Customers of three segments (office, workshop, garden) place orders for
    items of the product categories of their segment, with an occasional
    item from another category.  Every order follows one of three process
    variants (standard, express without confirmation, problem with a failed
    delivery and a payment reminder); the items of an order are picked one
    by one and packed into one package.  Events relate to the objects they
    touch, orders relate to their customer (object-to-object).  Read it with
    :func:`cocross.io.from_ocel`.

    Parameters
    ----------
    n_customers : int, default 12
    n_orders : int, default 40
    random_state : int, optional, default 0

    Returns
    -------
    log : dict
        ``objectTypes``, ``eventTypes``, ``objects`` and ``events`` in the
        OCEL 2.0 JSON layout (times as ISO strings).
    truth : dict
        ``segment`` of every customer, ``category`` of every item,
        ``variant`` of every order (dicts keyed by object id), ``params``.

    Examples
    --------
    >>> log, truth = make_ocel_log(random_state=0)
    >>> sorted({o["type"] for o in log["objects"]})
    ['customer', 'item', 'order', 'package']
    """
    rng = np.random.default_rng(random_state)
    objects: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    segment, category, variant = {}, {}, {}
    customers = []
    for c in range(n_customers):
        cid = f"c{c + 1:02d}"
        segment[cid] = _SEGMENTS[c % len(_SEGMENTS)]
        customers.append(cid)
        objects.append(
            {"id": cid, "type": "customer", "attributes": [{"name": "segment", "value": segment[cid]}]}
        )
    t = np.datetime64("2026-01-05T08:00")
    n_item, n_event = 0, 0

    def event(kind: str, ids: list[str], when: np.datetime64) -> None:
        nonlocal n_event
        n_event += 1
        events.append(
            {
                "id": f"e{n_event:04d}",
                "type": kind,
                "time": str(when),
                "relationships": [{"objectId": i, "qualifier": ""} for i in ids],
            }
        )

    for k in range(n_orders):
        cid = customers[int(rng.integers(n_customers))]
        oid, pid = f"o{k + 1:03d}", f"p{k + 1:03d}"
        var = str(rng.choice(list(_VARIANTS), p=[0.6, 0.25, 0.15]))
        variant[oid] = var
        objects.append(
            {"id": oid, "type": "order", "relationships": [{"objectId": cid, "qualifier": "placed by"}]}
        )
        objects.append({"id": pid, "type": "package"})
        items = []
        for _ in range(int(rng.integers(1, 5))):
            seg = segment[cid] if rng.random() < 0.85 else _SEGMENTS[int(rng.integers(len(_SEGMENTS)))]
            n_item += 1
            iid = f"i{n_item:04d}"
            category[iid] = str(rng.choice(_CATEGORIES[seg]))
            objects.append(
                {"id": iid, "type": "item", "attributes": [{"name": "category", "value": category[iid]}]}
            )
            items.append(iid)
        t = t + np.timedelta64(int(rng.integers(20, 240)), "m")
        when = t
        for act in _VARIANTS[var]:
            when = when + np.timedelta64(int(rng.integers(5, 600)), "m")
            if act == "place order":
                event(act, [oid, cid, *items], when)
            elif act in ("confirm order", "pay order", "payment reminder"):
                event(act, [oid], when)
            elif act == "pick item":
                for iid in items:
                    event(act, [iid], when)
                    when = when + np.timedelta64(int(rng.integers(1, 30)), "m")
            elif act == "pack items":
                event(act, [*items, pid], when)
            else:
                event(act, [pid], when)
    log = {
        "objectTypes": [{"name": nm, "attributes": []} for nm in ("customer", "order", "item", "package")],
        "eventTypes": [
            {"name": nm, "attributes": []} for nm in dict.fromkeys(a for v in _VARIANTS.values() for a in v)
        ],
        "objects": objects,
        "events": sorted(events, key=lambda e: e["time"]),
    }
    truth = {
        "segment": segment,
        "category": category,
        "variant": variant,
        "params": dict(n_customers=n_customers, n_orders=n_orders, random_state=random_state),
    }
    return log, truth


# ------------------------------------------------------------ real data
def _present(n: int, rng: np.random.Generator, shuffle: bool) -> np.ndarray:
    """Presentation permutation: presented element ``i`` is source element ``perm[i]``."""
    return rng.permutation(n) if shuffle else np.arange(n)


def davis_southern_women(shuffle: bool = False, random_state: int | None = 0) -> Schema:
    """Davis' Southern Women: 18 women and the 14 social events they attended.

    The classical two-mode network of social network analysis, recorded by
    Davis, Gardner and Gardner (1941) in a town of the American South and
    taken here from :func:`networkx.davis_southern_women_graph`.  The
    recorded order of the table already shows two groups of women with
    partly shared events; ``shuffle=True`` hides it, which is what an
    ordering method has to undo.

    Parameters
    ----------
    shuffle : bool, default False
        Present the women and the events in a random order.
    random_state : int, optional, default 0
        Seed of the shuffle.

    Returns
    -------
    Schema
        Sets ``"woman"`` (18) and ``"event"`` (14, ``"E1"`` to ``"E14"``),
        relation ``"attends"`` (binary).  ``meta`` holds ``source``,
        ``recorded_order`` (per set, the order of the original table, for a
        shuffled schema) and ``groups``: per set, the group of every
        element, 0 or 1 for the women of the first and the second half of
        the recorded order (women 1-9 and 10-18), and for an event the group
        that sends at least two thirds of its guests (E1-E6 and E9-E14), -1
        for the two events shared by both groups (E7, E8).

    References
    ----------
    Davis, A., Gardner, B. B. and Gardner, M. R. (1941). *Deep South: A
    Social Anthropological Study of Caste and Class*. University of Chicago
    Press, Chicago.

    Hagberg, A. A., Schult, D. A. and Swart, P. J. (2008). Exploring network
    structure, dynamics, and function using NetworkX. *Proceedings of the
    7th Python in Science Conference*, 11-15. doi:10.25080/tcwv9851

    Examples
    --------
    >>> s = davis_southern_women()
    >>> s.sets["woman"].n, s.sets["event"].n, int(s.relations[0].matrix.sum())
    (18, 14, 89)
    """
    import networkx as nx

    G = nx.davis_southern_women_graph()
    women = list(G.graph["top"])
    events = list(G.graph["bottom"])
    iw = {w: i for i, w in enumerate(women)}
    ie = {e: j for j, e in enumerate(events)}
    m = np.zeros((len(women), len(events)))
    for u, v in G.edges():
        if u in ie:
            u, v = v, u
        m[iw[u], ie[v]] = 1.0
    rng = np.random.default_rng(random_state)
    pw = _present(len(women), rng, shuffle)
    pe = _present(len(events), rng, shuffle)
    s = Schema()
    s.add_set("woman", [women[i] for i in pw])
    s.add_set("event", [events[j] for j in pe])
    s.add_relation("woman", "event", m[np.ix_(pw, pe)], name="attends")
    gw = (np.arange(len(women)) >= 9).astype(int)
    # an event belongs to the group that sends at least two thirds of its guests
    share = m[gw == 1].sum(axis=0) / m.sum(axis=0)
    ge = np.where(share >= 2 / 3, 1, np.where(share <= 1 / 3, 0, -1))
    s.meta.update(
        source="Davis, Gardner and Gardner (1941), Deep South; via networkx.davis_southern_women_graph",
        recorded_order={"woman": np.argsort(pw, kind="stable"), "event": np.argsort(pe, kind="stable")},
        groups={"woman": gw[pw], "event": ge[pe]},
        params=dict(shuffle=shuffle, random_state=random_state),
    )
    return s


def les_miserables(shuffle: bool = False, random_state: int | None = 0) -> Schema:
    """Co-appearance of the 77 characters of Victor Hugo's *Les Misérables*.

    A one-mode weighted table: the weight of two characters is the number
    of chapters in which both appear.  The data are Knuth's (1993, the
    Stanford GraphBase), taken here from :func:`networkx.les_miserables_graph`.
    The recorded order is roughly the order in which the characters enter
    the novel.

    Parameters
    ----------
    shuffle : bool, default False
        Present the characters in a random order.
    random_state : int, optional, default 0
        Seed of the shuffle.

    Returns
    -------
    Schema
        Set ``"character"`` (77) and the symmetric one-mode relation
        ``"co-appearance"`` (254 pairs, zero diagonal).  ``meta`` holds
        ``source`` and ``recorded_order``.

    References
    ----------
    Knuth, D. E. (1993). *The Stanford GraphBase: A Platform for
    Combinatorial Computing*. ACM Press and Addison-Wesley, New York.

    Hagberg, A. A., Schult, D. A. and Swart, P. J. (2008). Exploring network
    structure, dynamics, and function using NetworkX. *Proceedings of the
    7th Python in Science Conference*, 11-15. doi:10.25080/tcwv9851

    Examples
    --------
    >>> s = les_miserables()
    >>> s.sets["character"].n, s.relations[0].one_mode, s.relations[0].matrix.nnz // 2
    (77, True, 254)
    """
    import networkx as nx

    G = nx.les_miserables_graph()
    names = list(G.nodes())
    idx = {c: i for i, c in enumerate(names)}
    m = np.zeros((len(names), len(names)))
    for u, v, d in G.edges(data=True):
        w = float(d.get("weight", 1.0))
        m[idx[u], idx[v]] = m[idx[v], idx[u]] = w
    rng = np.random.default_rng(random_state)
    p = _present(len(names), rng, shuffle)
    s = Schema()
    s.add_set("character", [names[i] for i in p])
    s.add_relation("character", "character", m[np.ix_(p, p)], name="co-appearance")
    s.meta.update(
        source="Knuth (1993), The Stanford GraphBase; via networkx.les_miserables_graph",
        recorded_order={"character": np.argsort(p, kind="stable")},
        params=dict(shuffle=shuffle, random_state=random_state),
    )
    return s


# family of every element of the product knowledge graph (-1: shared by families)
_PKG_FAMILY_NAMES = ("bicycle", "e-scooter", "kitchen", "garden")
_PKG_FAMILIES = {
    "Product": {
        "CityBike": 0, "TrekkingBike": 0, "FoldingBike": 0, "CargoBike": 0,
        "KickScooter": 1, "CommuterScooter": 1, "SeatedScooter": 1,
        "Blender": 2, "Kettle": 2, "Toaster": 2, "CoffeeMaker": 2,
        "Lawnmower": 3, "HedgeTrimmer": 3, "LeafBlower": 3,
    },
    "Component": {
        "BikeFrame": 0, "SuspensionFork": 0, "ChainSet": 0, "DiscBrake": 0, "ComfortSaddle": 0,
        "SportSaddle": 0, "HubMotor": 1, "ScooterDeck": 1, "FoldingStem": 1, "MotorController": 1,
        "BatteryPack": -1, "HeatingElement": 2, "Thermostat": 2, "GlassJug": 2, "SteelHousing": 2,
        "MixingBlade": 2, "CuttingBlade": 3, "BrushlessMotor": 3, "PolymerHousing": 3, "PowerCord": -1,
    },
    "Supplier": {
        "AlpineFrames": 0, "ChainWorks": 0, "SaddleCo": 0, "UrbanDeck": 1, "VoltDrive": 1,
        "CellPower": -1, "HeatTech": 2, "ClearGlass": 2, "SteelForm": 2, "PolyMould": 3,
    },
    "Standard": {
        "CycleSafety": 0, "LightEVSafety": 1, "BatteryTransport": -1, "HouseholdAppliance": 2,
        "GardenMachinery": 3,
    },
    "Market": {"Netherlands": 0, "Denmark": 0, "France": 1, "Spain": 1, "Germany": 3, "UnitedKingdom": 2},
    "Material": {
        "Aluminium": -1, "Steel": 0, "Leather": 0, "Copper": -1, "Lithium": -1, "Polymer": 3,
        "StainlessSteel": 2, "Glass": 2,
    },
}  # fmt: skip


def product_knowledge_graph(as_triples: bool = False) -> Any:
    """A small product knowledge graph shipped as an RDF (Turtle) file.

    A synthetic manufacturer makes four product families (bicycles,
    electric scooters, kitchen appliances, garden tools).  The file
    ``cocross/data/product_kg.ttl`` (250 triples, prefixes ``ex:``, ``rdf:``,
    ``rdfs:``) types every resource with one of the classes Product,
    Component, Material, Supplier, Standard and Market and links them with
    ``ex:hasComponent`` (Product-Component), ``ex:madeOf``
    (Component-Material), ``ex:suppliedBy`` (Component-Supplier),
    ``ex:compliesWith`` (Product-Standard), ``ex:soldIn`` (Product-Market) and
    ``ex:substitutes`` (Component-Component, written in both directions, so
    a one-mode table).  Products carry ``ex:annualVolume`` and components
    ``ex:unitCost`` as numeric literals; some resources have an
    ``rdfs:label``.  Most links stay inside a family and a few cross it, so
    a co-ordering shows the families as blocks with a few bridges.  The
    file is read by the built-in Turtle reader (:func:`cocross.io.read_turtle`)
    and turned into a schema by :func:`cocross.io.from_triples`; ``rdflib`` is
    not needed.

    Parameters
    ----------
    as_triples : bool, default False
        Return the triples instead of the schema.

    Returns
    -------
    Schema or list of (str, str, str)
        The schema has six sets and six relations; the volumes and unit
        costs are the element weights of Product and Component, the labels
        are the ``rdfs:label`` literals or the local names.  ``meta`` holds
        ``source``, ``path`` (of the Turtle file), ``rdf`` (see
        :func:`~cocross.io.from_triples`), ``families`` (per set, the planted
        family of every element, -1 for elements shared by families) and
        ``family_names``.

    Examples
    --------
    >>> s = product_knowledge_graph()
    >>> [r.name for r in s.relations]
    ['hasComponent', 'compliesWith', 'soldIn', 'madeOf', 'suppliedBy', 'substitutes']
    >>> len(product_knowledge_graph(as_triples=True))
    250
    """
    from importlib import resources

    from .io import from_triples, read_turtle

    res = resources.files("cocross").joinpath("data/product_kg.ttl")
    text = res.read_text(encoding="utf-8")
    triples, prefixes = read_turtle(text)
    if as_triples:
        return triples
    s = from_triples(
        triples,
        prefixes=prefixes,
        literal_weights={"ex:annualVolume": "Product", "ex:unitCost": "Component"},
        label="rdfs:label",
    )
    families = {}
    for name, iris in s.meta["rdf"]["iris"].items():
        fam = _PKG_FAMILIES.get(name, {})
        families[name] = np.array([fam.get(i.split(":", 1)[1], -1) for i in iris])
    s.meta.update(
        source="synthetic product knowledge graph shipped with cocross (data/product_kg.ttl)",
        path=str(res),
        families=families,
        family_names=list(_PKG_FAMILY_NAMES),
    )
    return s


# ---------------------------------------------------- bipartite patterns
PATTERN_KINDS = (
    "blocks",
    "biclique",
    "complete",
    "nested",
    "banded",
    "staircase",
    "checkerboard",
    "random",
    "powerlaw",
    "robinson",
)


def _segments(n: int, k: int) -> np.ndarray:
    """Label ``0..k-1`` of ``n`` consecutive elements cut into ``k`` near-equal runs."""
    k = max(1, min(k, n))
    return np.repeat(np.arange(k), _sizes(n, k))


def bipartite_pattern(
    kind: str,
    n_rows: int = 30,
    n_cols: int = 40,
    *,
    k: int = 4,
    noise: float = 0.0,
    weights: str = "binary",
    random_state: int | None = 0,
    shuffle: bool = True,
    density: float | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """One table drawn from a classical kind of bipartite graph.

    In the planted order every kind has a typical look:

    ``"blocks"``
        ``k`` diagonal blocks, a link inside a block with probability
        ``density`` (default 0.7): groups of rows using groups of columns;
    ``"biclique"``
        ``k`` disjoint complete bicliques (blocks with every link present);
        the crossings inside a block cannot be avoided, none between blocks;
    ``"complete"``
        every row linked to every column: all orders are equally good;
    ``"nested"``
        the rows' neighbourhoods are nested (an ordered staircase in the
        upper-left corner), as in ecological networks; ``density`` (default
        0.5) is the share of ones;
    ``"banded"``
        a band of half-width ``1/(2k)`` (in scaled positions) along the
        diagonal: a continuous gradient, no groups;
    ``"staircase"``
        every row holds one run of consecutive columns, with starts and
        ends that never go back (the consecutive-ones property);
    ``"checkerboard"``
        ``k x k`` groups, block ``(a, b)`` dense when ``a + b`` is even:
        it is two block-diagonal groups in disguise (``truth["block_orders"]``);
    ``"random"``
        independent links with probability ``density`` (default 0.2):
        nothing to find;
    ``"powerlaw"``
        Chung-Lu style links between rows and columns with power-law
        degrees (exponent about 2.5), share of ones ``density`` (default
        0.15): hubs and a long tail;
    ``"robinson"``
        a one-mode symmetric matrix (``n_cols`` is ignored) whose values
        fall away from the diagonal (points on a line, linked when closer
        than ``1/k``), the shape of Robinson (1951, doi:10.2307/276978)
        that seriation looks for.

    Parameters
    ----------
    kind : str
        One of :data:`PATTERN_KINDS`.
    n_rows, n_cols : int, default 30, 40
        Table size (``robinson`` is ``n_rows x n_rows``).
    k : int, default 4
        Number of groups (blocks, bicliques, checkerboard), or the band and
        neighbourhood scale (banded, staircase, robinson); also the number
        of label groups of the other kinds.
    noise : float, default 0.0
        Every entry is flipped (link removed or added) with this
        probability (symmetric pairs together for ``robinson``).
    weights : {"binary", "counts", "lognormal"}, default "binary"
        Link weights; links of the pattern are heavier than noise links, and
        for ``banded`` and ``robinson`` the weights also fall away from the
        diagonal.
    random_state : int, optional, default 0
        Seed.
    shuffle : bool, default True
        Present rows and columns in a random order (the same one for
        ``robinson``).
    density : float, optional
        Link probability where the kind has one (see above).

    Returns
    -------
    matrix : ndarray of shape (n_rows, n_cols)
    truth : dict
        ``row_order`` and ``col_order`` (the planted orders, so
        ``matrix[np.ix_(row_order, col_order)]`` is the pattern),
        ``row_labels`` and ``col_labels`` (planted group of every row and
        column, as presented), the same as ``orders`` and ``labels`` dicts
        with keys ``"row"`` and ``"col"``, ``planted_crossings`` (weighted
        crossings of the planted orders), ``kind``, ``one_mode``,
        ``params``; ``block_orders`` for ``checkerboard``.

    Examples
    --------
    >>> m, truth = bipartite_pattern("blocks", 12, 16, k=3, random_state=0)
    >>> m.shape, truth["kind"], sorted(set(truth["row_labels"].tolist()))
    ((12, 16), 'blocks', [0, 1, 2])
    """
    if kind not in PATTERN_KINDS:
        raise ValueError(f"kind must be one of {PATTERN_KINDS}")
    if weights not in WEIGHT_TYPES:
        raise ValueError(f"weights must be one of {WEIGHT_TYPES}")
    if not 0 <= noise <= 1:
        raise ValueError("noise must be in [0, 1]")
    if density is not None and not 0 < density <= 1:
        raise ValueError("density must be in (0, 1]")
    if k < 1:
        raise ValueError("k must be at least 1")
    one_mode = kind == "robinson"
    n_rows = int(n_rows)
    n_cols = n_rows if one_mode else int(n_cols)
    if n_rows < 2 or n_cols < 2:
        raise ValueError("a pattern needs at least two rows and two columns")
    rng = np.random.default_rng(random_state)
    zr, zc = _segments(n_rows, k), _segments(n_cols, k)
    x = (np.arange(n_rows) + 0.5) / n_rows
    y = (np.arange(n_cols) + 0.5) / n_cols
    decay = None
    extra: dict[str, Any] = {}
    if kind in ("blocks", "biclique"):
        if k > min(n_rows, n_cols):
            raise ValueError("k is larger than the table")
        d = density if density is not None else (0.7 if kind == "blocks" else 1.0)
        same = zr[:, None] == zc[None, :]
        pat = same & (rng.random((n_rows, n_cols)) < d)
        for i in np.flatnonzero(~pat.any(axis=1)):  # keep every row and column linked
            pat[i, rng.choice(np.flatnonzero(same[i]))] = True
        for j in np.flatnonzero(~pat.any(axis=0)):
            pat[rng.choice(np.flatnonzero(same[:, j])), j] = True
    elif kind == "complete":
        pat = np.ones((n_rows, n_cols), bool)
    elif kind == "nested":
        d = density if density is not None else 0.5
        # row and column "generality" in (0, 1]; a link when the two together are large enough
        gen_r = 1.0 - np.arange(n_rows) / n_rows
        gen_c = 1.0 - np.arange(n_cols) / n_cols
        score = gen_r[:, None] + gen_c[None, :]
        cut = np.quantile(score, 1.0 - d)
        pat = score > cut - 1e-12
        pat[:, 0] = True
        pat[0, :] = True
    elif kind == "banded":
        h = 1.0 / (2 * k)
        dist = np.abs(x[:, None] - y[None, :])
        pat = dist <= h
        for i in np.flatnonzero(~pat.any(axis=1)):
            pat[i, np.argmin(dist[i])] = True
        for j in np.flatnonzero(~pat.any(axis=0)):
            pat[np.argmin(dist[:, j]), j] = True
        decay = 1.0 - dist / (h * 1.5)
    elif kind == "staircase":
        lo = max(1, n_cols // (2 * k))
        hi = max(lo + 1, (2 * n_cols) // k)
        length = rng.integers(lo, hi + 1, size=n_rows)
        starts = np.sort(rng.integers(0, max(1, n_cols - lo), size=n_rows))
        starts[0] = 0
        ends = np.sort(np.minimum(starts + length, n_cols))
        ends[-1] = n_cols
        ends = np.maximum(ends, starts + 1)
        pat = np.zeros((n_rows, n_cols), bool)
        for i in range(n_rows):
            pat[i, starts[i] : ends[i]] = True
        for j in np.flatnonzero(~pat.any(axis=0)):  # close gaps between runs
            i = int(np.searchsorted(starts, j, side="right")) - 1
            pat[max(i, 0), j] = True
    elif kind == "checkerboard":
        if k > min(n_rows, n_cols):
            raise ValueError("k is larger than the table")
        d = density if density is not None else 0.8
        dense = ((zr[:, None] + zc[None, :]) % 2) == 0
        pat = dense & (rng.random((n_rows, n_cols)) < d)
        extra["parity"] = (zr % 2, zc % 2)
    elif kind == "random":
        d = density if density is not None else 0.2
        pat = rng.random((n_rows, n_cols)) < d
    elif kind == "powerlaw":
        d = density if density is not None else 0.15
        a = (np.arange(n_rows) + 1.0) ** (-1.0 / 1.5)
        b = (np.arange(n_cols) + 1.0) ** (-1.0 / 1.5)
        p = np.outer(a, b)
        p *= d * n_rows * n_cols / p.sum()
        for _ in range(20):  # rescale after clipping so that the share of ones stays near d
            p = np.minimum(p, 1.0)
            p *= d * n_rows * n_cols / max(p.sum(), 1e-12)
        pat = rng.random((n_rows, n_cols)) < np.minimum(p, 1.0)
    else:  # robinson
        h = 1.0 / k
        pts = np.sort(rng.random(n_rows))
        dist = np.abs(pts[:, None] - pts[None, :])
        pat = dist <= h
        np.fill_diagonal(pat, False)
        decay = 1.0 - dist / (h * 1.5)
        extra["points"] = pts
    # weights of pattern links, noise flips
    m = np.zeros((n_rows, n_cols))
    m[pat] = _draw_weights(int(pat.sum()), True, rng, weights)
    if decay is not None and weights != "binary":
        m[pat] *= np.clip(decay[pat], 0.1, 1.0)
    if noise > 0:
        flip = rng.random((n_rows, n_cols)) < noise
        if one_mode:
            flip = np.triu(flip, 1)
            flip = flip | flip.T
        add = flip & ~pat
        m[flip & pat] = 0.0
        m[add] = _draw_weights(int(add.sum()), False, rng, weights)
    if one_mode:
        m = np.triu(m, 1)
        m = m + m.T
    # presentation
    pr = _present(n_rows, rng, shuffle)
    pc = pr if one_mode else _present(n_cols, rng, shuffle)
    mat = m[np.ix_(pr, pc)]
    ro, co = np.argsort(pr, kind="stable"), np.argsort(pc, kind="stable")
    from .metrics import crossings

    truth: dict[str, Any] = {
        "kind": kind,
        "one_mode": one_mode,
        "row_order": ro,
        "col_order": co,
        "row_labels": zr[pr],
        "col_labels": zc[pc],
        "orders": {"row": ro, "col": co},
        "labels": {"row": zr[pr], "col": zc[pc]},
        "planted_crossings": float(crossings(mat, ro, co)),
        "params": dict(
            kind=kind,
            n_rows=n_rows,
            n_cols=n_cols,
            k=k,
            noise=noise,
            weights=weights,
            random_state=random_state,
            shuffle=shuffle,
            density=density,
        ),
    }
    if "parity" in extra:
        par_r, par_c = extra["parity"]
        truth["block_orders"] = {
            "row": np.lexsort((order_to_pos(ro), par_r[pr])),
            "col": np.lexsort((order_to_pos(co), par_c[pc])),
        }
    if "points" in extra:
        truth["points"] = extra["points"][pr]
    return mat, truth


# ----------------------------------------------------- multipartite graphs
def _parse_spec(
    schema_spec: Any, sizes: int | dict[str, int]
) -> tuple[dict[str, int], list[tuple[str, str, str | None]]]:
    """Set sizes and edges ``(source, target, name)`` of a schema specification."""
    edges: list[tuple[str, str, str | None]] = []
    names: list[str] = []
    node_size: dict[str, int] = {}
    if hasattr(schema_spec, "nodes") and hasattr(schema_spec, "edges"):
        for nd, data in schema_spec.nodes(data=True):
            names.append(str(nd))
            if "size" in data:
                node_size[str(nd)] = int(data["size"])
        for e in schema_spec.edges(data=True):
            data = e[-1] if isinstance(e[-1], dict) else {}
            nm = data.get("name")
            edges.append((str(e[0]), str(e[1]), None if nm is None else str(nm)))
    else:
        for e in schema_spec:
            e = tuple(e)
            if len(e) not in (2, 3):
                raise ValueError(f"an edge is (source, target) or (source, target, name), got {e!r}")
            a, b = str(e[0]), str(e[1])
            edges.append((a, b, None if len(e) == 2 else str(e[2])))
            for x in (a, b):
                if x not in names:
                    names.append(x)
    if not edges:
        raise ValueError("the schema needs at least one relation")
    out = {}
    for nm in names:
        if nm in node_size:
            out[nm] = node_size[nm]
        elif isinstance(sizes, dict):
            out[nm] = int(sizes.get(nm, 20))
        else:
            out[nm] = int(sizes)
    return out, edges


def make_multipartite(
    schema_spec: Any,
    *,
    k: int = 3,
    density: float = 0.5,
    noise: float = 0.05,
    random_state: int | None = 0,
    shuffle: bool = True,
    sizes: int | dict[str, int] = 20,
    weights: str = "binary",
) -> tuple[Schema, dict[str, Any]]:
    """Aligned blocks planted on any schema graph (a multipartite graph).

    Every set is cut into ``k`` blocks and block ``b`` of a set is linked to
    block ``b`` of every neighbouring set, so one order per set shows all
    relations as block diagonal at once.  The schema graph is given as a
    list of edges or as a networkx graph; an edge from a set to itself is a
    one-mode relation (a symmetric design structure matrix), repeated edges
    are parallel relations.

    Parameters
    ----------
    schema_spec : list of (source, target) or (source, target, name), or networkx.Graph
        The relations.  Nodes of a networkx graph may carry a ``size`` and
        edges a ``name``; a MultiGraph gives parallel relations.
    k : int, default 3
        Number of planted blocks in every set.
    density, noise : float, default 0.5, 0.05
        Link probabilities inside and outside the blocks.
    random_state : int, optional, default 0
    shuffle : bool, default True
        Present the elements in a random order.
    sizes : int or dict of str to int, default 20
        Size of every set (a dict may leave sets out: 20).
    weights : {"binary", "counts", "lognormal"}, default "binary"

    Returns
    -------
    schema : Schema
    truth : dict
        ``labels``, ``orders``, ``cells``, ``n_blocks``, ``edges`` and
        ``params`` as for the other generators.

    Examples
    --------
    >>> s, truth = make_multipartite([("author", "paper"), ("paper", "concept"), ("paper", "paper")],
    ...                              sizes={"author": 12, "paper": 15, "concept": 9}, random_state=0)
    >>> [r.name for r in s.relations], s.relations[2].one_mode
    (['author-paper', 'paper-concept', 'paper-paper'], True)
    """
    _check(density, noise, weights)
    set_sizes, edges = _parse_spec(schema_spec, sizes)
    rng = np.random.default_rng(random_state)
    labels, orders = {}, {}
    s = Schema()
    for name, n in set_sizes.items():
        z, order = _planted_set(n, k, rng, shuffle)
        labels[name], orders[name] = z, order
        s.add_set(name, [f"{name}_{i}" for i in range(n)])
    for a, b, nm in edges:
        m = _block_matrix(labels[a], labels[b], rng, density, noise, weights)
        if a == b:
            m = np.triu(m, 1)
            m = m + m.T
        s.add_relation(a, b, m, name=nm or f"{a}-{b}")
    s.meta.update(generator="make_multipartite")
    truth = {
        "labels": labels,
        "orders": orders,
        "cells": {nm: _cells(labels[nm], orders[nm]) for nm in labels},
        "n_blocks": k,
        "edges": [(a, b) for a, b, _ in edges],
        "params": dict(
            k=k,
            density=density,
            noise=noise,
            random_state=random_state,
            shuffle=shuffle,
            sizes=dict(set_sizes),
            weights=weights,
        ),
    }
    return s, truth


# ----------------------------------------------------- supplier timeline
def supplier_timeline(
    n_periods: int = 6,
    n_suppliers: int = 24,
    n_parts: int = 40,
    n_families: int = 4,
    *,
    drift: float = 0.05,
    break_period: int | None = None,
    n_switch: int = 1,
    density: float = 0.6,
    noise: float = 0.04,
    weights: str = "counts",
    shuffle: bool = True,
    random_state: int | None = 0,
    names: Sequence[str] = ("supplier", "part"),
) -> tuple[list[Schema], dict[str, Any]]:
    """Supplier x part tables over time: slow drift and one structural break.

    Suppliers and parts belong to ``n_families`` part families (castings,
    machined parts, ...) that lie on a line of related technologies: a
    supplier delivers most parts of its family, now and then a part of a
    neighbouring family and rarely anything else.  From one period to the
    next a share ``drift`` of the parts moves to a neighbouring family
    (redesigns, slow drift), and the delivery volumes change a little.  In
    ``break_period`` ``n_switch`` suppliers of one family switch to the
    family two steps away (an acquisition, a new plant): a structural break
    that a sequence of orders shows as a jump over a whole block.  Links are
    kept between periods unless the families change, so consecutive tables
    differ only where the story says they do.

    Parameters
    ----------
    n_periods : int, default 6
    n_suppliers, n_parts : int, default 24, 40
    n_families : int, default 4
        At least three, so that the switch skips a family.
    drift : float, default 0.05
        Share of parts that change family between consecutive periods.
    break_period : int, optional
        Period of the switch (0-based, at least 1); default the middle,
        ``n_periods // 2``.
    n_switch : int, default 1
        Number of suppliers that switch.
    density, noise : float, default 0.6, 0.04
        Link probability inside a family, and the base probability outside:
        ``2 * noise`` to a neighbouring family, ``noise / 4`` further away.
    weights : {"binary", "counts", "lognormal"}, default "counts"
        Delivery volumes; counts are deliveries per period.
    shuffle : bool, default True
        One random presentation order, the same in every period.
    random_state : int, optional, default 0
    names : (str, str), default ("supplier", "part")

    Returns
    -------
    schemas : list of Schema
        One pair schema per period with the relation ``"supplies"``;
        ``meta["period"]`` is its index.
    truth : dict
        ``labels`` and ``orders`` (lists with one dict per period),
        ``moved`` (parts that changed family at every step),
        ``break_period``, ``switched`` (indices of the switching suppliers),
        ``from_family``, ``to_family``, ``n_families`` and ``params``.

    Examples
    --------
    >>> schemas, truth = supplier_timeline(random_state=0)
    >>> len(schemas), truth["break_period"], len(truth["switched"])
    (6, 3, 1)
    """
    _check(density, noise, weights)
    if n_periods < 2:
        raise ValueError("a timeline needs at least two periods")
    if n_families < 3:
        raise ValueError("n_families must be at least 3")
    if not 0 <= drift <= 1:
        raise ValueError("drift must be in [0, 1]")
    bp = n_periods // 2 if break_period is None else int(break_period)
    if not 1 <= bp < n_periods:
        raise ValueError("break_period must be in [1, n_periods)")
    rng = np.random.default_rng(random_state)
    s_name, p_name = names
    zs0 = np.repeat(np.arange(n_families), _sizes(n_suppliers, n_families))
    zp0 = np.repeat(np.arange(n_families), _sizes(n_parts, n_families))
    ps, pp = _permutation(n_suppliers, rng, shuffle), _permutation(n_parts, rng, shuffle)
    zs, zp = zs0[ps], zp0[pp]
    rank_s = order_to_pos(np.argsort(ps, kind="stable"))
    rank_p = order_to_pos(np.argsort(pp, kind="stable"))
    from_family = int(rng.integers(n_families))
    to_family = from_family + 2 if from_family + 2 < n_families else from_family - 2
    cand = np.flatnonzero(zs == from_family)
    if n_switch < 0 or n_switch >= len(cand):
        raise ValueError("n_switch must be smaller than the size of a family")
    switched = np.sort(rng.choice(cand, size=n_switch, replace=False))
    u = rng.random((n_suppliers, n_parts))  # persistent link draws
    base_in = _draw_weights(n_suppliers * n_parts, True, rng, weights).reshape(n_suppliers, n_parts)
    base_out = _draw_weights(n_suppliers * n_parts, False, rng, weights).reshape(n_suppliers, n_parts)
    level = np.ones(n_suppliers)
    schemas, labels, orders, moved = [], [], [], []
    for t in range(n_periods):
        if t > 0:
            kk = int(round(drift * n_parts))
            who = np.sort(rng.choice(n_parts, size=kk, replace=False))
            step = rng.choice([-1, 1], size=kk)
            step[zp[who] == 0] = 1
            step[zp[who] == n_families - 1] = -1
            zp = zp.copy()
            zp[who] = zp[who] + step
            moved.append(who)
            level = level * np.exp(rng.normal(0.0, 0.1, n_suppliers))
        if t == bp:
            zs = zs.copy()
            zs[switched] = to_family
        same = zs[:, None] == zp[None, :]
        gap = np.abs(zs[:, None] - zp[None, :])
        link = u < np.where(same, density, np.where(gap == 1, 2.0 * noise, 0.25 * noise))
        for i in np.flatnonzero(~(link & same).any(axis=1)):  # a supplier keeps a part of its family
            c = np.flatnonzero(same[i])
            if len(c):
                link[i, c[np.argmin(u[i, c])]] = True
        for j in np.flatnonzero(~link.any(axis=0)):
            c = np.flatnonzero(same[:, j])
            if len(c):
                link[c[np.argmin(u[c, j])], j] = True
        if weights == "binary":
            m = link.astype(float)
        else:
            m = np.where(link, np.where(same, base_in, base_out), 0.0) * level[:, None]
            if weights == "counts":
                m = np.where(link, np.maximum(1.0, np.round(m)), 0.0)
        s = Schema()
        s.add_set(s_name, [f"{s_name}_{i}" for i in range(n_suppliers)])
        s.add_set(p_name, [f"{p_name}_{i}" for i in range(n_parts)])
        s.add_relation(s_name, p_name, m, name="supplies")
        s.meta.update(period=t, generator="supplier_timeline")
        schemas.append(s)
        labels.append({s_name: zs.copy(), p_name: zp.copy()})
        orders.append({s_name: np.lexsort((rank_s, zs)), p_name: np.lexsort((rank_p, zp))})
    truth = {
        "labels": labels,
        "orders": orders,
        "moved": moved,
        "break_period": bp,
        "switched": switched,
        "from_family": from_family,
        "to_family": to_family,
        "n_families": n_families,
        "params": dict(
            n_periods=n_periods,
            n_suppliers=n_suppliers,
            n_parts=n_parts,
            n_families=n_families,
            drift=drift,
            break_period=break_period,
            n_switch=n_switch,
            density=density,
            noise=noise,
            weights=weights,
            shuffle=shuffle,
            random_state=random_state,
        ),
    }
    return schemas, truth
