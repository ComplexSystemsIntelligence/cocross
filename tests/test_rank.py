import itertools

import numpy as np
import pytest
import scipy.sparse as sp

from cocross import CoCross, Schema, crossings
from cocross.cells import segment
from cocross.rank import (
    consensus,
    crossing_matrix,
    kemeny_exact,
    kemeny_refine,
    kendall_tau_distance,
    leagues,
    linear_ordering_cost,
    oriented,
    rank_intervals,
    serialrank,
    srd,
)


def test_kendall_distance_equals_crossings_of_matching():
    rng = np.random.default_rng(0)
    for _ in range(10):
        n = int(rng.integers(2, 30))
        a, b = rng.permutation(n), rng.permutation(n)
        assert kendall_tau_distance(a, b) == pytest.approx(crossings(sp.eye(n), a, b))
    assert kendall_tau_distance([0, 1, 2], [2, 1, 0]) == 3
    assert kendall_tau_distance([0, 1, 2], [2, 1, 0], normalized=True) == 1.0
    with pytest.raises(ValueError):
        kendall_tau_distance([0, 1], [0, 1, 2])


def test_oriented():
    assert oriented([0, 1, 2], reference=[1.0, 2.0, 3.0]).tolist() == [2, 1, 0]
    assert oriented([2, 1, 0], reference=[1.0, 2.0, 3.0]).tolist() == [2, 1, 0]
    assert oriented([0, 1, 2], reference=[1.0, 2.0, 3.0], descending=False).tolist() == [0, 1, 2]
    assert oriented([2, 0, 1], reference_order=[1, 0, 2]).tolist() == [1, 0, 2]
    with pytest.raises(ValueError):
        oriented([0, 1, 2])


def test_crossing_matrix_is_linear_ordering_form():
    rng = np.random.default_rng(1)
    w = rng.random((6, 5)) * (rng.random((6, 5)) < 0.6)
    fixed = rng.permutation(5)
    c = crossing_matrix(w, fixed)
    for _ in range(6):
        o = rng.permutation(6)
        assert linear_ordering_cost(o, c) == pytest.approx(crossings(w, o, fixed))


def test_kemeny_exact_and_refine():
    rng = np.random.default_rng(2)
    c = rng.random((7, 7))
    best = min(linear_ordering_cost(p, c) for p in itertools.permutations(range(7)))
    assert linear_ordering_cost(kemeny_exact(c), c) == pytest.approx(best)
    ref = kemeny_refine(rng.permutation(7), c)
    assert linear_ordering_cost(ref, c) >= best - 1e-12
    assert sorted(ref.tolist()) == list(range(7))
    with pytest.raises(ValueError):
        kemeny_exact(np.zeros((20, 20)))


def test_consensus():
    orders = [[0, 1, 2, 3], [0, 2, 1, 3], [0, 1, 2, 3]]
    assert consensus(orders).tolist() == [0, 1, 2, 3]
    assert consensus(orders, method="borda").tolist() == [0, 1, 2, 3]
    # weights can overturn the majority
    assert consensus(orders, weights=[1, 5, 1]).tolist() == [0, 2, 1, 3]
    rng = np.random.default_rng(3)
    base = rng.permutation(15)
    noisy = []
    for _ in range(5):
        o = base.copy()
        i = int(rng.integers(0, 14))
        o[i], o[i + 1] = o[i + 1], o[i]
        noisy.append(o)
    cons = consensus(noisy)
    assert kendall_tau_distance(cons, base) <= 2
    with pytest.raises(ValueError):
        consensus(orders, method="other")


def test_serialrank_recovers_ranking_with_missing():
    rng = np.random.default_rng(4)
    n = 12
    true = rng.permutation(n)
    pos = np.argsort(true)
    c = np.sign(pos[None, :] - pos[:, None]).astype(float)
    order = serialrank(c)
    assert order.tolist() == true.tolist()
    # a few missing comparisons
    miss = np.triu(rng.random((n, n)) < 0.15, 1)
    c2 = c.copy()
    c2[miss] = np.nan
    c2[miss.T] = np.nan
    assert kendall_tau_distance(serialrank(c2), true) <= 3
    # AHP reciprocal matrix
    w = np.array([0.5, 0.3, 0.2])
    a = w[:, None] / w[None, :]
    o, f = serialrank(a, return_scores=True)
    assert o.tolist() == [0, 1, 2] and len(f) == 3


def test_srd():
    x = np.column_stack([np.arange(6), np.arange(6)[::-1], np.arange(6)])
    res = srd(x, reference=np.arange(6))
    assert res.loc["m0", "srd"] == 0
    assert res.loc["m1", "srd_normalized"] == pytest.approx(100.0)
    # odd n and ties: average ranks
    y = np.array([[1.0], [1.0], [2.0]])
    r = srd(y, reference=[1.0, 2.0, 3.0])
    assert r["srd"].iloc[0] == pytest.approx(1.0)
    # orders as input
    ro = srd([[0, 1, 2, 3], [3, 2, 1, 0]], reference=[0, 1, 2, 3])
    assert set(ro.index) == {"m0", "m1"}


def _blocks(seed=0):
    rng = np.random.default_rng(seed)
    m = np.kron(np.eye(3), np.ones((4, 3)))
    m = np.where(rng.random(m.shape) < 0.03, 1 - m, m)
    s = Schema()
    s.add_relation("u", "v", m[rng.permutation(12)][:, rng.permutation(9)])
    return s


def test_rank_intervals_and_leagues():
    s = _blocks()
    df = rank_intervals(s, "u", n_boot=4, random_state=0, max_iter=10)
    assert list(df.columns) == ["element", "label", "rank", "median", "lower", "upper", "mean", "width"]
    assert len(df) == 12 and (df["upper"] >= df["lower"]).all()
    assert 0.0 <= df.attrs["stability"] <= 1.0
    df2 = rank_intervals(s, "u", n_boot=3, noise="bootstrap", random_state=1, max_iter=10,
                         reference=np.arange(12.0))
    assert df2["rank"].tolist() == list(range(1, 13))
    m = CoCross(random_state=0).fit(s)
    cells = segment(m, on="u", n_cells=3)
    lg = leagues(cells, m)
    assert lg["league"].max() == 3 and lg["league"].iloc[0] == 1
    assert lg.groupby("league")["rank_in_league"].min().eq(1).all()
    lg2 = leagues(cells, reference=np.arange(12.0))
    assert lg2["element"].tolist() == oriented(cells.order, reference=np.arange(12.0)).tolist()
    assert lg2["rank"].tolist() == list(range(1, 13))


def test_srd_random_validation():
    from cocross.rank import srd_random

    rnd = srd_random(8, 2000, random_state=0)
    assert rnd.shape == (2000,) and 0 <= rnd.min() and rnd.max() <= 100
    x = np.column_stack([np.arange(8.0), np.arange(8.0)[::-1]])
    res = srd(x, reference=np.arange(8.0), n_random=500, random_state=1)
    assert res.loc["m0", "p_random"] < 0.01 and res.loc["m1", "p_random"] == pytest.approx(1.0)
