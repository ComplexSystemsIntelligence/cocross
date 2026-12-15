"""Tests of the generators and flagship instances in cocross.datasets."""

from __future__ import annotations

import numpy as np
import pytest

from cocross import CoCross, Schema
from cocross import datasets as ds
from cocross.metrics import total_objective

GENERATORS = [
    ds.make_star,
    ds.make_chain,
    ds.make_cycle,
    ds.make_dsm,
    ds.make_signed,
    ds.make_overlapping,
    ds.make_cell_formation,
    ds.tool_assignment,
    ds.traceability_qfd,
    ds.university_ranking,
    ds.flavour_network_synthetic,
]


def _same(a: Schema, b: Schema) -> bool:
    if list(a.sets) != list(b.sets):
        return False
    for ra, rb in zip(a.relations, b.relations):
        if ra.name != rb.name or (ra.matrix != rb.matrix).nnz:
            return False
    return all(a.sets[k].labels == b.sets[k].labels for k in a.sets)


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda f: f.__name__)
def test_valid_and_deterministic(gen):
    s1, t1 = gen(random_state=3)
    s2, _ = gen(random_state=3)
    assert isinstance(s1, Schema)
    assert _same(s1, s2)
    for name, order in t1["orders"].items():
        assert sorted(order.tolist()) == list(range(s1.sets[name].n))
    for name, lab in t1["labels"].items():
        assert len(lab) == s1.sets[name].n
    for r in s1.relations:
        assert r.matrix.shape == (s1.sets[r.source].n, s1.sets[r.target].n)
    assert "params" in t1


@pytest.mark.parametrize("gen", [ds.make_star, ds.make_chain, ds.make_cycle], ids=lambda f: f.__name__)
def test_planted_blocks_are_contiguous_and_better_than_random(gen):
    s, truth = gen(random_state=0, noise=0.0)
    for name, order in truth["orders"].items():
        assert ds.block_contiguity(order, truth["labels"][name]) == 1.0
    rng = np.random.default_rng(0)
    rand = {k: rng.permutation(v.n) for k, v in s.sets.items()}
    assert total_objective(s, truth["orders"]) < total_objective(s, rand)


def test_shuffle_false_gives_identity_orders():
    s, truth = ds.make_chain(shuffle=False, random_state=0)
    for name, order in truth["orders"].items():
        assert np.array_equal(order, np.arange(s.sets[name].n))


@pytest.mark.parametrize("weights", ["binary", "counts", "lognormal"])
def test_weight_types(weights):
    s, _ = ds.make_star(30, (10, 12), weights=weights, random_state=1)
    data = s.relations[0].matrix.data
    assert (data > 0).all()
    if weights == "binary":
        assert set(np.unique(data)) == {1.0}
    elif weights == "counts":
        assert np.allclose(data, np.round(data))
    else:
        assert len(np.unique(data)) > 10


def test_bad_arguments():
    with pytest.raises(ValueError):
        ds.make_star(weights="gaussian")
    with pytest.raises(ValueError):
        ds.make_chain((5,))
    with pytest.raises(ValueError):
        ds.make_star(3, (2,), n_blocks=4)


def test_cycle_twist_and_kind():
    s, truth = ds.make_cycle(twist=True, random_state=0)
    assert s.kind() == "cycle" and truth["frustrated"]


def test_dsm_buses_and_symmetry():
    s, truth = ds.make_dsm(30, 3, buses=2, random_state=0)
    m = s.relations[0].matrix.toarray()
    assert np.allclose(m, m.T) and np.all(np.diag(m) == 0)
    assert len(truth["buses"]) == 2
    deg = (m > 0).sum(axis=1)
    assert deg[truth["buses"]].min() > np.median(deg)


def test_signed_one_mode_and_mirror():
    s, truth = ds.make_signed(30, one_mode=True, random_state=0)
    r = s.relations[0]
    assert r.one_mode and r.signed and truth["n_negative"] > 0
    s2, t2 = ds.make_signed(30, 20, noise=0.0, random_state=0)
    m = s2.relations[0].matrix.toarray()
    za, zb = t2["labels"]["row"], t2["labels"]["col"]
    k = t2["n_blocks"]
    neg = np.argwhere(m < 0)
    assert all(zb[j] == k - 1 - za[i] for i, j in neg)


def test_temporal_drift():
    schemas, truth = ds.make_temporal(4, 40, 20, 4, drift=0.2, random_state=0)
    assert len(schemas) == 4 and len(truth["moved"]) == 3
    assert all(len(m) == 8 for m in truth["moved"])
    assert all(s.sets["unit"].labels == schemas[0].sets["unit"].labels for s in schemas)
    changed = (truth["labels"][0]["unit"] != truth["labels"][-1]["unit"]).sum()
    assert 0 < changed <= 24


def test_overlapping_blocks():
    s, truth = ds.make_overlapping(40, 30, 3, overlap=0.3, random_state=0)
    mr = truth["membership"]["row"]
    assert (mr.sum(axis=1) >= 1).all() and (mr.sum(axis=1) == 2).any()
    assert len(truth["blocks"]) == 3


def test_cell_formation_efficacy():
    s, truth = ds.make_cell_formation(12, 20, 3, voids=0.0, exceptional=0.0, random_state=0)
    assert truth["grouping_efficacy"] == pytest.approx(1.0)
    assert truth["exceptional"] == []


def test_tool_assignment_shape_and_capacity():
    s, truth = ds.tool_assignment(random_state=0)
    uses = s.relation("uses")
    assert uses.matrix.shape == (60, 120) and uses.meta["capacity"] == 40
    assert s.sets["product"].weights is not None and (s.sets["product"].weights > 0).all()
    kind = truth["tool_kind"]
    users = np.asarray((uses.matrix > 0).sum(axis=0)).ravel()
    assert users[kind == "common"].mean() > users[kind == "kit"].mean() > users[kind == "special"].mean()
    # one family fits a magazine, the whole range does not
    assert max(truth["family_tools"]) <= truth["magazine"] < 120
    fits = s.relation("fits").matrix.toarray()
    assert fits[kind == "common"].all()


def test_traceability_defects():
    s, truth = ds.traceability_qfd(random_state=1)
    roof = s.relation("roof")
    assert roof.one_mode and roof.signed and roof.role == "context"
    ver = s.relation("verification").matrix.toarray()
    comps = s.sets["component"].labels
    tests = s.sets["test"].labels
    assert ver[comps.index("K15 Frame lock")].sum() == 0
    assert ver[:, tests.index("T15 Kickstand load test")].sum() == 0
    assert s.sets["requirement"].weights.max() == 5


def test_university_ranking_tables():
    s, truth = ds.university_ranking(40, 3, random_state=0)
    assert len(truth["schemas"]) == 3 and len(truth["periods"]) == 3
    perf = truth["performance"][truth["periods"][-1]]
    assert perf.shape == (40, 9)
    assert np.allclose(truth["stakeholder_weights"].sum(axis=1), 1.0)
    assert s.relation("stakeholder weights").role == "supplementary"
    assert len(truth["by_field"]) == 5


def test_flavour_network():
    s, truth = ds.flavour_network_synthetic(random_state=0)
    assert set(s.sets) == {"recipe", "ingredient", "compound"}
    assert "vanillin" in s.sets["compound"].labels


def test_fit_recovers_signed_blocks():
    s, truth = ds.make_signed(30, 24, 3, noise=0.0, random_state=0)
    m = CoCross(random_state=0, n_init=2).fit(s)
    for name in ("row", "col"):
        assert ds.block_contiguity(m.orders_[name], truth["labels"][name]) > 0.6


def test_order_agreement():
    o = np.arange(10)
    assert ds.order_agreement(o[::-1], o) == pytest.approx(1.0)
    assert ds.order_agreement(np.random.default_rng(0).permutation(10), o) < 1.0


def test_ocel_log_reads_into_a_schema():
    from cocross.io import from_ocel

    log, truth = ds.make_ocel_log(n_customers=6, n_orders=15, random_state=0)
    log2, _ = ds.make_ocel_log(n_customers=6, n_orders=15, random_state=0)
    assert log == log2
    assert len(truth["variant"]) == 15 and set(truth["variant"].values()) <= {
        "standard",
        "express",
        "problem",
    }
    s = from_ocel(log)
    assert set(s.sets) == {"customer", "order", "item", "package", "activity"}
    co = s.relation("customer-order").matrix.toarray()
    assert (co.sum(axis=0) >= 1).all()  # every order has its customer
    times = [e["time"] for e in log["events"]]
    assert times == sorted(times)
