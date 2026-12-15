"""Tests of the v2 views of cocross.viz (Agg backend, no display)."""

from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import Arc  # noqa: E402

from cocross import CoCross, Schema, metrics  # noqa: E402
from cocross import viz  # noqa: E402
from cocross.viz import layered, static  # noqa: E402

TABLE = np.array([
    [1, 0, 1, 0, 0, 1, 0],
    [0, 1, 0, 1, 1, 0, 0],
    [1, 0, 1, 0, 0, 1, 1],
    [0, 1, 0, 1, 0, 0, 0],
    [0, 0, 1, 0, 0, 1, 1],
    [0, 1, 0, 0, 1, 0, 0],
], float)


def _blocks(rng, ga, gb, p_in=0.8, p_out=0.05):
    same = np.asarray(ga)[:, None] == np.asarray(gb)[None, :]
    return (rng.random(same.shape) < np.where(same, p_in, p_out)).astype(float)


@pytest.fixture(scope="module")
def df():
    return pd.DataFrame(TABLE, index=[f"M{i + 1}" for i in range(6)], columns=[f"P{j + 1}" for j in range(7)])


@pytest.fixture(scope="module")
def star():
    rng = np.random.default_rng(0)
    gm = rng.permutation(np.repeat([0, 1, 2], 4))
    gp = rng.permutation(np.repeat([0, 1, 2], 5))
    go = rng.permutation(np.repeat([0, 1, 2], 2))
    s = Schema()
    s.add_set("machine", [f"M{i}" for i in range(12)], weights=rng.uniform(1, 4, 12))
    s.add_set("part", [f"P{i}" for i in range(15)])
    s.add_set("operator", [f"op{i}" for i in range(6)])
    s.add_relation("machine", "part", _blocks(rng, gm, gp) * rng.uniform(1, 3, (12, 15)), name="uses")
    s.add_relation("machine", "operator", _blocks(rng, gm, go), name="staffed", role="context")
    dsm = np.triu(_blocks(rng, gp, gp, 0.6, 0.0), 1)
    dsm = dsm + dsm.T
    dsm[0, 1] = dsm[1, 0] = -1.0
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


def _fonts(fig):
    """Font sizes of every visible text of a drawn figure."""
    fig.canvas.draw()
    out = []
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text().strip():
            out.append(t.get_fontsize())
    return out


def _ok(fig, min_font=5.0):
    assert isinstance(fig, Figure)
    sizes = _fonts(fig)
    assert not sizes or min(sizes) >= min_font - 1e-9, f"font below {min_font} pt: {min(sizes)}"
    plt.close(fig)


# ------------------------------------------------------------------ helpers
def test_crossing_pairs_match_bruteforce():
    rng = np.random.default_rng(2)
    for _ in range(5):
        m = (rng.random((9, 11)) < 0.35).astype(float)
        ro, co = rng.permutation(9), rng.permutation(11)
        pr, pc = np.argsort(ro), np.argsort(co)
        r, c = np.nonzero(m)
        i, j, complete = layered._crossing_pairs(pr[r], pc[c])
        assert complete
        assert len(i) == metrics.crossings_bruteforce(m, ro, co, weighted=False)
        assert np.all(i < j)


def test_barycentres_by_hand():
    pos = np.arange(7)  # columns in input order, positions 1..7
    b = layered._barycentres(static.sp.csr_matrix(TABLE), pos, signed=False)
    assert b[0] == pytest.approx((1 + 3 + 6) / 3)
    assert b[3] == pytest.approx((2 + 4) / 2)
    med = layered._barycentres(static.sp.csr_matrix(TABLE), pos, signed=False, median=True)
    assert med[0] == 3.0
    signed = np.array([[1.0, -1.0, 0.0]])
    assert layered._barycentres(static.sp.csr_matrix(signed), np.arange(3), True)[0] == pytest.approx(1.5)


def test_captions_hidden_and_readable(star):
    _, m, _ = star
    fig = viz.mosaic(m)
    text = viz.caption(fig)
    assert text and "relation" in text
    assert not fig._supxlabel.get_visible()
    plt.close(fig)
    old = viz.show_captions(True)
    try:
        fig = viz.mosaic(m)
        assert fig._supxlabel.get_visible()
        plt.close(fig)
    finally:
        viz.show_captions(old)
    assert viz.show_captions(old) is old


# ------------------------------------------------------------------ heatmap
def test_heatmap_plain_table_title_and_labels(df):
    fig = viz.heatmap(df)
    ax = fig.axes[0]
    assert f"{int(metrics.crossings(TABLE))} crossings" in ax.get_title(loc="left")
    assert [t.get_text() for t in ax.get_yticklabels()] == list(df.index)
    assert [t.get_text() for t in ax.get_xticklabels()] == list(df.columns)
    _ok(fig)
    w = df * np.arange(1, 8)
    fig = viz.heatmap(w, row_order=[5, 4, 3, 2, 1, 0])
    assert "weighted crossings" in fig.axes[0].get_title(loc="left")
    assert len(fig.axes) == 2  # the matrix and its colour bar
    assert fig.axes[0].get_yticklabels()[0].get_text() == "M6"
    _ok(fig)


def test_heatmap_one_mode_uses_one_order(star):
    s, m, _ = star
    fig = viz.heatmap(m, relation="dsm")
    ax = fig.axes[0]
    xs = [t.get_text() for t in ax.get_xticklabels()]
    ys = [t.get_text() for t in ax.get_yticklabels()]
    assert xs == ys == [s.sets["part"].labels[i] for i in m.orders_["part"]]
    _ok(fig)


def test_heatmap_cells_and_exceptions():
    m = np.array([[1, 1, 0, 0], [1, 1, 0, 1], [0, 0, 1, 1], [1, 0, 1, 1]], float)
    fig = viz.heatmap(m, cells=(np.array([0, 0, 1, 1]), np.array([0, 0, 1, 1])), highlight_exceptions="all")
    ax = fig.axes[0]
    from matplotlib.collections import PatchCollection

    cols = [c for c in ax.collections if isinstance(c, PatchCollection)]
    assert len(cols[0].get_paths()) == 2  # (1, 3) and (3, 0) lie outside their cells
    assert "2 outlined squares" in viz.caption(fig)
    _ok(fig)


def test_heatmap_hides_labels_when_too_small_and_bins():
    rng = np.random.default_rng(3)
    big = (rng.random((150, 140)) < 0.05).astype(float)
    fig = viz.heatmap(big)
    assert len(fig.axes[0].get_yticklabels()) == 0
    _ok(fig)
    fig = viz.heatmap(big, max_elements=100)
    assert "bins" in viz.caption(fig)
    _ok(fig)


def test_heatmap_into_given_axes(df):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3))
    out = viz.heatmap(df, ax=axes[1], colorbar=False)
    assert out is fig
    _ok(fig)


# ------------------------------------------------------------------- mosaic
def test_mosaic_single_relation_is_a_heatmap(df):
    s = Schema.from_matrices({("machine", "part"): df})
    fig = viz.mosaic(s)
    assert len(fig.axes) == 1  # binary: no colour bar
    assert "crossings" in fig.axes[0].get_title(loc="left")
    assert len(fig.axes[0].get_images()) == 1
    _ok(fig)


def test_mosaic_compact_draws_only_filled_blocks(star, chain):
    s, m, truth = star
    fig = viz.mosaic(m, cells=truth)
    blocks = [a for a in fig.axes if a.get_images()]
    assert len(blocks) == len(s.relations)  # star: machine x {part, operator} and the part DSM
    _ok(fig)
    rows, cols, place = static._compact_layout(chain[0], chain[2], chain[0].relations)
    assert len(rows) * len(cols) == 4 and len(place) == 3  # staircase
    fig = viz.mosaic(chain[1])
    assert len([a for a in fig.axes if a.get_images()]) == 3
    _ok(fig)
    fig = viz.mosaic(m, layout="full")
    assert len(fig.axes) == 1
    _ok(fig)
    with pytest.raises(ValueError):
        viz.mosaic(m, layout="nope")


def test_mosaic_old_signature_still_works(star):
    s, m, truth = star
    _ok(viz.mosaic((s, m.orders_), truth, ["part", "machine"], mirror=False, labels=False, theme="pe"))


# ------------------------------------------------------------- block matrix
def test_block_matrix_links_and_pattern(star, chain):
    s, m, _ = star
    fig = viz.block_matrix(m)
    texts = {t.get_text() for t in fig.axes[0].texts}
    assert {"machine (12)", "part (15)", "operator (6)"} <= texts
    _ok(fig)
    fig = viz.block_matrix(chain[0], mode="blocks")
    names = [t.get_text() for t in fig.axes[0].texts]
    assert sum("(transposed)" in t for t in names) == 3
    _ok(fig)
    with pytest.raises(ValueError):
        viz.block_matrix(m, mode="x")


# ---------------------------------------------------------------- bipartite
def test_bipartite_counts_and_dots(df):
    fig = viz.bipartite(df)
    n = int(metrics.crossings(TABLE, weighted=False))
    assert fig._suptitle.get_text() == f"{n} crossings"
    dots = [c for c in fig.axes[0].collections if c.get_offsets().shape[0] == n and c.get_zorder() == 4]
    assert dots, "one dot per crossing"
    _ok(fig)


def test_bipartite_annotations_and_options(df, star):
    fig = viz.bipartite(df, annotate="positions")
    texts = [t.get_text() for t in fig.axes[0].texts]
    assert texts.count("7") >= 1 and "M1" in texts
    _ok(fig)
    fig = viz.bipartite(df, annotate="barycentres")
    assert "3.33" in [t.get_text() for t in fig.axes[0].texts]
    _ok(fig)
    fig = viz.bipartite(df, annotate="crossings", orientation="horizontal")
    nums = [int(t.get_text()) for t in fig.axes[0].texts if t.get_text().isdigit()]
    assert sum(nums) == 4 * int(metrics.crossings(TABLE, weighted=False))  # every crossing counted at 4 ends
    _ok(fig)
    fig = viz.bipartite(df, highlight=["P3"])
    assert fig._suptitle.get_text().startswith("links of P3")
    _ok(fig)
    _, m, _ = star
    fig = viz.bipartite(m, relation="uses", weights="both", element_weights="degree")
    sizes = [c.get_sizes() for c in fig.axes[0].collections if c.get_zorder() == 5]
    assert len(np.unique(np.round(sizes[0], 3))) > 1  # node size follows the weights
    _ok(fig)
    _ok(viz.bipartite(m, relation="dsm"))  # one-mode and signed
    with pytest.raises(ValueError):
        viz.bipartite(df, orientation="diagonal")
    with pytest.raises(ValueError):
        viz.bipartite(df, annotate="nonsense")


def test_bipartite_compare_titles(df):
    orders = {"recorded": (np.arange(6), np.arange(7)), "reversed": (np.arange(6)[::-1], np.arange(7))}
    fig = viz.bipartite_compare(df, orders, ncols=2)
    titles = [a.get_title() for a in fig.axes if a.get_title()]
    for (name, (ro, co)), t in zip(orders.items(), titles):
        assert t == f"{name}\n{int(metrics.crossings(TABLE, ro, co, weighted=False))} crossings"
    _ok(fig)


def test_sweep_steps_follow_the_barycentre(df):
    fig = viz.sweep_steps(df, n_steps=3)
    titles = [a.get_title() for a in fig.axes if a.get_title()]
    assert len(titles) == 4 and titles[0].startswith("Start")
    # first half-step: rows sorted by the barycentre of their columns
    b = layered._barycentres(static.sp.csr_matrix(TABLE), np.arange(7), False)
    ro = np.asarray(sorted(range(6), key=lambda i: (b[i], i)))
    n1 = int(metrics.crossings(TABLE, ro, np.arange(7), weighted=False))
    assert titles[1].endswith(f"{n1} crossings")
    _ok(fig)
    _ok(viz.sweep_steps(TABLE, n_steps=2, method="median", first="columns", theme="pe"))
    with pytest.raises(ValueError):
        viz.sweep_steps(TABLE, method="spectral")


# ------------------------------------------------------------- multipartite
def test_multipartite_layers_arcs_and_counts(star, chain):
    s, m, truth = star
    fig = viz.multipartite(m, cells=truth)
    ax = fig.axes[0]
    texts = " ".join(t.get_text() for t in ax.texts)
    c_uses = metrics.crossings(s.relation("uses").matrix, m.orders_["machine"], m.orders_["part"],
                               weighted=False)
    assert f"uses: {int(c_uses)} crossings" in texts
    assert any(isinstance(p, Arc) for p in ax.patches)  # the part DSM as arcs
    _ok(fig)
    assert layered._layer_path(chain[0], chain[2]) in (chain[2], chain[2][::-1])
    fig = viz.multipartite(chain[1], orientation="horizontal", show_crossings=False)
    _ok(fig)
    fig = viz.multipartite(m, layers=["operator", "part", "machine"], one_mode="none")
    assert "not drawn" in viz.caption(fig) and "staffed" in viz.caption(fig)
    _ok(fig)


# ----------------------------------------------------------------- alluvial
def test_alluvial_swaps_and_labels():
    orders = {"t1": [0, 1, 2, 3], "t2": [1, 0, 2, 3], "t3": [1, 0, 3, 2]}
    fig = viz.alluvial(orders, labels=list("abcd"))
    texts = [t.get_text() for t in fig.axes[0].texts]
    assert texts.count("1 swap") == 2
    _ok(fig)
    fig = viz.alluvial([["a", "b", "c"], ["b", "a", "d"]], highlight=["a"], weights=None)
    texts = [t.get_text() for t in fig.axes[0].texts]
    assert "d" in texts and "c" in texts  # an element entering and one leaving are labelled
    _ok(fig)
    _ok(viz.alluvial(list(orders.values()), highlight=2, weights=[1, 2, 3, 4], theme="pe"))


# --------------------------------------------------------------------- html
def test_html_linked_views_and_pinning(star, tmp_path):
    s, m, truth = star
    p = viz.to_html(m, tmp_path / "page.html", cells=truth)
    text = open(p, encoding="utf-8").read()
    assert "https://" not in text and "http://" not in text.replace("http://www.w3.org/2000/svg", "")
    blob = re.search(r'<script type="application/json" id="cocross-data">(.*?)</script>', text, re.S).group(1)
    data = json.loads(blob)
    assert data["canPin"] is True
    assert set(data["layers"]) == {"machine", "part", "operator"}
    for r in data["relations"]:
        assert {"expected", "strength", "complete", "binary"} <= set(r)
        rel = s.relation(r["name"])
        assert r["expected"] == pytest.approx(metrics.expected_crossings(rel.matrix))
    for token in ("function sweep(", "function relCrossings(", 'id="layers"', 'id="reorder"', "reset orders"):
        assert token in text
    assert data["sets"][0]["weights"] is not None  # element weights reach the tooltips


def test_html_large_schema_does_not_offer_pinning(tmp_path):
    rng = np.random.default_rng(7)
    s = Schema()
    s.add_relation("a", "b", (rng.random((1500, 900)) < 0.002).astype(float))
    data_text = open(viz.to_html(s, tmp_path / "big.html", max_elements=3000), encoding="utf-8").read()
    blob = re.search(r'id="cocross-data">(.*?)</script>', data_text, re.S).group(1)
    assert json.loads(blob)["canPin"] is False


# ------------------------------------------------------ polish (agent V): figsize, ax, fitted labels
from cocross import datasets  # noqa: E402

W_BOOK = 4.98


@pytest.fixture(scope="module")
def polish():
    out = {}
    s, _ = datasets.make_cell_formation(n_machines=16, n_parts=30, n_operators=8, random_state=3)
    out["cf"] = (s, CoCross(random_state=0).fit(s))
    s, _ = datasets.traceability_qfd()
    out["qfd"] = (s, CoCross(random_state=0).fit(s))
    s = datasets.product_knowledge_graph()
    out["kg"] = (s, CoCross(random_state=0).fit(s))
    return out


def _boxes(fig, texts):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    return [t.get_window_extent(r) for t in texts if t.get_visible() and t.get_text().strip()]


def _overlap(boxes, tol=1.0):
    """Pairs of display boxes that overlap by more than ``tol`` pixels in both directions."""
    hits = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if min(a.x1, b.x1) - max(a.x0, b.x0) > tol and min(a.y1, b.y1) - max(a.y0, b.y0) > tol:
                hits.append((i, j))
    return hits


def test_views_take_figsize_and_ax(polish):
    s, m = polish["cf"]
    sq, mq = polish["qfd"]
    rng = np.random.default_rng(0)
    orders = {f"t{t}": rng.permutation(10) for t in range(4)}
    iv = np.column_stack([np.arange(10.0), np.arange(10.0) + 3])
    conf = rng.integers(0, 9, (6, 6))
    X = pd.DataFrame(rng.normal(size=(12, 5)), columns=list("abcde"))
    calls = {
        "schema_graph": lambda **k: viz.schema_graph(m, **k),
        "radial": lambda **k: viz.radial(mq, **k),
        "parallel_lists": lambda **k: viz.parallel_lists(mq, ["requirement", "function", "component"], **k),
        "convergence": lambda **k: viz.convergence(m, **k),
        "rank_bump": lambda **k: viz.rank_bump(orders, **k),
        "rank_intervals": lambda **k: viz.rank_intervals(iv, **k),
        "conflict_map": lambda **k: viz.conflict_map(conf, **k),
        "alluvial": lambda **k: viz.alluvial(orders, **k),
    }
    multi = {
        "chain": lambda **k: viz.chain(mq, ["requirement", "function", "component"], **k),
        "star": lambda **k: viz.star(m, "machine", **k),
        "before_after": lambda **k: viz.before_after(s, m, **k),
        "component_maps": lambda **k: viz.component_maps(X, goal="a", **k),
        "small_multiples": lambda **k: viz.small_multiples([m, m, m], ncols=3, **k),
        "aggregated": lambda **k: viz.aggregated(m, **k),
    }
    for name, call in {**calls, **multi}.items():
        fig = call(figsize=(W_BOOK, 3.0))
        assert tuple(np.round(fig.get_size_inches(), 2)) == (W_BOOK, 3.0), name
        _ok(fig)
    for name, call in calls.items():
        fig0, axes = plt.subplots(1, 2, figsize=(8, 3.5))
        fig = call(ax=axes[1])
        assert fig is fig0 and (axes[1].has_data() or axes[1].texts or axes[1].patches), name
        _ok(fig)


def test_schema_graph_fills_figure_without_overlaps(polish):
    s, m = polish["kg"]
    assert s.kind() == "tree"
    for obj in (s, m):
        fig = viz.schema_graph(obj, figsize=(W_BOOK, 2.8))
        ax = fig.axes[0]
        nodes = [t for t in ax.texts if "elements" in t.get_text()]
        assert len(nodes) == len(s.sets)
        assert not _overlap(_boxes(fig, nodes))
        assert ax.get_position().width * W_BOOK > 0.7 * (W_BOOK - (0.8 if obj is m else 0.0))
        _ok(fig)
    pos = {name: (i, 0) for i, name in enumerate(s.sets)}
    fig = viz.schema_graph(s, pos=pos, figsize=(W_BOOK, 2.0))
    xs = {t.get_text().split("\n")[0]: t.get_position()[0] for t in fig.axes[0].texts
          if "elements" in t.get_text()}
    assert [xs[name] for name in s.sets] == sorted(xs.values())
    _ok(fig)
    fig = viz.schema_graph(s, pos={"Product": (0, 0), "Market": (5, 0)})  # partial: others placed around
    _ok(fig)


def test_mosaic_compact_narrow_block_labels(polish):
    _, m = polish["cf"]
    fig = viz.mosaic(m, figsize=(4.9, 2.9))
    for ax in fig.axes:
        ticks = [t for t in ax.get_xticklabels() if t.get_text()]
        if ticks:
            assert not _overlap(_boxes(fig, ticks)), "column labels overlap"
    _ok(fig)


def test_multipartite_gap_notes_do_not_overlap(polish):
    _, m = polish["cf"]
    fig = viz.multipartite(m, layers=["part", "machine", "operator", "machine", "part"], figsize=(5.0, 4.0))
    ax = fig.axes[0]
    notes = [t for t in ax.texts if "crossings" in t.get_text()]
    assert not _overlap(_boxes(fig, notes))
    assert "routing 712" in viz.caption(fig).replace(",", "") or any("712" in t.get_text() for t in notes)
    assert "crossings: routing" in viz.caption(fig)
    _ok(fig)


def test_small_multiples_short_notes():
    from cocross import dynamic

    ss, _ = datasets.supplier_timeline(random_state=0)
    fits = dynamic.fit_sequence(ss[:3], temporal_coupling=0.25, random_state=0)
    fig = viz.small_multiples(fits, relation="supplies", ncols=3, figsize=(W_BOOK, 2.2))
    labs = [ax.xaxis.label for ax in fig.axes if ax.get_xlabel()]
    assert labs and all("% of pairs" in t.get_text() and "swapped" in t.get_text() for t in labs)
    heads = [ax.title for ax in fig.axes] + [ax._left_title for ax in fig.axes]
    assert not _overlap(_boxes(fig, labs)) and not _overlap(_boxes(fig, heads))
    _ok(fig)


def test_block_matrix_set_captions_fit(polish):
    for key, size in (("kg", (4.6, 4.5)), ("qfd", (3.4, 3.4))):
        _, m = polish[key]
        fig = viz.block_matrix(m, figsize=size)
        ax = fig.axes[0]
        caps = [t for t in ax.texts if t.get_fontweight() == "bold"]
        assert caps
        assert not _overlap(_boxes(fig, caps)), key
        _ok(fig)
    fig = viz.block_matrix(polish["kg"][0], mode="blocks", figsize=(3.0, 3.0))
    _ok(fig)


def test_radial_labels_thinned_on_small_figures(polish):
    _, m = polish["qfd"]
    fig = viz.radial(m, figsize=(3.5, 3.5))
    ax = fig.axes[0]
    fig.canvas.draw()
    labs = [t for t in ax.texts if t.get_fontweight() != "bold"]
    assert labs and min(t.get_fontsize() for t in labs) >= 5.0
    by_rot: dict[float, list] = {}
    for t in labs:
        by_rot.setdefault(round(t.get_rotation(), 1), []).append(t)
    for group in by_rot.values():  # labels of one axis: anchors at least one font height apart
        pts = np.array([ax.transData.transform(t.get_position()) for t in group]) * 72 / fig.dpi
        if len(pts) > 1:
            d = np.hypot(*np.diff(pts[np.argsort(pts[:, 1])], axis=0).T)
            assert d.min() >= 0.8 * min(t.get_fontsize() for t in group)
    _ok(fig)
    _ok(viz.radial(m, labels=True, figsize=(2.5, 2.5)))
