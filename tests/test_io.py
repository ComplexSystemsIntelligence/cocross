"""Tests of cocross.io: Excel, networkx, GraphML, OCEL, hatvis, blockclust."""

from __future__ import annotations

import json

import numpy as np
import pytest

from cocross import CoCross, Schema
from cocross import io as cio
from cocross.datasets import make_chain, make_overlapping, traceability_qfd


def _dense(s: Schema, name: str) -> np.ndarray:
    return s.relation(name).matrix.toarray()


def test_excel_round_trip(tmp_path):
    pytest.importorskip("openpyxl")
    s, _ = traceability_qfd(random_state=0)
    path = cio.to_excel_mdm(s, tmp_path / "mdm.xlsx")
    back = cio.from_excel_mdm(path)
    assert list(back.sets) == list(s.sets)
    for r in s.relations:
        b = back.relation(r.name)
        assert (b.source, b.target, b.role, b.signed) == (r.source, r.target, r.role, r.signed)
        assert np.allclose(b.matrix.toarray(), r.matrix.toarray())
    assert np.allclose(back.sets["requirement"].weights, s.sets["requirement"].weights)


def test_excel_model_orders_and_plain_sheets(tmp_path):
    pytest.importorskip("openpyxl")
    import pandas as pd

    s, _ = make_chain((8, 6, 5), n_blocks=2, random_state=0)
    m = CoCross(random_state=0, n_init=1).fit(s)
    path = cio.to_excel_mdm(m, tmp_path / "fit.xlsx")
    back = cio.from_excel_mdm(path)
    assert back.sets["A"].labels == m.labels("A")
    assert np.allclose(_dense(back, "A-B"), m.reordered("A-B"))
    plain = tmp_path / "plain.xlsx"
    with pd.ExcelWriter(plain, engine="openpyxl") as xw:
        pd.DataFrame([[1, 0], [0, 2]], index=["m1", "m2"], columns=["p1", "p2"]).to_excel(
            xw, sheet_name="machine-part"
        )
        pd.DataFrame([[0, 1], [1, 0]], index=["p1", "p2"], columns=["p1", "p2"]).to_excel(
            xw, sheet_name="part"
        )
    s2 = cio.from_excel_mdm(plain)
    assert set(s2.sets) == {"machine", "part"}
    assert s2.relation("part").one_mode
    assert _dense(s2, "machine-part")[1, 1] == 2


def test_networkx_round_trip():
    s, _ = make_chain((6, 5, 4), n_blocks=2, weights="counts", random_state=0)
    G = cio.to_networkx(s)
    assert G.number_of_nodes() == 15
    back = cio.from_networkx(G)
    for r in s.relations:
        assert np.allclose(_dense(back, r.name), r.matrix.toarray())


def test_networkx_one_mode_directed_and_multi():
    import networkx as nx

    G = nx.Graph()
    for n in "abc":
        G.add_node(n, type="part")
    G.add_edge("a", "b", weight=2)
    back = cio.from_networkx(G)
    m = _dense(back, "part-part")
    assert m[0, 1] == m[1, 0] == 2
    D = nx.MultiDiGraph()
    D.add_node("x", type="u")
    D.add_node("y", type="v")
    D.add_edge("x", "y", kind="r1")
    D.add_edge("x", "y", kind="r2", weight=3)
    s = cio.from_networkx(D, relation_attr="kind")
    assert {r.name for r in s.relations} == {"r1", "r2"}
    with pytest.raises(ValueError):
        G.add_node("z")
        cio.from_networkx(G)


def test_graphml(tmp_path):
    import networkx as nx

    s, _ = traceability_qfd(random_state=0)
    path = cio.to_graphml(s, tmp_path / "s.graphml")
    G = nx.read_graphml(path)
    assert G.number_of_nodes() == sum(es.n for es in s.sets.values())


OCEL = {
    "objectTypes": [{"name": "order"}, {"name": "item"}, {"name": "package"}],
    "eventTypes": [{"name": "place order"}, {"name": "pack"}, {"name": "ship"}],
    "objects": [
        {"id": "o1", "type": "order", "relationships": [{"objectId": "i1", "qualifier": "contains"}]},
        {"id": "o2", "type": "order"},
        {"id": "i1", "type": "item"},
        {"id": "i2", "type": "item"},
        {"id": "i3", "type": "item"},
        {"id": "p1", "type": "package"},
    ],
    "events": [
        {
            "id": "e1",
            "type": "place order",
            "relationships": [{"objectId": "o1"}, {"objectId": "i1"}, {"objectId": "i2"}],
        },
        {"id": "e2", "type": "place order", "relationships": [{"objectId": "o2"}, {"objectId": "i3"}]},
        {
            "id": "e3",
            "type": "pack",
            "relationships": [{"objectId": "i1"}, {"objectId": "i2"}, {"objectId": "p1"}],
        },
        {"id": "e4", "type": "ship", "relationships": [{"objectId": "p1"}]},
    ],
}


def test_ocel(tmp_path):
    s = cio.from_ocel(OCEL)
    assert set(s.sets) == {"order", "item", "package", "activity"}
    io_ = _dense(s, "item-order")
    assert io_.shape == (3, 2)
    assert io_[0, 0] == 2  # i1-o1: shared event e1 and an o2o relationship
    ii = _dense(s, "item-item")
    assert ii[0, 1] == ii[1, 0] == 2  # i1, i2 share e1 and e3
    act = _dense(s, "activity-package")
    assert act.sum() == 2
    path = tmp_path / "log.json"
    path.write_text(json.dumps(OCEL))
    s2 = cio.from_ocel(path)
    assert np.allclose(_dense(s2, "item-order"), io_)
    s3 = cio.from_ocel(OCEL, include_o2o=False)
    assert _dense(s3, "item-order")[0, 0] == 1


def test_hatvis():
    s, _ = make_chain((6, 5, 4), n_blocks=2, random_state=0)
    inc = cio.to_hatvis(s)
    assert set(inc) == set(s.sets["B"].labels)
    assert all(node.split(":")[0] in {"A", "C"} for nodes in inc.values() for node in nodes)
    m = CoCross(random_state=0, n_init=1).fit(s)
    inc2 = cio.to_hatvis(m, edges="A")
    assert list(inc2) == m.labels("A")


def test_blockclust_hub():
    s, truth = make_overlapping(30, 20, 3, overlap=0.3, random_state=0)
    blocks = truth["blocks"]
    neg = [{"row": [], "col": []} for _ in blocks]
    outside = np.setdiff1d(np.arange(30), blocks[0]["row"])[:2]
    neg[0]["row"] = outside
    hub = cio.from_blockclust(blocks, {"row": 30, "col": 20}, weights=[1.0, 2.0, 3.0], signed_negations=neg)
    br = _dense(hub, "block-row")
    assert br.shape == (3, 30)
    assert np.allclose(br[1, blocks[1]["row"]], 2.0)
    assert (br[0, outside] < 0).all() and hub.relation("block-row").signed
    assert hub.relation("row co-membership").role == "context"
    # added to an existing schema with the data relation
    both = cio.from_blockclust(blocks, {"row": 30, "col": 20}, schema=s.copy(), co_membership=False)
    assert {r.name for r in both.relations} == {"row-col", "block-row", "block-col"}
    m = CoCross(random_state=0, n_init=2).fit(both)
    assert set(m.orders_) == {"row", "col", "block"}


def test_blockclust_sequence_and_contribution():
    s = cio.from_blockclust(
        [([0, 1], [2]), ([2], [0, 1])], [3, 3], weights=[{"mode0": [0.5, 0.25]}, 1.0], co_membership=False
    )
    m0 = _dense(s, "block-mode0")
    assert m0[0, 0] == 0.5 and m0[0, 1] == 0.25 and m0[1, 2] == 1.0


def test_excel_keeps_missing_entries(tmp_path):
    pytest.importorskip("openpyxl")
    s = Schema()
    s.add_relation("a", "b", np.array([[1.0, np.nan, 0.0], [0.0, 2.0, np.nan]]), name="ab")
    back = cio.from_excel_mdm(cio.to_excel_mdm(s, tmp_path / "m.xlsx"))
    r = back.relation("ab")
    assert r.mask is not None
    assert np.array_equal(r.mask.toarray(), s.relation("ab").mask.toarray())
    assert np.allclose(r.matrix.toarray(), [[1, 0, 0], [0, 2, 0]])
