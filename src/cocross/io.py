"""Reading and writing schemas: Excel, networkx, GraphML, OCEL 2.0, RDF triples,
hatvis and blockclust.

The functions convert between a :class:`~cocross.Schema` and the formats in
which linked tables usually arrive or are passed on:

* :func:`from_excel_mdm` / :func:`to_excel_mdm` - a workbook with one sheet
  per relation (a multi-domain matrix, MDM), the way engineers keep DSMs and
  QFD houses; ``openpyxl`` is needed;
* :func:`from_networkx` / :func:`to_networkx` / :func:`to_graphml` - typed
  graphs, where the node type names the entity set;
* :func:`from_ocel` - object-centric event logs (a subset of OCEL 2.0 JSON);
* :func:`from_triples` / :func:`to_triples` / :func:`from_rdf` - labelled
  graphs given as (subject, predicate, object) triples: classes become
  entity sets and every (class, predicate, class) combination a relation;
  :func:`read_turtle` and :func:`write_turtle` read and write a plain subset
  of Turtle without ``rdflib`` (:func:`from_rdf` needs it);
* :func:`to_hatvis` - the incidence dictionary of a hypergraph;
* :func:`from_blockclust` - the blocks of a multi-dimensional block
  clustering as a hub set of a star schema.
"""

from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
import pandas as pd
import scipy.sparse as sp

from .schema import Schema

__all__ = [
    "from_excel_mdm",
    "to_excel_mdm",
    "from_networkx",
    "to_networkx",
    "to_graphml",
    "from_ocel",
    "to_hatvis",
    "from_blockclust",
    "from_triples",
    "to_triples",
    "from_rdf",
    "read_turtle",
    "write_turtle",
]

_SETS_SHEET = "_sets"
_RELATIONS_SHEET = "_relations"
_ORDERS_SHEET = "_orders"


def _split(model_or_schema: Any) -> tuple[Schema, dict[str, np.ndarray] | None]:
    if isinstance(model_or_schema, Schema):
        return model_or_schema, None
    schema = getattr(model_or_schema, "schema_", None)
    orders = getattr(model_or_schema, "orders_", None)
    if schema is None:
        raise TypeError("expected a Schema or a fitted CoCross model")
    return schema, orders


def _sheet_name(name: str, used: set[str]) -> str:
    bad = "[]:*?/\\"
    base = "".join("_" if c in bad else c for c in name)[:31] or "relation"
    out, k = base, 2
    while out in used or out.startswith("_"):
        suffix = f"~{k}"
        out, k = (base[: 31 - len(suffix)] + suffix), k + 1
    used.add(out)
    return out


# ------------------------------------------------------------------ Excel
def to_excel_mdm(model_or_schema: Any, path: str | os.PathLike) -> str:
    """Write a schema (or a fitted model) to an Excel workbook.

    Every relation becomes a sheet with the row labels in the first column
    and the column labels in the first row.  Two index sheets describe the
    schema: ``_sets`` (set, label, weight) and ``_relations`` (sheet, name,
    source, target, role, coupling, weight, signed).  For a fitted
    :class:`~cocross.CoCross` the matrices are written in the found orders
    and an ``_orders`` sheet lists the order of every set.

    Parameters
    ----------
    model_or_schema : Schema or CoCross
    path : str or path-like
        Target ``.xlsx`` file.

    Returns
    -------
    str
        The path written.

    Examples
    --------
    >>> from cocross.datasets import make_chain
    >>> s, _ = make_chain((6, 5, 4), n_blocks=2, random_state=0)
    >>> to_excel_mdm(s, "/tmp/chain.xlsx")  # doctest: +SKIP
    '/tmp/chain.xlsx'
    """
    schema, orders = _split(model_or_schema)
    sets_rows = []
    for name, es in schema.sets.items():
        idx = orders[name] if orders is not None and name in orders else np.arange(es.n)
        for i in idx:
            w = np.nan if es.weights is None else float(es.weights[i])
            sets_rows.append({"set": name, "label": es.labels[i], "weight": w})
    used: set[str] = set()
    rel_rows, frames = [], []
    for r in schema.relations:
        sheet = _sheet_name(r.name, used)
        ro = orders[r.source] if orders is not None and r.source in orders else np.arange(r.matrix.shape[0])
        co = orders[r.target] if orders is not None and r.target in orders else np.arange(r.matrix.shape[1])
        m = r.matrix.toarray()
        if r.mask is not None:
            m = np.where(r.mask.toarray(), m, np.nan)
        rows = schema.sets[r.source].labels
        cols = schema.sets[r.target].labels
        frames.append(
            (
                sheet,
                pd.DataFrame(m[np.ix_(ro, co)], index=[rows[i] for i in ro], columns=[cols[j] for j in co]),
            )
        )
        rel_rows.append(
            {
                "sheet": sheet,
                "name": r.name,
                "source": r.source,
                "target": r.target,
                "role": r.role,
                "coupling": r.coupling,
                "weight": r.weight,
                "signed": bool(r.signed),
            }
        )
    path = os.fspath(path)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        pd.DataFrame(sets_rows).to_excel(xw, sheet_name=_SETS_SHEET, index=False)
        pd.DataFrame(rel_rows).to_excel(xw, sheet_name=_RELATIONS_SHEET, index=False)
        for sheet, df in frames:
            df.to_excel(xw, sheet_name=sheet)
        if orders is not None:
            olist = [
                {"set": k, "position": p, "label": schema.sets[k].labels[i]}
                for k, v in orders.items()
                for p, i in enumerate(v)
            ]
            pd.DataFrame(olist).to_excel(xw, sheet_name=_ORDERS_SHEET, index=False)
    return path


def from_excel_mdm(path: str | os.PathLike) -> Schema:
    """Read a schema from an Excel workbook.

    The workbook either has the index sheets written by
    :func:`to_excel_mdm`, or only relation sheets.  A plain relation sheet
    is named ``"source-target"`` (``"source x target"`` is accepted too;
    ``"part"`` alone, or ``"part-part"``, is a one-mode relation), holds the
    row labels in its first column and the column labels in its first row.
    Empty cells are zero; a sheet listed in ``_relations`` keeps empty cells
    as missing values only when the relation had a mask.

    Parameters
    ----------
    path : str or path-like
        An ``.xlsx`` file.

    Returns
    -------
    Schema

    Examples
    --------
    >>> s = from_excel_mdm("/tmp/chain.xlsx")  # doctest: +SKIP
    """
    book = pd.read_excel(path, sheet_name=None, index_col=None, header=0)
    s = Schema()
    if _RELATIONS_SHEET in book:
        if _SETS_SHEET in book:
            sets = book[_SETS_SHEET]
            for name, grp in sets.groupby("set", sort=False):
                w = grp["weight"].to_numpy(float)
                labels = [str(x) for x in grp["label"]]
                s.add_set(str(name), labels, weights=None if np.isnan(w).all() else w)
        for _, row in book[_RELATIONS_SHEET].iterrows():
            df = book[str(row["sheet"])]
            df = df.set_index(df.columns[0])
            src, tgt = str(row["source"]), str(row["target"])
            df.index = [str(x) for x in df.index]
            df.columns = [str(x) for x in df.columns]
            if src in s.sets:
                df = df.reindex(index=s.sets[src].labels)
            if tgt in s.sets:
                df = df.reindex(columns=s.sets[tgt].labels)
            arr = df.to_numpy(float)
            mask = ~np.isnan(arr) if np.isnan(arr).any() else None
            s.add_relation(
                src,
                tgt,
                pd.DataFrame(np.nan_to_num(arr), index=df.index, columns=df.columns),
                name=str(row["name"]),
                role=str(row["role"]),
                coupling=float(row["coupling"]),
                weight=float(row["weight"]),
                signed=bool(row["signed"]),
                mask=mask,
            )
        return s
    for sheet, df in book.items():
        if sheet.startswith("_"):
            continue
        name = str(sheet)
        for sep in ("-", " x ", "|", "×"):
            if sep in name:
                src, tgt = (x.strip() for x in name.split(sep, 1))
                break
        else:
            src = tgt = name.strip()
        df = df.set_index(df.columns[0])
        df.index = [str(x) for x in df.index]
        df.columns = [str(x) for x in df.columns]
        if src in s.sets:
            df = df.reindex(index=s.sets[src].labels)
        if tgt in s.sets:
            df = df.reindex(columns=s.sets[tgt].labels)
        s.add_relation(src, tgt, df.fillna(0.0), name=name)
    return s


# --------------------------------------------------------------- networkx
def from_networkx(
    G: Any,
    type_attr: str = "type",
    weight: str = "weight",
    relation_attr: str | None = None,
    label_attr: str | None = "label",
) -> Schema:
    """Build a schema from a typed graph.

    Every node carries its entity set in the attribute ``type_attr``.  The
    edges between nodes of types ``a`` and ``b`` become the relation
    ``a-b`` (in the order the types are first met, or in the direction of
    the edges of a directed graph); edges inside one type become a
    one-mode relation.  With ``relation_attr`` the edges are further split
    by that attribute (parallel relations).

    Parameters
    ----------
    G : networkx.Graph, DiGraph, MultiGraph or MultiDiGraph
    type_attr : str, default "type"
        Node attribute naming the entity set.
    weight : str, default "weight"
        Edge attribute with the link weight (1 when missing).  Parallel
        edges of a multigraph are summed.
    relation_attr : str, optional
        Edge attribute naming the relation.
    label_attr : str, optional, default "label"
        Node attribute with the element label; the node itself when missing.

    Returns
    -------
    Schema

    Examples
    --------
    >>> import networkx as nx
    >>> G = nx.Graph()
    >>> G.add_node("m1", type="machine"); G.add_node("p1", type="part")
    >>> G.add_edge("m1", "p1", weight=2.0)
    >>> from_networkx(G).relations[0].matrix.toarray()
    array([[2.]])
    """
    members: dict[str, list[Any]] = {}
    labels: dict[str, list[str]] = {}
    where: dict[Any, tuple[str, int]] = {}
    weights_of: dict[str, list[float]] = defaultdict(list)
    for node, data in G.nodes(data=True):
        t = data.get(type_attr)
        if t is None:
            raise ValueError(f"node {node!r} has no {type_attr!r} attribute")
        t = str(t)
        members.setdefault(t, [])
        labels.setdefault(t, [])
        where[node] = (t, len(members[t]))
        members[t].append(node)
        lab = data.get(label_attr) if label_attr else None
        labels[t].append(str(node) if lab is None else str(lab))
        weights_of[t].append(float(data.get("weight", np.nan)))
    directed = G.is_directed()
    links: dict[tuple[str, str, str | None], dict[tuple[int, int], float]] = {}
    for u, v, data in G.edges(data=True):
        (tu, iu), (tv, iv) = where[u], where[v]
        w = float(data.get(weight, 1.0))
        rname = None if relation_attr is None else data.get(relation_attr)
        rname = None if rname is None else str(rname)
        if not directed and tu != tv:
            key = None
            for k in links:
                if {k[0], k[1]} == {tu, tv} and k[2] == rname:
                    key = k
                    break
            if key is None:
                key = (tu, tv, rname)
            if key[0] != tu:
                iu, iv = iv, iu
        else:
            key = (tu, tv, rname)
        d = links.setdefault(key, {})
        d[(iu, iv)] = d.get((iu, iv), 0.0) + w
        if tu == tv and not directed and iu != iv:
            d[(iv, iu)] = d.get((iv, iu), 0.0) + w
    s = Schema()
    for t in members:
        w = np.asarray(weights_of[t])
        s.add_set(t, labels[t], weights=None if np.isnan(w).all() else np.nan_to_num(w, nan=1.0))
    for (a, b, rname), d in links.items():
        rows = [i for i, _ in d]
        cols = [j for _, j in d]
        m = sp.coo_matrix((list(d.values()), (rows, cols)), shape=(len(members[a]), len(members[b]))).tocsr()
        s.add_relation(a, b, m, name=rname)
    return s


def to_networkx(schema_or_model: Any, include: str = "all") -> Any:
    """Convert a schema into a typed networkx graph.

    Nodes are ``"set:label"`` strings with attributes ``type`` (the set),
    ``label``, ``weight`` (element weight, when given) and, for a fitted
    model, ``position`` (place in the found order).  Every non-zero entry
    of a relation is an edge with attributes ``weight`` and ``relation``.
    A :class:`networkx.MultiGraph` is returned when two relations join the
    same pair of sets; otherwise a :class:`networkx.Graph`.

    Parameters
    ----------
    schema_or_model : Schema or CoCross
    include : {"all", "active"}, default "all"
        ``"active"`` leaves out supplementary relations.

    Returns
    -------
    networkx.Graph or networkx.MultiGraph

    Examples
    --------
    >>> from cocross.datasets import make_chain
    >>> s, _ = make_chain((4, 3, 2), n_blocks=2, random_state=0)
    >>> G = to_networkx(s)
    >>> G.number_of_nodes()
    9
    """
    import networkx as nx

    schema, orders = _split(schema_or_model)
    rels = [r for r in schema.relations if include == "all" or r.strength > 0]
    pairs = [tuple(sorted((r.source, r.target))) for r in rels]
    multi = len(set(pairs)) < len(pairs)
    G = nx.MultiGraph() if multi else nx.Graph()
    pos = {}
    if orders is not None:
        from ._orders import order_to_pos

        pos = {k: order_to_pos(v) for k, v in orders.items()}
    for name, es in schema.sets.items():
        for i, lab in enumerate(es.labels):
            attrs: dict[str, Any] = {"type": name, "label": lab}
            if es.weights is not None:
                attrs["weight"] = float(es.weights[i])
            if name in pos:
                attrs["position"] = int(pos[name][i])
            G.add_node(f"{name}:{lab}", **attrs)
    for r in rels:
        coo = r.matrix.tocoo()
        rl, cl = schema.sets[r.source].labels, schema.sets[r.target].labels
        for i, j, w in zip(coo.row, coo.col, coo.data):
            if r.one_mode and j < i and r.matrix[j, i] == w:
                continue  # symmetric one-mode entry already added
            G.add_edge(f"{r.source}:{rl[i]}", f"{r.target}:{cl[j]}", weight=float(w), relation=r.name)
    return G


def to_graphml(schema_or_model: Any, path: str | os.PathLike, include: str = "all") -> str:
    """Write a schema (or a fitted model) as GraphML.

    The graph is the one of :func:`to_networkx`; Gephi, yEd and Cytoscape
    read it with the node types, labels, positions and edge weights.

    Parameters
    ----------
    schema_or_model : Schema or CoCross
    path : str or path-like
    include : {"all", "active"}, default "all"

    Returns
    -------
    str
        The path written.
    """
    import networkx as nx

    path = os.fspath(path)
    nx.write_graphml(to_networkx(schema_or_model, include=include), path)
    return path


# ------------------------------------------------------------------- OCEL
def from_ocel(
    obj: Any,
    include_o2o: bool = True,
    activity_set: str = "activity",
    min_count: int = 1,
) -> Schema:
    """Build a schema from an object-centric event log (OCEL 2.0 JSON).

    Only a subset of the standard is read: ``objects`` (``id``, ``type``,
    optional ``relationships``) and ``events`` (``id``, ``type``,
    ``relationships`` with ``objectId``).  Every object type becomes an
    entity set of its objects.  Two kinds of relations are made:

    * object type x object type: the number of events two objects share
      (plus one for every object-to-object relationship when
      ``include_o2o``); a type paired with itself gives a one-mode relation;
    * activity x object type: how many events of an activity touch an
      object, so the activities form one more set.

    Parameters
    ----------
    obj : dict, str or path-like
        The parsed JSON, a JSON string, or a path to a ``.json`` file.
    include_o2o : bool, default True
        Add the object-to-object relationships.
    activity_set : str, default "activity"
        Name of the set of event types.
    min_count : int, default 1
        Drop object pairs that share fewer events.

    Returns
    -------
    Schema

    Examples
    --------
    >>> log = {
    ...     "objects": [{"id": "o1", "type": "order"}, {"id": "i1", "type": "item"}],
    ...     "events": [{"id": "e1", "type": "place order",
    ...                 "relationships": [{"objectId": "o1"}, {"objectId": "i1"}]}],
    ... }
    >>> s = from_ocel(log)
    >>> sorted(s.sets)
    ['activity', 'item', 'order']
    """
    if isinstance(obj, (str, os.PathLike)):
        text = os.fspath(obj)
        if os.path.exists(text):
            with open(text, encoding="utf-8") as fh:
                obj = json.load(fh)
        else:
            obj = json.loads(text)
    objects = obj.get("objects", [])
    events = obj.get("events", [])
    otype: dict[str, str] = {}
    by_type: dict[str, list[str]] = {}
    for o in objects:
        t = str(o["type"])
        otype[str(o["id"])] = t
        by_type.setdefault(t, []).append(str(o["id"]))
    index = {t: {oid: i for i, oid in enumerate(ids)} for t, ids in by_type.items()}
    activities = sorted({str(e["type"]) for e in events})
    a_index = {a: i for i, a in enumerate(activities)}
    pair_counts: dict[tuple[str, str], dict[tuple[int, int], float]] = defaultdict(lambda: defaultdict(float))
    act_counts: dict[str, dict[tuple[int, int], float]] = defaultdict(lambda: defaultdict(float))
    order_types = sorted(by_type)
    rank = {t: i for i, t in enumerate(order_types)}

    def add_pair(a: str, b: str, w: float) -> None:
        ta, tb = otype[a], otype[b]
        if rank[ta] > rank[tb] or (ta == tb and a > b):
            a, b, ta, tb = b, a, tb, ta
        pair_counts[(ta, tb)][(index[ta][a], index[tb][b])] += w
        if ta == tb:
            pair_counts[(ta, tb)][(index[tb][b], index[ta][a])] += w

    for e in events:
        ids = []
        for rel in e.get("relationships", []):
            oid = str(rel["objectId"])
            if oid in otype and oid not in ids:
                ids.append(oid)
        ai = a_index[str(e["type"])]
        for oid in ids:
            act_counts[otype[oid]][(ai, index[otype[oid]][oid])] += 1.0
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                add_pair(ids[x], ids[y], 1.0)
    if include_o2o:
        for o in objects:
            for rel in o.get("relationships", []) or []:
                tid = str(rel["objectId"])
                if tid in otype and tid != str(o["id"]):
                    add_pair(str(o["id"]), tid, 1.0)
    s = Schema()
    for t in order_types:
        s.add_set(t, by_type[t])
    if activities:
        s.add_set(activity_set, activities)
    for (ta, tb), d in sorted(pair_counts.items()):
        keep = {k: v for k, v in d.items() if v >= min_count}
        if not keep:
            continue
        rows, cols = zip(*keep)
        m = sp.coo_matrix((list(keep.values()), (rows, cols)), shape=(len(by_type[ta]), len(by_type[tb])))
        s.add_relation(ta, tb, m.tocsr(), name=f"{ta}-{tb}")
    for t in order_types:
        d = act_counts.get(t)
        if not d:
            continue
        rows, cols = zip(*d)
        m = sp.coo_matrix((list(d.values()), (rows, cols)), shape=(len(activities), len(by_type[t])))
        s.add_relation(activity_set, t, m.tocsr(), name=f"{activity_set}-{t}")
    return s


# ----------------------------------------------------------------- hatvis
def to_hatvis(
    schema_or_model: Any,
    edges: str | None = None,
    threshold: float = 0.0,
) -> dict[str, list[str]]:
    """The schema as a hypergraph incidence dictionary.

    Every element of the set ``edges`` becomes a hyperedge whose nodes are
    the elements it is linked to (with a weight above ``threshold``) in any
    relation; nodes are named ``"set:label"``.  This is the incidence
    format ``{edge: [node, ...]}`` that the hatvis hypergraph package (and
    most hypergraph libraries) read.  For a fitted model the hyperedges and
    their nodes follow the found orders.

    Parameters
    ----------
    schema_or_model : Schema or CoCross
    edges : str, optional
        The set whose elements are the hyperedges; default the set with the
        most relations (the centre of a star).
    threshold : float, default 0.0
        Minimum absolute link weight.

    Returns
    -------
    dict of str to list of str

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("product", "tool", np.array([[1, 0], [1, 1]]))
    >>> to_hatvis(s, edges="product")
    {'product[0]': ['tool:tool[0]'], 'product[1]': ['tool:tool[0]', 'tool:tool[1]']}
    """
    schema, orders = _split(schema_or_model)
    if edges is None:
        edges = max(schema.sets, key=lambda k: (len(schema.incident(k, active_only=False)), schema.sets[k].n))
    es = schema.sets[edges]
    from ._orders import order_to_pos

    pos = {k: order_to_pos(v) for k, v in (orders or {}).items()}
    out: dict[str, list[str]] = {}
    seq = orders[edges] if orders is not None and edges in orders else np.arange(es.n)
    for i in seq:
        nodes: list[tuple[str, int, str]] = []
        for r, side in schema.incident(edges, active_only=False):
            m = r.matrix
            if side in ("row", "both"):
                row = m.getrow(i)
                other = r.target
                idx, val = row.indices, row.data
            else:
                col = m.getcol(i).tocoo()
                other = r.source
                idx, val = col.row, col.data
            for j, w in zip(idx, val):
                if abs(w) > threshold and not (other == edges and j == i):
                    nodes.append((other, int(j), schema.sets[other].labels[j]))
        seen: dict[str, tuple[str, float]] = {}
        for other, j, lab in nodes:
            key = f"{other}:{lab}"
            rank = float(pos[other][j]) if other in pos else float(j)
            seen.setdefault(key, (other, rank))
        names = sorted(seen, key=lambda k: (list(schema.sets).index(seen[k][0]), seen[k][1]))
        out[es.labels[i]] = names
    return out


# ------------------------------------------------------------- blockclust
def _block_members(block: Any, modes: Sequence[str]) -> dict[str, np.ndarray]:
    if isinstance(block, Mapping):
        return {str(k): np.asarray(v, int) for k, v in block.items()}
    seq = list(block)
    if len(seq) != len(modes):
        raise ValueError("a block given as a sequence needs one index list per mode")
    return {m: np.asarray(v, int) for m, v in zip(modes, seq)}


def from_blockclust(
    blocks: Sequence[Any],
    set_sizes: Mapping[str, int] | Sequence[int],
    weights: Sequence[Any] | None = None,
    signed_negations: Sequence[Any] | None = None,
    labels: Mapping[str, Sequence[str]] | None = None,
    hub: str = "block",
    co_membership: bool = True,
    negation_weight: float = 0.5,
    schema: Schema | None = None,
) -> Schema:
    """Blocks of a multi-dimensional block clustering as a hub set.

    Every block found by blockclust (or any biclustering) becomes an
    element of a new set ``hub``; the relation between the hub and a mode
    (dimension) is the membership of the elements of that mode in the
    blocks.  The membership weight can be the purity of the block, its
    significance (``-log p``) or the contribution of each element.  With
    ``signed_negations`` elements that were tested but left out of a block
    (near misses, the dimension negations of MDMBC) get a negative weight,
    so they are pushed away from the block.  With ``co_membership`` every
    mode gets a one-mode context relation counting in how many blocks two
    elements appear together.

    Ordering the resulting star with :class:`~cocross.CoCross` places
    overlapping blocks next to each other and puts the elements shared by
    several blocks between them.

    Parameters
    ----------
    blocks : sequence
        One entry per block: a dict ``{mode: element indices}`` or a
        sequence of index lists, one per mode (in the order of
        ``set_sizes``).  A block may leave out a mode.
    set_sizes : dict of str to int, or sequence of int
        Size of every mode; a sequence names the modes ``"mode0"``, ...
    weights : sequence, optional
        Membership weight per block: a float (purity, ``-log p``) or a dict
        ``{mode: array}`` with one weight per member (contribution).  Default
        1.
    signed_negations : sequence, optional
        Per block, a dict ``{mode: indices}`` of near-miss non-members; they
        get the weight ``-negation_weight`` times the block weight.
    labels : dict of str to list of str, optional
        Element labels per mode.
    hub : str, default "block"
        Name of the hub set.
    co_membership : bool, default True
        Add the co-membership relations as context.
    negation_weight : float, default 0.5
        Strength of the repulsion of near misses.
    schema : Schema, optional
        Add to this schema (which may already hold the data relations).

    Returns
    -------
    Schema
        Relations ``"block-<mode>"`` (signed when there are negations) and,
        optionally, ``"<mode> co-membership"``.

    Examples
    --------
    >>> s = from_blockclust([{"row": [0, 1], "col": [0]}, {"row": [1, 2], "col": [1, 2]}],
    ...                     {"row": 3, "col": 3}, weights=[0.9, 0.7])
    >>> s.relation("block-row").matrix.toarray()
    array([[0.9, 0.9, 0. ],
           [0. , 0.7, 0.7]])
    """
    if isinstance(set_sizes, Mapping):
        sizes = {str(k): int(v) for k, v in set_sizes.items()}
    else:
        sizes = {f"mode{i}": int(v) for i, v in enumerate(set_sizes)}
    modes = list(sizes)
    n_b = len(blocks)
    s = schema if schema is not None else Schema()
    s.add_set(hub, [f"{hub}{b + 1}" for b in range(n_b)])
    for m in modes:
        if m not in s.sets:
            lab = None if labels is None or m not in labels else list(labels[m])
            s.add_set(m, lab, n=sizes[m])
    mats = {m: np.zeros((n_b, sizes[m])) for m in modes}
    for b, blk in enumerate(blocks):
        members = _block_members(blk, modes)
        w = 1.0 if weights is None else weights[b]
        for m, idx in members.items():
            if m not in mats:
                raise KeyError(f"unknown mode {m!r}")
            if isinstance(w, Mapping):
                vals = np.asarray(w.get(m, np.ones(len(idx))), float)
            else:
                vals = np.full(len(idx), float(w))
            mats[m][b, idx] = vals
        if signed_negations is not None and signed_negations[b]:
            base = float(w) if not isinstance(w, Mapping) else 1.0
            for m, idx in _block_members(signed_negations[b], modes).items():
                idx = np.asarray(idx, int)
                free = mats[m][b, idx] == 0
                mats[m][b, idx[free]] = -negation_weight * base
    for m in modes:
        s.add_relation(hub, m, mats[m], name=f"{hub}-{m}", signed=bool((mats[m] < 0).any()))
    if co_membership:
        for m in modes:
            member = (mats[m] > 0).astype(float)
            co = member.T @ member
            np.fill_diagonal(co, 0.0)
            if co.any():
                s.add_relation(m, m, co, name=f"{m} co-membership", role="context", coupling=0.5)
    return s


# -------------------------------------------------------------------- RDF
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
OWL_NS = "http://www.w3.org/2002/07/owl#"
XSD_NS = "http://www.w3.org/2001/XMLSchema#"
_DEFAULT_PREFIXES = {"rdf": RDF_NS, "rdfs": RDFS_NS, "owl": OWL_NS, "xsd": XSD_NS}
_RDF_TYPE = RDF_NS + "type"
# classes whose instances are vocabulary (classes, properties), not elements
_META_CLASSES = {
    RDFS_NS + "Class",
    RDFS_NS + "Datatype",
    RDF_NS + "Property",
    OWL_NS + "Class",
    OWL_NS + "ObjectProperty",
    OWL_NS + "DatatypeProperty",
    OWL_NS + "AnnotationProperty",
    OWL_NS + "SymmetricProperty",
    OWL_NS + "TransitiveProperty",
    OWL_NS + "FunctionalProperty",
    OWL_NS + "InverseFunctionalProperty",
    OWL_NS + "Ontology",
}
# predicates that describe the vocabulary; their triples are skipped
_SCHEMA_PREDICATES = {
    RDFS_NS + "subClassOf",
    RDFS_NS + "subPropertyOf",
    RDFS_NS + "domain",
    RDFS_NS + "range",
    OWL_NS + "inverseOf",
    OWL_NS + "equivalentClass",
    OWL_NS + "equivalentProperty",
    OWL_NS + "disjointWith",
}
_NUMBER = re.compile(r"^[+-]?(?:\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)$")
_LITERAL = re.compile(
    r'^(?:"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\')(?:@([A-Za-z][\w-]*)|\^\^(.+))?$', re.S
)
_PNAME = re.compile(r"^([A-Za-z][\w.-]*)?:(.*)$", re.S)
_ESCAPES = {"t": "\t", "n": "\n", "r": "\r", "b": "\b", "f": "\f", '"': '"', "'": "'", "\\": "\\"}


def _unescape(text: str) -> str:
    def rep(m: re.Match[str]) -> str:
        c = m.group(1)
        if c in _ESCAPES:
            return _ESCAPES[c]
        return chr(int(m.group(2) or m.group(3), 16))

    return re.sub(r"\\(?:([tnrbf\"'\\])|u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8}))", rep, text)


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")


def _literal_term(value: Any, datatype: str | None = None, lang: str | None = None) -> str:
    """A literal written in N-Triples/Turtle form, e.g. ``"12"^^xsd:integer``."""
    if datatype is None and lang is None and not isinstance(value, str):
        if isinstance(value, (bool, np.bool_)):
            return f'"{str(bool(value)).lower()}"^^xsd:boolean'
        if isinstance(value, (int, np.integer)):
            return f'"{int(value)}"^^xsd:integer'
        if isinstance(value, (float, np.floating)):
            return f'"{float(value)!r}"^^xsd:double'
    out = '"' + _escape(str(value)) + '"'
    if lang:
        return out + "@" + lang
    if datatype:
        return out + "^^" + datatype
    return out


class _Terms:
    """Canonical forms of RDF terms under a prefix map."""

    def __init__(self, prefixes: Mapping[str, str] | None) -> None:
        self.prefixes = dict(_DEFAULT_PREFIXES)
        self.prefixes.update({str(k).rstrip(":"): str(v) for k, v in (prefixes or {}).items()})
        self.used: set[str] = set()

    def expand(self, term: Any) -> str:
        """Full IRI for a resource term (prefixed names with unknown prefixes stay as written)."""
        t = str(term).strip()
        if type(term).__name__ == "BNode" and not t.startswith("_:"):
            return "_:" + t
        if t == "a":
            return _RDF_TYPE
        if t.startswith("<") and t.endswith(">"):
            return t[1:-1]
        if t.startswith("_:") or "://" in t:
            return t
        m = _PNAME.match(t)
        if m and (m.group(1) or "") in self.prefixes:
            return self.prefixes[m.group(1) or ""] + m.group(2)
        return t

    def compact(self, iri: str) -> str:
        """Prefixed name of a canonical term where a prefix fits, else ``<iri>``."""
        best_p, best_ns = None, ""
        for p, ns in self.prefixes.items():
            if ns and iri.startswith(ns) and len(ns) > len(best_ns):
                if re.fullmatch(r"[\w-]*(?:\.[\w-]+)*", iri[len(ns) :]):
                    best_p, best_ns = p, ns
        if best_p is not None:
            self.used.add(best_p)
            return f"{best_p}:{iri[len(best_ns) :]}"
        if "://" in iri or iri.startswith("urn:"):
            return f"<{iri}>"
        return iri


def _local_name(term: str) -> str:
    """Short name of a canonical term: the part after the last ``#``, ``/`` or ``:``."""
    if term.startswith("_:"):
        return term
    for sep in ("#", "/", ":"):
        if sep in term:
            tail = term.rsplit(sep, 1)[1]
            if tail:
                return tail
    return term


def _unique_names(terms: Sequence[str], compact: Any) -> list[str]:
    short = [_local_name(t) for t in terms]
    counts: dict[str, int] = defaultdict(int)
    for x in short:
        counts[x] += 1
    return [x if counts[x] == 1 else compact(t) for x, t in zip(short, terms)]


def _parse_object(obj: Any) -> tuple[str, Any, float | None]:
    """Classify an object term: ``("literal", text, number or None)`` or ``("resource", term, None)``."""
    kind = type(obj).__name__
    if kind == "Literal":  # rdflib.Literal (a str subclass)
        text = str(obj)
        try:
            num = float(text)
        except ValueError:
            num = None
        return "literal", text, num
    if isinstance(obj, (bool, np.bool_)):
        return "literal", str(bool(obj)).lower(), None
    if isinstance(obj, (int, float, np.integer, np.floating)):
        return "literal", str(obj), float(obj)
    if not isinstance(obj, str):
        return "resource", str(obj), None
    t = obj.strip()
    m = _LITERAL.match(t)
    if m:
        text = _unescape(m.group(1) if m.group(1) is not None else m.group(2))
        try:
            num = float(text) if m.group(3) is None else None
        except ValueError:
            num = None
        return "literal", text, num
    if _NUMBER.match(t):
        return "literal", t, float(t)
    return "resource", t, None


def _triple_rows(triples: Any) -> list[tuple[Any, Any, Any, float | None]]:
    if isinstance(triples, pd.DataFrame):
        if triples.shape[1] < 3:
            raise ValueError("a triple table needs three columns (subject, predicate, object)")
        cols = list(triples.columns)
        if triples.shape[1] >= 4:
            w = pd.to_numeric(triples[cols[3]], errors="coerce").to_numpy(float)
            return [
                (a, b, c, None if np.isnan(x) else float(x))
                for a, b, c, x in zip(triples[cols[0]], triples[cols[1]], triples[cols[2]], w)
            ]
        return [(a, b, c, None) for a, b, c in zip(triples[cols[0]], triples[cols[1]], triples[cols[2]])]
    out: list[tuple[Any, Any, Any, float | None]] = []
    for t in triples:
        t = tuple(t)
        if len(t) == 3:
            out.append((t[0], t[1], t[2], None))
        elif len(t) == 4:
            out.append((t[0], t[1], t[2], float(t[3])))
        else:
            raise ValueError(f"a triple has three items (or four with a weight), got {t!r}")
    return out


def from_triples(
    triples: Any,
    *,
    type_predicate: str = "rdf:type",
    literal_weights: Mapping[str, str | None] | Sequence[str] | None = None,
    min_links: int = 1,
    label: str | None = None,
    prefixes: Mapping[str, str] | None = None,
    symmetric: Iterable[str] = (),
) -> Schema:
    """Build a schema from (subject, predicate, object) triples.

    A labelled graph, such as an RDF knowledge graph, is read as a set of
    linked tables.  The classes given by ``type_predicate`` triples become
    the entity sets (an element without a class goes to the set
    ``"Thing"``), and every combination ``(class of subject, predicate,
    class of object)`` with at least ``min_links`` links becomes a relation:
    a two-mode table between two classes, or a one-mode table when both
    ends are of the same class.  A relation is named after its predicate,
    or ``"<class>.<predicate>.<class>"`` when the predicate links more than
    one pair of classes.  Literal objects are not links: numeric literals of
    the predicates in ``literal_weights`` become element weights (product
    volumes, unit costs), the literals of ``label`` become element labels,
    and the others are ignored.  Vocabulary triples (classes and properties
    declared with ``rdfs:Class``, ``owl:ObjectProperty``, ...,
    ``rdfs:subClassOf``, ``rdfs:domain``, ...) are skipped.

    Terms are prefixed names (``ex:Bike``), full IRIs (``<http://...>`` or
    bare ``http://...``), blank nodes (``_:b1``) or literals in Turtle form
    (``"text"``, ``"12.5"^^xsd:decimal``, ``"Bike"@en``); plain numbers count
    as literals too.  Prefixed names and full IRIs of the same resource are
    matched through ``prefixes`` (``rdf``, ``rdfs``, ``owl`` and ``xsd`` are
    known).

    Parameters
    ----------
    triples : iterable of tuple, or pandas.DataFrame
        ``(subject, predicate, object)`` triples, or four-tuples whose last
        item is a link weight (repeated links are then added up; without a
        weight a repeated triple counts once, as in RDF).  A DataFrame gives
        the triples in its first three columns and optional weights in the
        fourth.
    type_predicate : str, default "rdf:type"
        Predicate naming the class of a subject (Turtle's ``a`` is the
        same).  An element with several classes goes to the first one met.
    literal_weights : dict of str to str, or sequence of str, optional
        ``{predicate: set name}``: numeric literals of the predicate become
        the weights of that set; a set name of ``None``, or a plain list of
        predicates, gives the weights to the class of the subjects.  Several
        values of one element are averaged; elements without a value get
        the mean of the set.
    min_links : int, default 1
        Combinations with fewer links are dropped (listed in
        ``meta["rdf"]["dropped"]``).
    label : str, optional
        Predicate whose literals label the elements (e.g. ``"rdfs:label"``);
        by default, and for elements without such a literal, the label is
        the local name of the IRI (``ex:CityBike`` gives ``"CityBike"``).
    prefixes : dict of str to str, optional
        Namespace of every prefix, e.g. ``{"ex": "http://example.org/"}``.
    symmetric : iterable of str, optional
        Predicates whose one-mode relations are made symmetric (a link in
        either direction gives both entries).  Predicates declared as
        ``owl:SymmetricProperty`` in the triples are symmetric too.

    Returns
    -------
    Schema
        Sets in the order their classes are first met (``"Thing"`` last),
        elements in the order of their first type triple (untyped elements
        after them, in the order they are first met).  ``schema.meta["rdf"]``
        keeps ``prefixes`` (those used), ``iris`` (the IRI of every element,
        per set), ``classes`` (class IRI per set), ``predicates`` (predicate
        IRI per relation), ``weights`` (weight predicate per set),
        ``dropped`` and ``n_triples``; every relation also has
        ``meta["predicate"]``.

    References
    ----------
    Cyganiak, R., Wood, D. and Lanthaler, M. (eds.) (2014). *RDF 1.1
    Concepts and Abstract Syntax*. W3C Recommendation, 25 February 2014.
    https://www.w3.org/TR/rdf11-concepts/

    Examples
    --------
    >>> triples = [
    ...     ("ex:bike", "rdf:type", "ex:Product"), ("ex:frame", "a", "ex:Component"),
    ...     ("ex:bike", "ex:hasComponent", "ex:frame"), ("ex:bike", "ex:annualVolume", "1200"),
    ... ]
    >>> s = from_triples(triples, literal_weights={"ex:annualVolume": "Product"})
    >>> list(s.sets), s.relations[0].name, s.sets["Product"].weights
    (['Product', 'Component'], 'hasComponent', array([1200.]))
    """
    if min_links < 1:
        raise ValueError("min_links must be at least 1")
    terms = _Terms(prefixes)
    rows = _triple_rows(triples)
    type_preds = {_RDF_TYPE, terms.expand(type_predicate)}
    label_pred = None if label is None else terms.expand(label)
    sym_preds = {terms.expand(p) for p in symmetric}
    if literal_weights is None:
        weight_preds: dict[str, str | None] = {}
    elif isinstance(literal_weights, Mapping):
        weight_preds = {terms.expand(k): (None if v is None else str(v)) for k, v in literal_weights.items()}
    else:
        weight_preds = {terms.expand(k): None for k in literal_weights}

    first_seen: dict[str, int] = {}

    def seen(node: str) -> None:
        if node not in first_seen:
            first_seen[node] = len(first_seen)

    types: dict[str, list[str]] = {}
    typed_at: dict[str, int] = {}
    class_seq: list[str] = []
    vocab: set[str] = set()
    links: dict[tuple[str, str, str], float] = {}
    literals: list[tuple[str, str, str, float | None]] = []
    for subj, pred, obj, w in rows:
        s_c = terms.expand(subj)
        p_c = terms.expand(pred)
        vocab.add(p_c)
        if p_c in type_preds:
            o_c = terms.expand(obj)
            if o_c in _META_CLASSES:
                vocab.add(s_c)
                if o_c == OWL_NS + "SymmetricProperty":
                    sym_preds.add(s_c)
                continue
            vocab.add(o_c)
            seen(s_c)
            typed_at.setdefault(s_c, len(typed_at))
            lst = types.setdefault(s_c, [])
            if o_c not in lst:
                lst.append(o_c)
            if o_c not in class_seq:
                class_seq.append(o_c)
            continue
        if p_c in _SCHEMA_PREDICATES:
            vocab.add(s_c)
            continue
        kind, value, num = _parse_object(obj)
        if kind == "literal":
            literals.append((s_c, p_c, value, num))
            continue
        o_c = terms.expand(value)
        seen(s_c)
        seen(o_c)
        key = (s_c, p_c, o_c)
        if w is None:
            links[key] = links.get(key, 0.0) if key in links else 1.0
        else:
            links[key] = links.get(key, 0.0) + w
    # elements: typed nodes and link ends that are not vocabulary terms
    linked = {k[0] for k in links} | {k[2] for k in links}
    nodes = sorted(
        (n for n in first_seen if n not in vocab and (n in types or n in linked)),
        key=lambda n: (0, typed_at[n]) if n in typed_at else (1, first_seen[n]),
    )
    thing = "Thing"
    cls_of = {n: (types[n][0] if n in types else thing) for n in nodes}
    used_classes = [c for c in class_seq if any(cls_of[n] == c for n in nodes)]
    if any(c == thing for c in cls_of.values()):
        used_classes.append(thing)
    set_names = dict(zip(used_classes, _unique_names(used_classes, terms.compact)))
    if thing in set_names:
        set_names[thing] = thing
    members: dict[str, list[str]] = {c: [] for c in used_classes}
    for n in nodes:
        members[cls_of[n]].append(n)
    index = {n: i for c in used_classes for i, n in enumerate(members[c])}

    # labels and weights from literals
    label_of: dict[str, str] = {}
    values: dict[tuple[str, str], list[float]] = defaultdict(list)
    for s_c, p_c, value, num in literals:
        if s_c not in index:
            continue
        if label_pred is not None and p_c == label_pred and s_c not in label_of:
            label_of[s_c] = value
        if p_c in weight_preds and num is not None and np.isfinite(num):
            target = weight_preds[p_c]
            if target is None or set_names[cls_of[s_c]] == target:
                values[(s_c, p_c)].append(num)
    weights_of: dict[str, np.ndarray] = {}
    weight_pred_of: dict[str, str] = {}
    for p_c, target in weight_preds.items():
        for c in used_classes:
            name = set_names[c]
            if target is not None and name != target:
                continue
            vals = np.array(
                [np.mean(values[(n, p_c)]) if values.get((n, p_c)) else np.nan for n in members[c]]
            )
            if np.isnan(vals).all():
                continue
            if name in weights_of:
                raise ValueError(f"set {name!r} gets element weights from two predicates")
            weights_of[name] = np.where(np.isnan(vals), np.nanmean(vals), vals)
            weight_pred_of[name] = terms.compact(p_c)
        if target is not None and target not in weights_of and target not in set_names.values():
            raise KeyError(f"literal_weights names an unknown set {target!r}")

    s = Schema()
    iris: dict[str, list[str]] = {}
    for c in used_classes:
        name = set_names[c]
        short = _unique_names(members[c], terms.compact)
        labs = [label_of.get(n, x) for n, x in zip(members[c], short)]
        counts: dict[str, int] = defaultdict(int)
        for x in labs:
            counts[x] += 1
        labs = [x if counts[x] == 1 else f"{x} ({y})" for x, y in zip(labs, short)]
        s.add_set(name, labs, weights=weights_of.get(name))
        iris[name] = [terms.compact(n) for n in members[c]]

    # relations: one per (class, predicate, class)
    groups: dict[tuple[str, str, str], dict[tuple[int, int], float]] = {}
    for (s_c, p_c, o_c), w in links.items():
        if s_c not in index or o_c not in index:
            continue
        key = (cls_of[s_c], p_c, cls_of[o_c])
        d = groups.setdefault(key, {})
        d[(index[s_c], index[o_c])] = d.get((index[s_c], index[o_c]), 0.0) + w
    kept = {k: d for k, d in groups.items() if len(d) >= min_links}
    dropped = [
        (set_names[k[0]], terms.compact(k[1]), set_names[k[2]], len(d))
        for k, d in groups.items()
        if len(d) < min_links
    ]
    preds = list(dict.fromkeys(k[1] for k in kept))
    pred_names = dict(zip(preds, _unique_names(preds, terms.compact)))
    n_groups: dict[str, int] = defaultdict(int)
    for k in kept:
        n_groups[k[1]] += 1
    predicates: dict[str, str] = {}
    for (cs, p_c, co), d in kept.items():
        a, b = set_names[cs], set_names[co]
        name = pred_names[p_c] if n_groups[p_c] == 1 else f"{a}.{pred_names[p_c]}.{b}"
        rr = [i for i, _ in d]
        cc = [j for _, j in d]
        m = sp.coo_matrix((list(d.values()), (rr, cc)), shape=(s.sets[a].n, s.sets[b].n)).tocsr()
        if a == b and p_c in sym_preds:
            m = m.maximum(m.T).tocsr()
        rel = s.add_relation(a, b, m, name=name)
        rel.meta["predicate"] = terms.compact(p_c)
        predicates[rel.name] = rel.meta["predicate"]
    s.meta["rdf"] = {
        "iris": iris,
        "classes": {set_names[c]: (None if c == thing else terms.compact(c)) for c in used_classes},
        "predicates": predicates,
        "weights": weight_pred_of,
        "label": None if label_pred is None else terms.compact(label_pred),
        "dropped": dropped,
        "n_triples": len(rows),
    }
    s.meta["rdf"]["prefixes"] = {p: terms.prefixes[p] for p in sorted(terms.used)}
    return s


def _safe_local(text: str) -> str:
    """A Turtle-safe local name: runs of other characters become one underscore."""
    out = re.sub(r"[^\w-]+", "_", str(text).strip()).strip("_")
    return out if out and out[0] != "-" else "_" + out


def to_triples(
    schema_or_model: Any,
    prefix: str = "ex:",
    *,
    labels: bool | str = "auto",
    element_weights: bool = True,
    link_weights: bool = False,
    positions: bool = True,
) -> list[tuple[Any, ...]]:
    """Write a schema (or a fitted model) as (subject, predicate, object) triples.

    Every element becomes a resource ``<prefix><label>`` (made unique, and
    with the set name in front when two sets share a label) typed with its
    set as class; every non-zero entry of a relation becomes a triple whose
    predicate is the relation name.  Element weights become numeric
    literals ``<prefix>weight``, and for a fitted model the place of every
    element in the found order becomes ``<prefix>position``.  A schema read
    by :func:`from_triples` keeps its IRIs, classes and predicates, so
    ``from_triples(to_triples(schema))`` gives the same tables back.

    Parameters
    ----------
    schema_or_model : Schema or CoCross
    prefix : str, default "ex:"
        A prefix (ending with a colon) or a full namespace IRI for the new
        names.
    labels : bool or "auto", default "auto"
        Add ``rdfs:label`` literals with the element labels: always, never,
        or only where the label differs from the local name of the IRI.
    element_weights : bool, default True
        Add the element weights as literals.
    link_weights : bool, default False
        Give every link triple a fourth item, its weight (signed values
        kept); :func:`from_triples` reads four-tuples back.  Without it only
        the presence of a link is written.
    positions : bool, default True
        For a fitted model, add the position of every element.

    Returns
    -------
    list of tuple of str
        Type triples first (all elements, in input order), then literals,
        then links relation by relation.  Terms are prefixed names or
        Turtle literals, ready for :func:`write_turtle`.

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("machine", "part", np.array([[1, 0], [1, 1]]), name="processes")
    >>> to_triples(s)[:2]
    [('ex:machine_0', 'rdf:type', 'ex:machine'), ('ex:machine_1', 'rdf:type', 'ex:machine')]
    """
    schema, orders = _split(schema_or_model)
    rdf_meta = getattr(schema, "meta", {}).get("rdf", {})
    full_ns = not prefix.endswith(":")

    def name(local: str) -> str:
        return f"<{prefix}{local}>" if full_ns else f"{prefix}{local}"

    used: set[str] = set()
    iri_of: dict[str, list[str]] = {}
    plain: dict[str, list[bool]] = {}
    clashes: dict[str, int] = defaultdict(int)
    for nm, es in schema.sets.items():
        for lab in set(es.labels):
            clashes[_safe_local(lab)] += 1
    for nm, es in schema.sets.items():
        known = rdf_meta.get("iris", {}).get(nm)
        if known is not None and len(known) == es.n:
            iri_of[nm] = list(known)
            plain[nm] = [_local_name(i.strip("<>")) == lab for i, lab in zip(known, es.labels)]
            used.update(known)
            continue
        out, ok = [], []
        for lab in es.labels:
            base = _safe_local(lab)
            if clashes[base] > 1:
                base = f"{_safe_local(nm)}_{base}"
            cand, k = base, 2
            while name(cand) in used:
                cand, k = f"{base}_{k}", k + 1
            used.add(name(cand))
            out.append(name(cand))
            ok.append(cand == lab)
        iri_of[nm], plain[nm] = out, ok
    classes = rdf_meta.get("classes", {})
    triples: list[tuple[Any, ...]] = []
    for nm, es in schema.sets.items():
        cls = classes.get(nm) or name(_safe_local(nm))
        triples.extend((i, "rdf:type", cls) for i in iri_of[nm])
    for nm, es in schema.sets.items():
        if labels is True or (labels == "auto" and not all(plain[nm])):
            triples.extend(
                (i, "rdfs:label", _literal_term(lab))
                for i, lab, ok in zip(iri_of[nm], es.labels, plain[nm])
                if labels is True or not ok
            )
        if element_weights and es.weights is not None:
            wp = rdf_meta.get("weights", {}).get(nm) or name("weight")
            triples.extend((i, wp, _literal_term(float(w))) for i, w in zip(iri_of[nm], es.weights))
        if positions and orders is not None and nm in orders:
            from ._orders import order_to_pos

            pos = order_to_pos(np.asarray(orders[nm], int))
            triples.extend((i, name("position"), _literal_term(int(p))) for i, p in zip(iri_of[nm], pos))
    for r in schema.relations:
        pred = (
            r.meta.get("predicate") or rdf_meta.get("predicates", {}).get(r.name) or name(_safe_local(r.name))
        )
        coo = r.matrix.tocoo()
        src, tgt = iri_of[r.source], iri_of[r.target]
        for i, j, w in sorted(zip(coo.row.tolist(), coo.col.tolist(), coo.data.tolist())):
            if link_weights:
                triples.append((src[i], pred, tgt[j], float(w)))
            else:
                triples.append((src[i], pred, tgt[j]))
    return triples


def from_rdf(path_or_graph: Any, format: str | None = None, **kw: Any) -> Schema:
    """Build a schema from an RDF file or an ``rdflib`` graph.

    The graph is parsed with ``rdflib`` (any format it reads: Turtle,
    RDF/XML, N-Triples, JSON-LD, ...) and passed to :func:`from_triples`
    with its namespace prefixes.  Because an RDF graph is a set, the triples
    are sorted first, so the result does not depend on the parser.

    Parameters
    ----------
    path_or_graph : str, path-like or rdflib.Graph
        A file (or URL) to parse, or a graph.
    format : str, optional
        ``rdflib`` format name (``"turtle"``, ``"xml"``, ``"nt"``, ...);
        guessed from the file name when omitted.
    **kw
        Passed to :func:`from_triples` (``type_predicate``,
        ``literal_weights``, ``min_links``, ``label``, ``prefixes``,
        ``symmetric``).

    Returns
    -------
    Schema

    Raises
    ------
    ImportError
        When ``rdflib`` is not installed (``pip install rdflib``); a plain
        Turtle file can be read without it by :func:`read_turtle` and
        :func:`from_triples`.

    Examples
    --------
    >>> s = from_rdf("products.ttl", literal_weights={"ex:annualVolume": "Product"})  # doctest: +SKIP
    """
    try:
        import rdflib
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise ImportError(
            "cocross.io.from_rdf needs rdflib (pip install rdflib, or pip install 'cocross[rdf]'); "
            "a plain Turtle file can be read without it: triples, prefixes = io.read_turtle(path); "
            "io.from_triples(triples, prefixes=prefixes)"
        ) from exc
    if isinstance(path_or_graph, rdflib.Graph):
        g = path_or_graph
    else:
        src = os.fspath(path_or_graph)
        fmt = format or rdflib.util.guess_format(src) or "turtle"
        g = rdflib.Graph()
        g.parse(src, format=fmt)

    def term(t: Any) -> str:
        if isinstance(t, rdflib.Literal):
            if t.language:
                return _literal_term(str(t), lang=str(t.language))
            if t.datatype is not None:
                return _literal_term(str(t), datatype=f"<{t.datatype}>")
            return _literal_term(str(t))
        if isinstance(t, rdflib.BNode):
            return f"_:{t}"
        return f"<{t}>"

    triples = sorted((term(a), term(b), term(c)) for a, b, c in g)
    pfx = {str(p): str(ns) for p, ns in g.namespaces()}
    pfx.update(kw.pop("prefixes", None) or {})
    return from_triples(triples, prefixes=pfx, **kw)


# ---------------------------------------------------------- Turtle subset
_TTL_TOKEN = re.compile(
    r"""
    (?P<ws>\s+|\#[^\n]*)
  | (?P<iri><[^<>"{}|^`\\\s]*>)
  | (?P<lstr>\"\"\"(?:[^"\\]|\\.|"(?!""))*\"\"\"|'''(?:[^'\\]|\\.|'(?!''))*''')
  | (?P<str>"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')
  | (?P<dt>\^\^)
  | (?P<at>@[A-Za-z][\w-]*)
  | (?P<num>[+-]?(?:\d+\.\d*[eE][+-]?\d+|\.\d+[eE][+-]?\d+|\d+[eE][+-]?\d+|\d*\.\d+|\d+))
  | (?P<punct>[.;,\[\]()])
  | (?P<name>_:[\w-]+(?:\.[\w-]+)*|(?:[A-Za-z][\w-]*(?:\.[\w-]+)*)?:(?:[\w%:-]+(?:\.[\w%:-]+)*)?|[A-Za-z]\w*)
    """,
    re.X | re.S,
)


def _ttl_tokens(text: str) -> list[tuple[str, str, int]]:
    out, pos = [], 0
    while pos < len(text):
        m = _TTL_TOKEN.match(text, pos)
        if m is None:
            line = text.count("\n", 0, pos) + 1
            raise ValueError(f"Turtle: cannot read {text[pos : pos + 20]!r} (line {line})")
        kind = m.lastgroup or ""
        if kind != "ws":
            out.append((kind, m.group(), text.count("\n", 0, pos) + 1))
        pos = m.end()
    return out


def read_turtle(source: Any) -> tuple[list[tuple[str, str, str]], dict[str, str]]:
    """Read the triples of a plain Turtle document, without ``rdflib``.

    The subset covers what hand-written data files use: ``@prefix`` /
    ``PREFIX`` and ``@base`` / ``BASE`` declarations, comments, prefixed
    names, IRIs, blank node labels (``_:b1``), ``a``, predicate lists with
    ``;``, object lists with ``,``, string literals (with ``@lang`` or
    ``^^datatype``, long strings included), numbers and booleans.
    Anonymous blank nodes (``[ ... ]``) and collections (``( ... )``) are not
    supported; use :func:`from_rdf` (which needs ``rdflib``) for them.

    Parameters
    ----------
    source : str or path-like
        A file name or the Turtle text itself.

    Returns
    -------
    triples : list of (str, str, str)
        Terms as written (prefixed names or ``<iri>``, ``a`` as
        ``rdf:type``), literals in N-Triples form (``"12"^^xsd:integer`` for
        the number 12).  Pass them to :func:`from_triples`.
    prefixes : dict of str to str
        The declared prefixes (the empty prefix as ``""``).

    Examples
    --------
    >>> ttl = '@prefix ex: <http://example.org/> .\\nex:bike a ex:Product ; ex:annualVolume 1200 .'
    >>> read_turtle(ttl)[0]
    [('ex:bike', 'rdf:type', 'ex:Product'), ('ex:bike', 'ex:annualVolume', '"1200"^^xsd:integer')]
    """
    text = os.fspath(source) if isinstance(source, os.PathLike) else str(source)
    if "\n" not in text and len(text) < 4096 and os.path.exists(text):
        with open(text, encoding="utf-8") as fh:
            text = fh.read()
    toks = _ttl_tokens(text)
    prefixes: dict[str, str] = {}
    base = ""
    triples: list[tuple[str, str, str]] = []
    i = 0

    def fail(msg: str) -> ValueError:
        line = toks[min(i, len(toks) - 1)][2] if toks else 1
        return ValueError(f"Turtle: {msg} (line {line})")

    def take() -> tuple[str, str, int]:
        nonlocal i
        if i >= len(toks):
            raise fail("unexpected end of the document")
        t = toks[i]
        i += 1
        return t

    def iri(tok: str) -> str:
        inner = tok[1:-1]
        if base and not re.match(r"^[A-Za-z][\w+.-]*:", inner):
            inner = base + inner
        return f"<{inner}>"

    def resource(kind: str, tok: str) -> str:
        if kind == "iri":
            return iri(tok)
        if kind == "name":
            if tok == "a":
                return "rdf:type"
            if ":" not in tok:
                raise fail(f"unexpected word {tok!r}")
            return tok
        if kind == "punct" and tok in "[(":
            raise fail("anonymous blank nodes and collections are not supported (use from_rdf)")
        raise fail(f"expected an IRI or a prefixed name, got {tok!r}")

    def obj() -> str:
        kind, tok, _ = take()
        if kind in ("str", "lstr"):
            q = 3 if kind == "lstr" else 1
            value = _unescape(tok[q:-q])
            if i < len(toks) and toks[i][0] == "at":
                return _literal_term(value, lang=take()[1][1:])
            if i < len(toks) and toks[i][0] == "dt":
                take()
                k2, t2, _ = take()
                return _literal_term(value, datatype=resource(k2, t2))
            return _literal_term(value)
        if kind == "num":
            if re.search(r"[eE]", tok):
                return _literal_term(tok, datatype="xsd:double")
            if "." in tok:
                return _literal_term(tok, datatype="xsd:decimal")
            return _literal_term(tok, datatype="xsd:integer")
        if kind == "name" and tok in ("true", "false"):
            return _literal_term(tok, datatype="xsd:boolean")
        return resource(kind, tok)

    while i < len(toks):
        kind, tok, _ = toks[i]
        word = tok.lower()
        if (kind == "at" and word in ("@prefix", "@base")) or (kind == "name" and word in ("prefix", "base")):
            i += 1
            if word.endswith("prefix"):
                k2, pname, _ = take()
                if k2 != "name" or not pname.endswith(":"):
                    raise fail(f"bad prefix name {pname!r}")
                k3, ns, _ = take()
                if k3 != "iri":
                    raise fail("a prefix needs an IRI")
                prefixes[pname[:-1]] = iri(ns)[1:-1]
            else:
                k3, ns, _ = take()
                if k3 != "iri":
                    raise fail("a base needs an IRI")
                base = iri(ns)[1:-1]
            if kind == "at":
                if take()[1] != ".":
                    raise fail("a directive ends with '.'")
            continue
        subject = resource(*take()[:2])
        while True:
            verb = resource(*take()[:2])
            while True:
                triples.append((subject, verb, obj()))
                sep = take()[1]
                if sep != ",":
                    break
            if sep == ";":
                while i < len(toks) and toks[i][:2] == ("punct", ";"):
                    i += 1
                if i < len(toks) and toks[i][:2] == ("punct", "."):
                    i += 1
                    break
                continue
            if sep == ".":
                break
            raise fail(f"expected ',', ';' or '.', got {sep!r}")
    return triples, prefixes


def write_turtle(
    triples: Iterable[Sequence[Any]],
    path: str | os.PathLike | None = None,
    prefixes: Mapping[str, str] | None = None,
) -> str:
    """Write triples as a Turtle document.

    Triples with the same subject are grouped (``;`` between predicates,
    ``,`` between objects).  Every prefix used by a term is declared: the
    given ``prefixes`` first, then ``rdf``, ``rdfs``, ``owl``, ``xsd`` and
    ``ex`` (``http://example.org/``).

    Parameters
    ----------
    triples : iterable of (subject, predicate, object)
        Terms as returned by :func:`to_triples` or :func:`read_turtle`;
        plain numbers are written as literals.
    path : str or path-like, optional
        File to write.
    prefixes : dict of str to str, optional
        Namespace of every prefix.

    Returns
    -------
    str
        The Turtle text.

    Examples
    --------
    >>> print(write_turtle([("ex:bike", "rdf:type", "ex:Product")]))
    @prefix ex: <http://example.org/> .
    @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
    <BLANKLINE>
    ex:bike a ex:Product .
    <BLANKLINE>
    """
    known = dict(_DEFAULT_PREFIXES)
    known["ex"] = "http://example.org/"
    known.update({str(k).rstrip(":"): str(v) for k, v in (prefixes or {}).items()})
    groups: dict[str, list[tuple[str, str]]] = {}
    used: set[str] = set()

    def fmt(t: Any) -> str:
        if not isinstance(t, str):
            return _literal_term(t)
        t = t.strip()
        if _NUMBER.match(t):
            return _literal_term(t, datatype="xsd:decimal" if "." in t else "xsd:integer")
        m = _LITERAL.match(t)
        if m and m.group(4):
            dt = m.group(4)
            pm = _PNAME.match(dt)
            if pm and not dt.startswith("<"):
                used.add(pm.group(1) or "")
            return t
        if m:
            return t
        if not (t.startswith("<") or t.startswith("_:")):
            pm = _PNAME.match(t)
            if pm is None:
                raise ValueError(f"cannot write the term {t!r} in Turtle")
            used.add(pm.group(1) or "")
        return t

    for tr in triples:
        if len(tr) != 3:
            raise ValueError("Turtle has no link weights: write three-item triples")
        s_, p_, o_ = (fmt(x) for x in tr)
        groups.setdefault(s_, []).append(("a" if p_ == "rdf:type" else p_, o_))
    missing = sorted(p for p in used if p not in known)
    if missing:
        raise ValueError(f"unknown prefixes {missing}; pass them in prefixes")
    lines = [f"@prefix {p}: <{known[p]}> ." for p in sorted(used)]
    lines.append("")
    for subj, po in groups.items():
        by_pred: dict[str, list[str]] = {}
        for p_, o_ in po:
            by_pred.setdefault(p_, []).append(o_)
        parts = [f"{p_} {', '.join(objs)}" for p_, objs in by_pred.items()]
        lines.append(subj + " " + " ;\n    ".join(parts) + " .")
    text = "\n".join(lines) + "\n"
    if path is not None:
        with open(os.fspath(path), "w", encoding="utf-8") as fh:
            fh.write(text)
    return text
