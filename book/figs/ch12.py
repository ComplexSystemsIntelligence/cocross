"""Figures and numbers of chapter 12, A catalogue of views.

Every figure is drawn by a function of ``cocross.viz``; this script only chooses the data,
the parameters and the panel arrangement. The interactive page is written with
``viz.to_html`` and photographed in headless Chromium (playwright).
"""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import running_example as rx
from _common import FIG, num, plt
from _common import save as _save

from cocross import CoCross, Schema, cells, datasets, mcdm, metrics, rank, viz
from cocross.dynamic import fit_sequence, temporal_drift

CACHE = pathlib.Path(__file__).resolve().parent / "cache"
CACHE.mkdir(exist_ok=True)


GENERIC = ("Radial layout", "Parallel lists", "Sankey bands", "Schema:", "Convergence",
           "Rank intervals", "Rank changes", "Rank flows", "Conflict map", "Component maps",
           "Aggregated", "Multipartite drawing", "Block matrix", "Mosaic of", "Staircase",
           "Star around", "Relation ", "Barycentre sweep", "Median sweep")


def save(fig, name):  # noqa: F811 - house style: no generic titles inside figures
    """Remove the generic title a view writes (the caption carries it), then save."""
    sup = getattr(fig, "_suptitle", None)
    if sup is not None:
        sup.set_text("")
    for ax in fig.axes:
        for loc in ("left", "center"):
            if ax.get_title(loc=loc).startswith(GENERIC):
                ax.set_title("", loc=loc)
        for txt in list(ax.texts):
            if txt.get_text().startswith(GENERIC):
                txt.set_text("")
    for txt in list(fig.texts):
        if txt.get_text().startswith(GENERIC):
            txt.set_text("")
    import re
    for ax in fig.axes:
        lab = ax.get_xlabel()
        hit = re.match(r"order change of [^:]+: (\d+%) of pairs", lab)
        if hit:
            ax.set_xlabel(f"{hit.group(1)} of pairs swapped", fontsize=6.5)
    _save(fig, name)


def _rx_frame(values: str = "binary") -> pd.DataFrame:
    w, m, p = rx.table(values)
    return pd.DataFrame(w, index=m, columns=p)


def _rx_model() -> CoCross:
    return CoCross(random_state=0).fit(rx.schema())


def _cellform(n_operators: int = 0, seed: int = 0):
    s, truth = datasets.make_cell_formation(n_machines=16, n_parts=30, n_cells=4,
                                            n_operators=n_operators, random_state=seed)
    m = CoCross(random_state=0).fit(s)
    return s, truth, m


SHORT = {"requirement": "req", "characteristic": "char", "function": "func",
         "component": "comp", "test": "test"}


def _short(s: Schema, names: dict | None = None) -> Schema:
    """A copy of a schema with labels cut to their code (R01 ...) and optional set names."""
    names = names or {}
    out = Schema()
    for k, es in s.sets.items():
        out.add_set(names.get(k, k), labels=[str(x).split()[0] for x in es.labels],
                    weights=es.weights)
    for r in s.relations:
        out.add_relation(names.get(r.source, r.source), names.get(r.target, r.target), r.matrix,
                         name=r.name, role=r.role, coupling=r.coupling, weight=r.weight,
                         signed=r.signed)
    return out


def _trace(names: dict | None = None):
    s, truth = datasets.traceability_qfd(random_state=0)
    s = _short(s, names)
    m = CoCross(method="median", random_state=0).fit(s)
    return s, truth, m


# ---------------------------------------------------------------- two-layer drawings

def fig_bipartite_pair() -> None:
    df = _rx_frame()
    m = _rx_model()
    s0 = rx.schema(element_weights=False)
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.37))
    viz.bipartite((s0, {"machines": np.arange(6), "parts": np.arange(7)}), annotate="crossings",
                  ax=axes[0], title="(a) recorded order")
    viz.bipartite((s0, m.orders_), annotate="crossings", ax=axes[1], title="(b) co-ordered")
    fig.tight_layout()
    save(fig, "ch12_bipartite_pair")
    num("ch12_rx_recorded", metrics.crossings(df.to_numpy()))
    num("ch12_rx_coordered", m.crossings_["uses"])
    num("ch12_rx_planted", metrics.crossings(df.to_numpy(), *rx.planted_orders()))


def fig_bipartite_options() -> None:
    m = _rx_model()
    sc = rx.schema("counts")
    fig, axes = plt.subplots(2, 2, figsize=(4.98, 4.27))
    axes = axes.ravel()
    viz.bipartite((sc, m.orders_), weights="both", ax=axes[0], title="(a) weights")
    viz.bipartite((rx.schema(), m.orders_), highlight=["P6"], ax=axes[1],
                  title="(b) highlight P6")
    viz.bipartite((rx.schema(), m.orders_), annotate="barycentres", ax=axes[2],
                  title="(c) barycentres")
    ss, _ = datasets.make_signed(n_rows=6, n_cols=7, n_blocks=2, random_state=3)
    ms = CoCross(random_state=0).fit(ss)
    viz.bipartite(ms, ax=axes[3], title="(d) signed links")
    fig.tight_layout()
    save(fig, "ch12_bipartite_options")
    num("ch12_rx_weighted", metrics.crossings(sc.relations[0].matrix, m.orders_["machines"],
                                              m.orders_["parts"]))


def fig_bipartite_horizontal() -> None:
    df = _rx_frame()
    m = _rx_model()
    fig = viz.bipartite((rx.schema(), m.orders_), orientation="horizontal", annotate="positions",
                        figsize=(4.98, 1.50))
    save(fig, "ch12_bipartite_horizontal")
    del df


def fig_compare() -> None:
    df = _rx_frame()
    w = df.to_numpy()
    m = _rx_model()
    deg_r = np.argsort(-w.sum(1), kind="stable")
    deg_c = np.argsort(-w.sum(0), kind="stable")
    alpha = (np.arange(6), np.arange(7))
    orders = {"recorded": alpha, "by degree": (deg_r, deg_c), "planted": rx.planted_orders(),
              "co-ordered": (m.orders_["machines"], m.orders_["parts"])}
    fig = viz.bipartite_compare(df, orders, ncols=2)
    fig.set_size_inches(4.98, 4.6)
    save(fig, "ch12_compare")
    num("ch12_rx_degree", metrics.crossings(w, deg_r, deg_c))


def fig_sweep() -> None:
    fig = viz.sweep_steps(_rx_frame(), n_steps=3, ncols=2)
    import re
    counts = [int(re.search(r"(\d+) crossings", ax.get_title()).group(1)) for ax in fig.axes
              if re.search(r"(\d+) crossings", ax.get_title())]
    for k, v in enumerate(counts):
        num(f"ch12_sweep_{k}", v)
    save(fig, "ch12_sweep")


# ---------------------------------------------------------------- one relation as a matrix

def fig_heatmap_cells() -> None:
    s, truth, m = _cellform()
    c = cells.segment(m, on="machine")
    fig = viz.heatmap(m, cells=c, highlight_exceptions="all", figsize=(4.98, 2.85))
    save(fig, "ch12_heatmap_cells")
    met = cells.cell_metrics(m, c)
    num("ch12_cf_cells", c.n_cells)
    num("ch12_cf_exceptional", met["exceptional"])
    num("ch12_cf_voids", met["voids"])
    num("ch12_cf_efficacy", met["grouping_efficacy"])
    num("ch12_cf_ratio", m.crossing_ratios_[s.relations[0].name])


def fig_heatmap_small() -> None:
    m = _rx_model()
    sc = rx.schema("counts")
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.21), gridspec_kw={"width_ratios": [1, 1.25]})
    viz.heatmap((sc, m.orders_), ax=axes[0], colorbar=True, title="(a) weighted table")
    ss, _ = datasets.make_signed(n_rows=16, n_cols=16, one_mode=True, n_blocks=3, random_state=0)
    ms = CoCross(random_state=0).fit(ss)
    viz.heatmap(ms, ax=axes[1], title="(b) signed one-mode table")
    num("ch12_signed_ratio", list(ms.crossing_ratios_.values())[0])
    W = ms.schema_.relations[0].matrix
    W = W.toarray() if hasattr(W, "toarray") else np.asarray(W)
    o = ms.orders_[list(ms.schema_.sets)[0]]
    pos = np.empty(len(o))
    pos[o] = np.arange(len(o))
    iu = np.triu_indices(len(o), 1)
    d = np.abs(pos[:, None] - pos[None, :])[iu]
    num("ch12_signed_dpos", float(d[W[iu] > 0].mean()))
    num("ch12_signed_dneg", float(d[W[iu] < 0].mean()))
    fig.tight_layout()
    save(fig, "ch12_heatmap_small")


# ---------------------------------------------------------------- many relations as matrices

def fig_mosaic_star() -> None:
    s, truth, m = _cellform(n_operators=8)
    c = cells.segment(m, on="machine")
    fig = viz.mosaic(m, cells=c, figsize=(4.98, 2.61))
    save(fig, "ch12_mosaic_star")
    num("ch12_cfo_ratio_ops", m.crossing_ratios_[s.relations[1].name])


def fig_mosaic_trace() -> None:
    s, truth = _star_dsm()
    m = CoCross(random_state=0).fit(s)
    fig = viz.mosaic(m, figsize=(4.98, 4.0))
    save(fig, "ch12_mosaic_trace")
    s2, _, _ = _trace()
    num("ch12_trace_sets", len(s2.sets))
    num("ch12_trace_rels", len(s2.relations))
    num("ch12_dsm_ratio_bom", m.crossing_ratios_["assembly"])


def fig_block_matrix() -> None:
    s, truth = datasets.make_chain(sizes=(12, 16, 14, 10), n_blocks=3, random_state=0)
    m = CoCross(random_state=0).fit(s)
    fig = viz.block_matrix(m, figsize=(3.4, 3.4))
    save(fig, "ch12_block_links")
    spec = [("M", "P", "uses"), ("M", "O", "runs"), ("M", "T", "needs"), ("P", "P", "BOM")]
    s2, _ = datasets.make_multipartite(spec, sizes={"M": 10, "P": 14, "O": 6, "T": 8},
                                       random_state=0)
    fig = viz.block_matrix(s2, mode="blocks", figsize=(3.4, 3.4))
    save(fig, "ch12_block_pattern")


def fig_mosaic_full() -> None:
    s, truth = datasets.make_chain(sizes=(12, 16, 14, 10), n_blocks=3, random_state=0)
    for k, es in s.sets.items():
        es.labels = [f"{k.lower()}{i + 1}" for i in range(es.n)]
    m = CoCross(random_state=0).fit(s)
    fig = viz.mosaic(m, layout="full", figsize=(3.4, 3.4))
    save(fig, "ch12_mosaic_full")
    fig = viz.mosaic(m, figsize=(4.98, 5.0))
    save(fig, "ch12_mosaic_chain")


def fig_chain() -> None:
    s, truth, m = _trace()
    c = cells.joint_segment(m, on="component", n_cells=4)
    fig = viz.chain(m, path=["requirement", "function", "component", "test"], cells=c,
                    figsize=(4.98, 4.9))
    save(fig, "ch12_chain")
    num("ch12_trace_comp_cells", c.n_cells)


def fig_star() -> None:
    s, truth, m = _cellform(n_operators=8)
    c = cells.segment(m, on="machine")
    fig = viz.star(m, centre="machine", cells=c, figsize=(4.98, 2.5))
    save(fig, "ch12_star")


# ---------------------------------------------------------------- many layers of nodes

def fig_multipartite_chain() -> None:
    m = CoCross(random_state=0).fit(rx.chain_schema())
    fig = viz.multipartite(m, figsize=(4.98, 2.53))
    save(fig, "ch12_multipartite_chain")
    for r, v in m.crossings_.items():
        num(f"ch12_rxchain_{r}", v)


def fig_multipartite_trace() -> None:
    spec = [("feature", "module", "implements"), ("module", "module", "calls"),
            ("module", "developer", "owns"), ("developer", "team", "member"),
            ("feature", "feature", "depends")]
    s, truth = datasets.make_multipartite(spec, k=3, density=0.55, noise=0.04,
                                          sizes={"feature": 9, "module": 12, "developer": 10,
                                                 "team": 4}, random_state=1)
    m = CoCross(random_state=0).fit(s)
    fig = viz.multipartite(m, figsize=(4.98, 2.85))
    save(fig, "ch12_multipartite_trace")
    for r, v in m.crossings_.items():
        num(f"ch12_mp_{r}", v)


def fig_parallel() -> None:
    s, truth = datasets.make_chain(sizes=(10, 14, 12), n_blocks=3, density=0.55, random_state=1)
    m = CoCross(random_state=0).fit(s)
    sets = list(s.sets)
    c = cells.segment(m, on=sets[1])
    fig = viz.parallel_lists(m, sets=sets, bundles=c, figsize=(2.4, 2.8))
    save(fig, "ch12_parallel_bundles")
    fig = viz.parallel_lists(m, sets=sets, bundles=c, sankey=True, figsize=(2.4, 2.8))
    save(fig, "ch12_parallel_sankey")


def fig_radial() -> None:
    s, truth = datasets.make_cycle(sizes=(10, 12, 10, 12), n_blocks=3, random_state=0)
    m = CoCross(random_state=0).fit(s)
    fig = viz.radial(m, figsize=(2.4, 2.4))
    save(fig, "ch12_radial")
    st, _ = datasets.make_cycle(sizes=(10, 12, 10, 12), n_blocks=3, twist=True, random_state=0)
    mt = CoCross(random_state=0).fit(st)
    fig = viz.radial(mt, figsize=(2.4, 2.4))
    save(fig, "ch12_radial_twist")
    num("ch12_cycle_obj", m.objective_)
    num("ch12_cycle_twist_obj", mt.objective_)
    for key, mm in [("plain", m), ("twist", mt)]:
        r = mm.crossing_ratios_
        worst = max(r, key=r.get)
        num(f"ch12_cycle_{key}_worst", worst)
        num(f"ch12_cycle_{key}_worst_ratio", r[worst])
        num(f"ch12_cycle_{key}_max_ratio_others",
            max(v for k, v in r.items() if k != worst))


# ---------------------------------------------------------------- diagnostic views

def _star_dsm():
    spec = [("machine", "part", "uses"), ("machine", "operator", "runs"),
            ("machine", "tool", "needs"), ("part", "part", "assembly")]
    s, truth = datasets.make_multipartite(spec, sizes={"machine": 10, "part": 14, "operator": 6,
                                                       "tool": 8}, noise=0.08, random_state=0)
    return s, truth


def fig_schema_graph() -> None:
    s, truth = _star_dsm()
    m = CoCross(random_state=0).fit(s)
    fig = viz.schema_graph(m, figsize=(4.98, 2.7))
    save(fig, "ch12_schema_ratio")
    from cocross.context import tension
    tn = tension(s, m.orders_)
    r = m.crossing_ratios_
    best, worst = min(r, key=r.get), max(r, key=r.get)
    num("ch12_sg_best", best)
    num("ch12_sg_best_ratio", r[best])
    num("ch12_sg_worst", worst)
    num("ch12_sg_worst_ratio", r[worst])
    num("ch12_sg_worst_tension", tn[worst])
    num("ch12_sg_best_tension", tn[best])
    s2, _, m2 = _trace()
    tn2 = tension(s2, m2.orders_)
    num("ch12_trace_roof_tension", tn2["roof"])
    num("ch12_trace_roof_ratio", m2.crossing_ratios_["roof"])


def fig_convergence() -> None:
    s, truth = datasets.make_chain(sizes=(60, 80, 50, 70), n_blocks=4, noise=0.08, random_state=0)
    models = [CoCross(n_init=1, random_state=0).fit(s),
              CoCross(method="median", n_init=1, random_state=0).fit(s),
              CoCross(init="random", n_init=1, random_state=0).fit(s)]
    names = ["barycentre, spectral start", "median, spectral start", "barycentre, random start"]
    fig = viz.convergence(models, names=names, figsize=(4.2, 2.6))
    save(fig, "ch12_convergence")
    for k, mm in zip(["bary", "median", "random"], models):
        num(f"ch12_conv_{k}", mm.objective_)


def fig_before_after() -> None:
    s, truth, m = _cellform()
    fig = viz.before_after(s, m, figsize=(4.98, 2.3))
    for ax, ttl in zip(fig.axes[:2], ["(a) recorded order", "(b) co-ordered"]):
        ax.set_title(ttl, fontsize=8, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
    save(fig, "ch12_before_after")
    r = s.relations[0]
    num("ch12_cf_before", metrics.crossings(r.matrix))
    num("ch12_cf_after", m.crossings_[r.name])


# ---------------------------------------------------------------- ranking views

CITY_INDICATORS = ["income", "jobs", "patents", "tourism", "green", "air", "rent", "commute"]


def _cities():
    """A synthetic benchmark of 30 cities on 8 indicators (larger is better on every one).

    Two latent factors, economic strength and quality of life, pull the indicators in different
    directions, so that the rankings disagree in a controlled way.
    """
    rng = np.random.default_rng(12)
    n = 30
    econ, life = rng.normal(size=n), rng.normal(size=n)
    load = np.array([[1.0, 0.1], [0.8, 0.3], [0.9, -0.2], [0.5, 0.4], [-0.3, 0.9], [-0.5, 0.8],
                     [-0.8, 0.3], [-0.6, 0.5]])
    raw = np.c_[econ, life] @ load.T + 0.45 * rng.normal(size=(n, 8))
    X = (raw - raw.min(0)) / (raw.max(0) - raw.min(0))
    labels = [f"C{k + 1:02d}" for k in range(n)]
    df = pd.DataFrame(X, index=labels, columns=CITY_INDICATORS)
    s = Schema()
    s.add_set("city", labels=labels)
    s.add_set("indicator", labels=CITY_INDICATORS)
    s.add_relation("city", "indicator", X, name="score")
    return df, s


def fig_rank_bump() -> None:
    df, s = _cities()
    X = df.to_numpy()
    weights = {"equal": np.ones(8), "economy": np.r_[3, 3, 3, 1, 1, 1, 1, 1],
               "liveability": np.r_[1, 1, 1, 1, 3, 3, 3, 3], "cost of living": np.r_[1, 1, 1, 1, 1, 1, 4, 4]}
    orders = [np.argsort(-(X @ w), kind="stable") for w in weights.values()]
    fig = viz.rank_bump(orders, labels=list(df.index), names=list(weights), highlight=5,
                        figsize=(4.3, 3.9))
    save(fig, "ch12_rank_bump")
    d = [rank.kendall_tau_distance(orders[0], o, normalized=True) for o in orders[1:]]
    num("ch12_bump_maxdist", max(d))
    num("ch12_bump_n", X.shape[0])
    places = np.array([np.argsort(o) + 1 for o in orders])
    mover = int(np.argmax(places.max(0) - places.min(0)))
    num("ch12_bump_mover", df.index[mover])
    for k, nm in enumerate(["equal", "econ", "live", "cost"]):
        num(f"ch12_bump_mover_{nm}", int(places[k, mover]))


def fig_rank_intervals() -> None:
    df, s = _cities()
    path = CACHE / "ch12_intervals_city.pkl"
    if path.exists():
        iv = pd.read_pickle(path)
    else:
        iv = rank.rank_intervals(s, "city", n_boot=40, random_state=0, n_init=2)
        iv.to_pickle(path)
    fig = viz.rank_intervals(iv.sort_values("rank").reset_index(drop=True), figsize=(4.98, 3.9))
    save(fig, "ch12_rank_intervals")
    num("ch12_iv_median_width", float(np.median(iv["width"])))
    num("ch12_iv_max_width", float(np.max(iv["width"])))
    num("ch12_iv_widest", iv.loc[iv["width"].idxmax(), "label"])


def fig_alluvial() -> None:
    schemas, truth = datasets.make_temporal(n_periods=5, n_rows=14, n_cols=12, n_blocks=3,
                                            drift=0.15, random_state=2)
    models = fit_sequence(schemas, temporal_coupling=0.1, random_state=0, n_init=2)
    rows = list(schemas[0].sets)[0]
    orders = {f"t{t + 1}": mm.orders_[rows] for t, mm in enumerate(models)}
    lab = schemas[0].sets[rows].labels
    fig = viz.alluvial(orders, labels=lab, highlight=[0], figsize=(4.98, 2.21))
    save(fig, "ch12_alluvial")
    dr = temporal_drift([mm.orders_ for mm in models], set_name=rows)
    num("ch12_alluvial_drift_max", float(np.max(dr)))
    p0 = [int(np.flatnonzero(o == 0)[0]) + 1 for o in orders.values()]
    num("ch12_alluvial_unit0", ", ".join(map(str, p0)))


def fig_conflict_map() -> None:
    df, s = _cities()
    cm = mcdm.conflict_matrix(df, normalized=True)
    fig = viz.conflict_map(cm, figsize=(4.0, 3.6))
    save(fig, "ch12_conflict_map")
    v = cm.to_numpy().copy()
    np.fill_diagonal(v, -1)
    i, j = np.unravel_index(np.argmax(v), v.shape)
    num("ch12_conflict_max", float(v[i, j]) * 100, digits=0)
    num("ch12_conflict_pair", f"{cm.index[i]} and {cm.columns[j]}")
    v[v < 0] = 2
    i, j = np.unravel_index(np.argmin(v), v.shape)
    num("ch12_conflict_min", float(v[i, j]) * 100, digits=0)
    num("ch12_conflict_minpair", f"{cm.index[i]} and {cm.columns[j]}")
    num("ch12_conflict_index", mcdm.conflict_index(df))


def fig_component_maps() -> None:
    df, s = _cities()
    goal = "income"
    fig = viz.component_maps(df, goal=goal, ncols=8, figsize=(4.98, 2.7))
    save(fig, "ch12_component_maps")
    co = viz.component_order(df, goal=goal)
    num("ch12_cm_goal", goal)
    num("ch12_cm_vars", df.shape[1])
    num("ch12_cm_units", df.shape[0])
    num("ch12_cm_keys", ", ".join(sorted(co)))


# ---------------------------------------------------------------- time and size

def fig_small_multiples() -> None:
    schemas, truth = datasets.make_temporal(n_periods=4, n_rows=30, n_cols=20, n_blocks=3,
                                            drift=0.1, random_state=0)
    models = fit_sequence(schemas, temporal_coupling=0.1, random_state=0, n_init=2)
    names = [f"period {t + 1}" for t in range(4)]
    fig = viz.small_multiples(models, names=names, ncols=2, figsize=(4.98, 3.7))
    save(fig, "ch12_small_multiples")
    fig = viz.small_multiples(models, names=names, ncols=2, common="first",
                              figsize=(4.98, 3.7))
    save(fig, "ch12_small_multiples_first")
    rows = list(schemas[0].sets)[0]
    for tc in (0.1, 0.5):
        ms = models if tc == 0.1 else fit_sequence(schemas, temporal_coupling=tc, random_state=0,
                                                   n_init=2)
        k = str(tc).replace(".", "")
        num(f"ch12_sm_ratio_last_{k}", list(ms[-1].crossing_ratios_.values())[0])
        num(f"ch12_sm_drift_last_{k}", float(temporal_drift([mm.orders_ for mm in ms],
                                                            set_name=rows)[-1]))


def fig_aggregated() -> None:
    s, truth = datasets.make_chain(sizes=(600, 800, 500), n_blocks=5, density=0.08, noise=0.01,
                                   random_state=0)
    m = CoCross(n_init=2, random_state=0).fit(s)
    sets = list(s.sets)
    c = cells.segment(m, on=sets[1], n_cells=5)
    fig = viz.aggregated(m, n_bins=30, figsize=(4.98, 2.06))
    save(fig, "ch12_aggregated")
    num("ch12_big_elements", sum(v.n for v in s.sets.values()))
    num("ch12_big_links", int(sum((r.matrix != 0).sum() for r in s.relations)))
    del c


# ---------------------------------------------------------------- the interactive page

def _panels(imgs, name, titles, vertical=False):
    if vertical:
        hs = [im.shape[0] / im.shape[1] for im in imgs]
        fig, axes = plt.subplots(len(imgs), 1, figsize=(4.98, 4.98 * sum(hs) + 0.4),
                                 gridspec_kw={"height_ratios": hs})
    else:
        widths = [im.shape[1] / im.shape[0] for im in imgs]
        fig, axes = plt.subplots(1, len(imgs), figsize=(6.3, 4.98 / sum(widths) + 0.25),
                                 gridspec_kw={"width_ratios": widths})
    for ax, im, ttl in zip(np.atleast_1d(axes), imgs, titles):
        ax.imshow(im, interpolation="lanczos")
        ax.set_title(ttl, fontsize=7.5)
        ax.axis("off")
    fig.subplots_adjust(left=0.005, right=0.995, bottom=0.005, top=0.93 if not vertical else 0.96,
                        wspace=0.03, hspace=0.12)
    fig.savefig(FIG / f"{name}.pdf", dpi=250)
    plt.close(fig)


def fig_html() -> None:
    from playwright.sync_api import sync_playwright

    s, truth = datasets.make_cell_formation(n_machines=12, n_parts=18, n_cells=3,
                                            n_operators=6, random_state=1)
    m = CoCross(random_state=0).fit(s)
    c = cells.segment(m, on="machine")
    html = CACHE / "ch12_page.html"
    viz.to_html(m, html, cells=c, title="Machines, parts and operators")
    scale = 2

    def grab(page, tag):
        path = CACHE / f"ch12_html_{tag}.png"
        page.screenshot(path=str(path), full_page=True)
        img = plt.imread(path)
        boxes = {}
        for key, sel in [("tables", ".panel >> nth=0"), ("layers", ".panel >> nth=1"),
                         ("info", "#info")]:
            bb = page.locator(sel).bounding_box()
            x0, y0 = int(bb["x"] * scale), int(bb["y"] * scale)
            x1, y1 = int((bb["x"] + bb["width"]) * scale), int((bb["y"] + bb["height"]) * scale)
            boxes[key] = img[y0:y1, x0:x1]
        return boxes

    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1100, "height": 2400}, device_scale_factor=scale)
        page.goto(html.resolve().as_uri())
        page.wait_for_timeout(300)
        res = page.evaluate("() => ({js: window.cocross.nowCrossings(),"
                            " py: window.cocross.D.relations.map(r => r.crossings)})")
        load = grab(page, "load")
        nodes = page.locator("#layers circle.node")
        n_op, n_m = s.sets["operator"].n, s.sets["machine"].n
        k = n_op + n_m + 13
        num("ch12_html_part", m.schema_.sets["part"].labels[m.orders_["part"][13]])
        bb = nodes.nth(k).bounding_box()
        page.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
        page.wait_for_timeout(300)
        hl = page.evaluate("() => document.querySelectorAll('.hl').length")
        hover = grab(page, "hover")
        page.mouse.down()
        page.mouse.up()
        page.wait_for_timeout(300)
        page.mouse.move(3, 3)
        page.wait_for_timeout(200)
        st = page.evaluate("() => ({now: window.cocross.nowCrossings(), pins: window.cocross.pins,"
                           " status: document.getElementById('status').innerText})")
        pinned = grab(page, "pinned")
        b.close()
    num("ch12_html_js", int(sum(res["js"])))
    num("ch12_html_py", int(sum(res["py"])))
    num("ch12_html_pinned", int(sum(st["now"])))
    num("ch12_html_highlighted", int(hl))
    pj = int(m.orders_["part"][13])
    num("ch12_html_part_links", int((m.schema_.relations[0].matrix.toarray()[:, pj] != 0).sum()
                                    if hasattr(m.schema_.relations[0].matrix, "toarray")
                                    else (np.asarray(m.schema_.relations[0].matrix)[:, pj] != 0).sum()))
    _panels([load["tables"], load["layers"]], "ch12_html_load",
            ["(a) tables view at load", "(b) layers view at load"])
    _panels([hover["tables"], hover["layers"]], "ch12_html_hover",
            ["(a) tables view, pointer on one part", "(b) layers view, the same part"])
    _panels([pinned["layers"], pinned["info"]], "ch12_html_pinned",
            ["(a) layers view after pinning the part", "(b) status line and crossings per relation"],
            vertical=True)


# ---------------------------------------------------------------- themes and captions

def fig_themes() -> None:
    m = _rx_model()
    sc = rx.schema("counts")
    fig, axes = plt.subplots(1, 3, figsize=(4.98, 1.74))
    custom = viz.get_theme("default")
    import dataclasses

    custom = dataclasses.replace(custom, name="custom", brand="#7A1F5C",
                                 seq=("#FFFFFF", "#E8B7D4", "#B0417F", "#5C0F3D"))
    for ax, th, t in zip(axes, ["default", "pe", custom], ["default", "pe", "custom"]):
        viz.heatmap((sc, m.orders_), ax=ax, theme=th, colorbar=False, title=f"theme {t}")
    fig.tight_layout()
    save(fig, "ch12_themes")
    viz.show_captions(False)
    f2 = viz.heatmap((sc, m.orders_))
    num("ch12_caption_len", len(viz.caption(f2).split()))
    plt.close(f2)


