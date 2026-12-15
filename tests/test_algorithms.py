"""Algorithm tests: refinement, exact one-sided solver, weights, context, dynamics."""

from __future__ import annotations

from itertools import permutations

import numpy as np
import pytest
import scipy.sparse as sp

from cocross import CoCross, Schema, crossings
from cocross.context import add_derived, balance_weights, contextual_orders, derived_relation, tension
from cocross.dynamic import fit_sequence, insert_elements, temporal_crossings, temporal_drift
from cocross.exact import crossing_matrix, one_sided_bruteforce, one_sided_exact, order_cost, solve_lop
from cocross.metrics import total_objective
from cocross.refine import adjacent_exchange, pairwise_cost, refine_orders, sift_order
from cocross.weights import (
    TRANSFORMS,
    alpha_cut,
    apply_transform,
    negative_share,
    sample_weights,
    split_signed,
    to_signed,
    transform_matrix,
)


def planted(n1: int, n2: int, k: int, rng: np.random.Generator, p_in: float = 0.7, p_out: float = 0.03):
    a = np.arange(n1) * k // n1
    b = np.arange(n2) * k // n2
    p = np.where(a[:, None] == b[None, :], p_in, p_out)
    return (rng.random(p.shape) < p).astype(float)


def chain_schema(rng: np.random.Generator, noise: float = 0.03):
    sizes = {"a": 30, "b": 24, "c": 20, "d": 16}
    perms = {nm: rng.permutation(n) for nm, n in sizes.items()}
    s = Schema()
    for x, y in (("a", "b"), ("b", "c"), ("c", "d")):
        m = planted(sizes[x], sizes[y], 4, rng, 0.7, noise)
        s.add_relation(x, y, m[perms[x]][:, perms[y]])
    truth = {nm: np.argsort(p) for nm, p in perms.items()}
    return s, truth


# --------------------------------------------------------------------------- refine
def test_pairwise_cost_decomposes_crossings() -> None:
    rng = np.random.default_rng(0)
    m = rng.integers(-1, 2, (5, 6)).astype(float)
    co = rng.permutation(6)
    c = pairwise_cost(m, co, signed=True)
    for p in permutations(range(5)):
        p = np.asarray(p)
        assert order_cost(p, c) == pytest.approx(crossings(m, p, co, signed=True))


@pytest.mark.parametrize("method", ["adjacent", "sifting"])
def test_refine_never_worse(method: str) -> None:
    rng = np.random.default_rng(1)
    s = Schema()
    s.add_relation("a", "b", planted(25, 20, 3, rng))
    s.add_relation("a", "a", np.triu(planted(25, 25, 3, rng), 1))
    signed = planted(20, 12, 3, rng) * np.where(rng.random((20, 12)) < 0.3, -1, 1)
    s.add_relation("b", "c", signed)
    s.add_relation("c", "d", planted(12, 8, 2, rng), role="context", coupling=0.4)
    for seed in range(3):
        r = np.random.default_rng(seed)
        start = {nm: r.permutation(st.n) for nm, st in s.sets.items()}
        for norm in (True, False):
            out = refine_orders(s, start, method=method, normalized=norm, max_rounds=3)
            assert (
                total_objective(s, out, normalized=norm) <= total_objective(s, start, normalized=norm) + 1e-9
            )
            for nm in s.sets:
                assert sorted(out[nm]) == list(range(s.sets[nm].n))
    out = refine_orders(s, start, method=method)
    assert total_objective(s, out) < 0.8 * total_objective(s, start)


def test_sifting_reaches_one_sided_optimum_often() -> None:
    rng = np.random.default_rng(2)
    hits = 0
    for _ in range(10):
        m = (rng.random((7, 8)) < 0.4).astype(float)
        co = rng.permutation(8)
        c = pairwise_cost(m, co)
        _, best = one_sided_bruteforce(m, co)
        o, gain = sift_order(rng.permutation(7), c)
        assert gain >= 0
        hits += order_cost(o, c) <= best + 1e-9
        o2, gain2 = adjacent_exchange(rng.permutation(7), c)
        assert gain2 >= 0 and order_cost(o2, c) >= best - 1e-9
    assert hits >= 7


def test_refine_respects_fixed_anchor() -> None:
    s = Schema()
    s.add_relation("a", "b", np.eye(4))
    s.anchor("b", order=[1, 0, 3, 2], fixed=True)
    out = refine_orders(s, {"a": np.arange(4), "b": np.array([1, 0, 3, 2])}, method="sifting")
    assert out["b"].tolist() == [1, 0, 3, 2]
    assert out["a"].tolist() == [1, 0, 3, 2]
    with pytest.raises(ValueError):
        refine_orders(s, {"a": np.arange(4), "b": np.arange(4)}, method="bogus")


def test_estimator_refine_improves_or_equal() -> None:
    rng = np.random.default_rng(3)
    s, _ = chain_schema(rng, noise=0.1)
    base = CoCross(n_init=2, random_state=0).fit(s).objective_
    for ref in ("adjacent", "sifting"):
        assert CoCross(n_init=2, refine=ref, random_state=0).fit(s).objective_ <= base + 1e-9


# --------------------------------------------------------------------------- exact
def test_exact_matches_bruteforce() -> None:
    rng = np.random.default_rng(4)
    for _ in range(15):
        n = int(rng.integers(2, 8))
        m = rng.integers(0, 3, (n, 6)).astype(float)
        fixed = rng.permutation(6)
        order, value = one_sided_exact(m, fixed)
        _, best = one_sided_bruteforce(m, fixed)
        assert value == pytest.approx(best)
        assert crossings(m, order, fixed) == pytest.approx(value)
        order_c, value_c = one_sided_exact(m.T, fixed, side="col")
        assert value_c == pytest.approx(best)
    m = rng.integers(-1, 2, (6, 5)).astype(float)
    fixed = rng.permutation(5)
    o, v = one_sided_exact(m, fixed, signed=True)
    assert crossings(m, o, fixed, signed=True) == pytest.approx(v)
    assert v == pytest.approx(one_sided_bruteforce(m, fixed, signed=True)[1])


def test_exact_medium_and_lop() -> None:
    rng = np.random.default_rng(5)
    m = (rng.random((18, 25)) < 0.25).astype(float)
    fixed = np.arange(25)
    order, value, optimal = one_sided_exact(m, fixed, time_limit=30, return_status=True)
    assert optimal
    c = crossing_matrix(m, fixed)
    sifted, _ = sift_order(np.arange(18), c)
    assert value <= order_cost(sifted, c) + 1e-9
    o, v, ok = solve_lop(np.array([[0.0, 5.0], [1.0, 0.0]]))
    assert o.tolist() == [1, 0] and v == 1.0 and ok
    with pytest.raises(ValueError):
        crossing_matrix(-np.eye(3), np.arange(3), side="col", signed=True)


# --------------------------------------------------------------------------- weights
def test_transforms_keep_sign_and_shape() -> None:
    m = np.array([[0.0, 2.0, 1.0], [-3.0, 0.0, 4.0]])
    for how in TRANSFORMS:
        out = transform_matrix(m, how)
        assert out.shape == m.shape
        if how != "residual":
            assert np.array_equal(np.sign(out), np.sign(m))
    assert sp.issparse(transform_matrix(sp.csr_matrix(m), "log1p"))
    assert transform_matrix(m, "binary", threshold=1.5).tolist() == [[0, 1, 0], [-1, 0, 1]]
    assert np.allclose(np.abs(transform_matrix(m, "row")).sum(axis=1), 1)
    with pytest.raises(ValueError):
        transform_matrix(m, "bogus")
    s = Schema()
    s.add_relation("a", "b", np.abs(m))
    s.add_relation("b", "c", np.eye(3))
    t = apply_transform(s, "rank", relations=["a-b"])
    assert t.relations[1] is s.relations[1]
    assert t.relations[0].matrix.max() == 1.0


def test_signed_helpers() -> None:
    m = np.array([[1.0, -2.0], [0.0, 3.0]])
    pos, neg = split_signed(m)
    assert np.allclose(pos.toarray() - neg.toarray(), m)
    assert negative_share(m) == pytest.approx(2 / 6)
    z = to_signed(np.array([[1.0, 3.0], [2.0, 2.0]]))
    assert np.allclose(z, [[-1, 1], [0, 0]])
    lo, hi = alpha_cut(0, 1, 3, 0.5)
    assert (lo, hi) == (0.5, 2.0)


@pytest.mark.parametrize("how", ["bootstrap", "lognormal", "interval", "fuzzy"])
def test_sample_weights(how: str) -> None:
    rng = np.random.default_rng(6)
    s = Schema()
    s.add_relation("a", "b", planted(10, 8, 2, rng) * 2.0)
    copies = sample_weights(s, n=5, scale=0.2, how=how, rng=1)
    assert len(copies) == 5
    for c in copies:
        assert c.relations[0].matrix.shape == (10, 8)
        assert c.sets is not s.sets or c.sets == s.sets
    base = s.relations[0].matrix.sum()
    totals = [c.relations[0].matrix.sum() for c in copies]
    assert np.mean(totals) == pytest.approx(base, rel=0.25)
    if how == "interval":
        lo = s.relations[0].matrix * 0.5
        hi = s.relations[0].matrix * 1.5
        c = sample_weights(s, n=2, how="interval", bounds={"a-b": (lo, hi)}, rng=0)[0]
        d = c.relations[0].matrix.data / s.relations[0].matrix.data
        assert d.min() >= 0.5 and d.max() <= 1.5


# --------------------------------------------------------------------------- context
def test_contextual_orders_coupling_extremes() -> None:
    rng = np.random.default_rng(7)
    s = Schema()
    s.add_relation("a", "b", planted(24, 20, 3, rng))
    s.add_relation("a", "c", planted(24, 16, 3, rng)[rng.permutation(24)])
    alone = contextual_orders(s, coupling=0.0, random_state=0)
    shared = contextual_orders(s, coupling=1.0, random_state=0)
    assert all(d == 0.0 for r in shared.bending.values() for d in r.values())
    assert sum(alone.crossing_ratios.values()) <= sum(shared.crossing_ratios.values()) + 1e-9
    assert max(alone.bending["a-b"]["a"], alone.bending["a-c"]["a"]) > 0
    with pytest.raises(ValueError):
        contextual_orders(s, coupling=2.0)


def test_tension_and_derived() -> None:
    rng = np.random.default_rng(8)
    s = Schema()
    s.add_relation("a", "b", planted(20, 15, 3, rng))
    s.add_relation("b", "c", planted(15, 10, 3, rng))
    m = CoCross(random_state=0).fit(s)
    t = tension(s, m.orders_)
    lam = {r.name: r.strength for r in s.relations}
    assert sum(lam[k] * t[k] for k in t) / sum(lam.values()) == pytest.approx(1.0)
    d = derived_relation(s, "a", "b", "c")
    assert d.shape == (20, 10)
    assert np.allclose(d.toarray(), s.relations[0].matrix.toarray() @ s.relations[1].matrix.toarray())
    rel = add_derived(s, "c", "b", "a")
    assert rel.role == "supplementary" and rel.matrix.shape == (10, 20)
    m2 = CoCross(random_state=0).fit(s)
    assert m2.objective_ == pytest.approx(m.objective_)
    assert derived_relation(s, "a", "b", "c", normalize="row").max() <= 1.0 + 1e-12
    b = balance_weights(s, n_iter=2, random_state=0)
    assert sum(r.weight for r in b.relations if r.strength > 0) == pytest.approx(2.0)


# --------------------------------------------------------------------------- dynamic
def test_fit_sequence_is_stabler_with_coupling() -> None:
    rng = np.random.default_rng(9)
    base = planted(30, 20, 3, rng, 0.6, 0.08)
    schemas = []
    for _ in range(4):
        flip = rng.random(base.shape) < 0.08
        s = Schema()
        s.add_relation("a", "b", np.abs(base - flip))
        schemas.append(s)
    loose = fit_sequence(schemas, temporal_coupling=0.0, random_state=0)
    tight = fit_sequence(schemas, temporal_coupling=2.0, random_state=0)
    d_loose = temporal_drift(loose, "a", undirected=True).mean()
    d_tight = temporal_drift(tight, "a", undirected=True).mean()
    assert d_tight <= d_loose + 1e-9
    assert d_tight < 0.2
    drift = temporal_drift([m.orders_ for m in tight])
    assert set(drift) == {"a", "b"} and len(drift["a"]) == 3
    assert temporal_crossings(np.arange(4), np.array([1, 0, 3, 2])) == 2
    assert tight[1].schema_ is schemas[1]


def test_insert_elements_at_barycentre() -> None:
    s = Schema()
    s.add_relation("a", "b", np.eye(6))
    m = CoCross(random_state=0).fit(s)
    new_rows = np.zeros((2, 6))
    new_rows[0, 2] = 1.0
    order = insert_elements(m, "a", {"a-b": new_rows}, labels=["new0", "new1"])
    pos_b2 = int(np.flatnonzero(m.orders_["b"] == 2)[0])
    pos_new = int(np.flatnonzero(order == 6)[0])
    assert abs(pos_new - pos_b2) <= 1
    assert order[-1] == 7  # no links: last
    insert_elements(m, "a", {"a-b": new_rows}, labels=["new0", "new1"], inplace=True)
    assert m.schema_.sets["a"].n == 8
    assert m.schema_.relations[0].matrix.shape == (8, 6)
    assert m.crossings_["a-b"] == pytest.approx(
        crossings(m.schema_.relations[0].matrix, m.orders_["a"], m.orders_["b"])
    )
    with pytest.raises(ValueError):
        insert_elements(m, "a", {"a-b": np.zeros((1, 3))})


# --------------------------------------------------------------------------- recovery
@pytest.mark.parametrize("noise", [0.02, 0.08])
def test_planted_chain_recovery(noise: float) -> None:
    rng = np.random.default_rng(10)
    s, truth = chain_schema(rng, noise)
    assert s.kind() == "chain"
    m = CoCross(random_state=0, refine="sifting").fit(s)
    rand = np.mean(
        [total_objective(s, {nm: rng.permutation(st.n) for nm, st in s.sets.items()}) for _ in range(5)]
    )
    assert m.objective_ < 0.5 * rand
    assert m.objective_ <= 1.1 * total_objective(s, truth)


# --------------------------------------------------------------------------- crossing mechanisms
def test_hyperedge_and_path_crossings() -> None:
    import pandas as pd

    from cocross.context import records_schema
    from cocross.metrics import hyperedge_crossings, path_crossings, probabilistic_crossings

    rng = np.random.default_rng(11)
    rec = pd.DataFrame(
        {"x": rng.integers(0, 4, 25), "y": rng.integers(0, 3, 25), "z": rng.integers(0, 5, 25)}
    )
    orders = {"x": rng.permutation(4), "y": rng.permutation(3), "z": rng.permutation(5)}
    pos = {k: np.argsort(v) for k, v in orders.items()}
    x = np.column_stack([pos[k][rec[k].to_numpy()] for k in ("x", "y", "z")])
    brute = sum(
        (x[i, k] - x[j, k]) * (x[i, k + 1] - x[j, k + 1]) < 0
        for i in range(25)
        for j in range(i + 1, 25)
        for k in range(2)
    )
    assert hyperedge_crossings(rec, orders, ["x", "y", "z"]) == brute
    gaps = hyperedge_crossings(rec, orders, ["x", "y", "z"], per_gap=True)
    assert set(gaps) == {("x", "y"), ("y", "z")}
    # path crossings of a chain equal hyperedge crossings of the joined walks
    s = Schema()
    ab = (rng.random((5, 4)) < 0.5).astype(float)
    bc = (rng.random((4, 3)) < 0.5).astype(float)
    s.add_relation("a", "b", ab)
    s.add_relation("c", "b", bc.T)
    o = {"a": rng.permutation(5), "b": rng.permutation(4), "c": rng.permutation(3)}
    walks = [(i, j, k) for i in range(5) for j in range(4) for k in range(3) if ab[i, j] and bc[j, k]]
    frame = pd.DataFrame(walks, columns=["a", "b", "c"])
    assert path_crossings(s, o, ["a", "b", "c"]) == hyperedge_crossings(frame, o, ["a", "b", "c"])
    p = rng.random((4, 4))
    assert probabilistic_crossings(p) == pytest.approx(crossings(p))
    assert probabilistic_crossings(p, weights=2 * np.ones((4, 4))) == pytest.approx(4 * crossings(p))
    with pytest.raises(ValueError):
        probabilistic_crossings(2 * p)
    schema, codes = records_schema(rec.astype(str), ["x", "y", "z"])
    m = CoCross(random_state=0).fit(schema)
    assert hyperedge_crossings(codes, m.orders_, ["x", "y", "z"]) == pytest.approx(sum(m.crossings_.values()))


def test_one_mode_swap_deltas_exact() -> None:
    from cocross._orders import order_to_pos
    from cocross.refine import _OneModeTerm, _walk_deltas

    rng = np.random.default_rng(12)
    for _ in range(100):
        n = int(rng.integers(2, 9))
        m = (rng.integers(0, 3, (n, n)) * (rng.random((n, n)) < 0.5)).astype(float)
        s = Schema()
        term = _OneModeTerm(s.add_relation("x", "x", m), 1.0)
        o = rng.permutation(n)
        k = int(rng.integers(0, n - 1))
        o2 = o.copy()
        o2[k], o2[k + 1] = o[k + 1], o[k]
        real = crossings(m, o2, o2) - crossings(m, o, o)
        assert term.swap_delta(order_to_pos(o).astype(float), o[k], o[k + 1]) == pytest.approx(real)
        p = int(rng.integers(0, n))
        slots, deltas = _walk_deltas(o, p, np.zeros((n, n)), [term], n)
        for t, d in zip(slots, deltas):
            new = np.insert(np.delete(o, p), t, o[p])
            assert crossings(m, new, new) - crossings(m, o, o) == pytest.approx(d)


def test_apply_element_weights() -> None:
    from cocross.weights import apply_element_weights

    s = Schema()
    s.add_set("a", labels=["x", "y"], weights=[1.0, 3.0])
    s.add_relation("a", "b", np.ones((2, 2)))
    s.add_relation("b", "c", np.eye(2))
    t = apply_element_weights(s)
    assert np.allclose(t.relations[0].matrix.toarray(), [[1, 1], [3, 3]])
    assert t.relations[1] is s.relations[1]
    assert np.allclose(apply_element_weights(s, power=0.5).relations[0].matrix.toarray()[1], np.sqrt(3))
    assert apply_element_weights(s, sets=["b"]).relations[0] is s.relations[0]


# --------------------------------------------------------------------------- element weights
def test_element_weights_pull_and_cost() -> None:
    from sklearn.base import clone

    def fitted(heavy: int, use: bool) -> list[int]:
        s = Schema()
        w = np.ones(5)
        w[heavy] = 10.0
        s.add_set("a", n=5, weights=w)
        m = np.zeros((5, 2))
        m[0, 0] = m[4, 0] = 1.0  # b0 between a0 and a4
        m[2, 1] = 1.0  # b1 in the middle
        s.add_relation("a", "b", m)
        s.anchor("a", order=np.arange(5), fixed=True)
        return CoCross(n_init=1, element_weights=use, random_state=0).fit(s).orders_["b"].tolist()

    assert fitted(4, True) == [1, 0]  # heavy a4 pulls b0 to the end
    assert fitted(0, True) == [0, 1]  # heavy a0 pulls b0 to the front
    assert fitted(4, False) == fitted(0, False)  # weights ignored
    assert clone(CoCross(element_weights=False)).get_params()["element_weights"] is False

    rng = np.random.default_rng(14)
    mat = rng.random((4, 3)) * (rng.random((4, 3)) < 0.6)
    rw, cw = rng.random(4) + 0.5, rng.random(3) + 0.5
    ro, co = rng.permutation(4), rng.permutation(3)
    scaled = np.diag(rw) @ mat @ np.diag(cw)
    assert crossings(mat, ro, co, row_weights=rw, col_weights=cw) == pytest.approx(crossings(scaled, ro, co))
    s = Schema()
    s.add_set("a", n=4, weights=rw)
    s.add_relation("a", "b", mat)
    o = {"a": ro, "b": co}
    from cocross.metrics import crossing_ratio as ratio
    from cocross.weights import apply_element_weights

    assert total_objective(s, o, element_weights=True) == pytest.approx(
        total_objective(apply_element_weights(s, normalize=True), o)
    )
    assert total_objective(s, o, element_weights=True) == pytest.approx(
        ratio(mat, ro, co, row_weights=rw / rw.mean())
    )
    assert total_objective(s, o, element_weights=False) == pytest.approx(ratio(mat, ro, co))


def test_contextual_orders_reproducible_across_hash_seeds() -> None:
    import os
    import subprocess
    import sys

    code = (
        "import numpy as np\n"
        "from cocross import Schema\n"
        "from cocross.context import contextual_orders\n"
        "rng = np.random.default_rng(3)\n"
        "s = Schema()\n"
        "for a, b in [('recipe', 'ingredient'), ('ingredient', 'compound'), ('zeta', 'recipe')]:\n"
        "    n1 = s.sets[a].n if a in s.sets else 12\n"
        "    n2 = s.sets[b].n if b in s.sets else 10\n"
        "    s.add_relation(a, b, (rng.random((n1, n2)) < 0.3).astype(float))\n"
        "r = contextual_orders(s, coupling=0.2, random_state=0)\n"
        "print({k: {kk: round(v, 6) for kk, v in d.items()} for k, d in r.bending.items()})\n"
        "print({k: v.tolist() for k, v in r.consensus.items()})\n"
    )
    outs = []
    src = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src")
    for seed in ("0", "1", "123"):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": src}
        res = subprocess.run(
            [sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120
        )
        assert res.returncode == 0, res.stderr
        outs.append(res.stdout)
    assert outs[0] == outs[1] == outs[2]
