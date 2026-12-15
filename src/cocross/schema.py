"""Relational schemas: entity sets, the relations between them and their roles.

A :class:`Schema` holds the data that :class:`~cocross.CoCross` orders.  An
*entity set* is a list of named elements (machines, parts, criteria, ...).  A
*relation* is a weighted matrix between two sets; when both sides are the same
set (a design structure matrix) the relation is *one-mode* and its rows and
columns always share one order.  The sets are the vertices of the *schema
graph* and the relations are its edges, so a schema can be a star, a chain, a
tree, a cycle or any graph, with self-loops and parallel edges.

Every relation has a *role*:

``"core"``
    pulls the orders with its full weight;
``"context"``
    pulls with a reduced strength, ``coupling`` in ``(0, 1]``;
``"supplementary"``
    does not pull at all; a set reached only through such relations is
    placed after the fit by a single barycentre pass.

A set can also carry an *anchor*: a target order that is either fixed or
pulls the set with a given strength (goal-oriented ordering).
"""

from __future__ import annotations

import dataclasses

from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

import numpy as np
import scipy.sparse as sp

__all__ = ["EntitySet", "Relation", "Anchor", "Schema", "ROLES"]

ROLES = ("core", "context", "supplementary")


@dataclass
class EntitySet:
    """A named set of elements.

    Parameters
    ----------
    name : str
        Name of the set.
    labels : list of str
        Names of the elements, in input order.
    weights : ndarray of shape (n,), optional
        Element weights (volume, importance).  ``None`` means unit weights.
    """

    name: str
    labels: list[str]
    weights: np.ndarray | None = None

    @property
    def n(self) -> int:
        """Number of elements."""
        return len(self.labels)


@dataclass
class Relation:
    """A weighted relation between two entity sets.

    Parameters
    ----------
    name : str
        Name of the relation.
    source, target : str
        Names of the row set and the column set.
    matrix : scipy.sparse.csr_matrix
        Weights, shape ``(n_source, n_target)``.  Zero means no link.
    role : {"core", "context", "supplementary"}
        How strongly the relation shapes the orders.
    coupling : float
        Strength of a context relation, in ``(0, 1]``; 1 for core.
    weight : float
        Importance of the relation (lambda in the book).
    signed : bool
        Whether negative entries are repulsive links.
    mask : scipy.sparse.csr_matrix of bool, optional
        Observed entries; ``None`` means every entry is observed.  Entries
        outside the mask are missing, not zero.
    """

    name: str
    source: str
    target: str
    matrix: sp.csr_matrix
    role: str = "core"
    coupling: float = 1.0
    weight: float = 1.0
    signed: bool = False
    mask: sp.csr_matrix | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def one_mode(self) -> bool:
        """True when rows and columns are the same set."""
        return self.source == self.target

    @property
    def strength(self) -> float:
        """Effective pull: ``weight * coupling`` (0 for supplementary)."""
        if self.role == "supplementary":
            return 0.0
        return float(self.weight) * float(self.coupling)


@dataclass
class Anchor:
    """A target order for one set.

    Parameters
    ----------
    positions : ndarray of shape (n,)
        Target position of every element, scaled to ``[0, 1]``.
    strength : float
        Pull towards the target (mu in the book); ignored when ``fixed``.
    fixed : bool
        If True the set keeps the target order and is never updated.
    """

    positions: np.ndarray
    strength: float = 1.0
    fixed: bool = False


def _as_csr(matrix: Any) -> sp.csr_matrix:
    if sp.issparse(matrix):
        out = sp.csr_matrix(matrix, dtype=float)
    else:
        arr = np.asarray(matrix, dtype=float)
        if arr.ndim != 2:
            raise ValueError("a relation matrix must be two-dimensional")
        out = sp.csr_matrix(np.nan_to_num(arr, nan=0.0))
    out.eliminate_zeros()
    return out


def _labels_from(matrix: Any, axis: int) -> list[str] | None:
    """Row or column labels of a pandas DataFrame; None for anything else."""
    if sp.issparse(matrix) or isinstance(matrix, (list, tuple, np.ndarray)):
        return None
    index = getattr(matrix, "index" if axis == 0 else "columns", None)
    if index is None or callable(index):
        return None
    try:
        return [str(x) for x in index]
    except TypeError:
        return None


class Schema:
    """A set of entity sets and the weighted relations between them.

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> s.add_relation("machine", "part", np.eye(3))
    Relation(name='machine-part', ...)
    """

    def __init__(self) -> None:
        self.sets: dict[str, EntitySet] = {}
        self.relations: list[Relation] = []
        self.anchors: dict[str, Anchor] = {}
        # free-form description: data source, RDF identifiers, planted groups, ...
        self.meta: dict[str, Any] = {}

    # ------------------------------------------------------------------ sets
    def add_set(
        self,
        name: str,
        labels: Sequence[Any] | None = None,
        n: int | None = None,
        weights: Iterable[float] | None = None,
    ) -> EntitySet:
        """Add an entity set (or update the labels of an existing one).

        Parameters
        ----------
        name : str
            Name of the set.
        labels : sequence, optional
            Element names; defaults to ``name[0]``, ``name[1]``, ...
        n : int, optional
            Number of elements when no labels are given.
        weights : iterable of float, optional
            Element weights.

        Returns
        -------
        EntitySet
        """
        if labels is None:
            if n is None:
                raise ValueError("give labels or n")
            labels = [f"{name}[{i}]" for i in range(n)]
        lab = [str(x) for x in labels]
        w = None if weights is None else np.asarray(list(weights), float)
        if w is not None and len(w) != len(lab):
            raise ValueError("weights and labels differ in length")
        if name in self.sets and self.sets[name].n != len(lab):
            raise ValueError(f"set {name!r} already has {self.sets[name].n} elements")
        es = EntitySet(name, lab, w)
        self.sets[name] = es
        return es

    # ------------------------------------------------------------- relations
    def add_relation(
        self,
        source: str,
        target: str,
        matrix: Any,
        name: str | None = None,
        role: str = "core",
        coupling: float | None = None,
        weight: float = 1.0,
        signed: bool | None = None,
        mask: Any = None,
    ) -> Relation:
        """Add a relation between two sets (creating the sets when needed).

        Parameters
        ----------
        source, target : str
            Row set and column set; equal for a one-mode relation.
        matrix : array-like, sparse matrix or pandas.DataFrame
            Weights of shape ``(n_source, n_target)``.  A DataFrame gives the
            labels of new sets.  NaN entries are treated as missing.
        name : str, optional
            Defaults to ``"source-target"`` (made unique).
        role : {"core", "context", "supplementary"}, default "core"
        coupling : float, optional
            Strength of a context relation; default 0.5 for context, 1 for core.
        weight : float, default 1.0
            Importance of the relation.
        signed : bool, optional
            Defaults to True when the matrix has negative entries.
        mask : array-like of bool, optional
            Observed entries.  Defaults to the non-NaN entries of a dense
            input, or to all entries.

        Returns
        -------
        Relation
        """
        if role not in ROLES:
            raise ValueError(f"role must be one of {ROLES}")
        dense_nan = None
        if not sp.issparse(matrix):
            arr = np.asarray(matrix, dtype=float)
            if np.isnan(arr).any():
                dense_nan = ~np.isnan(arr)
        rows = _labels_from(matrix, 0)
        cols = _labels_from(matrix, 1)
        csr = _as_csr(matrix)
        n_s, n_t = csr.shape
        if source not in self.sets:
            self.add_set(source, labels=rows, n=n_s)
        if target not in self.sets:
            self.add_set(target, labels=cols, n=n_t)
        if self.sets[source].n != n_s or self.sets[target].n != n_t:
            raise ValueError(
                f"matrix shape {csr.shape} does not fit sets ({self.sets[source].n}, {self.sets[target].n})"
            )
        if source == target and n_s != n_t:
            raise ValueError("a one-mode relation must be square")
        if mask is None and dense_nan is not None:
            mask = dense_nan
        mk = (
            None
            if mask is None
            else sp.csr_matrix(np.asarray(mask, bool) if not sp.issparse(mask) else mask, dtype=bool)
        )
        if signed is None:
            signed = bool(csr.nnz and csr.data.min() < 0)
        if coupling is None:
            coupling = 0.5 if role == "context" else 1.0
        if not 0 <= coupling <= 1:
            raise ValueError("coupling must be in [0, 1]")
        base = name or f"{source}-{target}"
        nm, k = base, 2
        while any(r.name == nm for r in self.relations):
            nm, k = f"{base}#{k}", k + 1
        rel = Relation(nm, source, target, csr, role, float(coupling), float(weight), bool(signed), mk)
        self.relations.append(rel)
        return rel

    def relation(self, name: str) -> Relation:
        """Return the relation called ``name``.

        Parameters
        ----------
        name : str
            Name of the relation.

        Returns
        -------
        Relation

        Raises
        ------
        KeyError
            If no relation has that name.
        """
        for r in self.relations:
            if r.name == name:
                return r
        raise KeyError(name)

    # --------------------------------------------------------------- anchors
    def anchor(
        self,
        set_name: str,
        target: Sequence[float] | np.ndarray | None = None,
        order: Sequence[int] | np.ndarray | None = None,
        strength: float = 1.0,
        fixed: bool = False,
    ) -> Anchor:
        """Anchor a set to a target order (goal-oriented ordering).

        Parameters
        ----------
        set_name : str
            The anchored set.
        target : sequence of float, optional
            A score per element; the target order sorts it ascending
            (give ``-score`` to put the highest first).
        order : sequence of int, optional
            The target order itself (element indices, first to last).
        strength : float, default 1.0
            Pull towards the target, relative to the links of the set.
        fixed : bool, default False
            Keep the target order exactly.

        Returns
        -------
        Anchor
        """
        n = self.sets[set_name].n
        if order is not None:
            from ._orders import order_to_pos

            pos = order_to_pos(np.asarray(order, int))
        elif target is not None:
            score = np.asarray(target, float)
            if len(score) != n:
                raise ValueError("target length differs from the set size")
            from ._orders import order_to_pos

            pos = order_to_pos(np.argsort(score, kind="stable"))
        else:
            raise ValueError("give target or order")
        a = Anchor(pos / max(n - 1, 1), float(strength), bool(fixed))
        self.anchors[set_name] = a
        return a

    # ----------------------------------------------------------------- graph
    def incident(self, set_name: str, active_only: bool = True) -> list[tuple[Relation, str]]:
        """Relations touching a set, with the side the set is on.

        Parameters
        ----------
        set_name : str
            Name of the set.
        active_only : bool, default True
            Skip relations without pull (strength 0, e.g. supplementary).

        Returns
        -------
        list of (Relation, str)
            Each relation with ``"row"``, ``"col"`` or ``"both"`` (one-mode).
        """
        out = []
        for r in self.relations:
            if active_only and r.strength <= 0:
                continue
            if r.source == set_name and r.target == set_name:
                out.append((r, "both"))
            elif r.source == set_name:
                out.append((r, "row"))
            elif r.target == set_name:
                out.append((r, "col"))
        return out

    def neighbours(self, set_name: str, active_only: bool = True) -> list[str]:
        """Sets linked to ``set_name`` by a relation (itself for a self-loop).

        Parameters
        ----------
        set_name : str
            Name of the set.
        active_only : bool, default True
            Skip relations without pull (strength 0, e.g. supplementary).

        Returns
        -------
        list of str
        """
        out: list[str] = []
        for r, side in self.incident(set_name, active_only):
            other = r.target if side == "row" else r.source
            if other not in out:
                out.append(other)
        return out

    def kind(self) -> str:
        """Shape of the active schema graph.

        Returns
        -------
        str
            ``"pair"``, ``"star"``, ``"chain"``, ``"tree"``, ``"cycle"`` or
            ``"general"``.
        """
        names = [s for s in self.sets if self.incident(s)]
        edges = {
            tuple(sorted((r.source, r.target))) for r in self.relations if r.strength > 0 and not r.one_mode
        }
        if not edges:
            return "pair" if names else "general"
        deg = {s: 0 for s in names}
        for a, b in edges:
            deg[a] += 1
            deg[b] += 1
        n_v, n_e = len([s for s in deg if deg[s] > 0]), len(edges)
        parent = {s: s for s in deg}

        def _root(s: str) -> str:
            while parent[s] != s:
                parent[s] = parent[parent[s]]
                s = parent[s]
            return s

        for a, b in edges:
            parent[_root(a)] = _root(b)
        n_comp = len({_root(s) for s in deg if deg[s] > 0})
        if n_comp > 1:
            # several disconnected parts: a forest behaves like a tree, anything with a cycle is general
            return "tree" if n_e == n_v - n_comp else "general"
        if n_e == 1:
            return "pair"
        if n_e == n_v - 1:
            if max(deg.values()) == n_e:
                return "star"
            if max(deg.values()) <= 2:
                return "chain"
            return "tree"
        if n_e == n_v and max(deg.values()) == 2:
            return "cycle"
        return "general"

    def copy(self) -> "Schema":
        """A copy whose sets, relations and anchors can be changed independently.

        The entity sets, relations and anchors are new objects, so changing the role,
        coupling or weight of a relation of the copy leaves the original untouched; the
        matrices and label lists themselves are shared (they are treated as read only).

        Returns
        -------
        Schema
        """
        s = Schema()
        s.sets = {k: dataclasses.replace(v) for k, v in self.sets.items()}
        s.relations = [dataclasses.replace(r) for r in self.relations]
        s.anchors = {k: dataclasses.replace(a) for k, a in self.anchors.items()}
        s.meta = dict(getattr(self, "meta", {}))
        return s

    # ------------------------------------------------- multipartite views
    def block_matrix(
        self,
        orders: Any = None,
        sets: Sequence[str] | None = None,
        symmetric: bool = True,
    ) -> tuple[sp.csr_matrix, dict[str, tuple[int, int]]]:
        """The structured block matrix (supra-adjacency) of the schema.

        All entity sets are stacked along both axes, one after the other, so
        the relation between sets ``a`` and ``b`` becomes the block in the
        rows of ``a`` and the columns of ``b``.  A two-mode relation fills
        that block and, with ``symmetric=True``, its transpose fills the
        mirror block; a one-mode relation (a design structure matrix) sits
        on the diagonal.  The shape of the schema graph shows in the
        pattern of non-empty blocks: a star gives an arrowhead, a chain a
        block-tridiagonal matrix, a cycle a block-cyclic one, and one-mode
        tables on the diagonal give the multi-domain matrix (MDM) of
        Lindemann, Maurer and Braun (2009, doi:10.1007/978-3-540-87889-6).

        Parameters
        ----------
        orders : dict of str to array of int, or fitted CoCross, optional
            Order of every set (element indices, first to last); sets
            without an order keep their input order.  A fitted model gives
            its ``orders_``.
        sets : sequence of str, optional
            The sets to include, in this sequence; default every set in the
            order of :attr:`sets`.  Relations with a set outside the list
            are left out.
        symmetric : bool, default True
            Fill both off-diagonal blocks of a two-mode relation (the
            adjacency matrix of the undirected multipartite graph); with
            False only the block of the relation's own direction is filled.

        Returns
        -------
        matrix : scipy.sparse.csr_matrix
            Square matrix of size ``sum of set sizes``.  Parallel relations
            between the same two sets are added up.
        offsets : dict of str to (int, int)
            Rows (and columns) ``start:stop`` of every set.

        Examples
        --------
        >>> import numpy as np
        >>> from cocross import Schema
        >>> s = Schema()
        >>> _ = s.add_relation("a", "b", np.array([[1, 0], [0, 1]]))
        >>> _ = s.add_relation("b", "c", np.array([[1], [1]]))
        >>> B, off = s.block_matrix()
        >>> B.shape, off["c"]
        ((5, 5), (4, 5))
        """
        if orders is not None and not isinstance(orders, dict):
            orders = getattr(orders, "orders_", None)
            if orders is None:
                raise TypeError("orders must be a dict of orders or a fitted CoCross model")
        names = list(self.sets) if sets is None else [str(x) for x in sets]
        for nm in names:
            if nm not in self.sets:
                raise KeyError(nm)
        if len(set(names)) != len(names):
            raise ValueError("sets must not repeat")
        offsets: dict[str, tuple[int, int]] = {}
        start = 0
        for nm in names:
            offsets[nm] = (start, start + self.sets[nm].n)
            start += self.sets[nm].n
        perm = {}
        for nm in names:
            o = None if orders is None else orders.get(nm)
            perm[nm] = np.arange(self.sets[nm].n) if o is None else np.asarray(o, int)
        rows: list[np.ndarray] = []
        cols: list[np.ndarray] = []
        vals: list[np.ndarray] = []
        for r in self.relations:
            if r.source not in offsets or r.target not in offsets:
                continue
            m = r.matrix[perm[r.source]][:, perm[r.target]].tocoo()
            r0, c0 = offsets[r.source][0], offsets[r.target][0]
            rows.append(m.row + r0)
            cols.append(m.col + c0)
            vals.append(m.data)
            if symmetric and not r.one_mode:
                rows.append(m.col + c0)
                cols.append(m.row + r0)
                vals.append(m.data)
        if rows:
            out = sp.coo_matrix(
                (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(start, start)
            ).tocsr()
        else:
            out = sp.csr_matrix((start, start))
        out.sum_duplicates()
        out.eliminate_zeros()
        return out, offsets

    def to_multipartite(self) -> Any:
        """The schema as one multipartite (k-partite) networkx graph.

        Every element becomes a node ``"set:label"`` with the attributes
        ``set`` (its entity set), ``label``, ``index`` (position in the
        input order), ``subset`` (the number of its set, for
        :func:`networkx.multipartite_layout`) and ``weight`` when the set has
        element weights.  Every non-zero entry of a relation becomes an edge
        with the attributes ``relation`` and ``weight``.  A one-mode
        relation gives edges inside its set; a directed one (an asymmetric
        matrix) is added up over both directions.  When several relations
        join the same two elements the weights are added and ``relation``
        names the first, while ``relations`` lists them all.

        Returns
        -------
        networkx.Graph
            With the graph attributes ``sets`` (set names in order) and
            ``kind`` (the shape of the schema graph, see :meth:`kind`).

        Examples
        --------
        >>> import numpy as np
        >>> from cocross import Schema
        >>> s = Schema()
        >>> _ = s.add_relation("woman", "event", np.array([[1, 1], [0, 1]]))
        >>> G = s.to_multipartite()
        >>> G.number_of_nodes(), G.number_of_edges(), G.nodes["woman:woman[0]"]["set"]
        (4, 3, 'woman')
        """
        import networkx as nx

        G = nx.Graph(sets=list(self.sets), kind=self.kind())
        for k, (name, es) in enumerate(self.sets.items()):
            for i, lab in enumerate(es.labels):
                attrs: dict[str, Any] = {"set": name, "label": lab, "index": i, "subset": k}
                if es.weights is not None:
                    attrs["weight"] = float(es.weights[i])
                G.add_node(f"{name}:{lab}", **attrs)
        for r in self.relations:
            m = r.matrix
            if r.one_mode:
                sym = (abs(m - m.T) > 1e-12).nnz == 0
                m = sp.triu(m if sym else m + m.T).tocsr()
            coo = m.tocoo()
            rl, cl = self.sets[r.source].labels, self.sets[r.target].labels
            for i, j, w in zip(coo.row, coo.col, coo.data):
                if w == 0:
                    continue
                u, v = f"{r.source}:{rl[i]}", f"{r.target}:{cl[j]}"
                if G.has_edge(u, v):
                    d = G.edges[u, v]
                    d["weight"] += float(w)
                    if r.name not in d["relations"]:
                        d["relations"].append(r.name)
                else:
                    G.add_edge(u, v, relation=r.name, relations=[r.name], weight=float(w))
        return G

    # ---------------------------------------------------------- constructors
    @classmethod
    def from_matrices(cls, relations: dict[tuple[str, str], Any], **kwargs: Any) -> "Schema":
        """Build a schema from ``{(source, target): matrix}``.

        Parameters
        ----------
        relations : dict of (str, str) to array-like
            Matrix of every relation, keyed by its source and target sets.
        **kwargs
            Passed to every :meth:`add_relation`.

        Returns
        -------
        Schema
        """
        s = cls()
        for (a, b), m in relations.items():
            s.add_relation(a, b, m, **kwargs)
        return s

    @classmethod
    def from_long(
        cls,
        frame: Any,
        source: str,
        target: str,
        value: str | None = None,
        schema: "Schema | None" = None,
        **kwargs: Any,
    ) -> "Schema":
        """Add a relation from a long table (one row per link).

        Parameters
        ----------
        frame : pandas.DataFrame
            Long table.
        source, target : str
            Column names holding the element labels; also used as set names.
        value : str, optional
            Column of weights; 1 for every row when omitted.  Repeated pairs
            are summed.
        schema : Schema, optional
            Add to this schema instead of a new one.
        **kwargs
            Passed to :meth:`add_relation`.

        Returns
        -------
        Schema
            The new schema, or ``schema`` with the relation added.
        """
        s = schema if schema is not None else cls()
        a = [str(x) for x in frame[source]]
        b = [str(x) for x in frame[target]]
        w = np.ones(len(a)) if value is None else np.asarray(frame[value], float)
        la = s.sets[source].labels if source in s.sets else sorted(set(a))
        lb = s.sets[target].labels if target in s.sets else sorted(set(b))
        if source == target:
            la = lb = s.sets[source].labels if source in s.sets else sorted(set(a) | set(b))
        ia = {x: i for i, x in enumerate(la)}
        ib = {x: i for i, x in enumerate(lb)}
        m = sp.coo_matrix((w, ([ia[x] for x in a], [ib[x] for x in b])), shape=(len(la), len(lb))).tocsr()
        if source not in s.sets:
            s.add_set(source, la)
        if target not in s.sets:
            s.add_set(target, lb)
        s.add_relation(source, target, m, **kwargs)
        return s

    def __repr__(self) -> str:
        sets = ", ".join(f"{k}({v.n})" for k, v in self.sets.items())
        rels = ", ".join(f"{r.name}[{r.role}]" for r in self.relations)
        return f"Schema(sets=[{sets}], relations=[{rels}], kind={self.kind()!r})"
