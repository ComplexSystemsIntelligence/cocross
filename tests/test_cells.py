import itertools

import numpy as np
import pytest

from cocross import CoCross, Schema
from cocross.cells import (
    Cells,
    _distinct_counts,
    _grid,
    _segment_stats,
    _solve,
    _valid_mask,
    joint_segment,
    pareto_front,
    segment,
)


def _planted(seed=1, sizes=(5, 8, 6, 4), cols=(4, 6, 3, 5), p_in=0.85, flip=0.03):
    rng = np.random.default_rng(seed)
    m = np.zeros((sum(sizes), sum(cols)))
    r0 = c0 = 0
    for a, b in zip(sizes, cols):
        m[r0:r0 + a, c0:c0 + b] = rng.random((a, b)) < p_in
        r0, c0 = r0 + a, c0 + b
    m = np.where(rng.random(m.shape) < flip, 1 - m, m)
    return m


def test_perfect_blocks_all_objectives():
    m = np.kron(np.eye(3), np.ones((2, 2)))
    for obj in ["efficacy", "density", "modularity", "msr"]:
        c = segment(m, objective=obj)
        assert isinstance(c, Cells)
        assert c.n_cells == 3, obj
        assert c.boundaries.tolist() == [0, 2, 4, 6]
    c = segment(m)
    assert c.score == pytest.approx(1.0) and c.efficacy == pytest.approx(1.0)
    assert c.labels["cols"].tolist() == [0, 0, 1, 1, 2, 2]
    assert c.voids["matrix"] == 0 and len(c.exceptional["matrix"]) == 0
    assert c.curve is not None and c.curve["score"].max() == pytest.approx(1.0)
    assert c.members(1).tolist() == [2, 3]
    assert c.members(2, "cols").tolist() == [4, 5]
    assert len(c.to_frame()) == 12


def _brute(stats, alphas, objective, valid, k):
    t = valid.shape[0] - 1
    best, arg = -np.inf, None
    for cuts in itertools.combinations(range(1, t), k - 1):
        cs = [0, *cuts, t]
        a, b = np.array(cs[:-1]), np.array(cs[1:])
        if not valid[a, b].all():
            continue
        if objective in ("efficacy", "density"):
            num = sum(al * s["num"][a, b].sum() / s["total"] for al, s in zip(alphas, stats))
            den = sum(al * (1 + s["mu"] * s["voids"][a, b].sum() / s["total"])
                      for al, s in zip(alphas, stats))
            v = num / den
        elif objective == "modularity":
            v = sum(al * s["value"][a, b].sum() for al, s in zip(alphas, stats))
        else:
            v = -sum(al * s["ssr"][a, b].sum() / s["ss_total"] for al, s in zip(alphas, stats))
        if v > best + 1e-12:
            best, arg = v, cs
    return best, arg


@pytest.mark.parametrize("objective", ["efficacy", "density", "modularity", "msr"])
def test_dynamic_programme_is_exact(objective):
    from cocross.cells import _blocks

    rng = np.random.default_rng(2)
    m = _planted(2, sizes=(3, 4, 3), cols=(3, 2, 4), flip=0.1) * rng.integers(1, 4, (10, 9))
    s = Schema()
    s.add_relation("r", "c", m)
    order = np.arange(10)
    blocks = _blocks(s, "r", ["r-c"], None)
    blocks[0].alpha = 1.0
    grid = _grid(10, 1500)
    stats = [_segment_stats(blocks[0], order, grid, objective)]
    valid = _valid_mask(grid, 1, None, None)
    for k in (2, 3, 4):
        cuts, curve = _solve(stats, np.array([1.0]), objective, valid, k, k)
        best, _ = _brute(stats, [1.0], objective, valid, k)
        a, b = np.array(cuts[:-1]), np.array(cuts[1:])
        if objective in ("efficacy", "density"):
            st = stats[0]
            den = 1 + st["mu"] * st["voids"][a, b].sum() / st["total"]
            got = (st["num"][a, b].sum() / st["total"]) / den
        elif objective == "modularity":
            got = stats[0]["value"][a, b].sum()
        else:
            got = -stats[0]["ssr"][a, b].sum() / stats[0]["ss_total"]
        assert got == pytest.approx(best)


def test_ssr_matches_cheng_church():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(7, 5))
    from cocross.cells import _ssr_rows

    grid = np.arange(8)
    ssr = _ssr_rows(x, grid)
    sub = x[2:6]
    res = sub - sub.mean(1, keepdims=True) - sub.mean(0, keepdims=True) + sub.mean()
    assert ssr[2, 6] == pytest.approx((res**2).sum())
    # an additive band has zero residue
    add = np.add.outer(np.arange(4.0), np.arange(5.0))
    assert _ssr_rows(add, np.arange(5))[0, 4] == pytest.approx(0.0, abs=1e-9)


def test_planted_blocks_after_cocross():
    m = _planted()
    rng = np.random.default_rng(0)
    s = Schema()
    s.add_relation("part", "machine", m[rng.permutation(23)][:, rng.permutation(18)])
    model = CoCross(random_state=0, n_init=3).fit(s)
    c = segment(model, n_cells=4)
    assert c.n_cells == 4 and c.sizes.sum() == 23
    assert c.efficacy > 0.6
    ex = c.exceptional["part-machine"]
    assert list(ex.columns) == ["source", "target", "weight"]
    # efficacy identity: e_in / (e + voids)
    e = int((m != 0).sum())
    assert c.efficacy == pytest.approx((e - len(ex)) / (e + c.voids["part-machine"]))
    assert set(c.profiles["part-machine"].index) == set(range(4))
    assert {"cell", "first", "last", "size", "n_machine", "weight_in", "voids"} <= set(c.table.columns)
    auto = segment(model, objective="modularity")
    assert 2 <= auto.n_cells <= 8
    with pytest.raises(ValueError):
        segment(model, objective="other")
    with pytest.raises(ValueError):
        segment(model, n_cells=30)


def test_capacity_and_pareto():
    rng = np.random.default_rng(4)
    m = _planted(4, sizes=(6, 5, 7), cols=(5, 4, 6), p_in=0.6, flip=0.05)
    s = Schema()
    s.add_relation("product", "tool", m)
    orders = {"product": np.arange(18), "tool": np.arange(15)}
    c = segment(orders, s, on="product", capacity=8, min_size=2)
    assert c.loads is not None and (c.loads <= 8).all() and c.capacity == 8
    for k in range(c.n_cells):
        rows = c.members(k)
        assert c.loads[k] == int((m[rows] != 0).any(axis=0).sum())
    assert (c.sizes >= 2).all()
    pf = pareto_front(orders, s, on="product", max_cells=6)
    assert pf["min_capacity"].is_monotonic_decreasing
    assert pf["extra_load"].is_monotonic_increasing
    assert pf.loc[0, "extra_load"] == 0 and pf["pareto"].any()
    # brute-force check of the bottleneck value for K = 3
    cnt = _distinct_counts(m, np.arange(18), np.arange(19))
    best = min(max(cnt[0, a], cnt[a, b], cnt[b, 18]) for a in range(1, 17) for b in range(a + 1, 18))
    assert pf.loc[2, "min_capacity"] == best
    pfc = pareto_front(orders, s, on="product", capacity=int(best), max_cells=4)
    assert not pfc.loc[0, "feasible"] and pfc.loc[2, "feasible"]
    with pytest.raises(ValueError):
        segment(orders, s, on="product", capacity=1)
    assert rng is not None


def test_joint_segment_chain():
    rng = np.random.default_rng(5)
    a = np.kron(np.eye(3), np.ones((3, 4)))
    b = np.kron(np.eye(3), np.ones((4, 2)))
    s = Schema()
    s.add_relation("x", "y", a)
    s.add_relation("y", "z", b)
    s.add_relation("y", "y", np.kron(np.eye(3), np.ones((4, 4))), name="dsm")
    orders = {"x": np.arange(9), "y": np.arange(12), "z": np.arange(6)}
    c = joint_segment(orders, s, on="y")
    assert c.on == "y" and c.n_cells == 3
    assert set(c.relations) == {"x-y", "y-z", "dsm"}
    assert c.labels["x"].tolist() == [0, 0, 0, 1, 1, 1, 2, 2, 2]
    assert c.labels["z"].tolist() == [0, 0, 1, 1, 2, 2]
    assert all(v == pytest.approx(1.0) for v in c.relation_efficacy.values())
    big = np.kron(np.eye(4), np.ones((60, 5)))
    big = np.where(rng.random(big.shape) < 0.02, 1 - big, big)
    cg = segment(big, max_positions=60, objective="density")
    assert cg.n_cells == 4 and all(b % 4 == 0 for b in cg.boundaries)


def test_refinement_never_lowers_the_score():
    for seed in range(4):
        m = _planted(seed, sizes=(5, 8, 6, 4), cols=(4, 6, 3, 5), p_in=0.7, flip=0.08)
        for obj in ("efficacy", "density", "modularity"):
            a = segment(m, objective=obj, n_cells=4, refine_rounds=0)
            b = segment(m, objective=obj, n_cells=4, refine_rounds=5)
            assert b.score >= a.score - 1e-12


def test_tool_switches_ktns():
    from cocross.cells import tool_switches

    jobs = np.array([[1, 1, 0, 0], [0, 0, 1, 1], [1, 1, 0, 0]])
    assert tool_switches(jobs, capacity=2)["switches"] == 4
    assert tool_switches(jobs, capacity=3)["switches"] == 2
    res = tool_switches(jobs)
    assert res["switches"] == 0 and res["capacity"] == 4 and res["breaks"] == 2
    with pytest.raises(ValueError):
        tool_switches(jobs, capacity=1)
    # KTNS is optimal for a fixed sequence: compare with brute force over eviction choices
    rng = np.random.default_rng(6)
    need = (rng.random((6, 6)) < 0.35).astype(float)
    need[need.sum(1) == 0, 0] = 1.0
    cap = 3

    def brute(i, mag):
        if i == len(need):
            return 0
        req = frozenset(np.nonzero(need[i])[0].tolist())
        missing = req - mag
        keep = mag & req
        best = None
        others = sorted(mag - req)
        room = cap - len(req)
        for r in range(min(room, len(others)) + 1):
            for kept in itertools.combinations(others, r):
                if len(missing) == 0 and len(kept) != len(others):
                    continue
                v = len(missing) + brute(i + 1, frozenset(keep | missing | set(kept)))
                best = v if best is None else min(best, v)
        return best

    first = sorted(set(np.nonzero(need.any(0))[0].tolist()), key=lambda j: np.nonzero(need[:, j])[0][0])[:cap]
    assert tool_switches(need, capacity=cap)["switches"] == brute(0, frozenset(first))
    s = Schema()
    s.add_relation("job", "tool", need)
    model_orders = {"job": np.arange(6)[::-1], "tool": np.arange(6)}
    rev = tool_switches(need[::-1], capacity=cap)["switches"]
    assert tool_switches(model_orders, s, capacity=cap)["switches"] == rev
