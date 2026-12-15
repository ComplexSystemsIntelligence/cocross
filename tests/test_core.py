"""Core tests: schema, estimator, crossing counts and measures."""

from __future__ import annotations

import numpy as np
import pytest
import scipy.sparse as sp
from sklearn.base import clone

from cocross import CoCross, Schema, crossing_ratio, crossings, expected_crossings
from cocross.metrics import (
    anchor_cost,
    anti_robinson_events,
    bandwidth,
    crossings_bruteforce,
    grouping_efficacy,
    kendall_distance,
    morans_i,
    msr,
    q_measure,
    stability,
    total_objective,
    weighted_inversions,
)
from cocross.order import coarsen, expand_orders, spectral_orders


def planted(n1: int, n2: int, k: int, rng: np.random.Generator, p_in: float = 0.7, p_out: float = 0.03):
    a = np.arange(n1) * k // n1
    b = np.arange(n2) * k // n2
    p = np.where(a[:, None] == b[None, :], p_in, p_out)
    return (rng.random(p.shape) < p).astype(float)


# --------------------------------------------------------------------------- crossings
@pytest.mark.parametrize("signed", [False, True])
@pytest.mark.parametrize("weighted", [False, True])
def test_crossings_match_bruteforce(signed: bool, weighted: bool) -> None:
    rng = np.random.default_rng(0)
    for _ in range(60):
        n1, n2 = rng.integers(1, 9, 2)
        m = rng.integers(-3, 4, (n1, n2)).astype(float) * rng.random((n1, n2)).round(1)
        ro, co = rng.permutation(n1), rng.permutation(n2)
        fast = crossings(m, ro, co, signed=signed, weighted=weighted)
        slow = crossings_bruteforce(m, ro, co, signed=signed, weighted=weighted)
        assert fast == pytest.approx(slow, abs=1e-9)


def test_crossings_integer_weights_exact() -> None:
    rng = np.random.default_rng(1)
    m = rng.integers(0, 5, (40, 30)).astype(float)
    ro, co = rng.permutation(40), rng.permutation(30)
    assert crossings(m, ro, co) == crossings_bruteforce(m, ro, co)


def test_weighted_inversions() -> None:
    assert weighted_inversions(np.array([2, 0, 1])) == 2.0
    assert weighted_inversions(np.array([3, 2, 1, 0])) == 6.0
    assert weighted_inversions(np.array([1, 0]), np.array([2.0, 3.0])) == 6.0
    assert weighted_inversions(np.array([5])) == 0.0


def test_crossings_fast_on_1e5_links() -> None:
    import time

    rng = np.random.default_rng(2)
    m = sp.random(5000, 5000, density=0.004, random_state=3, format="csr")
    assert m.nnz == 100000
    ro, co = rng.permutation(5000), rng.permutation(5000)
    t = time.perf_counter()
    crossings(m, ro, co)
    assert time.perf_counter() - t < 1.0


def test_expected_crossings_matches_random_mean() -> None:
    rng = np.random.default_rng(4)
    m = rng.integers(0, 3, (6, 5)).astype(float)
    vals = [crossings(m, rng.permutation(6), rng.permutation(5)) for _ in range(3000)]
    assert np.mean(vals) == pytest.approx(expected_crossings(m), rel=0.05)


def test_signed_mirror_identity() -> None:
    rng = np.random.default_rng(5)
    m = rng.random((6, 7)) * (rng.random((6, 7)) < 0.5)
    ro, co = rng.permutation(6), rng.permutation(7)
    assert crossings(-m, ro, co, signed=True) == pytest.approx(crossings(m, ro, co[::-1]))


# --------------------------------------------------------------------------- measures
def test_measures_basic() -> None:
    blocks = np.kron(np.eye(3), np.ones((3, 3)))
    rng = np.random.default_rng(6)
    p = rng.permutation(9)
    assert q_measure(blocks) > 0.6
    assert q_measure(blocks) > q_measure(blocks, p, p)
    labels = np.repeat(np.arange(3), 3)
    assert grouping_efficacy(blocks, labels, labels) == 1.0
    noisy = blocks.copy()
    noisy[0, 8] = 1
    noisy[1, 1] = 0
    assert grouping_efficacy(noisy, labels, labels) == pytest.approx((27 - 1) / (27 + 1))
    assert morans_i(blocks) > morans_i(blocks, p, p)
    assert msr(np.add.outer(np.arange(3.0), np.arange(4.0))) == pytest.approx(0.0)
    assert msr(np.eye(3)) > 0
    assert bandwidth(np.eye(4) + np.eye(4, k=2)) == 2.0
    assert bandwidth(np.eye(4) + np.eye(4, k=1), kind="mean") == 1.0
    robinson = np.array([[3, 2, 1], [2, 3, 2], [1, 2, 3]])
    assert anti_robinson_events(robinson) == 0
    assert anti_robinson_events(robinson, np.array([0, 2, 1])) > 0


def test_kendall_and_stability() -> None:
    a = np.arange(5)
    assert kendall_distance(a, a) == 0.0
    assert kendall_distance(a, a[::-1]) == 1.0
    assert kendall_distance(a, a[::-1], undirected=True) == 0.0
    assert kendall_distance(np.array([0, 1, 2]), np.array([1, 0, 2])) == pytest.approx(1 / 3)
    assert stability([a, a, a]) == 1.0
    out = stability([{"x": a}, {"x": a[::-1]}])
    assert out == {"x": 0.0}


# --------------------------------------------------------------------------- schema
def test_schema_kinds_and_roles() -> None:
    s = Schema()
    s.add_relation("a", "b", np.eye(3))
    assert s.kind() == "pair"
    s.add_relation("a", "c", np.eye(3))
    assert s.kind() == "star"
    s.add_relation("b", "c", np.eye(3))
    assert s.kind() == "cycle"
    with pytest.raises(ValueError):
        s.add_relation("a", "d", np.eye(3), role="bogus")
    r = s.add_relation("a", "e", np.eye(3), role="supplementary")
    assert r.strength == 0.0


# --------------------------------------------------------------------------- estimator
def test_planted_star_recovery() -> None:
    rng = np.random.default_rng(7)
    s = Schema()
    truth = {}
    for nm, n in (("b", 30), ("c", 24), ("d", 18)):
        m = planted(40, n, 4, rng)
        pr, pc = rng.permutation(40) if not truth else truth["perm_a"], rng.permutation(n)
        truth.setdefault("perm_a", pr)
        s.add_relation("a", nm, m[truth["perm_a"]][:, pc])
        truth[nm] = np.argsort(pc)
    model = CoCross(random_state=0).fit(s)
    truth_orders = {"a": np.argsort(truth["perm_a"]), **{k: truth[k] for k in "bcd"}}
    rand = {nm: rng.permutation(st.n) for nm, st in s.sets.items()}
    obj_truth = total_objective(s, truth_orders)
    assert model.objective_ < 0.5 * total_objective(s, rand)
    assert model.objective_ <= 1.15 * obj_truth
    assert all(v < 0.3 for v in model.crossing_ratios_.values())


def test_sklearn_api_and_attributes() -> None:
    m = CoCross(n_init=2, multilevel=50, refine="adjacent", random_state=1)
    c = clone(m)
    assert c.get_params()["multilevel"] == 50
    s = Schema()
    s.add_relation("a", "b", np.eye(4))
    assert m.fit(s) is m
    for attr in (
        "orders_",
        "positions_",
        "crossings_",
        "crossing_ratios_",
        "objective_",
        "history_",
        "n_iter_",
    ):
        assert hasattr(m, attr)
    assert m.reordered("a-b").shape == (4, 4)
    assert len(m.labels("a")) == 4
    assert "objective" in m.summary()
    with pytest.raises(ValueError):
        CoCross(method="nope").fit(s)
    with pytest.raises(TypeError):
        CoCross().fit(np.eye(3))


@pytest.mark.parametrize("shape", [(1, 1), (1, 3), (2, 2), (3, 1)])
@pytest.mark.parametrize("refine", [None, "adjacent", "sifting"])
def test_tiny_sets(shape: tuple[int, int], refine: str | None) -> None:
    s = Schema()
    s.add_relation("a", "b", np.ones(shape))
    for method in ("barycenter", "median"):
        m = CoCross(method=method, refine=refine, random_state=0).fit(s)
        assert sorted(m.orders_["a"]) == list(range(shape[0]))
        assert sorted(m.orders_["b"]) == list(range(shape[1]))


def test_zero_rows_empty_relation_disconnected() -> None:
    s = Schema()
    m = np.zeros((5, 4))
    m[0, 1] = m[3, 2] = 1
    s.add_relation("a", "b", m)
    s.add_relation("a", "c", np.zeros((5, 3)))
    s.add_relation("x", "y", np.kron(np.eye(2), np.ones((2, 2))))
    model = CoCross(random_state=0, refine="sifting").fit(s)
    assert model.crossings_["a-b"] == 0.0
    assert model.crossings_["a-c"] == 0.0
    assert model.crossings_["x-y"] == pytest.approx(2.0)  # two K2,2 blocks, one crossing each
    for nm, st in s.sets.items():
        assert sorted(model.orders_[nm]) == list(range(st.n))


def test_spectral_keeps_components_together() -> None:
    s = Schema()
    s.add_relation("a", "b", np.kron(np.eye(3), np.ones((4, 4))))
    o = spectral_orders(s)
    comp = (np.arange(12) // 4)[o["a"]]
    assert np.all(np.diff(comp) != 0) == False  # noqa: E712 - runs exist
    assert len(np.flatnonzero(np.diff(comp))) == 2


def test_one_mode_dsm() -> None:
    rng = np.random.default_rng(8)
    d = planted(30, 30, 3, rng, 0.8, 0.02)
    p = rng.permutation(30)
    s = Schema()
    s.add_relation("x", "x", d[p][:, p])
    m = CoCross(random_state=0, refine="sifting").fit(s)
    truth = np.argsort(p)
    assert m.crossing_ratios_["x-x"] <= 1.2 * crossing_ratio(d[p][:, p], truth, truth) + 0.02
    assert m.crossing_ratios_["x-x"] < 0.4


def test_signed_relation_fit() -> None:
    rng = np.random.default_rng(9)
    m = planted(20, 20, 2, rng, 0.8, 0.05)
    s1, s2 = Schema(), Schema()
    s1.add_relation("a", "b", m)
    s2.add_relation("a", "b", -m)
    r1 = CoCross(random_state=0).fit(s1).crossing_ratios_["a-b"]
    r2 = CoCross(random_state=0).fit(s2).crossing_ratios_["a-b"]
    assert s2.relations[0].signed
    assert r2 == pytest.approx(r1, abs=0.05)


def test_anchors_fixed_and_soft() -> None:
    s = Schema()
    s.add_relation("a", "b", np.eye(5))
    s.anchor("b", order=[4, 3, 2, 1, 0], fixed=True)
    m = CoCross(random_state=0, refine="sifting").fit(s)
    assert m.orders_["b"].tolist() == [4, 3, 2, 1, 0]
    assert m.orders_["a"].tolist() == [4, 3, 2, 1, 0]
    s.anchors.clear()
    s.anchor("b", target=[5, 4, 3, 2, 1], strength=3.0)
    m = CoCross(random_state=0, n_init=1).fit(s)
    assert m.orders_["b"].tolist() == [4, 3, 2, 1, 0]
    assert anchor_cost(s, m.orders_) == 0.0
    assert anchor_cost(s, {"a": np.arange(5), "b": np.arange(5)}) == pytest.approx(6.0)


def test_supplementary_placed_after_fit() -> None:
    rng = np.random.default_rng(10)
    s = Schema()
    m = planted(20, 15, 3, rng, 0.9, 0.0)
    s.add_relation("a", "b", m)
    s.add_relation("a", "c", m[:, :10] @ np.eye(10), role="supplementary")
    model = CoCross(random_state=0).fit(s)
    assert "a-c" in model.crossings_
    best = crossing_ratio(m[:, :10], np.arange(20), np.arange(10))
    assert model.crossing_ratios_["a-c"] <= best + 0.05
    assert total_objective(s, model.orders_) == pytest.approx(model.objective_)


def test_multilevel_matches_plain_quality() -> None:
    rng = np.random.default_rng(11)
    m = planted(400, 300, 5, rng, 0.2, 0.005)
    p1, p2 = rng.permutation(400), rng.permutation(300)
    s = Schema()
    s.add_relation("a", "b", m[p1][:, p2])
    plain = CoCross(n_init=2, random_state=0).fit(s)
    multi = CoCross(n_init=2, multilevel=100, random_state=0).fit(s)
    assert multi.objective_ <= 1.1 * plain.objective_ + 0.02
    coarse, groups = coarsen(s, plain.orders_, max_size=100)
    assert coarse.sets["a"].n == 100 and coarse.sets["b"].n == 100
    assert coarse.relations[0].matrix.sum() == pytest.approx(s.relations[0].matrix.sum())
    back = expand_orders(
        coarse_orders={k: np.arange(v.n) for k, v in coarse.sets.items()},
        groups=groups,
        fine_orders=plain.orders_,
    )
    assert np.array_equal(back["a"], plain.orders_["a"])


def test_cycle_schema_converges() -> None:
    rng = np.random.default_rng(12)
    k = 3
    sizes = {"a": 24, "b": 18, "c": 15}
    perms = {nm: rng.permutation(n) for nm, n in sizes.items()}
    s = Schema()
    for x, y in (("a", "b"), ("b", "c"), ("c", "a")):
        m = planted(sizes[x], sizes[y], k, rng, 0.8, 0.03)
        s.add_relation(x, y, m[perms[x]][:, perms[y]])
    assert s.kind() == "cycle"
    model = CoCross(random_state=0).fit(s)
    truth = {nm: np.argsort(p) for nm, p in perms.items()}
    assert model.objective_ <= model.history_[0] + 1e-12
    assert model.objective_ <= 1.15 * total_objective(s, truth)
    assert np.isfinite(model.history_).all()


def test_median_update_matches_reference() -> None:
    from cocross._orders import rank_sort, scaled_positions
    from cocross.order import median_update, relation_scale

    rng = np.random.default_rng(13)
    s = Schema()
    s.add_relation("a", "b", rng.random((12, 9)) * (rng.random((12, 9)) < 0.4))
    s.add_relation("c", "a", -rng.random((7, 12)) * (rng.random((7, 12)) < 0.4), signed=True)
    orders = {nm: rng.permutation(st.n) for nm, st in s.sets.items()}
    x = {k: scaled_positions(v) for k, v in orders.items()}
    med = x["a"].copy()
    for i in range(12):
        vals, wts = [], []
        for rel, side in s.incident("a"):
            lam = rel.strength * relation_scale(rel, s)
            mm = rel.matrix.toarray() if side == "row" else rel.matrix.toarray().T
            other = x[rel.target] if side == "row" else x[rel.source]
            for j in np.flatnonzero(mm[i]):
                w = mm[i, j]
                vals.append(other[j] if w >= 0 else 1.0 - other[j])
                wts.append(lam * abs(w))
        if vals:
            o = np.argsort(vals)
            cw = np.cumsum(np.asarray(wts)[o])
            med[i] = np.asarray(vals)[o][np.searchsorted(cw, 0.5 * cw[-1])]
    assert np.array_equal(median_update(s, "a", orders), rank_sort(med, x["a"]))


def test_plain_list_and_dataframe_inputs() -> None:
    import pandas as pd

    s = Schema()
    r = s.add_relation("a", "b", [[1, 0], [0, 1]])
    assert r.matrix.shape == (2, 2)
    assert s.sets["a"].labels == ["a[0]", "a[1]"]
    s.add_relation("c", "d", ((1, 0, 2),))
    assert s.sets["d"].n == 3
    df = pd.DataFrame([[1, 0], [0, 1]], index=["x", "y"], columns=["u", "v"])
    s.add_relation("e", "f", df)
    assert s.sets["e"].labels == ["x", "y"] and s.sets["f"].labels == ["u", "v"]
    s.add_relation("g", "h", sp.csr_matrix(np.eye(2)))
    assert s.sets["g"].n == 2
