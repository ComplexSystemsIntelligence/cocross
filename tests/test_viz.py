"""Tests of cocross.viz on small planted schemas (Agg backend, no display)."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser

import numpy as np
import pandas as pd
import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from cocross import CoCross, Schema  # noqa: E402
from cocross import viz  # noqa: E402


def _blocks(rng, ga, gb, p_in=0.8, p_out=0.05):
    same = np.asarray(ga)[:, None] == np.asarray(gb)[None, :]
    return (rng.random(same.shape) < np.where(same, p_in, p_out)).astype(float)


@pytest.fixture(scope="module")
def star():
    rng = np.random.default_rng(0)
    gm = rng.permutation(np.repeat([0, 1, 2], 5))
    gp = rng.permutation(np.repeat([0, 1, 2], 6))
    go = rng.permutation(np.repeat([0, 1, 2], 2))
    s = Schema()
    s.add_set("machine", [f"M{i}" for i in range(15)])
    s.add_set("part", [f"P{i}" for i in range(18)])
    s.add_set("operator", [f"op{i}" for i in range(6)])
    s.add_relation("machine", "part", _blocks(rng, gm, gp) * rng.uniform(1, 3, (15, 18)), name="uses")
    s.add_relation("machine", "operator", _blocks(rng, gm, go), name="staffed", role="context", coupling=0.5)
    dsm = _blocks(rng, gp, gp, 0.5, 0.0)
    np.fill_diagonal(dsm, 0)
    dsm[0, 1] = -1.0
    s.add_relation("part", "part", dsm, name="dsm", signed=True)
    m = CoCross(n_init=2, random_state=0).fit(s)
    return s, m, {"machine": gm, "part": gp, "operator": go}


@pytest.fixture(scope="module")
def chain():
    rng = np.random.default_rng(1)
    g = [rng.permutation(np.repeat([0, 1], n)) for n in (4, 5, 4, 3)]
    s = Schema()
    names = ["req", "fun", "com", "tst"]
    for nm, x in zip(names, g):
        s.add_set(nm, [f"{nm}{i}" for i in range(len(x))])
    for i in range(3):
        s.add_relation(names[i], names[i + 1], _blocks(rng, g[i], g[i + 1]))
    return s, CoCross(n_init=2, random_state=0).fit(s), names


@pytest.fixture(scope="module")
def cycle():
    rng = np.random.default_rng(2)
    g = [rng.permutation(np.repeat([0, 1], 4)) for _ in range(3)]
    s = Schema()
    s.add_relation("A", "B", _blocks(rng, g[0], g[1]))
    s.add_relation("B", "C", _blocks(rng, g[1], g[2]))
    s.add_relation("C", "A", _blocks(rng, g[2], g[0]))
    return s, CoCross(n_init=2, random_state=0).fit(s)


def _ok(fig):
    assert isinstance(fig, Figure)
    assert len(fig.axes) >= 1
    fig.canvas.draw()
    plt.close(fig)


def test_mosaic_with_cells_and_pe_theme(star):
    s, m, truth = star
    _ok(viz.mosaic(m, cells=truth))
    _ok(viz.mosaic(m, sets=["part", "machine"], theme="pe", mirror=False))
    _ok(viz.mosaic((s, m.orders_)))


def test_mosaic_bins_large_input():
    rng = np.random.default_rng(3)
    s = Schema()
    s.add_relation("a", "b", (rng.random((300, 200)) < 0.02).astype(float))
    fig = viz.mosaic(s, max_elements=100)
    assert "bins" in fig.get_supxlabel()
    _ok(fig)


def test_chain_star_parallel_radial(star, chain, cycle):
    s, m, truth = star
    _, mc, names = chain
    _, my = cycle
    _ok(viz.chain(mc, names))
    _ok(viz.star(m, "machine", cells=truth))
    _ok(viz.parallel_lists(m, ["operator", "machine", "part"], bundles=truth))
    _ok(viz.parallel_lists(mc, names, sankey=True, max_edges=10))
    _ok(viz.radial(my))
    _ok(viz.radial(m, cells=truth, labels=False))
    with pytest.raises(ValueError):
        viz.chain(mc, ["req"])


def test_schema_graph_and_convergence(star, chain, cycle):
    s, m, _ = star
    _ok(viz.schema_graph(s))
    _ok(viz.schema_graph(m, metric="tension"))
    _ok(viz.schema_graph(chain[1]))
    _ok(viz.schema_graph(cycle[1], values={r.name: 0.5 for r in cycle[0].relations}))
    _ok(viz.convergence(m))
    _ok(viz.convergence({"a": m, "b": chain[1]}))
    _ok(viz.convergence([[3.0, 2.0, 1.5], [3.0, 2.5, 2.4]]))


def test_before_after(star):
    s, m, _ = star
    fig = viz.before_after(s, m, "uses")
    assert "ratio" in fig.axes[1].get_title(loc="left")
    _ok(fig)
    _ok(viz.before_after(s, m.orders_))


def test_rank_views():
    rng = np.random.default_rng(4)
    orders = {str(2020 + t): rng.permutation(8) for t in range(4)}
    _ok(viz.rank_bump(orders, labels=list("ABCDEFGH")))
    _ok(viz.rank_bump(list(orders.values()), highlight=[0, 1]))
    df = pd.DataFrame({"lower": [1, 2, 2, 4], "upper": [2, 4, 5, 4], "median": [1, 3, 3.5, 4]},
                      index=["w", "x", "y", "z"])
    _ok(viz.rank_intervals(df, leagues=["a", "a", "b", "b"]))
    _ok(viz.rank_intervals(np.array([[0.0, 0.2], [0.1, 0.5], [0.4, 0.9]])))


def test_conflict_map():
    c = np.array([[0, 2, 9], [2, 0, 8], [9, 8, 0]], float)
    fig = viz.conflict_map(c, labels=["cost", "price", "quality"])
    assert "versus" in fig.get_supxlabel()
    _ok(fig)


def test_srd_and_component_order():
    assert np.allclose(viz.srd([[1, 3], [2, 2], [3, 1]], [1, 2, 3]), [0.0, 1.0])
    rng = np.random.default_rng(5)
    t = np.linspace(0, 1, 30)
    X = pd.DataFrame({"goal": t, "near": t + 0.05 * rng.normal(size=30), "far": -t,
                      "mid": t + 0.6 * rng.normal(size=30), "noise": rng.normal(size=30)})
    info = viz.component_order(X, goal="goal")
    order = list(info["order"])
    g = order.index(0)
    assert g == len(order) // 2  # goal in the centre (balanced)
    names = info["names"]
    near = names.index("near")
    assert abs(order.index(near) - g) == 1  # the most similar variable is a neighbour of the goal
    plain = viz.component_order(X)
    assert sorted(plain["order"]) == list(range(5))
    assert plain["neighbour_discordance"] <= np.mean(plain["discordance"][np.triu_indices(5, 1)]) + 1e-9


def test_component_maps(star):
    rng = np.random.default_rng(6)
    X = pd.DataFrame(rng.normal(size=(20, 5)), columns=list("abcde"))
    extra = pd.DataFrame(rng.normal(size=(20, 2)), columns=["ctx1", "ctx2"])
    _ok(viz.component_maps(X, goal="c", extra=extra, cells=np.repeat([0, 1, 2, 3], 5)))
    _ok(viz.component_maps(X.to_numpy(), labels=list("vwxyz"), ncols=3))
    _ok(viz.component_maps((X.to_numpy(), list("vwxyz")), goal="w"))
    sec = {"a": rng.random((20, 6))}
    _ok(viz.component_maps(X, second=sec))
    big = pd.DataFrame(rng.normal(size=(150, 4)), columns=list("pqrs"))
    _ok(viz.component_maps(big, goal="p", theme="pe"))
    _, m, _ = star
    _ok(viz.component_maps(m, on="machine"))
    fig = viz.component_maps(m, on="machine", goal=0, max_panels=8)
    assert "not shown" in fig.get_supxlabel()
    _ok(fig)


def test_small_multiples_and_aggregated(star):
    s, m, truth = star
    _ok(viz.small_multiples([m, m, (s, m.orders_)], relation="uses", names=["t1", "t2", "t3"]))
    _ok(viz.small_multiples([m, m], common="first"))
    _ok(viz.aggregated(m, cells=truth))
    _ok(viz.aggregated(m, relations=["uses"], n_bins=4))


def test_cells_forms(star):
    s, m, truth = star

    class Cells:  # duck-typed stand-in for cocross.cells.Cells
        on = "machine"
        boundaries = [5, 10]

    _ok(viz.mosaic(m, cells=Cells()))
    _ok(viz.mosaic(m, cells=("part", truth["part"])))
    with pytest.raises(TypeError):
        viz.mosaic(m, cells=42)


class _Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


def test_to_html(star, tmp_path):
    s, m, truth = star
    p = viz.to_html(m, tmp_path / "page.html", cells=truth, title="Planted <star>")
    text = open(p, encoding="utf-8").read()
    assert text.startswith("<!DOCTYPE html>")
    assert "Planted &lt;star&gt;" in text
    assert "http://" not in text.replace("http://www.w3.org/2000/svg", "")
    assert "https://" not in text
    parser = _Collect()
    parser.feed(text)
    assert {"html", "head", "body", "script", "table"} <= set(parser.tags)
    blob = re.search(r'<script type="application/json" id="cocross-data">(.*?)</script>', text, re.S).group(1)
    data = json.loads(blob)
    labels = sum((st["labels"] for st in data["sets"]), [])
    for lab in ("M0", "P17", "op5"):
        assert lab in labels
    assert {r["name"] for r in data["relations"]} == {"uses", "staffed", "dsm"}
    assert any(st["cells"] for st in data["sets"])


def test_to_html_binned(tmp_path):
    rng = np.random.default_rng(7)
    s = Schema()
    s.add_relation("a", "b", (rng.random((400, 300)) < 0.01).astype(float))
    p = viz.to_html(s, tmp_path / "big.html", max_elements=200, theme="pe")
    text = open(p, encoding="utf-8").read()
    assert "merged into bins" in text
