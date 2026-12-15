import numpy as np
import pytest

from cocross import CoCross, Schema, crossings
from cocross._orders import order_to_pos
from cocross.anomaly import _quadrants_sorted, link_crossings, link_scores, structure_test


@pytest.mark.parametrize("signed", [False, True])
def test_link_contribution_equals_drop_without_link(signed):
    rng = np.random.default_rng(0)
    m = (rng.random((9, 7)) < 0.4) * rng.integers(1, 4, (9, 7)).astype(float)
    if signed:
        m = m * np.where(rng.random(m.shape) < 0.3, -1, 1)
    ro, co = rng.permutation(9), rng.permutation(7)
    i, j, d, c = link_crossings(m, ro, co, signed)
    total = crossings(m, ro, co, signed)
    assert c.sum() == pytest.approx(2 * total)
    for k in range(len(i)):
        m2 = m.copy()
        m2[i[k], j[k]] = 0
        assert total - crossings(m2, ro, co, signed) == pytest.approx(c[k])
    # the sort-based fallback agrees
    pr = order_to_pos(ro)[i]
    pc = order_to_pos(co)[j].copy()
    if signed:
        pc[d < 0] = 6 - pc[d < 0]
    assert np.allclose(_quadrants_sorted(pr, pc, np.abs(d)) * np.abs(d), c)


def test_link_scores_flag_planted_exception():
    m = np.kron(np.eye(3), np.ones((4, 4)))
    m[0, 11] = 1.0  # a link from the first block to the last
    s = Schema()
    s.add_relation("a", "b", m)
    orders = {"a": np.arange(12), "b": np.arange(12)}
    df = link_scores(s, orders)
    top = df.iloc[0]
    assert (top["source"], top["target"]) == (0, 11)
    assert top["ratio"] > df["ratio"].iloc[1:].max()
    assert list(df.columns)[:3] == ["relation", "source", "target"]
    # one-mode relation and a fitted model
    s2 = Schema()
    s2.add_relation("x", "x", np.kron(np.eye(2), np.ones((3, 3))))
    model = CoCross(random_state=0, n_init=2).fit(s2)
    d2 = link_scores(s2, model, relation="x-x", sort=False)
    assert len(d2) == 18 and (d2["crossings"] >= 0).all()


def test_structure_test_separates_blocks_from_noise():
    rng = np.random.default_rng(1)
    b = np.kron(np.eye(4), np.ones((5, 4)))
    b = np.where(rng.random(b.shape) < 0.05, 1 - b, b)
    res = structure_test(b, n_perm=19, random_state=0)
    assert res.p_value == pytest.approx(0.05)
    assert res.statistic < res.null.min() and res.effect < 1 and res.z > 0
    noise = (rng.random((20, 16)) < 0.25).astype(float)
    res2 = structure_test(noise, n_perm=19, random_state=0)
    assert res2.p_value > 0.05
    s = Schema()
    rel = s.add_relation("x", "x", np.kron(np.eye(2), np.ones((4, 4))))
    res3 = structure_test(rel, n_perm=9, random_state=0)
    assert 0 < res3.p_value <= 1 and len(res3.null) == 9


def test_element_scores():
    from cocross.anomaly import element_scores

    m = np.kron(np.eye(3), np.ones((4, 4)))
    m[0, 11] = 1.0
    s = Schema()
    s.add_relation("a", "b", m)
    orders = {"a": np.arange(12), "b": np.arange(12)}
    es = element_scores(s, orders, "a")
    assert es.loc[0, "element"] == 0 and len(es) == 12
    eb = element_scores(s, orders, "b")
    assert eb.loc[0, "element"] == 11
