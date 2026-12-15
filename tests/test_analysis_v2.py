"""Tests of the v2 analysis extensions (agent W4).

cells.cell_metrics, cells.cohesive_order, refine_orders(objective="max", groups=...),
refine.element_crossings, rank.aggregate, rank.compare_aggregations, mcdm.consistency_ratio,
mcdm.ahp_priorities(method=...), mcdm.topsis and the PROMETHEE preference functions.
"""

from __future__ import annotations

import itertools

import networkx as nx
import numpy as np
import pandas as pd
import pytest

import cocross as cx
from cocross import Schema, datasets
from cocross.cells import CohesiveOrder, cell_metrics, cohesive_order, segment
from cocross.mcdm import (
    PREFERENCE_FUNCTIONS,
    RANDOM_INDEX,
    ahp_priorities,
    consistency_ratio,
    preference_matrix,
    promethee_flows,
    topsis,
)
from cocross.metrics import crossings, grouping_efficacy, total_objective
from cocross.rank import (
    AGGREGATION_METHODS,
    aggregate,
    compare_aggregations,
    kendall_tau_distance,
)
from cocross.refine import element_crossings, refine_orders

# ------------------------------------------------------------------ cell metrics
A = np.array([[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]], float)
ROWS, COLS = [0, 0, 1], [0, 0, 1, 1]


def test_cell_metrics_hand_example() -> None:
    r = cell_metrics(A, ROWS, COLS)
    assert r["weighted"] is False
    assert (r["n_cells"], r["links"], r["links_inside"], r["exceptional"], r["voids"]) == (2, 6, 5, 1, 1)
    assert r["grouping_efficacy"] == pytest.approx(5 / 7)
    assert r["weighted_grouping_efficacy"] == pytest.approx(5 / 7)  # binary: both agree
    assert r["grouping_efficiency"] == pytest.approx(0.5 * 5 / 6 + 0.5 * 5 / 6)
    assert r["density"] == pytest.approx(5 / 6)
    assert r["modularity"] == pytest.approx((5 - 18 / 6) / 6)
    assert r["bond_energy"] == pytest.approx(4.0)
    # cell 0 = [[1, 1], [1, 0]] has residues +-1/4, cell 1 = [[1, 1]] none
    assert r["msr"] == pytest.approx(4 * 0.0625 / 6)
    tab = r["cells"]
    assert tab["density"].tolist() == pytest.approx([0.75, 1.0])
    assert tab["voids"].tolist() == [1, 0]
    assert tab["msr"].tolist() == pytest.approx([0.0625, 0.0])


def test_cell_metrics_weighted_hand_example() -> None:
    aw = A.copy()
    aw[0, 0] = 3.0  # W = 8, e = 6, mean link weight 4/3, W_in = 7, W_out = 1
    r = cell_metrics(aw, ROWS, COLS)
    assert r["weighted"] is True
    assert r["weight"] == pytest.approx(8.0) and r["exceptional_weight"] == pytest.approx(1.0)
    assert r["weighted_grouping_efficacy"] == pytest.approx(7 / (8 + 4 / 3))
    assert r["grouping_efficacy"] == pytest.approx(5 / 7)  # the classical one ignores weights
    eta1 = 5.25 / (5.25 + 1)  # 7 / (4/3) effective ones inside, one void
    eta2 = 5 / (5 + 0.75)  # five empty entries outside, 1 / (4/3) effective exceptional
    assert r["grouping_efficiency"] == pytest.approx(0.5 * eta1 + 0.5 * eta2)
    r0 = cell_metrics(aw, ROWS, COLS, weighted=False)
    assert r0["grouping_efficiency"] == pytest.approx(5 / 6)
    assert r0["weighted"] is False


def test_cell_metrics_agrees_with_metrics_and_member_lists() -> None:
    rng = np.random.default_rng(0)
    a = rng.random((12, 15)) * (rng.random((12, 15)) < 0.4)
    rl, cl = rng.integers(-1, 3, 12), rng.integers(0, 3, 15)
    for weighted in (False, True):
        r = cell_metrics(a, rl, cl, weighted=weighted)
        key = "weighted_grouping_efficacy" if weighted else "grouping_efficacy"
        assert r[key] == pytest.approx(grouping_efficacy(a, rl, cl, weighted=weighted))
    members_r = [np.flatnonzero(rl == k) for k in range(3)]
    members_c = [np.flatnonzero(cl == k) for k in range(3)]
    r1, r2 = cell_metrics(a, rl, cl), cell_metrics(a, members_r, members_c)
    for k in ("grouping_efficacy", "grouping_efficiency", "modularity", "msr", "voids"):
        assert r1[k] == pytest.approx(r2[k])
    b = (a > 0).astype(float)
    rb_w, rb_u = cell_metrics(b, rl, cl, weighted=True), cell_metrics(b, rl, cl, weighted=False)
    for k in ("grouping_efficiency", "density", "modularity", "msr", "bond_energy"):
        assert rb_w[k] == pytest.approx(rb_u[k])


def test_cell_metrics_modularity_is_newman_for_one_mode() -> None:
    g = nx.les_miserables_graph()
    nodes = list(g)
    a = nx.to_numpy_array(g, nodelist=nodes, weight="weight")
    comms = nx.community.greedy_modularity_communities(g, weight="weight")
    lab = np.zeros(len(nodes), int)
    for k, c in enumerate(comms):
        lab[[nodes.index(v) for v in c]] = k
    r = cell_metrics(a, lab)  # col_cells default to the row cells
    assert r["modularity"] == pytest.approx(nx.community.modularity(g, comms, weight="weight"))


def test_cell_metrics_perfect_blocks_and_cells_input() -> None:
    m = np.kron(np.eye(3), np.full((2, 3), 2.0))
    r = cell_metrics(m, [0, 0, 1, 1, 2, 2], [0, 0, 0, 1, 1, 1, 2, 2, 2])
    assert r["grouping_efficacy"] == 1.0 and r["grouping_efficiency"] == 1.0
    assert r["msr"] == pytest.approx(0.0) and r["exceptional"] == 0
    s, _ = datasets.make_cell_formation(random_state=1)
    model = cx.CoCross(random_state=0).fit(s)
    seg = segment(model)
    rel = seg.relations[0]
    out = cell_metrics(model, seg)
    assert out["grouping_efficacy"] == pytest.approx(seg.relation_efficacy[rel])
    assert out["voids"] == seg.voids[rel]
    assert cell_metrics(s.relation(rel), seg)["exceptional"] == len(seg.exceptional[rel])
    with pytest.raises(ValueError):
        cell_metrics(np.ones((2, 3)), [0, 1])


# --------------------------------------------------------------- cohesive order
def _contiguity(orders, truth, schema) -> float:
    return float(np.mean([datasets.block_contiguity(orders[nm], np.asarray(truth["labels"][nm]))
                          for nm in schema.sets if nm in truth["labels"]]))


def test_cohesive_order_keeps_dsm_modules_whole() -> None:
    rows = []
    for seed in range(4):
        s, truth = datasets.make_dsm(random_state=seed)
        base = cx.CoCross(random_state=0).fit(s)
        eff = cohesive_order(base)
        mod = cohesive_order(base, objective="modularity")
        rows.append((_contiguity(base.orders_, truth, s), _contiguity(eff.orders_, truth, s),
                     _contiguity(mod.orders_, truth, s), base.objective_, eff.objective_, mod.objective_))
        assert eff.objective_ == pytest.approx(total_objective(s, eff.orders_))
    c0, c_eff, c_mod, o0, o_eff, o_mod = np.mean(rows, axis=0)
    assert c0 < 0.5  # plain crossing minimisation breaks the modules (v1: about 0.45)
    assert c_eff > c0 + 0.15
    assert c_mod > 0.75
    assert o_eff < 1.03 * o0 and o_mod < 1.03 * o0  # at most a small crossing cost


def test_cohesive_order_result_is_model_like() -> None:
    s, truth = datasets.make_dsm(random_state=0)
    res = cohesive_order(s, random_state=0, objective="modularity")
    assert isinstance(res, CohesiveOrder)
    nm = "component"
    assert sorted(res.buses_[nm].tolist()) == sorted(truth["buses"].tolist())
    c = res.cells_[nm]
    # every cell is a run of the returned order
    z = c.labels[nm][res.orders_[nm]]
    assert int(np.sum(z[1:] != z[:-1])) == c.n_cells - 1
    assert np.array_equal(np.asarray(c.order), res.orders_[nm])
    seg = segment(res, on=nm)  # works like a fitted CoCross
    assert seg.n_cells >= 1
    assert res.reordered(s.relations[0].name).shape == (40, 40)
    assert res.labels(nm)[0] == s.sets[nm].labels[res.orders_[nm][0]]
    assert list(res.history_.columns) == ["round", "objective", "score", "n_cells", "n_buses", "accepted"]
    assert res.score_ == pytest.approx(res.history_.loc[res.history_["accepted"], "score"].max())


def test_cohesive_order_two_mode_schemas() -> None:
    s, truth = datasets.make_star(random_state=0, noise=0.1)
    base = cx.CoCross(random_state=0).fit(s)
    res = cohesive_order(base, rounds=3)
    assert _contiguity(res.orders_, truth, s) > _contiguity(base.orders_, truth, s) + 0.2
    assert res.objective_ < 1.03 * base.objective_
    fixed = cohesive_order(base, on="object", n_cells=4, rounds=1, buses=False)
    assert list(fixed.cells_) == ["object"]
    assert fixed.cells_["object"].n_cells <= 4
    assert _contiguity(fixed.orders_, truth, s) >= _contiguity(base.orders_, truth, s)
    with pytest.raises(ValueError):
        cohesive_order(base, objective="msr")
    with pytest.raises(ValueError):
        cohesive_order(base, tolerance=-0.1)
    with pytest.raises(TypeError):
        cohesive_order(np.eye(3))


# ------------------------------------------------------------------- refinement
def test_element_crossings_identities() -> None:
    rng = np.random.default_rng(3)
    a = rng.random((8, 9)) * (rng.random((8, 9)) < 0.5)
    s = Schema()
    s.add_relation("r", "c", a)
    o = {"r": rng.permutation(8), "c": rng.permutation(9)}
    ec = element_crossings(s, o)
    assert ec["r"].sum() == pytest.approx(2 * crossings(a, o["r"], o["c"]))
    assert ec["c"].sum() == pytest.approx(2 * crossings(a, o["r"], o["c"]))
    # brute force for one row: links of row 0 against all links
    pr, pc = np.argsort(o["r"]), np.argsort(o["c"])
    ii, jj = np.nonzero(a)
    tot = 0.0
    for j in np.flatnonzero(a[0]):
        x = (pr[ii] - pr[0]) * (pc[jj] - pc[j]) < 0
        tot += a[0, j] * float(a[ii[x], jj[x]].sum())
    assert ec["r"][0] == pytest.approx(tot)


@pytest.mark.parametrize("seed", [0, 1])
def test_minmax_refinement_lowers_the_worst_element(seed: int) -> None:
    s, _ = datasets.make_star(random_state=seed)
    o = cx.CoCross(random_state=0).fit(s).orders_

    def worst(orders):
        return max(float(v.max()) for v in element_crossings(s, orders, normalized=True).values())

    out = refine_orders(s, o, objective="max")
    assert worst(out) < worst(o) - 1e-9
    assert total_objective(s, out) <= 1.02 * total_objective(s, o) + 1e-12
    strict = refine_orders(s, o, objective="max", tolerance=0.0)
    assert total_objective(s, strict) <= total_objective(s, o) + 1e-12
    assert worst(strict) <= worst(o) + 1e-12
    with pytest.raises(ValueError):
        refine_orders(s, o, objective="median")
    with pytest.raises(ValueError):
        refine_orders(s, o, objective="max", tolerance=-1)


def test_refinement_inside_groups_keeps_runs() -> None:
    s, truth = datasets.make_dsm(buses=0, random_state=1)
    nm = "component"
    o = cx.CoCross(random_state=0).fit(s).orders_
    res = cohesive_order(cx.CoCross(random_state=0).fit(s), objective="modularity", rounds=1)
    lab = res.cells_[nm].labels[nm]
    order = res.orders_[nm]
    for method in ("adjacent", "sifting"):
        out = refine_orders(s, res.orders_, method=method, groups={nm: lab})
        # the same positions hold the same cell
        assert np.array_equal(lab[out[nm]], lab[order])
        assert total_objective(s, out) <= total_objective(s, res.orders_) + 1e-12
    mm = refine_orders(s, res.orders_, objective="max", groups={nm: lab})
    assert np.array_equal(lab[mm[nm]], lab[order])
    # two-mode, pure pairwise path
    s2, _ = datasets.make_cell_formation(random_state=0)
    o2 = cx.CoCross(random_state=0).fit(s2).orders_
    first = next(iter(s2.sets))
    grp = (np.argsort(np.argsort(o2[first])) // 5).astype(int)  # runs of five
    for method in ("adjacent", "sifting"):
        out = refine_orders(s2, o2, method=method, sets=[first], groups={first: grp})
        assert np.array_equal(grp[out[first]], grp[o2[first]])
    assert o is not None


# ---------------------------------------------------------------- aggregation
JUDGES = [[0, 1, 2, 3], [0, 2, 1, 3], [1, 0, 3, 2]]
# three voters A > B > C and two voters B > C > A: Borda elects B, the Condorcet winner is A
CONDORCET = [[0, 1, 2]] * 3 + [[1, 2, 0]] * 2


def test_aggregate_hand_examples() -> None:
    b = aggregate(JUDGES, "borda")
    assert b.order.tolist() == [0, 1, 2, 3]
    assert (3 * b.scores).tolist() == pytest.approx([8, 6, 3, 1])
    assert aggregate(JUDGES, "copeland").scores.tolist() == [3, 1, -1, -3]
    assert aggregate(CONDORCET, "borda").order.tolist() == [1, 0, 2]
    for meth in ("copeland", "median", "mc4", "kemeny"):
        assert aggregate(CONDORCET, meth).order.tolist() == [0, 1, 2], meth
    med = aggregate(CONDORCET, "median")
    assert med.scores.tolist() == [2.0, 1.0, 0.0]
    mc = aggregate(CONDORCET, "mc4")
    assert mc.scores.sum() == pytest.approx(1.0) and (mc.scores > 0).all()
    assert mc.scores[0] > 0.5  # the Condorcet winner holds most of the stationary mass


def test_aggregate_inputs_weights_and_errors() -> None:
    rng = np.random.default_rng(5)
    orders = [rng.permutation(7) for _ in range(5)]
    scores = np.vstack([7 - np.argsort(o) for o in orders]).astype(float)  # higher is better
    for meth in AGGREGATION_METHODS:
        a1, a2 = aggregate(orders, meth), aggregate(scores, meth)
        assert np.array_equal(a1.order, a2.order), meth
        df = pd.DataFrame(scores, index=[f"j{k}" for k in range(5)])
        assert np.array_equal(aggregate(df, meth).order, a1.order)
    w = [2, 1, 1, 1, 1]
    dup = [orders[0]] + orders
    for meth in AGGREGATION_METHODS:
        assert np.array_equal(aggregate(orders, meth, w).order, aggregate(dup, meth).order), meth
    same = [[2, 0, 1, 3]] * 3
    for meth in AGGREGATION_METHODS:
        assert aggregate(same, meth).order.tolist() == [2, 0, 1, 3], meth
    with pytest.raises(ValueError):
        aggregate(orders, "plurality")
    with pytest.raises(ValueError):
        aggregate(orders, weights=[1, 2])
    with pytest.raises(ValueError):
        aggregate(orders, "mc4", damping=1.0)


def test_kemeny_aggregation_is_optimal() -> None:
    rng = np.random.default_rng(11)
    base = np.arange(6)
    orders = [np.array(base)] * 2 + [rng.permutation(6) for _ in range(5)]

    def cost(o):
        return sum(kendall_tau_distance(o, j) for j in orders)

    best = min(cost(np.array(p)) for p in itertools.permutations(range(6)))
    assert cost(aggregate(orders, "kemeny").order) == best
    tab = compare_aggregations(orders)
    assert tab.loc["kemeny", "kemeny_cost"] == pytest.approx(best)
    assert tab["kemeny_cost"].min() == pytest.approx(best)
    assert tab.loc["kemeny", "to_kemeny"] == 0
    # per-judge columns are Kendall distances
    o_b = tab.attrs["orders"]["borda"]
    assert tab.loc["borda", "judge_3"] == kendall_tau_distance(o_b, orders[3])
    # many items: local search, never worse than Borda
    big = [rng.permutation(15) for _ in range(6)]
    t2 = compare_aggregations(big, ["borda", "kemeny"])
    assert t2.loc["kemeny", "kemeny_cost"] <= t2.loc["borda", "kemeny_cost"]


# -------------------------------------------------------------------- MCDM
def test_consistency_ratio_and_priorities() -> None:
    consistent = np.array([[1, 2, 4], [1 / 2, 1, 2], [1 / 4, 1 / 2, 1]])
    assert consistency_ratio(consistent) == pytest.approx(0.0, abs=1e-10)
    for meth in ("eigen", "geometric"):
        w, cr = ahp_priorities(consistent, method=meth)
        assert w == pytest.approx([4 / 7, 2 / 7, 1 / 7])
        assert cr == pytest.approx(0.0, abs=1e-10)
    a = np.array([[1, 2, 2], [1 / 2, 1, 2], [1 / 2, 1 / 2, 1]])
    lam = float(np.max(np.linalg.eigvals(a).real))
    assert consistency_ratio(a) == pytest.approx((lam - 3) / 2 / RANDOM_INDEX[3])
    assert consistency_ratio([[1, 5], [1 / 5, 1]]) == 0.0
    w_e, cr_e = ahp_priorities(a)  # default unchanged: principal eigenvector
    vals, vecs = np.linalg.eig(a)
    v = np.abs(vecs[:, np.argmax(vals.real)].real)
    assert w_e == pytest.approx(v / v.sum())
    w_g, cr_g = ahp_priorities(a, method="geometric")
    g = np.cbrt(a.prod(axis=1))
    assert w_g == pytest.approx(g / g.sum())
    assert cr_g == pytest.approx(cr_e)
    assert RANDOM_INDEX[9] == 1.45
    with pytest.raises(ValueError):
        ahp_priorities(a, method="mean")


def test_topsis() -> None:
    t = topsis([[1, 2], [3, 4], [2, 1]])
    assert t["closeness"].tolist() == pytest.approx([0.24, 1.0, 0.274], abs=1e-3)
    assert t["rank"].tolist() == [3, 1, 2]
    # a cost criterion: the smallest value is best
    c = topsis([[1, 2], [3, 4], [2, 1]], maximise=[True, False])
    x = np.array([[1, 2], [3, 4], [2, 1]], float)
    v = 0.5 * x / np.sqrt((x**2).sum(0))
    ideal, anti = np.array([v[:, 0].max(), v[:, 1].min()]), np.array([v[:, 0].min(), v[:, 1].max()])
    dp, dm = np.linalg.norm(v - ideal, axis=1), np.linalg.norm(v - anti, axis=1)
    assert c["closeness"].to_numpy() == pytest.approx(dm / (dp + dm))
    df = pd.DataFrame(x, index=["a", "b", "c"], columns=["speed", "cost"])
    assert list(topsis(df, weights=[3, 1]).index) == ["a", "b", "c"]
    assert topsis(df, weights=[0, 1])["rank"].tolist() == topsis(df[["cost"]])["rank"].tolist()


def test_promethee_preference_functions() -> None:
    g = np.array([[0.0], [0.3], [0.7], [1.5]])  # differences of 0.3, 0.7 and 1.5 over the first
    d = np.array([0.3, 0.7, 1.5])

    def deg(kind, **kw):
        return preference_matrix(g, preference=kind, **kw)[1:, 0]

    assert deg("usual") == pytest.approx([1, 1, 1])
    assert deg("u-shape", q=0.5) == pytest.approx([0, 1, 1])
    assert deg("v-shape", p=1.0) == pytest.approx([0.3, 0.7, 1.0])
    assert deg("level", q=0.5, p=1.0) == pytest.approx([0, 0.5, 1])
    assert deg("linear", q=0.2, p=1.0) == pytest.approx([0.125, 0.625, 1.0])
    assert deg("gaussian", s=0.5) == pytest.approx(1 - np.exp(-(d**2) / 0.5))
    for kind in PREFERENCE_FUNCTIONS:
        assert preference_matrix(g, preference=kind, q=0.2, p=1.0)[0, 1:] == pytest.approx([0, 0, 0])
    # default unchanged: usual criterion; linear keeps q = 0, p = 1
    perf = np.array([[3, 1, 2], [2, 2, 2], [1, 3, 0.5]])
    old_usual = (perf[:, None, :] > perf[None, :, :]).astype(float).mean(axis=2)
    assert preference_matrix(perf) == pytest.approx(old_usual)
    old_linear = np.clip(perf[:, None, :] - perf[None, :, :], 0, 1).mean(axis=2)
    assert preference_matrix(perf, preference="linear") == pytest.approx(old_linear)
    # one type per criterion
    mixed = preference_matrix(perf, preference=["usual", "v-shape", "level"], q=[0, 0, 0.5], p=[1, 2, 1])
    expect = ((perf[:, None, 0] > perf[None, :, 0]).astype(float)
              + np.clip((perf[:, None, 1] - perf[None, :, 1]) / 2, 0, 1)
              + np.where(perf[:, None, 2] - perf[None, :, 2] > 1, 1.0,
                         np.where(perf[:, None, 2] - perf[None, :, 2] > 0.5, 0.5, 0.0))) / 3
    assert mixed == pytest.approx(expect)
    flows = promethee_flows(perf, preference="gaussian", s=1.0)
    assert flows["phi"].sum() == pytest.approx(0.0, abs=1e-12)
    with pytest.raises(ValueError):
        preference_matrix(perf, preference="level", q=1.0, p=0.5)
    with pytest.raises(ValueError):
        preference_matrix(perf, preference="gaussian", s=0.0)
    with pytest.raises(ValueError):
        preference_matrix(perf, preference="step")
    with pytest.raises(ValueError):
        preference_matrix(perf, preference=["usual", "usual"])


def test_cohesive_order_crossing_tolerance_and_signed() -> None:
    s, _ = datasets.make_signed(random_state=0)
    base = cx.CoCross(random_state=0).fit(s)
    for tol in (0.0, 0.05):
        res = cohesive_order(base, rounds=2, tolerance=tol)
        assert res.objective_ <= base.objective_ * (1 + tol) + 1e-12
    free = cohesive_order(base, rounds=2, tolerance=None)
    assert free.score_ >= cohesive_order(base, rounds=2).score_ - 1e-12
