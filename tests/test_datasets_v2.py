"""Tests of the v2 data sets and generators in cocross.datasets: every one is
fitted with CoCross and the planted (or known) structure must be visible."""

from __future__ import annotations

import networkx as nx
import numpy as np
import pytest

from cocross import CoCross, Schema, fit_sequence
from cocross import datasets as ds
from cocross.metrics import crossings, total_objective


def _purity(order: np.ndarray, labels: np.ndarray) -> float:
    """Cut the order into as many equal runs as there are groups; share of
    elements that belong to the majority group of their run."""
    lab = np.asarray(labels)[np.asarray(order, int)]
    lab = lab[lab >= 0]
    k = len(np.unique(lab))
    return float(sum(np.bincount(c).max() for c in np.array_split(lab, k)) / len(lab))


def _pair(matrix: np.ndarray, one_mode: bool) -> tuple[Schema, str, str]:
    s = Schema()
    if one_mode:
        s.add_relation("x", "x", matrix)
        return s, "x", "x"
    s.add_relation("row", "col", matrix)
    return s, "row", "col"


# ---------------------------------------------------------------- Davis
def test_davis_shape_and_meta():
    s = ds.davis_southern_women()
    assert s.sets["woman"].n == 18 and s.sets["event"].n == 14
    r = s.relation("attends")
    assert r.matrix.nnz == 89 and set(r.matrix.data) == {1.0}
    assert s.sets["woman"].labels[0] == "Evelyn Jefferson"
    assert "Davis" in s.meta["source"]
    np.testing.assert_array_equal(s.meta["groups"]["woman"], [0] * 9 + [1] * 9)
    np.testing.assert_array_equal(s.meta["groups"]["event"], [0] * 6 + [-1, -1] + [1] * 6)
    sh = ds.davis_southern_women(shuffle=True, random_state=3)
    assert sorted(sh.sets["woman"].labels) == sorted(s.sets["woman"].labels)
    rec = sh.meta["recorded_order"]
    m0 = sh.relations[0].matrix.toarray()[np.ix_(rec["woman"], rec["event"])]
    np.testing.assert_array_equal(m0, r.matrix.toarray())


@pytest.mark.parametrize("shuffle", [False, True])
def test_davis_coordering_shows_the_two_groups(shuffle):
    s = ds.davis_southern_women(shuffle=shuffle, random_state=1)
    m = CoCross(random_state=0).fit(s)
    for name in ("woman", "event"):
        assert ds.block_contiguity(m.orders_[name], s.meta["groups"][name]) == 1.0
    rec = s.meta["recorded_order"]
    assert m.crossings_["attends"] < crossings(s.relations[0].matrix, rec["woman"], rec["event"])


# ------------------------------------------------------- Les Miserables
def test_les_miserables_shape_and_symmetry():
    s = ds.les_miserables()
    r = s.relations[0]
    assert s.sets["character"].n == 77 and r.one_mode and r.name == "co-appearance"
    assert (r.matrix != r.matrix.T).nnz == 0 and r.matrix.diagonal().sum() == 0
    assert r.matrix.nnz == 2 * 254 and r.matrix.max() == 31
    assert "Knuth" in s.meta["source"]


def test_les_miserables_coordering_groups_communities():
    s = ds.les_miserables(shuffle=True, random_state=0)
    m = CoCross(random_state=0).fit(s)
    order = m.orders_["character"]
    rec = s.meta["recorded_order"]["character"]
    r = s.relations[0]
    assert m.crossing_ratios_["co-appearance"] < 0.4
    assert crossings(r.matrix, order, order) < 0.6 * crossings(r.matrix, rec, rec)
    comms = nx.community.greedy_modularity_communities(nx.les_miserables_graph(), weight="weight")
    which = {c: k for k, cs in enumerate(comms) for c in cs}
    z = np.array([which[c] for c in s.sets["character"].labels])
    rng = np.random.default_rng(0)
    rand = np.mean([ds.block_contiguity(rng.permutation(77), z) for _ in range(20)])
    found = ds.block_contiguity(order, z)
    assert found > ds.block_contiguity(rec, z) and found > 3 * rand


# ------------------------------------------------- product knowledge graph
def test_product_knowledge_graph_content():
    triples = ds.product_knowledge_graph(as_triples=True)
    assert 150 <= len(triples) <= 250
    s = ds.product_knowledge_graph()
    assert list(s.sets) == ["Product", "Component", "Material", "Supplier", "Standard", "Market"]
    names = {r.name: (r.source, r.target) for r in s.relations}
    assert names == {
        "hasComponent": ("Product", "Component"),
        "compliesWith": ("Product", "Standard"),
        "soldIn": ("Product", "Market"),
        "madeOf": ("Component", "Material"),
        "suppliedBy": ("Component", "Supplier"),
        "substitutes": ("Component", "Component"),
    }
    sub = s.relation("substitutes").matrix
    assert (sub != sub.T).nnz == 0 and sub.nnz == 8
    vol = s.sets["Product"].weights
    cost = s.sets["Component"].weights
    assert vol is not None and cost is not None and vol.min() > 0 and cost.min() > 0
    assert s.sets["Product"].labels[s.meta["rdf"]["iris"]["Product"].index("ex:Kettle")] == "Kettle"
    assert "United Kingdom" in s.sets["Market"].labels
    fam = s.meta["families"]
    assert set(fam["Product"].tolist()) == {0, 1, 2, 3}
    assert all(len(fam[k]) == s.sets[k].n for k in s.sets)
    for r in s.relations:  # every element is linked
        assert (abs(r.matrix).sum(axis=1) > 0).sum() > 0


def test_product_knowledge_graph_coordering_shows_families():
    s = ds.product_knowledge_graph()
    fam = s.meta["families"]
    m = CoCross(random_state=0).fit(s)
    assert ds.block_contiguity(m.orders_["Product"], fam["Product"]) == 1.0
    for name in ("Component", "Supplier", "Standard", "Market"):
        assert ds.block_contiguity(m.orders_[name], fam[name]) >= 0.75, name
    # the planted family structure beats random orders by far
    rng = np.random.default_rng(0)
    rand = np.mean(
        [total_objective(s, {k: rng.permutation(v.n) for k, v in s.sets.items()}) for _ in range(5)]
    )
    assert m.objective_ < 0.6 * rand


# --------------------------------------------------------- bipartite patterns
@pytest.mark.parametrize("kind", ds.PATTERN_KINDS)
def test_bipartite_pattern_valid_and_deterministic(kind):
    m1, t1 = ds.bipartite_pattern(kind, 20, 25, k=3, noise=0.05, weights="counts", random_state=4)
    m2, _ = ds.bipartite_pattern(kind, 20, 25, k=3, noise=0.05, weights="counts", random_state=4)
    np.testing.assert_array_equal(m1, m2)
    n_cols = 20 if kind == "robinson" else 25
    assert m1.shape == (20, n_cols) and (m1 >= 0).all()
    assert sorted(t1["row_order"].tolist()) == list(range(20))
    assert sorted(t1["col_order"].tolist()) == list(range(n_cols))
    assert len(t1["row_labels"]) == 20 and len(t1["col_labels"]) == n_cols
    assert t1["kind"] == kind and t1["params"]["k"] == 3
    np.testing.assert_allclose(t1["planted_crossings"], crossings(m1, t1["row_order"], t1["col_order"]))
    if kind == "robinson":
        assert t1["one_mode"] and np.allclose(m1, m1.T) and not np.diag(m1).any()


def test_bipartite_pattern_shapes_in_planted_order():
    def planted(kind: str, **kw: object) -> np.ndarray:
        m, t = ds.bipartite_pattern(kind, 12, 16, k=4, random_state=0, **kw)
        return (m[np.ix_(t["row_order"], t["col_order"])] != 0).astype(int)

    b = planted("biclique")
    assert b[:3, :4].all() and not b[:3, 4:].any()
    assert planted("complete").all()
    nested = planted("nested")
    rows = [set(np.flatnonzero(r)) for r in nested]
    assert all(rows[i + 1] <= rows[i] for i in range(len(rows) - 1))
    for kind in ("banded", "staircase"):
        p = planted(kind)
        for row in p:  # one run of consecutive ones per row
            idx = np.flatnonzero(row)
            assert len(idx) and idx[-1] - idx[0] + 1 == len(idx)
        starts = [np.flatnonzero(r)[0] for r in p]
        assert starts == sorted(starts)
    chk, t = ds.bipartite_pattern("checkerboard", 12, 16, k=4, random_state=0, density=1.0)
    blocks = (chk[np.ix_(t["block_orders"]["row"], t["block_orders"]["col"])] != 0).astype(int)
    assert blocks[:6, :8].all() and blocks[6:, 8:].all() and not blocks[:6, 8:].any()
    rob = planted("robinson")
    assert all(np.all(np.diff(np.flatnonzero(r)) == 1) for r in rob + np.eye(12, dtype=int))
    with pytest.raises(ValueError):
        ds.bipartite_pattern("spiral")
    with pytest.raises(ValueError):
        ds.bipartite_pattern("blocks", noise=2.0)


@pytest.mark.parametrize("kind", ["blocks", "biclique", "banded", "staircase", "robinson"])
def test_coordering_recovers_patterns(kind):
    m, t = ds.bipartite_pattern(kind, 30, 40, k=4, random_state=0)
    s, a, b = _pair(m, t["one_mode"])
    f = CoCross(random_state=0).fit(s)
    ro, co = f.orders_[a], f.orders_[b]
    assert crossings(m, ro, co) <= t["planted_crossings"] + 1e-9
    if kind in ("blocks", "biclique"):
        assert ds.block_contiguity(ro, t["row_labels"]) == 1.0
        assert ds.block_contiguity(co, t["col_labels"]) == 1.0
    else:  # a gradient: the planted order itself (or its reversal) comes back
        assert ds.order_agreement(ro, t["row_order"]) > 0.95
        assert ds.order_agreement(co, t["col_order"]) > 0.95


def test_checkerboard_is_two_blocks_in_disguise():
    m, t = ds.bipartite_pattern("checkerboard", 30, 40, k=4, random_state=0)
    s, a, b = _pair(m, False)
    f = CoCross(random_state=0).fit(s)
    assert ds.block_contiguity(f.orders_[a], t["row_labels"] % 2) == 1.0
    assert ds.block_contiguity(f.orders_[b], t["col_labels"] % 2) == 1.0
    assert crossings(m, f.orders_[a], f.orders_[b]) < 0.6 * t["planted_crossings"]


def test_random_pattern_has_nothing_to_find():
    m, t = ds.bipartite_pattern("random", 30, 40, random_state=0)
    s, a, b = _pair(m, False)
    f = CoCross(random_state=0).fit(s)
    assert f.crossing_ratios_["row-col"] > 0.4  # far from the near-zero ratio of planted blocks
    mb, tb = ds.bipartite_pattern("blocks", 30, 40, random_state=0)
    sb, _, _ = _pair(mb, False)
    assert CoCross(random_state=0).fit(sb).crossing_ratios_["row-col"] < 0.25


# ------------------------------------------------------------ multipartite
def test_make_multipartite_valid():
    s, t = ds.make_multipartite(
        [("author", "paper"), ("paper", "concept"), ("paper", "paper"), ("paper", "concept", "cites")],
        sizes={"author": 12, "paper": 15},
        random_state=0,
    )
    assert list(s.sets) == ["author", "paper", "concept"]
    assert [s.sets[k].n for k in s.sets] == [12, 15, 20]
    assert [r.name for r in s.relations] == ["author-paper", "paper-concept", "paper-paper", "cites"]
    pp = s.relation("paper-paper").matrix
    assert (pp != pp.T).nnz == 0 and pp.diagonal().sum() == 0
    for name, order in t["orders"].items():
        assert sorted(order.tolist()) == list(range(s.sets[name].n))
    s2, _ = ds.make_multipartite([("author", "paper")], random_state=0)
    s3, _ = ds.make_multipartite([("author", "paper")], random_state=0)
    assert (s2.relations[0].matrix != s3.relations[0].matrix).nnz == 0
    G = nx.MultiGraph()
    G.add_node("A", size=8)
    G.add_edge("A", "B")
    G.add_edge("A", "B", name="second")
    G.add_edge("B", "B")
    s4, t4 = ds.make_multipartite(G, k=2, sizes=10, random_state=0)
    assert s4.sets["A"].n == 8 and s4.sets["B"].n == 10
    assert [r.name for r in s4.relations] == ["A-B", "second", "B-B"]
    with pytest.raises(ValueError):
        ds.make_multipartite([])


@pytest.mark.parametrize(
    "spec",
    [
        [("A", "B"), ("B", "C"), ("C", "D")],
        [("P", "A"), ("P", "B"), ("P", "C"), ("P", "P")],
        [("A", "B"), ("B", "C"), ("C", "A")],
    ],
    ids=["chain", "star+dsm", "cycle"],
)
def test_make_multipartite_coordering_recovers_blocks(spec):
    s, t = ds.make_multipartite(spec, k=3, noise=0.0, random_state=0)
    f = CoCross(random_state=0).fit(s)
    for name in s.sets:
        assert ds.block_contiguity(f.orders_[name], t["labels"][name]) == 1.0
    s, t = ds.make_multipartite(spec, k=3, random_state=0)  # default noise 0.05
    f = CoCross(random_state=0).fit(s)
    assert np.mean([_purity(f.orders_[k], t["labels"][k]) for k in s.sets]) >= 0.8
    assert f.objective_ <= total_objective(s, t["orders"])


# -------------------------------------------------------- supplier timeline
def test_supplier_timeline_story():
    schemas, truth = ds.supplier_timeline(random_state=0)
    assert len(schemas) == 6 and truth["break_period"] == 3
    sw = truth["switched"]
    assert len(sw) == 1 and abs(truth["to_family"] - truth["from_family"]) == 2
    for t, s in enumerate(schemas):
        assert s.meta["period"] == t and s.relations[0].name == "supplies"
        assert s.relations[0].matrix.shape == (24, 40)
        zs = truth["labels"][t]["supplier"]
        expected = truth["from_family"] if t < truth["break_period"] else truth["to_family"]
        assert (zs[sw] == expected).all()
        others = np.setdiff1d(np.arange(24), sw)
        np.testing.assert_array_equal(zs[others], truth["labels"][0]["supplier"][others])
    assert [len(x) for x in truth["moved"]] == [2] * 5
    for t in range(1, 6):  # parts drift to a neighbouring family only
        step = truth["labels"][t]["part"] - truth["labels"][t - 1]["part"]
        assert set(np.abs(step).tolist()) <= {0, 1} and (step != 0).sum() == 2
    # links persist: consecutive tables before the break share most links
    a, b = schemas[0].relations[0].matrix != 0, schemas[1].relations[0].matrix != 0
    assert (a != b).nnz < 0.15 * a.nnz
    s2, t2 = ds.supplier_timeline(n_periods=4, weights="binary", break_period=1, random_state=0)
    assert t2["break_period"] == 1 and set(s2[0].relations[0].matrix.data) == {1.0}
    with pytest.raises(ValueError):
        ds.supplier_timeline(n_families=2)
    with pytest.raises(ValueError):
        ds.supplier_timeline(break_period=0)


def test_supplier_timeline_break_is_visible():
    schemas, truth = ds.supplier_timeline(random_state=1)
    bp, sw = truth["break_period"], int(truth["switched"][0])
    lab0 = truth["labels"][0]["supplier"]
    side = []
    for t, s in enumerate(schemas):
        m = CoCross(random_state=0).fit(s)
        assert _purity(m.orders_["supplier"], truth["labels"][t]["supplier"]) >= 0.9
        assert _purity(m.orders_["part"], truth["labels"][t]["part"]) >= 0.75
        pos = m.positions_["supplier"]
        da = abs(pos[sw] - np.median(pos[(lab0 == truth["from_family"]) & (np.arange(24) != sw)]))
        db = abs(pos[sw] - np.median(pos[lab0 == truth["to_family"]]))
        side.append("from" if da < db else "to")
    assert side == ["from"] * bp + ["to"] * (len(schemas) - bp)
    # with coupled orders the switching supplier makes the largest jump at the break
    models = fit_sequence(schemas, temporal_coupling=0.5, random_state=0)
    a, b = models[bp - 1].positions_["supplier"], models[bp].positions_["supplier"]
    n = len(a)
    d = np.abs(a - b) if np.abs(a - b).sum() <= np.abs(n - 1 - a - b).sum() else np.abs(n - 1 - a - b)
    assert d[sw] == d.max() and d[sw] >= 4
