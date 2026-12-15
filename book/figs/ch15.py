"""Figures, tables and numbers of chapter 15 (evaluation, limits and software design).

The benchmark figures read the CSV files that ``benchmarks/run.py`` and
``benchmarks/seriation.py`` write to ``benchmarks/results``; the figures on the limits of
co-ordering compute their instances with ``cocross``. Expensive sweeps are cached in
``book/figs/cache/ch15_*.npz``.
"""

from __future__ import annotations

import pathlib
import time
import tracemalloc

import numpy as np
import pandas as pd
from _common import (BLUE, BRAND, GRAY, GREEN, INK, ORANGE, PURPLE, SKY, VERM, latex_table,
                     num, plt, save, save_table, width)

from cocross import CoCross, Schema, cells, datasets, io, metrics, seriate

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "benchmarks" / "results"
CACHE = pathlib.Path(__file__).resolve().parent / "cache"
CACHE.mkdir(exist_ok=True)

KINDS = ["blocks", "biclique", "checkerboard", "nested", "banded", "staircase", "powerlaw"]
STRUCT = KINDS[:6]  # the structured kinds of benchmarks/results/seriation.md
SER_METHODS = ["barycenter", "median", "greedy_insertion", "adjacent", "sifting", "exact",
               "anneal", "spectral", "ra", "roc", "bea", "olo", "degree", "random"]
SER_NAME = {"barycenter": "barycentre", "greedy_insertion": "greedy insertion",
            "adjacent": "adjacent exchange", "ra": "reciprocal averaging",
            "roc": "rank order clustering", "bea": "bond energy", "olo": "optimal leaf order",
            "anneal": "annealing", "degree": "by degree"}


def _thou(x) -> str:
    """An integer with thin spaces between groups of three digits (LaTeX)."""
    return f"{int(x):,}".replace(",", r"\,")


def _sname(m: str) -> str:
    return SER_NAME.get(m, m)


# --------------------------------------------------------------------------- 1. benchmarks
def fig_ch15_onesided() -> None:
    """Gap of one-sided heuristics to the exact linear-ordering optimum."""
    d = pd.read_csv(RES / "one_sided.csv")
    methods = ["barycentre", "median", "barycentre + adjacent", "barycentre + sifting",
               "random + sifting"]
    colours = [BLUE, ORANGE, SKY, GREEN, PURPLE]
    ns = sorted(d.n.unique())
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.46), sharey=True)
    for ax, noise in zip(axes, sorted(d.noise.unique())):
        sub = d[d.noise == noise]
        for k, (meth, col) in enumerate(zip(methods, colours)):
            for j, n in enumerate(ns):
                g = 100 * sub[(sub.method == meth) & (sub.n == n)].gap.to_numpy()
                x = j + (k - 2) * 0.15
                ax.scatter(np.full(g.size, x) + np.linspace(-0.03, 0.03, g.size), g, s=7,
                           color=col, alpha=0.6, lw=0)
                ax.plot([x - 0.06, x + 0.06], [g.mean()] * 2, color=col, lw=1.6)
        ax.set_xticks(range(len(ns)), [f"{n}" for n in ns])
        ax.set_xlabel("free elements (rows)")
        ax.set_title(f"noise {noise:g}")
        ax.axhline(0, color=GRAY, lw=0.6)
    axes[0].set_ylabel("excess over the exact optimum (%)")
    handles = [plt.Line2D([], [], color=c, marker="o", ms=4, lw=1.6) for c in colours]
    fig.legend(handles, methods, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.06))
    save(fig, "ch15_onesided")
    g = d.groupby("method").gap
    num("ch15_one_bary_mean", 100 * g.mean()["barycentre"], 2)
    num("ch15_one_bary_max", 100 * g.max()["barycentre"], 2)
    num("ch15_one_median_mean", 100 * g.mean()["median"], 2)
    num("ch15_one_median_max", 100 * g.max()["median"], 2)
    num("ch15_one_adj_max", 100 * g.max()["barycentre + adjacent"], 2)
    num("ch15_one_sift_max", 100 * g.max()["barycentre + sifting"], 2)
    num("ch15_one_runs", int(len(d) // len(methods)))
    num("ch15_one_proved", int(100 * d.proved.mean()))
    num("ch15_one_exact_s25", d[d.n == 25].exact_seconds.mean(), 3)
    num("ch15_one_seeds", int(d.seed.nunique()))


def fig_ch15_planted() -> None:
    """Objective relative to the planted orders, by method, schema kind and noise."""
    d = pd.read_csv(RES / "planted.csv")
    methods = ["random order", "union-graph seriation", "spectral only (balanced)",
               "barycentre, random start, 1 run", "median (8 runs)", "barycentre (8 runs)",
               "barycentre + sifting"]
    short = ["random order", "union-graph seriation", "spectral start only",
             "barycentre, 1 random start", "median, 8 starts", "barycentre, 8 starts",
             "barycentre + sifting"]
    colours = [GRAY, PURPLE, SKY, ORANGE, VERM, BLUE, GREEN]
    kinds = ["star", "chain", "cycle", "twisted cycle", "dsm"]
    piv = d.groupby(["kind", "noise", "method"]).rel.mean()
    fig, axes = plt.subplots(1, 5, figsize=width(1.0, 0.42), sharey=True)
    for ax, kind in zip(axes, kinds):
        for meth, col in zip(methods[1:], colours[1:]):
            y = [piv[(kind, nz, meth)] for nz in (0.02, 0.05, 0.1)]
            ax.plot([2, 5, 10], y, "-o", color=col, ms=3, lw=1.1)
        ax.axhline(1, color=INK, lw=0.7, ls="--")
        ax.set_title(kind if kind != "dsm" else "DSM")
        ax.set_xticks([2, 5, 10])
        ax.set_xlim(0, 12)
        ax.set_xlabel("noise (%)")
        ax.set_ylim(0.45, 1.12)
    axes[0].set_ylabel("objective / planted objective")
    handles = [plt.Line2D([], [], color=c, marker="o", ms=3, lw=1.1) for c in colours[1:]]
    fig.legend(handles, short[1:], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.1))
    save(fig, "ch15_planted")
    m = d.groupby("method").rel.mean()
    num("ch15_pl_random", m["random order"], 2)
    num("ch15_pl_union", m["union-graph seriation"], 2)
    num("ch15_pl_spectral", m["spectral only (balanced)"], 2)
    num("ch15_pl_one", m["barycentre, random start, 1 run"], 2)
    num("ch15_pl_median", m["median (8 runs)"], 2)
    num("ch15_pl_bary", m["barycentre (8 runs)"], 2)
    num("ch15_pl_sift", m["barycentre + sifting"], 2)
    t = d.groupby("method").seconds.mean()
    num("ch15_pl_t_bary", t["barycentre (8 runs)"], 2)
    num("ch15_pl_t_sift", t["barycentre + sifting"], 2)
    num("ch15_pl_t_one", t["barycentre, random start, 1 run"], 3)
    num("ch15_pl_t_spec", 1000 * t["spectral only (balanced)"], 1)
    num("ch15_pl_tw02_sift", piv[("twisted cycle", 0.02, "barycentre + sifting")], 2)
    num("ch15_pl_star02_sift", piv[("star", 0.02, "barycentre + sifting")], 2)
    num("ch15_pl_star10_sift", piv[("star", 0.1, "barycentre + sifting")], 2)
    num("ch15_pl_star02_union", piv[("star", 0.02, "union-graph seriation")], 2)
    num("ch15_pl_instances", int(len(d) // len(methods)))
    pv = piv.unstack()
    num("ch15_pl_median_wins", int((pv["median (8 runs)"] < pv["barycentre (8 runs)"]).sum()))
    num("ch15_pl_one_loses", int((pv["barycentre, random start, 1 run"]
                                  > pv["spectral only (balanced)"]).sum()))
    best = d.groupby(["kind", "noise", "method"]).rel.mean().unstack().idxmin(axis=1)
    num("ch15_pl_sift_best", int((best == "barycentre + sifting").sum()))
    num("ch15_pl_cells", int(len(best)))


def _ser() -> pd.DataFrame:
    d = pd.read_csv(RES / "seriation_patterns.csv")
    return d


def fig_ch15_seriation_heat() -> None:
    """Mean crossing ratio of every single-table method on every pattern kind."""
    d = _ser()
    fig, axes = plt.subplots(2, 1, figsize=width(1.0, 1.25), sharex=True,
                             gridspec_kw={"hspace": 0.12})
    methods = [m for m in SER_METHODS]
    for ax, size in zip(axes, ["30x40", "200x300"]):
        piv = d[d["size"] == size].groupby(["method", "kind"]).ratio.mean().unstack()
        mat = np.array([[piv.loc[m, k] if m in piv.index else np.nan for k in KINDS + ["random"]]
                        for m in methods])
        im = ax.imshow(mat, cmap="cividis_r", vmin=0.25, vmax=1.1, aspect="auto")
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                v = mat[i, j]
                if np.isnan(v):
                    ax.text(j, i, "n/a", ha="center", va="center", fontsize=6, color=GRAY)
                else:
                    ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6,
                            color="white" if v > 0.75 else INK)
        ax.set_yticks(range(len(methods)), [_sname(m) for m in methods])
        ax.set_title(f"{size.replace('x', ' × ')} tables")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
    axes[1].set_xticks(range(len(KINDS) + 1), KINDS + ["random"], rotation=35, ha="right")
    cb = fig.colorbar(im, ax=axes, shrink=0.5, pad=0.02)
    cb.set_label("crossing ratio (lower is better)")
    save(fig, "ch15_seriation_heat")
    for size, tag in (("30x40", "s"), ("200x300", "l")):
        sub = d[(d["size"] == size) & d.kind.isin(STRUCT)]
        g = sub.groupby("method").ratio.mean()
        for m in ["barycenter", "sifting", "anneal", "spectral", "ra", "roc", "bea", "olo",
                  "median", "adjacent"]:
            if m in g.index and not np.isnan(g[m]):
                num(f"ch15_ser_{tag}_{m}", g[m], 3)
        num(f"ch15_ser_{tag}_planted", sub.groupby("kind").planted_ratio.mean().mean(), 3)
        rnd = d[(d["size"] == size) & (d.kind == "random")].groupby("method").ratio.mean()
        num(f"ch15_ser_{tag}_random_best", rnd.drop(["identity", "random"]).min(), 2)
    nest = d[(d["size"] == "30x40") & (d.kind == "nested")]
    num("ch15_ser_nested_planted", nest.planted_ratio.mean(), 2)
    num("ch15_ser_nested_roc", nest[nest.method == "roc"].ratio.mean(), 2)
    num("ch15_ser_seeds", int(d.seed.nunique()))
    num("ch15_ser_noise", 5)


def fig_ch15_criteria() -> None:
    """Two yardsticks disagree: crossing ratio against relative bond energy."""
    d = _ser()
    sub = d[d.kind.isin(STRUCT) & d.ratio.notna() & (d.method != "identity")].copy()
    best_bond = sub.groupby(["size", "kind", "seed"]).bond.transform("max")
    sub["rel_bond"] = sub.bond / best_bond
    fig, ax = plt.subplots(figsize=width(0.8, 0.78))
    groups = {"crossing heuristics": (["barycenter", "median", "greedy_insertion", "adjacent",
                                       "sifting", "exact", "anneal"], BLUE),
              "spectral and correspondence": (["spectral", "ra"], GREEN),
              "classical seriation": (["roc", "bea", "olo"], VERM),
              "baselines": (["degree", "random"], GRAY)}
    small = sub[sub["size"] == "30x40"].groupby("method")[["ratio", "rel_bond"]].mean()
    large = sub[sub["size"] == "200x300"].groupby("method")[["ratio", "rel_bond"]].mean()
    for lab, (ms, col) in groups.items():
        for m in ms:
            if m in small.index and m in large.index:
                ax.plot([small.loc[m, "ratio"], large.loc[m, "ratio"]],
                        [small.loc[m, "rel_bond"], large.loc[m, "rel_bond"]], color=col, lw=0.6,
                        alpha=0.6, zorder=2)
            if m in small.index:
                ax.scatter(small.loc[m, "ratio"], small.loc[m, "rel_bond"], s=16,
                           facecolor="white", edgecolor=col, lw=1, zorder=3)
            if m in large.index:
                ax.scatter(large.loc[m, "ratio"], large.loc[m, "rel_bond"], s=18, color=col,
                           zorder=3, label=lab if m == ms[0] else None)
    offs = {"spectral": (5, -2), "ra": (5, -8), "roc": (4, -3), "bea": (5, -3),
            "olo": (4, -10), "degree": (-16, 6), "random": (-10, -11)}
    for m, off in offs.items():
        ax.annotate(_sname(m), (large.loc[m, "ratio"], large.loc[m, "rel_bond"]), xytext=off,
                    textcoords="offset points", fontsize=6)
    ax.set_xlabel("mean crossing ratio (lower is better)")
    ax.set_ylabel("bond energy / best bond energy")
    ax.set_xlim(0.3, 1.1)
    ax.set_ylim(0.3, 1.04)
    h, lb = ax.get_legend_handles_labels()
    h += [plt.Line2D([], [], ls="", marker="o", mfc="white", mec=INK, ms=4),
          plt.Line2D([], [], ls="", marker="o", color=INK, ms=4)]
    lb += ["30 × 40 tables", "200 × 300 tables"]
    ax.legend(h, lb, loc="lower left", frameon=False, fontsize=6)
    save(fig, "ch15_criteria")
    s = small
    num("ch15_crit_bea_bond", s.loc["bea", "rel_bond"], 3)
    num("ch15_crit_anneal_bond", s.loc["anneal", "rel_bond"], 3)
    rank = s.ratio.rank()
    num("ch15_crit_bea_rank", int(rank["bea"]))
    num("ch15_crit_nmethods", int(len(rank)))


def fig_ch15_time_quality() -> None:
    """Time per table against the gap to the best order found, 200 x 300 tables."""
    d = _ser()
    sub = d[d.kind.isin(STRUCT) & d.ratio.notna()].copy()
    best = sub.groupby(["size", "kind", "seed"]).crossings.transform("min")
    sub["gap"] = sub.crossings / best - 1
    cols = {**{m: BLUE for m in ["barycenter", "median", "greedy_insertion", "adjacent",
                                 "sifting", "exact", "anneal"]},
            "spectral": GREEN, "ra": GREEN, "roc": VERM, "bea": VERM, "olo": VERM,
            "degree": GRAY, "random": GRAY}
    fig, ax = plt.subplots(figsize=width(1.0, 0.5))
    size = "200x300"
    s = sub[sub["size"] == size].groupby("method")[["time_s", "gap"]].mean()
    s = s.drop([m for m in ["identity"] if m in s.index])
    offs = {"median": (-30, 2), "barycenter": (5, -2), "anneal": (-48, -4),
            "adjacent": (-74, 4), "sifting": (6, -6), "greedy_insertion": (5, -1),
            "bea": (6, -6), "roc": (6, 0), "olo": (6, -3), "spectral": (6, -3), "ra": (6, -2),
            "random": (6, -3), "degree": (6, -3)}
    for m, row in s.iterrows():
        tt = max(row.time_s, 1e-5)
        y = max(100 * row.gap, 0.03)
        ax.scatter(tt, y, s=18, color=cols.get(m, INK), zorder=3)
        ax.annotate(_sname(m), (tt, y), xytext=offs.get(m, (4, 2)),
                    textcoords="offset points", fontsize=6)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("seconds per table")
    ax.set_ylabel("crossings above the best found (%)")
    save(fig, "ch15_time_quality")
    s = sub[sub["size"] == "200x300"].groupby("method")[["time_s", "gap"]].mean()
    num("ch15_tq_l_bary_t", s.loc["barycenter", "time_s"], 2)
    num("ch15_tq_l_bary_gap", 100 * s.loc["barycenter", "gap"], 2)
    num("ch15_tq_l_sift_t", s.loc["sifting", "time_s"], 2)
    num("ch15_tq_l_greedy_t", s.loc["greedy_insertion", "time_s"], 2)
    num("ch15_tq_l_ra_t", 1000 * s.loc["ra", "time_s"], 0)
    num("ch15_tq_l_ra_gap", 100 * s.loc["ra", "gap"], 1)
    num("ch15_tq_l_median_gap", 100 * s.loc["median", "gap"], 2)
    num("ch15_tq_l_median_t", s.loc["median", "time_s"], 2)
    s2 = sub[sub["size"] == "30x40"].groupby("method")[["time_s", "gap"]].mean()
    num("ch15_tq_s_exact_t", s2.loc["exact", "time_s"], 2)
    real = pd.read_csv(RES / "seriation_real.csv")
    g = real.groupby(["table", "method"]).ratio.mean()
    dav = [t for t in real.table.unique() if t.startswith("Davis")][0]
    les = [t for t in real.table.unique() if t.startswith("Les")][0]
    num("ch15_real_davis_bary", g[(dav, "barycenter")], 3)
    num("ch15_real_davis_olo", g[(dav, "olo")], 3)
    num("ch15_real_davis_bea", g[(dav, "bea")], 3)
    num("ch15_real_les_anneal", g[(les, "anneal")], 3)
    num("ch15_real_les_bary", g[(les, "barycenter")], 3)
    num("ch15_real_les_roc", g[(les, "roc")], 3)
    num("ch15_real_les_ra", g[(les, "ra")], 3)


def fig_ch15_scaling() -> None:
    """Runtime of one crossing count and one fit against the number of links."""
    d = pd.read_csv(RES / "scaling.csv")
    ml = pd.read_csv(RES / "multilevel.csv")
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.5),
                             gridspec_kw={"width_ratios": [1.5, 1], "wspace": 0.35})
    ax = axes[0]
    for shape, mk in (("chain", "o"), ("star", "s")):
        s = d[d["shape"] == shape]
        ax.plot(s.links, s.fit_s, mk + "-", color=BLUE, ms=3.5, lw=1,
                label=f"one fit, {shape}")
        ax.plot(s.links, s.count_s.clip(lower=1e-4), mk + "--", color=ORANGE, ms=3.5, lw=1,
                label=f"one crossing count, {shape}")
    x = np.array([5e2, 1.2e6])
    ax.plot(x, 2e-5 * x, color=GRAY, lw=0.6, ls=":")
    ax.text(2e5, 2e-5 * 2e5 * 0.25, "slope 1", fontsize=6, color=GRAY)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("links")
    ax.set_ylabel("seconds")
    ax.legend(frameon=False, fontsize=6, loc="upper left")
    ax = axes[1]
    xs = np.arange(len(ml))
    ax.bar(xs - 0.18, ml.plain_s, 0.34, color=BLUE, label="8 starts on the full schema")
    ax.bar(xs + 0.18, ml.multilevel_s, 0.34, color=GREEN, label="multilevel")
    for i, r in ml.iterrows():
        ax.text(i - 0.18, r.plain_s + 0.4, f"{r.plain_objective:.3f}", ha="center", fontsize=6)
        ax.text(i + 0.18, r.multilevel_s + 0.4, f"{r.multilevel_objective:.3f}", ha="center",
                fontsize=6)
    ax.set_xticks(xs, [f"{s}\n{int(n):,} links".replace(",", " ") for s, n in
                       zip(ml["shape"], ml.links)])
    ax.set_ylabel("seconds")
    ax.legend(frameon=False, fontsize=6, loc="upper right")
    ax.set_ylim(0, ml.plain_s.max() * 1.6)
    save(fig, "ch15_scaling")
    big = d.loc[d.links.idxmax()]
    num("ch15_sc_links_max", _thou(big.links))
    num("ch15_sc_fit_max", big.fit_s, 1)
    num("ch15_sc_count_max", big.count_s, 2)
    num("ch15_sc_elements_max", _thou(big.elements))
    c = d[d["shape"] == "chain"]
    slope = np.polyfit(np.log(c.links[2:]), np.log(c.fit_s[2:]), 1)[0]
    num("ch15_sc_slope", slope, 2)
    st = d[d["shape"] == "star"]
    num("ch15_sc_slope_star", np.polyfit(np.log(st.links[2:]), np.log(st.fit_s[2:]), 1)[0], 2)
    for _, r in ml.iterrows():
        num(f"ch15_ml_{r['shape']}_links", _thou(r.links))
        num(f"ch15_ml_{r['shape']}_plain", r.plain_s, 1)
        num(f"ch15_ml_{r['shape']}_ml", r.multilevel_s, 1)
        num(f"ch15_ml_{r['shape']}_obj", r.multilevel_objective, 3)
        num(f"ch15_ml_{r['shape']}_objp", r.plain_objective, 3)


def num_ch15_memory() -> None:
    """Peak memory of one fit, measured with tracemalloc on two sparse chains."""
    cache = CACHE / "ch15_memory.npz"
    if cache.exists():
        z = np.load(cache)
        links, peaks = z["links"], z["peaks"]
    else:
        rng = np.random.default_rng(3)
        links, peaks = [], []
        for n, p in ((2000, 0.005), (6000, 0.003)):
            s = Schema()
            for a, b in (("a", "b"), ("b", "c")):
                import scipy.sparse as sp
                m = sp.random(n, n, density=p, random_state=rng, format="csr")
                m.data[:] = 1.0
                s.add_relation(a, b, m)
            nnz = sum(r.matrix.nnz for r in s.relations)
            tracemalloc.start()
            CoCross(n_init=1, max_iter=5, random_state=0).fit(s)
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            links.append(nnz)
            peaks.append(peak / 2**20)
        links, peaks = np.array(links), np.array(peaks)
        np.savez(cache, links=links, peaks=peaks)
    num("ch15_mem_links_small", _thou(links[0]))
    num("ch15_mem_peak_small", peaks[0], 1)
    num("ch15_mem_links_large", _thou(links[1]))
    num("ch15_mem_peak_large", peaks[1], 1)
    num("ch15_mem_bytes_per_link", 2**20 * (peaks[1] - peaks[0]) / (links[1] - links[0]), 0)


# --------------------------------------------------------------------------- 2. chance
def fig_ch15_null() -> None:
    """Crossing ratio that the barycentre reaches on random tables of growing size."""
    cache = CACHE / "ch15_null.npz"
    sizes = np.array([10, 20, 40, 80, 160, 320])
    dens = np.array([0.05, 0.2, 0.5])
    if cache.exists():
        z = np.load(cache)
        R, S = z["R"], z["S"]
    else:
        R = np.full((len(dens), len(sizes), 3), np.nan)
        S = np.full((len(sizes), 3), np.nan)
        for i, dd in enumerate(dens):
            for j, n in enumerate(sizes):
                for seed in range(3):
                    a, _ = datasets.bipartite_pattern("random", int(n), int(n * 4 / 3),
                                                      density=float(dd), random_state=seed)
                    if a.sum() < 2:
                        continue
                    ni = 4 if a.sum() < 3e4 else 1
                    R[i, j, seed] = seriate.seriate(a, "barycenter", n_init=ni,
                                                    random_state=seed).crossing_ratio
        for j, n in enumerate(sizes):
            for seed in range(3):
                a, _ = datasets.bipartite_pattern("blocks", int(n), int(n * 4 / 3), noise=0.05,
                                                  random_state=seed)
                S[j, seed] = seriate.seriate(a, "barycenter", n_init=4,
                                             random_state=seed).crossing_ratio
        np.savez(cache, R=R, S=S)
    fig, ax = plt.subplots(figsize=width(0.68, 0.62))
    for i, (dd, col) in enumerate(zip(dens, [SKY, BLUE, BRAND])):
        m = np.nanmean(R[i], axis=1)
        lo, hi = np.nanmin(R[i], axis=1), np.nanmax(R[i], axis=1)
        ax.fill_between(sizes, lo, hi, color=col, alpha=0.2, lw=0)
        ax.plot(sizes, m, "-o", color=col, ms=3, lw=1.1, label=f"random, density {dd:g}")
    ax.plot(sizes, S.mean(1), "-s", color=VERM, ms=3, lw=1.1,
            label="four planted blocks, 5% noise")
    ax.set_xscale("log")
    ax.set_xticks(sizes, [f"{n}×{int(n * 4 / 3)}" for n in sizes], rotation=30)
    ax.minorticks_off()
    ax.set_xlabel("table size (rows × columns)")
    ax.set_ylabel("crossing ratio of the barycentre order")
    ax.set_ylim(0, 1.0)
    ax.legend(frameon=False, fontsize=6, loc="center left", bbox_to_anchor=(1.02, 0.5))
    save(fig, "ch15_null")
    m = np.nanmean(R, axis=2)
    num("ch15_null_80_05", m[0, 3], 2)
    num("ch15_null_80_20", m[1, 3], 2)
    num("ch15_null_80_50", m[2, 3], 2)
    num("ch15_null_20_05", m[0, 1], 2)
    num("ch15_null_20_20", m[1, 1], 2)
    num("ch15_null_320_05", m[0, 5], 2)
    num("ch15_null_320_50", m[2, 5], 2)
    num("ch15_null_10_05", m[0, 0], 2)
    num("ch15_null_blocks_40", S.mean(1)[2], 2)
    num("ch15_null_blocks_320", S.mean(1)[5], 2)


# --------------------------------------------------------------------------- 3. modules
def _dsm(seed: int, buses: int = 2):
    s, truth = datasets.make_dsm(random_state=seed, buses=buses)
    return s, truth["labels"]["component"], truth["orders"]["component"]


MODCOL = [BLUE, ORANGE, GREEN, PURPLE, INK]


def fig_ch15_dsm_heat() -> None:
    """A DSM in the planted order, the CoCross order and the cohesive order."""
    s, lab, planted = _dsm(0)
    rel = s.relations[0]
    m = CoCross(random_state=0).fit(s)
    coh = cells.cohesive_order(m, objective="modularity", random_state=0)
    orders = [("planted modules", planted), ("CoCross", m.orders_["component"]),
              ("cohesive order", coh.orders_["component"])]
    fig, axes = plt.subplots(1, 3, figsize=width(1.0, 0.46))
    a = rel.matrix.toarray()
    for ax, (name, o) in zip(axes, orders):
        ax.imshow(a[np.ix_(o, o)] != 0, cmap=plt.matplotlib.colors.ListedColormap(
            ["white", BRAND]), interpolation="nearest")
        z = lab[o]
        for i, g in enumerate(z):
            ax.add_patch(plt.Rectangle((i - 0.5, -3.2), 1, 2.2, color=MODCOL[g], lw=0,
                                       clip_on=False))
            ax.add_patch(plt.Rectangle((-3.2, i - 0.5), 2.2, 1, color=MODCOL[g], lw=0,
                                       clip_on=False))
        ratio = metrics.crossing_ratio(rel.matrix, o, o)
        cont = datasets.block_contiguity(o, lab)
        ax.set_title(f"{name}\nratio {ratio:.3f}\ncontiguity {cont:.2f}", pad=10)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp_ in ax.spines.values():
            sp_.set_visible(True)
            sp_.set_color(GRAY)
            sp_.set_linewidth(0.5)
        ax.set_xlim(-3.4, len(o) - 0.5)
        ax.set_ylim(len(o) - 0.5, -3.4)
    save(fig, "ch15_dsm_heat")
    num("ch15_dsm_n", int(len(lab)))
    num("ch15_dsm_modules", int(lab.max()))
    num("ch15_dsm_buses", int((lab == lab.max()).sum()))
    for key, (_, o) in zip(("planted", "found", "cohesive"), orders):
        num(f"ch15_dsm_{key}_ratio", metrics.crossing_ratio(rel.matrix, o, o), 3)
        num(f"ch15_dsm_{key}_contig", datasets.block_contiguity(o, lab), 2)
    num("ch15_dsm_cells", int(coh.cells_["component"].n_cells))


def fig_ch15_dsm_seeds() -> None:
    """Contiguity against crossing ratio for ten DSMs, three orders each."""
    cache = CACHE / "ch15_dsm_seeds.npz"
    if cache.exists():
        z = np.load(cache)
        out = z["out"]
    else:
        out = np.zeros((2, 10, 4, 2))  # buses, seed, order(planted, cocross, eff, mod), (ratio, contig)
        for b, buses in enumerate((2, 0)):
            for seed in range(10):
                s, lab, planted = _dsm(seed, buses)
                rel = s.relations[0]
                m = CoCross(random_state=0).fit(s)
                ce = cells.cohesive_order(m, objective="efficacy", random_state=0)
                cm = cells.cohesive_order(m, objective="modularity", random_state=0)
                for k, o in enumerate((planted, m.orders_["component"], ce.orders_["component"],
                                       cm.orders_["component"])):
                    out[b, seed, k] = (metrics.crossing_ratio(rel.matrix, o, o),
                                       datasets.block_contiguity(o, lab))
        np.savez(cache, out=out)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.48), sharey=True)
    names = ["planted", "CoCross", "cohesive (efficacy)", "cohesive (modularity)"]
    cols = [INK, VERM, ORANGE, GREEN]
    marks = ["*", "o", "^", "s"]
    for b, ax in enumerate(axes):
        for seed in range(10):
            ax.plot(out[b, seed, [1, 3], 0], out[b, seed, [1, 3], 1], color=GRAY, lw=0.5,
                    zorder=1)
        for k in range(4):
            ax.scatter(out[b, :, k, 0], out[b, :, k, 1], s=16 if k else 30, color=cols[k],
                       marker=marks[k], label=names[k], zorder=3, alpha=0.9)
        ax.set_xlabel("crossing ratio")
        ax.set_title("two bus components" if b == 0 else "no bus components")
        ax.set_ylim(0, 1.06)
    axes[0].set_ylabel("module contiguity")
    h, lb = axes[1].get_legend_handles_labels()
    fig.legend(h, lb, frameon=False, fontsize=6, loc="upper center", ncol=4,
               bbox_to_anchor=(0.5, -0.07))
    save(fig, "ch15_dsm_seeds")
    mean = out.mean(axis=1)
    for b, tag in ((0, "bus"), (1, "nobus")):
        for k, key in enumerate(("planted", "found", "eff", "mod")):
            num(f"ch15_dsms_{tag}_{key}_ratio", mean[b, k, 0], 3)
            num(f"ch15_dsms_{tag}_{key}_contig", mean[b, k, 1], 2)
        num(f"ch15_dsms_{tag}_mod_min", out[b, :, 3, 1].min(), 2)
        num(f"ch15_dsms_{tag}_found_min", out[b, :, 1, 1].min(), 2)
    num("ch15_dsms_seeds", 10)


def table_ch15_dsm_decomp() -> None:
    """Where the crossings of a DSM come from, for the three orders of the heat map."""
    s, lab, planted = _dsm(0, buses=0)
    rel = s.relations[0]
    m = CoCross(random_state=0).fit(s)
    coh = cells.cohesive_order(m, objective="modularity", random_state=0)
    a = rel.matrix.toarray()
    r, c = np.nonzero(a)
    same = lab[r] == lab[c]
    rows = []
    for name, o in (("planted", planted), ("CoCross", m.orders_["component"]),
                    ("cohesive order", coh.orders_["component"])):
        p = np.argsort(o)
        pr, pc = p[r], p[c]
        cross = ((pr[:, None] - pr[None, :]) * (pc[:, None] - pc[None, :])) < 0
        cross = np.triu(cross, 1)
        mod_r = lab[r]
        within_same = same[:, None] & same[None, :] & (mod_r[:, None] == mod_r[None, :])
        within_diff = same[:, None] & same[None, :] & (mod_r[:, None] != mod_r[None, :])
        noise_any = ~(same[:, None] & same[None, :])
        tot = cross.sum()
        rows.append([name, int(cross[within_same].sum()), int(cross[within_diff].sum()),
                     int(cross[noise_any].sum()), int(tot),
                     f"{datasets.block_contiguity(o, lab):.2f}"])
    tex = latex_table(rows, ["order", "same module", "two modules", "noise link", "total",
                             "contiguity"], align="lrrrrr")
    save_table("ch15_dsm_decomp", tex)
    num("ch15_dec_planted_two", rows[0][2])
    num("ch15_dec_found_two", rows[1][2])
    num("ch15_dec_planted_same", rows[0][1])
    num("ch15_dec_found_same", rows[1][1])
    num("ch15_dec_planted_noise", rows[0][3])
    num("ch15_dec_found_noise", rows[1][3])
    num("ch15_dec_planted_tot", rows[0][4])
    num("ch15_dec_found_tot", rows[1][4])
    num("ch15_dec_coh_tot", rows[2][4])
    num("ch15_dec_noise_links", int((~same).sum() // 2))
    num("ch15_dec_links", int(len(r) // 2))


# --------------------------------------------------------------------------- 4. dense
def fig_ch15_dense() -> None:
    """Block tables with constant contrast and growing fill."""
    cache = CACHE / "ch15_dense.npz"
    pouts = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
    n, mcols, k = 60, 80, 3
    if cache.exists():
        z = np.load(cache)
        out = z["out"]
    else:
        from sklearn.metrics import adjusted_rand_score as ari

        out = np.zeros((len(pouts), 5, 9))
        for i, pout in enumerate(pouts):
            for seed in range(5):
                rng = np.random.default_rng(seed)
                rl = np.repeat(np.arange(k), n // k)
                cl = np.repeat(np.arange(k), mcols // k + 1)[:mcols]
                pr = np.where(rl[:, None] == cl[None, :], pout + 0.3, pout)
                a = (rng.random((n, mcols)) < pr).astype(float)
                perm_r, perm_c = rng.permutation(n), rng.permutation(mcols)
                a, rl = a[perm_r][:, perm_c], rl[perm_r]
                planted_r = np.argsort(rl, kind="stable")
                planted_c = np.argsort(cl[perm_c], kind="stable")
                b, _ = datasets.bipartite_pattern("random", n, mcols, density=float(a.mean()),
                                                  random_state=seed)

                def thirds(o):
                    lab = np.empty(n, int)
                    lab[o] = np.repeat(np.arange(k), n // k)
                    return lab

                bar = seriate.seriate(a, "barycenter", n_init=4, random_state=seed)
                olo = seriate.seriate(a, "olo")
                nul = seriate.seriate(b, "barycenter", n_init=4, random_state=seed)
                chi = seriate.seriate(a, "barycenter", n_init=4, random_state=seed,
                                      weighting="chi2")
                res = seriate.seriate(a, "barycenter", n_init=4, random_state=seed,
                                      weighting="residual")
                out[i, seed] = (a.mean(), metrics.crossing_ratio(a, planted_r, planted_c),
                                bar.crossing_ratio, nul.crossing_ratio,
                                ari(rl, thirds(bar.row_order)), ari(rl, thirds(olo.row_order)),
                                olo.crossing_ratio, ari(rl, thirds(chi.row_order)),
                                ari(rl, thirds(res.row_order)))
        np.savez(cache, out=out)
    mean = out.mean(axis=1)
    fill = mean[:, 0]
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.48), gridspec_kw={"wspace": 0.38})
    ax = axes[0]
    ax.plot(fill, mean[:, 1], "-*", color=INK, ms=5, lw=1, label="planted order")
    ax.plot(fill, mean[:, 2], "-o", color=BLUE, ms=3, lw=1.1, label="barycentre order")
    ax.plot(fill, mean[:, 3], "--", color=GRAY, lw=1.1,
            label="barycentre, random table")
    ax.set_xlabel("fill (share of non-zero entries)")
    ax.set_ylabel("crossing ratio")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    ax = axes[1]
    ax.plot(fill, mean[:, 4], "-o", color=BLUE, ms=3, lw=1.1, label="barycentre")
    ax.plot(fill, mean[:, 5], "-s", color=VERM, ms=3, lw=1.1, label="optimal leaf order")
    ax.set_xlabel("fill (share of non-zero entries)")
    ax.set_ylabel("recovery of row blocks (ARI)")
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    save(fig, "ch15_dense")
    num("ch15_dense_fill_lo", fill[1], 2)
    num("ch15_dense_fill_hi", fill[-1], 2)
    num("ch15_dense_planted_lo", mean[1, 1], 2)
    num("ch15_dense_planted_hi", mean[-1, 1], 2)
    num("ch15_dense_planted_0", mean[0, 1], 2)
    num("ch15_dense_found_hi", mean[-1, 2], 2)
    num("ch15_dense_null_hi", mean[-1, 3], 2)
    num("ch15_dense_found_lo", mean[1, 2], 2)
    num("ch15_dense_null_lo", mean[1, 3], 2)
    num("ch15_dense_ari_0", mean[0, 4], 2)
    num("ch15_dense_ari_lo", mean[1, 4], 2)
    num("ch15_dense_ari_mid", mean[4, 4], 2)
    num("ch15_dense_olo_lo", mean[1, 5], 2)
    num("ch15_dense_olo_mid", mean[4, 5], 2)
    num("ch15_dense_seeds", 5)
    num("ch15_dense_chi_lo", mean[1, 7], 2)
    num("ch15_dense_res_lo", mean[1, 8], 2)
    num("ch15_dense_chi_mid", mean[4, 7], 2)
    num("ch15_dense_res_mid", mean[4, 8], 2)


# --------------------------------------------------------------------------- 5. overlap
def _overlap_table(seed: int = 0):
    """Four row blocks; group 0 shares rows with each of the other three groups."""
    rng = np.random.default_rng(seed)
    k, size, shared = 4, 10, 3
    col_lab = np.repeat(np.arange(k), 8)
    members = [list(range(b * size, (b + 1) * size)) for b in range(k)]
    n = k * size
    extra = []
    for (b1, b2) in ((0, 1), (0, 2), (0, 3)):
        for _ in range(shared):
            members[b1].append(n)
            members[b2].append(n)
            extra.append((b1, b2))
            n += 1
    mem = np.zeros((n, k), bool)
    for b, ms in enumerate(members):
        mem[ms, b] = True
    p = np.where(mem[:, col_lab], 0.75, 0.03)
    a = (rng.random(p.shape) < p).astype(float)
    pr, pc = rng.permutation(n), rng.permutation(len(col_lab))
    return a[pr][:, pc], mem[pr], col_lab[pc]


def fig_ch15_overlap() -> None:
    """Overlapping groups along one order: a chain of overlaps fits, other overlaps do not."""
    s1, t1 = datasets.make_overlapping(random_state=0)
    m1 = CoCross(random_state=0).fit(s1)
    a2, mem2, cl2 = _overlap_table(0)
    s2 = Schema()
    s2.add_relation("row", "col", a2)
    m2 = CoCross(random_state=0).fit(s2)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.5),
                             gridspec_kw={"width_ratios": [1, 1], "wspace": 0.35})

    def spread(order, rows):
        pos = np.argsort(order)[rows]
        return (pos.max() - pos.min() + 1) / len(rows)

    spreads = []
    for ax, (a, mem, ro, co, title) in zip(axes, [
            (s1.relations[0].matrix.toarray(), t1["membership"]["row"], m1.orders_["row"],
             m1.orders_["col"], "overlaps form a chain"),
            (a2, mem2, m2.orders_["row"], m2.orders_["col"],
             "one group overlaps three others")]):
        ax.imshow(a[np.ix_(ro, co)] != 0, cmap=plt.matplotlib.colors.ListedColormap(
            ["white", BRAND]), interpolation="nearest", aspect="auto")
        k = mem.shape[1]
        for b in range(k):
            rows = np.flatnonzero(mem[ro, b])
            ax.scatter(np.full(rows.size, -1.8 - 1.6 * (k - 1 - b)), rows, s=9, marker="s",
                       color=MODCOL[b], clip_on=False, lw=0)
        ax.set_xlim(-1.8 - 1.6 * k, a.shape[1] - 0.5)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title)
        ax.set_xlabel("columns in the co-ordered order")
        spreads.append([spread(ro, np.flatnonzero(mem[:, b])) for b in range(k)])
    axes[0].set_ylabel("rows in the co-ordered order")
    save(fig, "ch15_overlap")
    num("ch15_ov1_maxspread", max(spreads[0]), 2)
    num("ch15_ov2_maxspread", max(spreads[1]), 2)
    num("ch15_ov2_minspread", min(spreads[1]), 2)
    num("ch15_ov1_shared", int((t1["membership"]["row"].sum(1) > 1).sum()))
    num("ch15_ov2_shared", int((mem2.sum(1) > 1).sum()))
    num("ch15_ov2_rows", int(a2.shape[0]))
    # the fix: blocks as a hub set (io.from_blockclust), drawn by co-ordering
    blocks = [{"row": np.flatnonzero(mem2[:, b]), "col": np.flatnonzero(cl2 == b)}
              for b in range(mem2.shape[1])]
    hub = io.from_blockclust(blocks, {"row": a2.shape[0], "col": a2.shape[1]}, schema=s2)
    m3 = CoCross(random_state=0).fit(hub)
    num("ch15_ov_hub_sets", len(hub.sets))
    num("ch15_ov_hub_rel", len(hub.relations))
    sp3 = [spread(m3.orders_["row"], np.flatnonzero(mem2[:, b])) for b in range(mem2.shape[1])]
    num("ch15_ov3_maxspread", max(sp3), 2)
    c = cells.segment(m2, on="row", n_cells=4)
    lab = c.set_labels["row"] if isinstance(c.set_labels, dict) else c.set_labels
    lab = np.asarray(lab)
    shared = mem2.sum(1) > 1
    num("ch15_ov_cells_shared_one", int(shared.sum()))


# --------------------------------------------------------------------------- 6. C1P
def _c1p(a, ro, co) -> bool:
    b = a[np.ix_(ro, co)] != 0
    ok_r = all((np.diff(np.flatnonzero(r)) == 1).all() for r in b if r.sum() > 1)
    ok_c = all((np.diff(np.flatnonzero(c)) == 1).all() for c in b.T if c.sum() > 1)
    return bool(ok_r and ok_c)


def fig_ch15_c1p() -> None:
    """Recovery of consecutive-ones orders as noise grows."""
    cache = CACHE / "ch15_c1p.npz"
    noises = np.array([0.0, 0.01, 0.02, 0.05, 0.1])
    methods = ["spectral", "ra", "barycenter", "sifting", "olo"]
    if cache.exists():
        z = np.load(cache)
        out = z["out"]
    else:
        out = np.zeros((2, len(noises), len(methods) + 1, 10, 3))
        for ki, kind in enumerate(("banded", "staircase")):
            for ni, noise in enumerate(noises):
                for seed in range(10):
                    a, tr = datasets.bipartite_pattern(kind, 30, 40, noise=noise,
                                                       random_state=seed)
                    for mi, meth in enumerate(methods):
                        r = seriate.seriate(a, meth, random_state=seed)
                        ag = 0.5 * (datasets.order_agreement(r.row_order, tr["row_order"])
                                    + datasets.order_agreement(r.col_order, tr["col_order"]))
                        out[ki, ni, mi, seed] = (ag, _c1p(a, r.row_order, r.col_order),
                                                 r.crossing_ratio)
                    out[ki, ni, -1, seed] = (1.0, _c1p(a, tr["row_order"], tr["col_order"]),
                                             metrics.crossing_ratio(a, tr["row_order"],
                                                                    tr["col_order"]))
        np.savez(cache, out=out)
    mean = out.mean(axis=3)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.46), sharey=True)
    cols = [GREEN, SKY, BLUE, BRAND, VERM]
    marks = ["o", "v", "s", "D", "^"]
    for ki, ax in enumerate(axes):
        for mi, meth in enumerate(methods):
            ax.plot(noises, mean[ki, :, mi, 0], "-" + marks[mi], color=cols[mi], ms=3, lw=1.1,
                    label=_sname(meth))
        ax.set_xlabel("share of flipped entries")
        ax.set_title(["banded tables", "staircase tables"][ki])
        ax.set_ylim(0.45, 1.02)
    axes[0].set_ylabel("agreement with the planted order")
    h, lb = axes[1].get_legend_handles_labels()
    fig.legend(h, lb, frameon=False, fontsize=6, loc="upper center", ncol=5,
               bbox_to_anchor=(0.5, -0.07))
    save(fig, "ch15_c1p")
    for ki, kind in enumerate(("banded", "staircase")):
        for mi, meth in enumerate(methods):
            num(f"ch15_c1p_{kind}_{meth}_0", mean[ki, 0, mi, 1], 2)
            num(f"ch15_c1p_{kind}_{meth}_agree10", mean[ki, -1, mi, 0], 2)
            num(f"ch15_c1p_{kind}_{meth}_ratio10", mean[ki, -1, mi, 2], 2)
        num(f"ch15_c1p_{kind}_planted_ratio10", mean[ki, -1, -1, 2], 2)
        num(f"ch15_c1p_{kind}_spectral_agree05", mean[ki, 3, 0, 0], 2)
        num(f"ch15_c1p_{kind}_olo_agree05", mean[ki, 3, 4, 0], 2)
        num(f"ch15_c1p_{kind}_sifting_agree05", mean[ki, 3, 3, 0], 2)
    num("ch15_c1p_seeds", 10)


# --------------------------------------------------------------------------- 7. API
def num_ch15_api() -> None:
    """Numbers of the API listings of the chapter (the snippets are run in the text check)."""
    s, truth = datasets.make_chain((40, 50, 30, 40), noise=0.05, random_state=1)
    m = CoCross(random_state=0).fit(s)
    num("ch15_api_obj", m.objective_, 3)
    m2 = CoCross(init=truth["orders"], n_init=1, random_state=0).fit(s)
    num("ch15_api_obj_truth", m2.objective_, 3)
    t0 = time.perf_counter()
    cells.cohesive_order(m, random_state=0)
    num("ch15_api_coh_s", time.perf_counter() - t0, 2)


# --------------------------------------------------------------------------- appendix C
def table_ch15_datasets() -> None:
    """Default sizes of every generator and dataset of cocross.datasets (appendix C)."""
    from cocross import io as cio

    def row(name, s):
        sets = ", ".join(f"{k.replace('_', ' ')} {v.n}" for k, v in s.sets.items())
        links = sum(int(r.matrix.nnz // (2 if r.source == r.target else 1)) for r in s.relations)
        return [r"\code{" + name.replace("_", r"\_") + "}", sets, len(s.relations), links]

    rows = [
        row("make_star", datasets.make_star(random_state=0)[0]),
        row("make_chain", datasets.make_chain(random_state=0)[0]),
        row("make_cycle", datasets.make_cycle(random_state=0)[0]),
        row("make_multipartite", datasets.make_multipartite(
            [("author", "paper"), ("paper", "concept"), ("paper", "paper")])[0]),
        row("make_dsm", datasets.make_dsm(random_state=0)[0]),
        row("make_signed", datasets.make_signed(random_state=0)[0]),
        row("make_overlapping", datasets.make_overlapping(random_state=0)[0]),
        row("make_cell_formation", datasets.make_cell_formation(random_state=0)[0]),
        row("make_temporal", datasets.make_temporal(random_state=0)[0][0]),
        row("supplier_timeline", datasets.supplier_timeline()[0][0]),
        row("davis_southern_women", datasets.davis_southern_women()),
        row("les_miserables", datasets.les_miserables()),
        row("product_knowledge_graph", datasets.product_knowledge_graph()),
        row("tool_assignment", datasets.tool_assignment()[0]),
        row("traceability_qfd", datasets.traceability_qfd()[0]),
        row("university_ranking", datasets.university_ranking()[0]),
        row("flavour_network_synthetic", datasets.flavour_network_synthetic()[0]),
        row("make_ocel_log", cio.from_ocel(datasets.make_ocel_log()[0])),
    ]
    lines = [r"\begin{tabularx}{\textwidth}{@{}l>{\raggedright}Xrr@{}}", r"\toprule",
             r"Function & Sets and sizes & Rel. & Links\\", r"\midrule"]
    for r in rows:
        lines.append(" & ".join(str(x) for x in r) + r"\\")
        if r[0].startswith(r"\code{supplier"):
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabularx}"]
    save_table("ch15_datasets", "\n".join(lines) + "\n")
    s = datasets.davis_southern_women()
    num("ch15_data_davis_links", int(s.relations[0].matrix.nnz))
    num("ch15_data_lesmis_pairs", int(datasets.les_miserables().relations[0].matrix.nnz // 2))
    num("ch15_data_kg_triples", len(datasets.product_knowledge_graph(as_triples=True)))
    num("ch15_data_kinds", len(datasets.PATTERN_KINDS))


# --------------------------------------------------------------------------- yardsticks
def num_ch15_running() -> None:
    """The three yardsticks on the running example of Part I."""
    import running_example as rx

    w, _, _ = rx.table()
    ro, co = rx.planted_orders()
    ex = seriate.seriate(w, "exact")
    ba = seriate.seriate(w, "barycenter", random_state=0)
    num("ch15_rx_recorded", metrics.crossings(w))
    num("ch15_rx_planted", metrics.crossings(w, ro, co))
    num("ch15_rx_exact", ex.crossings)
    num("ch15_rx_bary", ba.crossings)
    num("ch15_rx_expected", metrics.expected_crossings(w), 2)
    rng = np.random.default_rng(0)
    sample = [metrics.crossings(w, rng.permutation(6), rng.permutation(7)) for _ in range(2000)]
    num("ch15_rx_sd", float(np.std(sample)), 1)
    num("ch15_rx_lo", metrics.expected_crossings(w) - float(np.std(sample)), 1)
    num("ch15_rx_hi", metrics.expected_crossings(w) + float(np.std(sample)), 1)
    num("ch15_rx_ratio_planted", metrics.crossing_ratio(w, ro, co), 3)
    num("ch15_rx_ratio_exact", ex.crossing_ratio, 3)
    num("ch15_rx_ratio_recorded", metrics.crossing_ratio(w), 3)
