import itertools

import numpy as np
import pandas as pd
import pytest

from cocross import CoCross, Schema
from cocross.mcdm import (
    ahp_global_priorities,
    ahp_priorities,
    ahp_tree,
    anp_limit_priorities,
    anp_supermatrix,
    conflict_index,
    conflict_matrix,
    decision_chain,
    dematel,
    preference_matrix,
    promethee_flows,
    promethee_vs_crossing,
    qfd_houses,
    qfd_propagate,
    trade_off_pairs,
)
from cocross.rank import linear_ordering_cost


def _problem(seed=0, n=8, m=5):
    rng = np.random.default_rng(seed)
    return rng.random((n, m)), rng.random(m)


def test_promethee_flows_basic():
    f = promethee_flows([[3, 1], [2, 2], [1, 3]])
    assert np.allclose(f["phi"], 0.0)
    f = promethee_flows([[3, 3], [2, 2], [1, 1]])
    assert f["rank"].tolist() == [1, 2, 3]
    assert np.allclose(f["phi_plus"] - f["phi_minus"], f["phi"])
    # cost criterion reverses
    g = promethee_flows([[3, 3], [2, 2], [1, 1]], maximise=[False, False])
    assert g["rank"].tolist() == [3, 2, 1]
    lin = promethee_flows([[0.0], [0.5], [1.0]], preference="linear", q=0.0, p=1.0)
    assert lin["phi"].iloc[2] > lin["phi"].iloc[1] > lin["phi"].iloc[0]
    with pytest.raises(ValueError):
        preference_matrix([[1.0], [2.0]], preference="linear", q=1.0, p=0.5)


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_net_flow_is_row_sum_heuristic_of_lop(seed):
    perf, w = _problem(seed)
    flows = promethee_flows(perf, w)["phi"].to_numpy()
    cmp = promethee_vs_crossing(perf, w)
    n = len(perf)
    # net flow = minus the row sums of the net preference matrix / (n - 1)
    assert np.allclose(flows, -cmp.net_preference.sum(axis=1) / (n - 1))
    # so sorting by row sums (ascending) is the PROMETHEE II order
    assert np.array_equal(np.argsort(cmp.net_preference.sum(axis=1), kind="stable"),
                          np.argsort(-flows, kind="stable"))
    # c_ij is the weight of criteria preferring j over i
    i, j = 0, 1
    wn = w / w.sum()
    assert cmp.cost[i, j] == pytest.approx(wn[perf[j] > perf[i]].sum())
    # the crossing order is optimal for the LOP (brute force)
    best = min(linear_ordering_cost(p, cmp.cost) for p in itertools.permutations(range(n)))
    assert cmp.crossing_cost == pytest.approx(best)
    assert cmp.crossing_cost <= cmp.net_flow_cost + 1e-12
    assert cmp.exact
    tab = cmp.table()
    assert sorted(tab["crossing_rank"]) == list(range(1, n + 1))


def test_promethee_vs_crossing_large_uses_local_search():
    perf, w = _problem(5, n=14, m=4)
    cmp = promethee_vs_crossing(perf, w, exact_max_n=8)
    assert not cmp.exact
    assert cmp.crossing_cost <= cmp.net_flow_cost + 1e-12


def test_conflict_matrix_counts_discordant_pairs():
    perf, _ = _problem(6, n=7, m=4)
    cm = conflict_matrix(perf)
    n = len(perf)
    for k, ll in [(0, 1), (2, 3), (1, 3)]:
        disc = sum(
            (perf[a, k] - perf[b, k]) * (perf[a, ll] - perf[b, ll]) < 0
            for a in range(n) for b in range(a + 1, n)
        )
        assert cm.iloc[k, ll] == disc
    assert np.allclose(cm.to_numpy(), cm.to_numpy().T)
    assert np.allclose(np.diag(cm), 0)
    # crossings of the two axes in a parallel-coordinates drawing
    from cocross import crossings

    order_k = np.argsort(perf[:, 0])
    order_l = np.argsort(perf[:, 1])
    assert crossings(np.eye(n), order_k, order_l) == pytest.approx(cm.iloc[0, 1])
    nm = conflict_matrix(perf, normalized=True)
    assert nm.to_numpy().max() <= 1.0


def test_conflict_index_range():
    a = np.arange(8.0)
    assert conflict_index(np.column_stack([a, a, 2 * a])) == pytest.approx(0.0)
    assert conflict_index(np.column_stack([a, -a])) == pytest.approx(2.0)
    rng = np.random.default_rng(7)
    vals = [conflict_index(rng.random((30, 4))) for _ in range(5)]
    assert 0.7 < np.mean(vals) < 1.3
    # cost criterion turns the opposite pair into agreement
    assert conflict_index(np.column_stack([a, -a]), maximise=[True, False]) == pytest.approx(0.0)


def test_trade_off_pairs():
    perf = pd.DataFrame([[1, 0], [0, 1], [1, 1]], index=["x", "y", "z"], columns=["c1", "c2"])
    tp = trade_off_pairs(perf, top=None)
    assert len(tp) == 1
    assert (tp.loc[0, "a"], tp.loc[0, "b"]) == ("x", "y")
    assert tp.loc[0, "strength"] == pytest.approx(0.5)


def test_builders():
    rng = np.random.default_rng(8)
    perf = rng.random((6, 4))
    s = decision_chain(rng.random((3, 4)), perf, maximise=[True, True, False, True])
    assert isinstance(s, Schema)
    assert [r.name for r in s.relations] == ["weights", "performance"]
    assert s.relation("performance").matrix.shape == (4, 6)
    m = CoCross(random_state=0, n_init=2).fit(s)
    assert set(m.orders_) == {"stakeholder", "criterion", "alternative"}

    pr, cr = ahp_priorities([[1, 3, 5], [1 / 3, 1, 2], [1 / 5, 1 / 2, 1]])
    assert pr.sum() == pytest.approx(1.0) and pr.argmax() == 0 and cr < 0.1
    levels = [[[0.5, 0.3, 0.2]], rng.random((3, 4))]
    t = ahp_tree(levels)
    assert list(t.sets) == ["goal", "criterion", "alternative"]
    assert ahp_global_priorities(levels).shape == (4,)
    with pytest.raises(ValueError):
        ahp_tree([[[0.5, 0.5]], rng.random((3, 4))])

    clusters = {"A": 3, "B": ["x", "y"]}
    blocks = {("A", "B"): rng.random((3, 2)), ("B", "A"): rng.random((2, 3)), ("A", "A"): rng.random((3, 3))}
    anp = anp_supermatrix(clusters, blocks, context=[("A", "A")])
    assert anp.relation("A->A").role == "context"
    lim = anp_limit_priorities(clusters, blocks)
    assert lim["A"].sum() == pytest.approx(1.0) and lim["B"].shape == (2,)

    roof = rng.normal(size=(5, 5))
    q = qfd_houses([rng.random((4, 5)), rng.random((5, 6))], roof=roof)
    assert q.relation("roof").signed and q.relation("roof").one_mode
    assert [r.name for r in q.relations] == ["house1", "house2", "roof"]
    imp = qfd_propagate([1, 2, 3, 4], [rng.random((4, 5)), rng.random((5, 6))])
    assert [len(v) for v in imp] == [4, 5, 6]

    d = rng.random((5, 5)) * (1 - np.eye(5))
    ds, tab = dematel(d, threshold="mean")
    assert list(tab.columns) == ["D", "R", "D+R", "D-R", "group"]
    assert tab["D-R"].sum() == pytest.approx(0.0, abs=1e-9)
    assert ds.relations[0].one_mode


def test_axis_order_exact_and_heuristic():
    from cocross.mcdm import axis_order

    rng = np.random.default_rng(9)
    perf = rng.random((10, 6))
    cm = conflict_matrix(perf)
    o, v = axis_order(cm)
    best = min(
        sum(cm.iloc[p[i], p[i + 1]] for i in range(5)) for p in itertools.permutations(range(6))
    )
    assert v == pytest.approx(best) and sorted(o.tolist()) == list(range(6))
    o2, v2 = axis_order(perf)  # a decision matrix is turned into its conflict matrix
    assert v2 == pytest.approx(best)
    o3, v3 = axis_order(cm, exact_max_n=3)  # 2-opt heuristic
    assert v3 >= best - 1e-9 and sorted(o3.tolist()) == list(range(6))
