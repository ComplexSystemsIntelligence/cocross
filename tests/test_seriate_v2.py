"""Tests of cocross.seriate (single-table ordering) and the v2 additions to cocross.metrics."""

from __future__ import annotations

from itertools import permutations

import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp

from cocross import seriate as S
from cocross.exact import one_sided_bruteforce, solve_lop
from cocross.metrics import (
    bond_energy,
    crossing_ratio,
    crossings,
    crossings_bruteforce,
    expected_crossings,
    per_element_crossings,
)

PAIRS = ("product", "min", "max", "unit")


# --------------------------------------------------------------------------- planted tables
def planted_blocks(n_r: int, n_c: int, k: int, seed: int, density: float = 1.0, noise: float = 0.0):
    rng = np.random.default_rng(seed)
    zr = np.repeat(np.arange(k), np.diff(np.linspace(0, n_r, k + 1).astype(int)))
    zc = np.repeat(np.arange(k), np.diff(np.linspace(0, n_c, k + 1).astype(int)))
    a0 = (rng.random((n_r, n_c)) < np.where(zr[:, None] == zc[None, :], density, noise)).astype(float)
    pr, pc = rng.permutation(n_r), rng.permutation(n_c)
    return a0[pr][:, pc], zr[pr], zc[pc], a0


def planted_band(n_r: int, n_c: int, seed: int):
    """A shuffled table with the consecutive-ones property on both sides."""
    rng = np.random.default_rng(seed)
    lo = np.sort(rng.integers(0, n_c - 6, n_r))
    lo[0] = 0
    hi = np.maximum.accumulate(np.minimum(lo + rng.integers(3, 7, n_r), n_c))
    hi[-1] = n_c
    a0 = np.zeros((n_r, n_c))
    for i in range(n_r):
        a0[i, lo[i] : hi[i]] = 1
    pr, pc = rng.permutation(n_r), rng.permutation(n_c)
    return a0[pr][:, pc], a0


def contiguous(order: np.ndarray, labels: np.ndarray) -> bool:
    z = labels[order]
    return int(np.sum(z[1:] != z[:-1])) == len(np.unique(z)) - 1


def consecutive_ones(b: np.ndarray) -> bool:
    return all(np.all(np.diff(np.flatnonzero(x)) == 1) for x in b if x.any())


def brute_two_sided(a: np.ndarray) -> float:
    n_r, n_c = a.shape
    rows, cols = list(permutations(range(n_r))), list(permutations(range(n_c)))
    return min(crossings(a, np.array(p), np.array(q)) for p in rows for q in cols)


def is_perm(o: np.ndarray, n: int) -> bool:
    return sorted(np.asarray(o).tolist()) == list(range(n))


# --------------------------------------------------------------------------- metrics: pair rules
@pytest.mark.parametrize("pair", PAIRS)
def test_pair_rules_match_bruteforce(pair):
    rng = np.random.default_rng(1)
    for trial in range(25):
        n, k = rng.integers(1, 10), rng.integers(1, 10)
        a = (rng.random((n, k)) < 0.5) * rng.integers(1, 6, (n, k))
        if trial % 2:
            a = a * rng.random((n, k))  # many distinct weights: the divide-and-conquer path
        signed = trial % 3 == 0
        if signed:
            a = a * rng.choice([-1, 1], (n, k))
        ro, co = rng.permutation(n), rng.permutation(k)
        fast = crossings(a, ro, co, signed=signed, pair=pair)
        slow = crossings_bruteforce(a, ro, co, signed=signed, pair=pair)
        assert fast == pytest.approx(slow, rel=1e-10, abs=1e-10)


def test_pair_defaults_and_unit():
    rng = np.random.default_rng(2)
    a = (rng.random((8, 9)) < 0.4) * rng.random((8, 9))
    ro, co = rng.permutation(8), rng.permutation(9)
    assert crossings(a, ro, co) == crossings(a, ro, co, pair="product")
    assert crossings(a, ro, co, pair="unit") == crossings(a, ro, co, weighted=False)
    assert crossings(a, ro, co, pair="min") <= crossings(a, ro, co, pair="max")
    with pytest.raises(ValueError):
        crossings(a, pair="sum")


def test_min_rule_divide_and_conquer_equals_threshold_form():
    from cocross.metrics import _drawn_links, _min_pair

    m = sp.random(300, 400, density=0.1, random_state=3, format="csr")
    m.data = np.ceil(m.data * 5)  # five distinct weights
    rows, cols, w, _ = _drawn_links(m, None, None, False, True)
    by_threshold, _ = _min_pair(rows, cols, w, per_link=False)
    by_cdq, per_link = _min_pair(rows, cols, w, per_link=True)
    assert by_cdq == pytest.approx(by_threshold, rel=1e-12)
    assert per_link.sum() == pytest.approx(2 * by_cdq, rel=1e-12)


@pytest.mark.parametrize("pair", PAIRS)
def test_expected_crossings_by_enumeration(pair):
    rng = np.random.default_rng(4)
    a = (rng.random((3, 4)) < 0.7) * rng.random((3, 4))
    rows, cols = list(permutations(range(3))), list(permutations(range(4)))
    vals = [crossings(a, np.array(p), np.array(q), pair=pair) for p in rows for q in cols]
    assert expected_crossings(a, pair=pair) == pytest.approx(np.mean(vals), rel=1e-12)
    ro, co = rng.permutation(3), rng.permutation(4)
    ratio = crossing_ratio(a, ro, co, pair=pair)
    assert ratio == pytest.approx(crossings(a, ro, co, pair=pair) / expected_crossings(a, pair=pair))


@pytest.mark.parametrize("pair", PAIRS)
def test_per_element_crossings(pair):
    rng = np.random.default_rng(5)
    a = (rng.random((6, 7)) < 0.5) * rng.random((6, 7))
    ro, co = rng.permutation(6), rng.permutation(7)
    r, c = per_element_crossings(a, ro, co, pair=pair)
    total = crossings(a, ro, co, pair=pair)
    assert r.sum() == pytest.approx(2 * total) and c.sum() == pytest.approx(2 * total)
    # brute force per row
    m = sp.coo_matrix(a)
    pr, pc = np.argsort(ro), np.argsort(co)
    expect = np.zeros(6)
    for e in range(m.nnz):
        for f in range(m.nnz):
            if (pr[m.row[e]] - pr[m.row[f]]) * (pc[m.col[e]] - pc[m.col[f]]) < 0:
                x, y = m.data[e], m.data[f]
                expect[m.row[e]] += {"product": x * y, "min": min(x, y), "max": max(x, y), "unit": 1.0}[pair]
    np.testing.assert_allclose(r, expect)


def test_bond_energy():
    a = np.array([[1.0, 2.0, 0.0], [0.0, 3.0, 1.0]])
    # McCormick: 1/2 sum a_ij (left + right + up + down neighbours)
    padded = np.pad(a, 1)
    me = 0.5 * float(
        (a * (padded[1:-1, :-2] + padded[1:-1, 2:] + padded[:-2, 1:-1] + padded[2:, 1:-1])).sum()
    )
    assert bond_energy(a) == pytest.approx(me)
    assert bond_energy(sp.csr_matrix(a)) == pytest.approx(me)
    ro, co = np.array([1, 0]), np.array([2, 0, 1])
    assert bond_energy(a, ro, co) == pytest.approx(bond_energy(a[ro][:, co]))
    assert bond_energy(a, ro, co[::-1]) == pytest.approx(bond_energy(a, ro, co))
    with pytest.raises(ValueError):
        bond_energy(a, np.arange(3))


# --------------------------------------------------------------------------- seriate: every method
@pytest.mark.parametrize("method", list(S.METHODS))
def test_every_method_two_mode_and_one_mode(method):
    rng = np.random.default_rng(6)
    a = (rng.random((7, 9)) < 0.4) * rng.integers(1, 5, (7, 9))
    res = S.seriate(a, method, random_state=0, n_init=3)
    assert is_perm(res.row_order, 7) and is_perm(res.col_order, 9)
    assert res.crossings == pytest.approx(crossings(a, res.row_order, res.col_order))
    assert res.crossing_ratio == pytest.approx(crossing_ratio(a, res.row_order, res.col_order))
    assert res.method == method and res.time >= 0 and not res.one_mode
    sym = a[:7, :7] + a[:7, :7].T
    sym = sym[:7, :7]
    if method == "exact":
        sym = sym[:6, :6]
    r1 = S.seriate(sym, method, random_state=0, n_init=3)
    assert r1.one_mode and np.array_equal(r1.row_order, r1.col_order)
    assert r1.crossings == pytest.approx(crossings(sym, r1.row_order, r1.row_order))


@pytest.mark.parametrize("method", ["roc", "bea", "barycenter", "olo", "median", "spectral", "ra", "sifting"])
def test_block_recovery(method):
    a, zr, zc, a0 = planted_blocks(20, 24, 4, seed=7)
    res = S.seriate(a, method, random_state=0)
    assert contiguous(res.row_order, zr) and contiguous(res.col_order, zc)
    if method not in ("bea", "olo"):  # these order the two sides independently
        assert res.crossings == pytest.approx(crossings(a0))


@pytest.mark.parametrize("seed", range(6))
def test_spectral_recovers_consecutive_ones(seed):
    b, b0 = planted_band(25, 30, seed)
    res = S.seriate(b, "spectral")
    found = b[np.ix_(res.row_order, res.col_order)]
    assert consecutive_ones(found) and consecutive_ones(found.T)


def test_named_starts():
    b, _ = planted_band(20, 24, 3)
    atk = S.seriate(b, "spectral")
    res = S.seriate(b, "barycenter", init="atkins", n_init=1)
    assert res.history[0] == pytest.approx(atk.crossings) and res.crossings <= atk.crossings + 1e-9
    for init in ("spectral", "identity", "random", "degree", "ra"):
        assert is_perm(S.seriate(b, "median", init=init, n_init=1, random_state=0).row_order, 20)
    with pytest.raises(ValueError):
        S.seriate(b, "barycenter", init="nonsense")
    with pytest.raises(ValueError):
        S.seriate(b, "barycenter", init=(np.arange(3), np.arange(24)))


def test_spectral_recovers_robinson_one_mode():
    n = 15
    x = np.arange(n)
    r0 = np.maximum(0, 6 - np.abs(x[:, None] - x[None, :])).astype(float)  # Robinson similarity
    p = np.random.default_rng(8).permutation(n)
    res = S.seriate(r0[p][:, p], "spectral")
    found = p[res.row_order]
    assert np.array_equal(found, x) or np.array_equal(found, x[::-1])


def test_ra_aligns_rows_and_columns():
    a, _, _, a0 = planted_blocks(12, 15, 3, seed=9)
    assert S.seriate(a, "ra").crossings == pytest.approx(crossings(a0))


# --------------------------------------------------------------------------- exact
def test_exact_equals_bruteforce_two_sided():
    rng = np.random.default_rng(10)
    for trial in range(8):
        n_r, n_c = int(rng.integers(2, 5)), int(rng.integers(2, 6))
        a = (rng.random((n_r, n_c)) < 0.5) * rng.integers(1, 4, (n_r, n_c))
        res = S.seriate(a, "exact", random_state=trial)
        assert res.crossings == pytest.approx(brute_two_sided(a))
        assert res.info["optimal"] and res.info["mode"] == "global"


def test_exact_equals_bruteforce_one_mode():
    rng = np.random.default_rng(11)
    for n in (3, 5, 6):
        a = (rng.random((n, n)) < 0.5) * rng.random((n, n))
        res = S.seriate(a, "exact", one_mode=True)
        best = min(crossings(a, np.array(p), np.array(p)) for p in permutations(range(n)))
        assert res.crossings == pytest.approx(best)


def test_exact_global_on_a_wider_table_and_limits():
    rng = np.random.default_rng(12)
    a = (rng.random((5, 13)) < 0.35).astype(float)
    res = S.seriate(a, "exact", random_state=0)
    assert res.info["mode"] == "global" and res.info["optimal"]
    for method in ("barycenter", "sifting", "anneal", "greedy_insertion"):
        assert S.seriate(a, method, random_state=0).crossings >= res.crossings - 1e-9
    with pytest.raises(ValueError):
        S.seriate(np.ones((70, 5)), "exact")
    with pytest.raises(ValueError):
        S.seriate(np.ones((9, 9)), "exact", one_mode=True)


def test_lop_dynamic_programme_matches_milp():
    from cocross.seriate import _lop_dp

    rng = np.random.default_rng(13)
    for n in (2, 5, 9):
        c = rng.random((n, n))
        _, v_dp = _lop_dp(c)
        _, v_milp, ok = solve_lop(c)
        assert ok and v_dp == pytest.approx(v_milp)


# --------------------------------------------------------------------------- local search and annealing
def test_anneal_never_worse_than_start():
    rng = np.random.default_rng(14)
    for trial in range(5):
        a = (rng.random((12, 15)) < 0.3) * rng.random((12, 15))
        start = (rng.permutation(12), rng.permutation(15))
        res = S.seriate(a, "anneal", init=start, n_steps=400, random_state=trial)
        assert res.crossings <= crossings(a, *start) + 1e-9
        sym = a[:, :12] + a[:, :12].T
        o = rng.permutation(12)
        r1 = S.seriate(sym, "anneal", init=(o, o), n_steps=300, random_state=trial)
        assert r1.crossings <= crossings(sym, o, o) + 1e-9
    a = (rng.random((15, 18)) < 0.3).astype(float)
    res = S.seriate(a, "anneal", n_steps=3000, random_state=0)
    assert res.crossings <= res.info["start_crossings"] + 1e-9


@pytest.mark.parametrize("method", ["adjacent", "sifting"])
def test_local_search_never_worse_than_barycenter(method):
    a, *_ = planted_blocks(25, 30, 3, seed=15, density=0.5, noise=0.15)
    bary = S.seriate(a, "barycenter", random_state=1)
    res = S.seriate(a, method, random_state=1)
    assert res.history[1] <= res.history[0] + 1e-9
    assert res.crossings <= bary.crossings + 1e-9


def test_barycenter_history_and_reproducibility():
    a, *_ = planted_blocks(25, 30, 3, seed=16, density=0.5, noise=0.15)
    r1 = S.seriate(a, "barycenter", random_state=3)
    r2 = S.seriate(a, "barycenter", random_state=3)
    assert np.array_equal(r1.row_order, r2.row_order) and np.array_equal(r1.col_order, r2.col_order)
    assert min(r1.history) == pytest.approx(r1.crossings)
    r3 = S.seriate(a, "median", init="identity", n_init=1, random_state=0)
    assert r3.history[0] == pytest.approx(crossings(a))


# --------------------------------------------------------------------------- one-sided
def test_one_sided_methods():
    rng = np.random.default_rng(17)
    a = (rng.random((8, 9)) < 0.4) * rng.integers(1, 4, (8, 9))
    fixed = rng.permutation(9)
    _, opt = one_sided_bruteforce(a, fixed)
    found = S.one_sided(a, fixed, "exact")
    assert crossings(a, found, fixed) == pytest.approx(opt)
    bary = crossings(a, S.one_sided(a, fixed, "barycenter"), fixed)
    for method in ("identity", "random", "degree", "barycenter", "median", "greedy_insertion", "anneal"):
        o = S.one_sided(a, fixed, method, random_state=0)
        assert is_perm(o, 8) and crossings(a, o, fixed) >= opt - 1e-9
    for method in ("adjacent", "sifting", "anneal"):
        assert crossings(a, S.one_sided(a, fixed, method, random_state=0), fixed) <= bary + 1e-9
    rows = rng.permutation(8)
    oc = S.one_sided(a, rows, "exact", side="col")
    assert is_perm(oc, 9)
    assert crossings(a, rows, oc) == pytest.approx(one_sided_bruteforce(a, rows, side="col")[1])
    with pytest.raises(ValueError):
        S.one_sided(a, fixed, "spectral")
    with pytest.raises(ValueError):
        S.one_sided(a, fixed[:5])


# --------------------------------------------------------------------------- options and compare
def test_weighting_labels_and_apply():
    rng = np.random.default_rng(18)
    a = (rng.random((9, 11)) < 0.4) * rng.lognormal(2, 1, (9, 11))
    df = pd.DataFrame(a, index=[f"r{i}" for i in range(9)], columns=[f"c{j}" for j in range(11)])
    res = S.seriate(df, "barycenter", weighting="log1p", random_state=0)
    assert res.crossings == pytest.approx(crossings(a, res.row_order, res.col_order))
    assert res.row_labels == [f"r{i}" for i in res.row_order]
    out = res.apply(df)
    assert list(out.index) == res.row_labels and list(out.columns) == res.col_labels
    np.testing.assert_allclose(res.apply(a), a[np.ix_(res.row_order, res.col_order)])
    assert "barycenter" in repr(res)


def test_signed_tables():
    rng = np.random.default_rng(19)
    a = (rng.random((8, 10)) < 0.4) * rng.choice([-2.0, 1.0, 3.0], (8, 10))
    for method in ("barycenter", "median", "adjacent", "sifting", "spectral", "bea"):
        res = S.seriate(a, method, random_state=0)
        assert res.crossings == pytest.approx(crossings(a, res.row_order, res.col_order, signed=True))
    for method in ("greedy_insertion", "exact", "anneal"):
        with pytest.raises(ValueError):
            S.seriate(a, method)
    res = S.seriate(a, "anneal", signed=False, n_steps=200, random_state=0)
    assert res.crossings == pytest.approx(crossings(a, res.row_order, res.col_order))


def test_one_mode_detection_and_errors():
    sym = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float)
    assert S.seriate(sym, "identity").one_mode
    assert not S.seriate(np.triu(sym), "identity").one_mode
    assert S.seriate(np.triu(sym), "identity", one_mode=True).one_mode
    with pytest.raises(ValueError):
        S.seriate(np.ones((2, 3)), one_mode=True)
    with pytest.raises(ValueError):
        S.seriate(sym, "nonsense")
    with pytest.raises(ValueError):
        S.seriate(sym, n_init=0)


@pytest.mark.parametrize("shape", [(1, 1), (1, 5), (4, 1), (3, 3)])
def test_degenerate_tables(shape):
    for method in S.METHODS:
        a = np.zeros(shape) if shape == (3, 3) else np.ones(shape)
        res = S.seriate(a, method, random_state=0, n_init=2)
        assert res.crossings == 0.0
        assert is_perm(res.row_order, shape[0]) and is_perm(res.col_order, shape[1])


def test_compare_table():
    a, *_ = planted_blocks(20, 24, 4, seed=20, density=0.8, noise=0.05)
    tab = S.compare(a, n_repeats=2)
    assert list(tab.index) == list(S.METHODS)
    assert {"crossings", "ratio", "bond_energy", "morans_i", "time_s", "note"} <= set(tab.columns)
    assert tab.loc["barycenter", "ratio"] < tab.loc["random", "ratio"]
    assert tab.loc["identity", "runs"] == 1 and tab.loc["anneal", "runs"] == 2
    big = S.compare(np.kron(np.eye(5), np.ones((14, 14))), ["exact", "barycenter"], n_repeats=1)
    assert np.isnan(big.loc["exact", "crossings"]) and "exact" in big.loc["exact", "note"]
    spec = {"bary": {"method": "barycenter"}, "bary log": {"method": "barycenter", "weighting": "log1p"}}
    assert list(S.compare(a, spec, n_repeats=1).index) == ["bary", "bary log"]
