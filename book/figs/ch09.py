"""Chapter 9 -- From orders to cells: figures, tables and numbers.

Everything is computed with ``cocross.cells`` (``segment``, ``joint_segment``,
``pareto_front``, ``tool_switches``, ``cell_metrics``) and drawn with ``cocross.viz``
where a view fits. The DP table of section 4 is written as TikZ code with the numbers of
the package's own dynamic programme (``cells._segment_stats`` and ``cells._dp``).
"""

from __future__ import annotations

import numpy as np

import running_example as rx
from _common import (BRAND, GRAY, GREEN, ORANGE, PURPLE, VERM, latex_table, num,
                     plt, save, save_table, width)
from cocross import CoCross, Schema, cells, datasets, io, viz

ROWS_P = ["M2", "M6", "M4", "M3", "M1", "M5"]          # planted order, recorded labels
COLS_P = ["P4", "P2", "P7", "P5", "P1", "P6", "P3"]
ROW_CELLS = [0, 0, 0, 1, 1, 1]
COL_CELLS = [0, 0, 0, 0, 1, 1, 1]


def _planted(values: str = "binary") -> np.ndarray:
    w, _, _ = rx.table(values)
    r, c = rx.planted_orders()
    return w[np.ix_(r, c)]


def _r(x: float, d: int = 3) -> float:
    return round(float(x), d)


# ------------------------------------------------------------------ 1-3 metrics
def num_running_metrics() -> None:
    """Hand numbers of the running example (planted cells), unweighted and weighted."""
    wb = _planted("binary")
    wc = _planted("counts")
    u = cells.cell_metrics(wb, ROW_CELLS, COL_CELLS)
    num("ch09_run_links", u["links"])
    num("ch09_run_inside", u["links_inside"])
    num("ch09_run_exc", u["exceptional"])
    num("ch09_run_voids", u["voids"])
    num("ch09_run_entries_in", int(u["cells"]["entries"].sum()))
    num("ch09_run_entries_out", wb.size - int(u["cells"]["entries"].sum()))
    num("ch09_run_entries", wb.size)
    num("ch09_run_zeros_out", wb.size - int(u["cells"]["entries"].sum()) - u["exceptional"])
    num("ch09_run_density", u["density"])
    num("ch09_run_eff", u["grouping_efficiency"])
    num("ch09_run_ge", u["grouping_efficacy"])
    num("ch09_run_q", u["modularity"])
    num("ch09_run_be", u["bond_energy"])
    num("ch09_run_msr", u["msr"])
    for k, row in u["cells"].iterrows():
        num(f"ch09_run_cell{k}_links", int(row["links"]))
        num(f"ch09_run_cell{k}_entries", int(row["entries"]))
        num(f"ch09_run_cell{k}_voids", int(row["voids"]))
        num(f"ch09_run_cell{k}_density", row["density"])
    # modularity by hand: row and column sums of the cells
    k_rows = wb.sum(1)
    d_cols = wb.sum(0)
    e = wb.sum()
    num("ch09_run_rowsum_a", k_rows[:3].sum())
    num("ch09_run_rowsum_b", k_rows[3:].sum())
    num("ch09_run_colsum_a", d_cols[:4].sum())
    num("ch09_run_colsum_b", d_cols[4:].sum())
    num("ch09_run_exp_a", k_rows[:3].sum() * d_cols[:4].sum() / e, 2)
    num("ch09_run_exp_b", k_rows[3:].sum() * d_cols[4:].sum() / e, 2)
    w = cells.cell_metrics(wc, ROW_CELLS, COL_CELLS, weighted=True)
    num("ch09_run_W", w["weight"])
    num("ch09_run_Wout", w["exceptional_weight"])
    num("ch09_run_wbar", w["weight"] / w["links"], 3)
    num("ch09_run_wge", w["weighted_grouping_efficacy"])
    num("ch09_run_wdensity", w["density"])
    num("ch09_run_weff", w["grouping_efficiency"])
    num("ch09_run_wq", w["modularity"])
    num("ch09_run_wmsr", w["msr"])
    num("ch09_run_wbe", w["bond_energy"])
    # a heavy exceptional link instead of a light one
    heavy = wc.copy()
    heavy[2, 5] = 5
    h = cells.cell_metrics(heavy, ROW_CELLS, COL_CELLS, weighted=True)
    num("ch09_run_heavy_wge", h["weighted_grouping_efficacy"])
    num("ch09_run_heavy_ge", h["grouping_efficacy"])
    num("ch09_run_heavy_W", h["weight"])
    num("ch09_run_heavy_wbar", h["weight"] / h["links"], 3)
    # bond energy of the recorded order
    wrec, _, _ = rx.table("binary")
    num("ch09_run_be_recorded", cells.cell_metrics(
        wrec, ROW_CELLS, COL_CELLS, row_order=np.arange(6), col_order=np.arange(7))["bond_energy"])


def fig_running_heatmap() -> None:
    """The counts table in the planted order with its two cells (package view)."""
    wc = _planted("counts")
    s = Schema()
    s.add_set("machines", labels=ROWS_P)
    s.add_set("parts", labels=COLS_P)
    s.add_relation("machines", "parts", wc, name="uses")
    orders = {"machines": np.arange(6), "parts": np.arange(7)}
    c = cells.segment(orders, s, on="machines", objective="density", n_cells=2)
    fig, axes = plt.subplots(1, 2, figsize=width(0.92, 0.42))
    viz.heatmap(s, np.arange(6), np.arange(7), cells=c, ax=axes[0], annotate=True,
                highlight_exceptions="all", colorbar=False)
    wb = _planted("binary")
    sb = Schema()
    sb.add_set("machines", labels=ROWS_P)
    sb.add_set("parts", labels=COLS_P)
    sb.add_relation("machines", "parts", wb, name="uses")
    cb = cells.segment(orders, sb, on="machines", objective="efficacy", n_cells=2)
    viz.heatmap(sb, np.arange(6), np.arange(7), cells=cb, ax=axes[1], annotate=False,
                highlight_exceptions="all", colorbar=False)
    for ax, t in zip(axes, ["(a) link values (counts)", "(b) binarised"]):
        ax.set_title(t, fontsize=8, loc="left")
    fig.tight_layout()
    save(fig, "ch09_running_heatmap")
    num("ch09_runseg_cells", c.n_cells)
    num("ch09_runseg_voids", c.voids["uses"])
    num("ch09_runseg_exc", len(c.exceptional["uses"]))


def table_metrics() -> None:
    """Every measure on the running example: unweighted, weighted (counts), binarised."""
    wc = _planted("counts")
    wb = _planted("binary")
    u = cells.cell_metrics(wc, ROW_CELLS, COL_CELLS, weighted=False)
    w = cells.cell_metrics(wc, ROW_CELLS, COL_CELLS, weighted=True)
    heavy = wc.copy()
    heavy[2, 5] = 5
    h = cells.cell_metrics(heavy, ROW_CELLS, COL_CELLS, weighted=True)
    b = cells.cell_metrics(wb, ROW_CELLS, COL_CELLS)
    rows = [
        ["exceptional elements", u["exceptional"], u["exceptional_weight"], h["exceptional_weight"],
         b["exceptional"]],
        ["voids", u["voids"], w["voids"], h["voids"], b["voids"]],
        ["density", _r(u["density"]), _r(w["density"]), _r(h["density"]), _r(b["density"])],
        ["grouping efficiency", _r(u["grouping_efficiency"]), _r(w["grouping_efficiency"]),
         _r(h["grouping_efficiency"]), _r(b["grouping_efficiency"])],
        ["grouping efficacy", _r(u["grouping_efficacy"]), _r(w["weighted_grouping_efficacy"]),
         _r(h["weighted_grouping_efficacy"]), _r(b["grouping_efficacy"])],
        ["mean squared residue", _r(u["msr"]), _r(w["msr"]), _r(h["msr"]), _r(b["msr"])],
        ["modularity", _r(u["modularity"]), _r(w["modularity"]), _r(h["modularity"]),
         _r(b["modularity"])],
        ["bond energy", _r(u["bond_energy"], 1), _r(w["bond_energy"], 1), _r(h["bond_energy"], 1),
         _r(b["bond_energy"], 1)],
    ]
    tex = latex_table(rows, ["measure", "unweighted", "weighted", "heavy exception", "binarised"],
                      fmt="{:g}")
    save_table("ch09_metrics_table", tex)


def fig_metric_response() -> None:
    """How the measures react to voids, exceptional elements and the number of cells."""
    seeds = range(4)
    keys = [("grouping_efficiency", "grouping efficiency", ORANGE, "-"),
            ("grouping_efficacy", "grouping efficacy", BRAND, "-"),
            ("density", "density", GREEN, "--"),
            ("modularity", "modularity", PURPLE, "-.")]

    def run(vals, make):
        out = {k: [] for k, *_ in keys}
        for v in vals:
            acc = {k: [] for k, *_ in keys}
            for sd in seeds:
                s, t = make(v, sd)
                wmat = s.relations[0].matrix.toarray()
                r = cells.cell_metrics(wmat, t["labels"]["machine"], t["labels"]["part"])
                for k, *_ in keys:
                    acc[k].append(r[k])
            for k, *_ in keys:
                out[k].append(np.mean(acc[k]))
        return out

    voids = np.linspace(0, 0.6, 7)
    exc = np.linspace(0, 0.12, 7)
    ks = np.arange(2, 11)
    a = run(voids, lambda v, sd: datasets.make_cell_formation(
        30, 60, 5, voids=v, exceptional=0.02, random_state=sd))
    b = run(exc, lambda v, sd: datasets.make_cell_formation(
        30, 60, 5, voids=0.2, exceptional=v, random_state=sd))
    c = run(ks, lambda v, sd: datasets.make_cell_formation(
        30, 60, int(v), voids=0.2, exceptional=0.02, random_state=sd))
    fig, axes = plt.subplots(1, 3, figsize=width(1.0, 0.42), sharey=True)
    for ax, x, res, xl in zip(axes, [voids, exc, ks], [a, b, c],
                              ["voids (share inside)",
                               "exceptional (share outside)",
                               "planted cells"]):
        for k, lab, col, ls in keys:
            ax.plot(x, res[k], ls, color=col, label=lab, lw=1.4, marker="o", ms=2.5)
        ax.set_xlabel(xl)
        ax.set_ylim(0, 1.02)
        ax.grid(alpha=0.25, lw=0.5)
    axes[2].set_xticks(ks[::2])
    axes[0].set_ylabel("value of the measure")
    for ax, t in zip(axes, "abc"):
        ax.set_title(f"({t})", loc="left", fontsize=8)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, loc="lower center", ncol=4, fontsize=6.5,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "ch09_metric_response")
    num("ch09_resp_eff_k10", c["grouping_efficiency"][-1])
    num("ch09_resp_ge_k10", c["grouping_efficacy"][-1])
    num("ch09_resp_eff_k2", c["grouping_efficiency"][0])
    num("ch09_resp_ge_k2", c["grouping_efficacy"][0])
    num("ch09_resp_eff_v6", a["grouping_efficiency"][-1])
    num("ch09_resp_ge_v6", a["grouping_efficacy"][-1])
    num("ch09_resp_q_v6", a["modularity"][-1])
    num("ch09_resp_eff_e12", b["grouping_efficiency"][-1])
    num("ch09_resp_ge_e12", b["grouping_efficacy"][-1])
    num("ch09_resp_q_e12", b["modularity"][-1])
    num("ch09_resp_dens_e12", b["density"][-1])


# ------------------------------------------------------------------ 4 the DP
def table_dp() -> None:
    """TikZ code of the DP of section 4: run values g(q, p) and the table f(p, k)."""
    from cocross.cells import _backtrack, _blocks, _dp, _segment_stats
    s = rx.schema("binary", element_weights=False)
    r, c = rx.planted_orders()
    blk = _blocks(s, "machines", ["uses"], None)[0]
    grid = np.arange(7)
    g = _segment_stats(blk, r, grid, "modularity")["value"]
    valid = np.triu(np.ones((7, 7), bool), 1)
    f, arg = _dp(np.where(valid, g, -np.inf), 3)
    best = {k: _backtrack(arg, k, 6) for k in (1, 2, 3)}
    num("ch09_dp_f1", f[1, 6], 3)
    num("ch09_dp_f2", f[2, 6], 3)
    num("ch09_dp_f3", f[3, 6], 3)
    num("ch09_dp_g03", g[0, 3], 3)
    num("ch09_dp_g36", g[3, 6], 3)
    num("ch09_dp_g02", g[0, 2], 3)
    num("ch09_dp_g23", g[2, 3], 3)
    num("ch09_dp_g04", g[0, 4], 3)
    num("ch09_dp_g46", g[4, 6], 3)
    num("ch09_dp_f24", f[2, 4], 3)
    num("ch09_dp_f13", f[1, 3], 3)
    num("ch09_dp_f12", f[1, 2], 3)
    num("ch09_dp_f14", f[1, 4], 3)
    num("ch09_dp_f15", f[1, 5], 3)
    num("ch09_dp_g26", g[2, 6], 3)
    num("ch09_dp_g56", g[5, 6], 3)
    num("ch09_dp_g16", g[1, 6], 3)
    num("ch09_dp_cut2", best[2][1])
    # check: the package agrees
    orders = {"machines": r, "parts": c}
    seg = cells.segment(orders, s, on="machines", objective="modularity", n_cells=2,
                        refine_rounds=0)
    assert abs(seg.score - f[2, 6]) < 1e-9
    on2 = {(best[2][i], best[2][i + 1]) for i in range(2)}
    path_f = {(6, 2), (best[2][1], 1)}
    lines = [r"\begin{tikzpicture}[x=8.0mm, y=5.6mm, font=\scriptsize\sffamily]"]
    # left: g(q, p)
    lines.append(r"\node[font=\footnotesize\sffamily\bfseries, anchor=west] at (-0.6, 1.6)"
                 r" {(a) value $g(q,p)$ of a run};")
    for p in range(1, 7):
        lines.append(rf"\node[text=fcgray] at ({p}, 0.6) {{$p{{=}}{p}$}};")
    for q in range(0, 6):
        lines.append(rf"\node[text=fcgray, anchor=east] at (0.45, {-q}) {{$q{{=}}{q}$}};")
        for p in range(q + 1, 7):
            fill = "fcorange!35" if (q, p) in on2 else "fcpaper"
            lines.append(rf"\node[draw=white, fill={fill}, minimum width=7.7mm, minimum height=5.2mm]"
                         rf" at ({p}, {-q}) {{{g[q, p]:.3f}}};")
    # right: f(p, k)
    x0 = 8.4
    lines.append(rf"\node[font=\footnotesize\sffamily\bfseries, anchor=west] at ({x0 - 0.6}, 1.6)"
                 r" {(b) best value $f(p,k)$ and its last cut};")
    for p in range(0, 7):
        lines.append(rf"\node[text=fcgray] at ({x0 + p}, 0.95) {{$p{{=}}{p}$}};")
    for k in range(0, 4):
        lines.append(rf"\node[text=fcgray, anchor=east] at ({x0 - 0.55}, {-k * 1.25}) {{$k{{=}}{k}$}};")
        for p in range(0, 7):
            val = f[k, p]
            if not np.isfinite(val):
                txt = r"$-$"
            elif k == 0:
                txt = f"{val:.3f}"
            else:
                txt = rf"\shortstack{{{val:.3f}\\[-1pt]{{\tiny\color{{fcgray}}$q{{=}}{arg[k, p]}$}}}}"
            fill = "fcorange!35" if ((p, k) in path_f or (k == 0 and p == 0)) else "fcpaper"
            lines.append(rf"\node[draw=white, fill={fill}, minimum width=7.7mm, minimum height=7.0mm,"
                         rf" inner sep=0.5pt] at ({x0 + p}, {-k * 1.25}) {{{txt}}};")
    lines.append(r"\end{tikzpicture}")
    save_table("ch09_dp", "\n".join(lines) + "\n")


# ------------------------------------------------------------------ cell formation instance
def _cell_formation():
    s, t = datasets.make_cell_formation(30, 60, 5, voids=0.25, exceptional=0.03, random_state=0)
    m = CoCross(random_state=0).fit(s)
    return s, t, m


def _grouped_cols(m, c, row_set: str, col_set: str) -> np.ndarray:
    """Column order for drawing: columns grouped by their cell, the cells in the order of
    their row runs, and the co-ordered order kept inside every cell (presentation only)."""
    rows = np.asarray(m.orders_[row_set])
    rlab = np.asarray(c.labels[row_set])[rows]
    first: dict[int, int] = {}
    for pos, lab in enumerate(rlab):
        first.setdefault(int(lab), pos)
    cols = np.asarray(m.orders_[col_set])
    clab = np.asarray(c.labels[col_set])[cols]
    key = np.array([first.get(int(lab), len(rows)) for lab in clab])
    return cols[np.argsort(key, kind="stable")]


def fig_cells_heatmap() -> None:
    """The cell formation instance co-ordered and cut into cells (redo of v1 fig. 7.2)."""
    s, t, m = _cell_formation()
    c = cells.segment(m, on="machine", objective="efficacy")
    fig = viz.heatmap(m, row_order=m.orders_["machine"],
                      col_order=_grouped_cols(m, c, "machine", "part"), cells=c,
                      labels=False, highlight_exceptions=True, colorbar=False,
                      figsize=width(0.95, 0.5), title="")
    save(fig, "ch09_cells_heatmap")
    from sklearn.metrics import adjusted_rand_score
    num("ch09_cf_machines", 30)
    num("ch09_cf_parts", 60)
    num("ch09_cf_planted", 5)
    num("ch09_cf_planted_ge", t["grouping_efficacy"])
    num("ch09_cf_cells", c.n_cells)
    num("ch09_cf_ge", c.efficacy)
    num("ch09_cf_voids", c.voids["routing"])
    num("ch09_cf_exc", len(c.exceptional["routing"]))
    num("ch09_cf_ari", adjusted_rand_score(t["labels"]["machine"], c.labels["machine"]), 2)
    num("ch09_cf_ari_part", adjusted_rand_score(t["labels"]["part"], c.labels["part"]), 2)


def fig_ncells() -> None:
    """Score of the best segmentation for every number of cells, four objectives."""
    s, t, m = _cell_formation()
    objs = [("efficacy", "grouping efficacy", BRAND), ("density", "density (weighted efficacy)",
                                                       GREEN),
            ("modularity", "modularity", PURPLE), ("msr", "mean squared residue", VERM)]
    fig, axes = plt.subplots(2, 2, figsize=width(1.0, 0.62))
    axes = axes.ravel()
    for ax, (obj, lab, col) in zip(axes, objs):
        c = cells.segment(m, on="machine", objective=obj, max_cells=12)
        cur = c.curve
        ax.plot(cur["n_cells"], cur["score"], "-o", color=col, ms=2.5, lw=1.3)
        sel = cur.loc[cur["n_cells"] == c.n_cells, "score"].iloc[0]
        ax.plot([c.n_cells], [sel], "o", ms=7, mfc="none", mec=VERM if obj != "msr" else BRAND,
                mew=1.4)
        ax.axvline(5, color=GRAY, lw=0.6, ls=":")
        ax.set_xticks(range(2, int(cur["n_cells"].max()) + 1, 2))
        ax.set_xlabel("number of cells $K$")
        ax.set_title(lab, fontsize=7.5)
        ax.grid(alpha=0.25, lw=0.5)
        num(f"ch09_ncells_{obj}", c.n_cells)
        num(f"ch09_ncells_{obj}_score", sel)
    axes[0].set_ylabel("score of the best cut")
    axes[2].set_ylabel("score of the best cut")
    fig.tight_layout()
    save(fig, "ch09_ncells")


# ------------------------------------------------------------------ weighted vs binarised
def _weighted_table():
    """A product-machine table: heavy routine use in four groups, light occasional use
    that ties groups 2 and 3 together (a binarised table sees one group)."""
    rng = np.random.default_rng(3)
    sizes_r = [5, 5, 5, 5]
    sizes_c = [6, 6, 6, 6]
    n, m = sum(sizes_r), sum(sizes_c)
    w = np.zeros((n, m))
    r0 = np.cumsum([0] + sizes_r)
    c0 = np.cumsum([0] + sizes_c)
    for g in range(4):
        blk = rng.integers(3, 7, size=(sizes_r[g], sizes_c[g])).astype(float)
        blk[rng.random(blk.shape) < 0.15] = 0
        w[r0[g]:r0[g + 1], c0[g]:c0[g + 1]] = blk
    # occasional light use between groups 1 and 2 (0-based): most entries
    for a, b in ((1, 2), (2, 1)):
        sub = (rng.random((sizes_r[a], sizes_c[b])) < 0.7).astype(float)
        w[r0[a]:r0[a + 1], c0[b]:c0[b + 1]] = sub
    # a few scattered light exceptions
    for _ in range(4):
        i, j = rng.integers(n), rng.integers(m)
        if w[i, j] == 0:
            w[i, j] = 1
    perm_r = rng.permutation(n)
    perm_c = rng.permutation(m)
    s = Schema()
    s.add_set("machine", labels=[f"M{i + 1}" for i in range(n)])
    s.add_set("product", labels=[f"P{j + 1}" for j in range(m)])
    s.add_relation("machine", "product", w[np.ix_(perm_r, perm_c)], name="uses")
    lab_r = np.repeat(np.arange(4), sizes_r)[perm_r]
    return s, lab_r


def fig_weighted_binary() -> None:
    """The same weighted table cut by the binarised (efficacy) and the weighted (density) score."""
    s, lab = _weighted_table()
    m = CoCross(random_state=0).fit(s)
    cb = cells.segment(m, on="machine", objective="efficacy")
    cw = cells.segment(m, on="machine", objective="density")
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.5))
    viz.heatmap(m, cells=cb, ax=axes[0], labels=False, colorbar=False, annotate=False)
    viz.heatmap(m, cells=cw, ax=axes[1], labels=False, colorbar=True, annotate=False)
    axes[0].set_title(f"(a) binarised score: {cb.n_cells} cells", loc="left", fontsize=8)
    axes[1].set_title(f"(b) weighted score: {cw.n_cells} cells", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, "ch09_weighted_binary")
    w = s.relations[0].matrix.toarray()
    num("ch09_wb_rows", w.shape[0])
    num("ch09_wb_cols", w.shape[1])
    num("ch09_wb_cells_bin", cb.n_cells)
    num("ch09_wb_cells_w", cw.n_cells)
    rows = []
    for name, c in (("binarised (efficacy)", cb), ("weighted (density)", cw)):
        u = cells.cell_metrics(m, c, weighted=False)
        v = cells.cell_metrics(m, c, weighted=True)
        rows.append([name, c.n_cells, u["exceptional"], _r(v["exceptional_weight"], 0), u["voids"],
                     _r(u["grouping_efficacy"]), _r(v["weighted_grouping_efficacy"]),
                     _r(u["modularity"]), _r(v["modularity"])])
        key = "bin" if c is cb else "w"
        num(f"ch09_wb_{key}_exc", u["exceptional"])
        num(f"ch09_wb_{key}_excw", v["exceptional_weight"])
        num(f"ch09_wb_{key}_voids", u["voids"])
        num(f"ch09_wb_{key}_ge", u["grouping_efficacy"])
        num(f"ch09_wb_{key}_wge", v["weighted_grouping_efficacy"])
        num(f"ch09_wb_{key}_q", u["modularity"])
        num(f"ch09_wb_{key}_wq", v["modularity"])
    tex = latex_table(rows, ["cut by", "cells", "exc.", "exc.\\ weight", "voids", "GE",
                             "weighted GE", "$Q$", "weighted $Q$"], fmt="{:g}")
    save_table("ch09_wb_table", tex)
    wbar = w[w > 0].mean()
    num("ch09_wb_wbar", wbar, 2)


# ------------------------------------------------------------------ joint segmentation
def _partial_star():
    """A star whose leaves each separate only part of four object groups.

    Leaf ``features`` merges groups 0 and 1, leaf ``suppliers`` merges groups 2 and 3 and leaf
    ``sites`` merges groups 1 and 2: no leaf alone shows the four groups, all three together do.
    """
    rng = np.random.default_rng(7)
    n = 32
    grp = np.repeat(np.arange(4), 8)
    leaves = {"features": [[0, 1], [2], [3]], "suppliers": [[0], [1], [2, 3]],
              "sites": [[0], [1, 2], [3]]}
    s = Schema()
    perm = rng.permutation(n)
    s.add_set("product", labels=[f"P{i + 1}" for i in range(n)])
    truth = grp[perm]
    for name, parts in leaves.items():
        size = 6 * len(parts)
        w = np.zeros((n, size))
        for b, members in enumerate(parts):
            rows = np.isin(grp, members)
            w[np.ix_(rows, np.arange(6 * b, 6 * b + 6))] = rng.random((rows.sum(), 6)) < 0.7
        w = np.where(rng.random(w.shape) < 0.05, 1 - w, w)
        pc = rng.permutation(size)
        s.add_set(name, labels=[f"{name[0].upper()}{j + 1}" for j in range(size)])
        s.add_relation("product", name, w[np.ix_(perm, pc)], name=name)
    return s, truth


def fig_joint() -> None:
    """Cutting the centre of a star by one relation at a time and by all relations jointly."""
    from sklearn.metrics import adjusted_rand_score
    s, truth = _partial_star()
    m = CoCross(random_state=0).fit(s)
    rels = [r.name for r in s.relations]
    rows = []
    single = {}
    for r in rels:
        c = cells.segment(m, on="product", relation=r)
        single[r] = c
        a = adjusted_rand_score(truth, c.labels["product"])
        rows.append([f"{r} alone", c.n_cells, f"{a:.2f}", f"{c.relation_efficacy[r]:.3f}"])
        num(f"ch09_joint_{r}_cells", c.n_cells)
        num(f"ch09_joint_{r}_ari", a, 2)
    cj = cells.joint_segment(m, on="product")
    a = adjusted_rand_score(truth, cj.labels["product"])
    eff = ", ".join(f"{cj.relation_efficacy[r]:.2f}" for r in rels)
    rows.append(["all three jointly", cj.n_cells, f"{a:.2f}", eff])
    num("ch09_joint_cells", cj.n_cells)
    num("ch09_joint_ari", a, 2)
    num("ch09_joint_eff", cj.efficacy)
    save_table("ch09_joint_table", latex_table(rows, ["cut by", "cells", "ARI", "efficacy"],
                                                align="lrrl"))
    fig = viz.mosaic(m, cells=cj, labels=False, figsize=width(1.0, 0.42))
    if fig._suptitle is not None:
        fig._suptitle.set_text("")
    save(fig, "ch09_joint")


# ------------------------------------------------------------------ capacity
def _tools():
    ts, tt = datasets.tool_assignment(random_state=0)
    m = CoCross(random_state=0).fit(ts)
    return ts, tt, m


def fig_pareto() -> None:
    """Pareto front of the tool assignment: cells against the magazine they need."""
    ts, tt, m = _tools()
    fr = cells.pareto_front(m, on="product", capacity_relation="uses", max_cells=14)
    fig, axes = plt.subplots(1, 2, figsize=width(0.95, 0.38))
    ax = axes[0]
    ax.step(fr["n_cells"], fr["min_capacity"], where="mid", color=BRAND, lw=1.2)
    ax.plot(fr["n_cells"], fr["min_capacity"], "o", color=BRAND, ms=3)
    mag = tt["magazine"]
    ax.axhline(mag, color=VERM, lw=0.9, ls="--")
    ax.text(14, mag + 3, f"magazine {mag}", color=VERM, ha="right", fontsize=7)
    kmin = int(fr.loc[fr["min_capacity"] <= mag, "n_cells"].min())
    ax.plot([kmin], [fr.loc[fr["n_cells"] == kmin, "min_capacity"].iloc[0]], "o", ms=8,
            mfc="none", mec=VERM, mew=1.3)
    ax.set_xlabel("number of cells $K$")
    ax.set_ylabel("smallest magazine")
    ax.set_title("(a) magazine needed", loc="left", fontsize=8)
    ax.grid(alpha=0.25, lw=0.5)
    ax = axes[1]
    ax.plot(fr["n_cells"], fr["extra_load"], "-o", color=ORANGE, ms=3, lw=1.2)
    ax.set_xlabel("number of cells $K$")
    ax.set_ylabel("extra load")
    ax.set_title("(b) duplicated tools", loc="left", fontsize=8)
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout()
    save(fig, "ch09_pareto")
    num("ch09_tool_products", ts.sets["product"].size if hasattr(ts.sets["product"], "size")
        else len(ts.sets["product"].labels))
    num("ch09_tool_tools", len(ts.sets["tool"].labels))
    num("ch09_tool_machines", len(ts.sets["machine"].labels))
    num("ch09_tool_magazine", mag)
    num("ch09_tool_kmin", kmin)
    num("ch09_tool_cap_k1", fr.loc[fr["n_cells"] == 1, "min_capacity"].iloc[0])
    num("ch09_tool_cap_k2", fr.loc[fr["n_cells"] == 2, "min_capacity"].iloc[0])
    num("ch09_tool_cap_k4", fr.loc[fr["n_cells"] == 4, "min_capacity"].iloc[0])
    num("ch09_tool_extra_kmin", fr.loc[fr["n_cells"] == kmin, "extra_load"].iloc[0])
    num("ch09_tool_cap_kmax", fr["min_capacity"].iloc[-1])
    num("ch09_tool_kmax", int(fr["n_cells"].iloc[-1]))
    num("ch09_tool_extra_kmax", fr["extra_load"].iloc[-1])


def fig_capacity() -> None:
    """The product-tool table cut with and without the magazine limit."""
    ts, tt, m = _tools()
    mag = tt["magazine"]
    free = cells.segment(m, on="product", relation="uses", objective="efficacy")
    free_load = cells.segment(m, on="product", relation="uses", objective="efficacy",
                              n_cells=free.n_cells, capacity=10**6)
    tight = 30
    cap = cells.segment(m, on="product", relation="uses", objective="efficacy", capacity=tight)
    fig, axes = plt.subplots(2, 1, figsize=width(1.0, 0.78))
    for ax, cc in zip(axes, (free, cap)):
        viz.heatmap(m, row_order=m.orders_["product"],
                    col_order=_grouped_cols(m, cc, "product", "tool"), relation="uses",
                    cells=cc, ax=ax, labels=False, colorbar=False, highlight_exceptions=False)
    axes[0].set_title(f"(a) no limit: {free.n_cells} cells, largest load "
                      f"{int(free_load.loads.max())} tools", loc="left", fontsize=8)
    axes[1].set_title(f"(b) magazine of {tight}: {cap.n_cells} cells, largest load "
                      f"{int(cap.loads.max())} tools", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, "ch09_capacity")
    num("ch09_cap_free_cells", free.n_cells)
    num("ch09_cap_free_ge", free.efficacy)
    num("ch09_cap_free_maxload", int(free_load.loads.max()))
    num("ch09_cap_cells", cap.n_cells)
    num("ch09_cap_ge", cap.efficacy)
    num("ch09_cap_maxload", int(cap.loads.max()))
    num("ch09_cap_minsize1", int((cap.sizes == 1).sum()))
    num("ch09_cap_free_single", int((free.sizes == 1).sum()))
    num("ch09_cap_tight", tight)
    free3 = cells.segment(m, on="product", relation="uses", objective="efficacy", min_size=3)
    num("ch09_cap_min3_cells", free3.n_cells)


def fig_switches() -> None:
    """Tool switches of four production sequences for growing magazines."""
    ts, tt, m = _tools()
    rng = np.random.default_rng(0)
    caps = np.arange(20, 81, 5)
    orders_cc = dict(m.orders_)
    seq = {"co-ordered": orders_cc}
    fam = dict(m.orders_)
    fam["product"] = np.asarray(tt["orders"]["product"]) if "orders" in tt else fam["product"]
    seq["planted families"] = fam
    res = {k: [] for k in seq}
    rnd = []
    for cap in caps:
        for k, o in seq.items():
            res[k].append(cells.tool_switches(o, ts, on="product", relation="uses",
                                              capacity=int(cap))["switches"])
        vals = []
        for _ in range(20):
            o = dict(m.orders_)
            o["product"] = rng.permutation(len(o["product"]))
            vals.append(cells.tool_switches(o, ts, on="product", relation="uses",
                                            capacity=int(cap))["switches"])
        rnd.append((np.mean(vals), np.min(vals), np.max(vals)))
    rnd = np.array(rnd)
    fig, ax = plt.subplots(figsize=width(0.62, 0.62))
    ax.fill_between(caps, rnd[:, 1], rnd[:, 2], color=GRAY, alpha=0.2, lw=0)
    ax.plot(caps, rnd[:, 0], "-", color=GRAY, lw=1.2, label="random sequences (mean, range)")
    ax.plot(caps, res["planted families"], "--o", color=GREEN, ms=3, lw=1.2,
            label="planted families")
    ax.plot(caps, res["co-ordered"], "-o", color=BRAND, ms=3, lw=1.4, label="co-ordered")
    ax.set_xlabel("magazine capacity (tools)")
    ax.set_ylabel("tool switches after the first load")
    ax.legend(frameon=False, fontsize=7)
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout()
    save(fig, "ch09_switches")
    i40 = int(np.flatnonzero(caps == 40)[0])
    num("ch09_sw_cc40", res["co-ordered"][i40])
    num("ch09_sw_fam40", res["planted families"][i40])
    num("ch09_sw_rnd40", rnd[i40, 0], 0)
    br = cells.tool_switches(orders_cc, ts, on="product", relation="uses", capacity=40)
    num("ch09_sw_breaks_cc", br["breaks"])
    num("ch09_sw_initial", br["initial"])
    o = dict(m.orders_)
    o["product"] = rng.permutation(len(o["product"]))
    num("ch09_sw_breaks_rnd", cells.tool_switches(o, ts, on="product", relation="uses",
                                                  capacity=40)["breaks"])
    num("ch09_sw_cc20", res["co-ordered"][0])
    num("ch09_sw_rnd20", rnd[0, 0], 0)


def num_ktns() -> None:
    """The hand example of tool switching (five jobs, five tools, magazine of three)."""
    jobs = np.array([[1, 1, 0, 0, 0],
                     [0, 1, 1, 0, 0],
                     [1, 0, 0, 1, 0],
                     [0, 0, 1, 0, 1],
                     [1, 1, 0, 0, 0]])
    num("ch09_ktns_sw", cells.tool_switches(jobs, capacity=3)["switches"])
    num("ch09_ktns_breaks", cells.tool_switches(jobs, capacity=3)["breaks"])
    better = jobs[[0, 4, 2, 1, 3]]
    num("ch09_ktns_sw_better", cells.tool_switches(better, capacity=3)["switches"])


# ------------------------------------------------------------------ overlapping blocks
def fig_overlap() -> None:
    """Overlapping blocks as a hub set: the data and the memberships in one row order."""
    ov, ot = datasets.make_overlapping(60, 40, 4, overlap=0.3, random_state=0)
    hub = io.from_blockclust(ot["blocks"], {"row": 60, "col": 40}, schema=ov.copy())
    mh = CoCross(random_state=0).fit(hub)
    names = [r.name for r in hub.relations]
    member_rel = [r.name for r in hub.relations if "block" in (r.source, r.target)
                  and "row" in (r.source, r.target)][0]
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.55),
                             gridspec_kw={"width_ratios": [40, 9]})
    viz.heatmap(mh, relation="row-col", ax=axes[0], labels=False, colorbar=False)
    rel = hub.relation(member_rel)
    mat = rel.matrix.toarray()
    if rel.source == "block":
        mat = mat.T
    sm = Schema()
    sm.add_set("row", labels=hub.sets["row"].labels)
    sm.add_set("block", labels=hub.sets["block"].labels)
    sm.add_relation("row", "block", mat, name="member")
    viz.heatmap(sm, mh.orders_["row"], mh.orders_["block"], ax=axes[1], labels="auto",
                colorbar=False)
    axes[0].set_title("(a) rows x columns, co-ordered with the blocks", loc="left", fontsize=8)
    axes[1].set_title("(b) block membership", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, "ch09_overlap")
    pos = mh.positions_["row"]
    member = ot["membership"]["row"]
    centres = [pos[member[:, b]].mean() for b in range(member.shape[1])]
    shared = np.flatnonzero(member.sum(axis=1) == 2)
    between = 0
    for i in shared:
        a, b = np.flatnonzero(member[i])
        lo, hi = sorted((centres[a], centres[b]))
        between += lo <= pos[i] <= hi
    num("ch09_ov_shared", len(shared))
    num("ch09_ov_between", int(between))
    num("ch09_ov_relations", len(names))
