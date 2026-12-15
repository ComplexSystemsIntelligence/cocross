"""Chapter 13 -- Anomalies and statistical tests: figures, tables and numbers.

Crossing-based link and element scores (``cocross.anomaly``) on the running example, on cell
formation tables with planted exceptional links, on banded tables with planted far links, on
tables with a corrupted row and on a star schema with errors in one relation; and the
permutation test of structure. Comparison scores: the distance of a link from the diagonal of
the co-ordered table, the residual of a link against the density of its block (cells of
chapter 9) and against independence of rows and columns.
"""

from __future__ import annotations

import pathlib

import numpy as np

import running_example as rx
from _common import (BLUE, BRAND, GRAY, GREEN, INK, ORANGE, PURPLE, SKY, VERM, latex_table, num, plt,
                     save, save_table, width)
from cocross import CoCross, Schema, anomaly, cells, datasets, viz
from cocross._orders import order_to_pos

CACHE = pathlib.Path(__file__).resolve().parent / "cache"
CACHE.mkdir(exist_ok=True)
SCORE_NAMES = ["crossing ratio", "crossing contribution", "distance from diagonal", "block residual",
               "independence residual"]
SCORE_COLOURS = {"crossing ratio": BRAND, "crossing contribution": SKY, "distance from diagonal": GREEN,
                 "block residual": ORANGE, "independence residual": GRAY}


# ------------------------------------------------------------------ helpers
def all_scores(s: Schema, m) -> tuple[dict, np.ndarray, np.ndarray]:
    """Five scores for every link of the single relation of ``s`` under the orders of ``m``."""
    rel = s.relations[0]
    w = rel.matrix.toarray()
    df = anomaly.link_scores(s, m, sort=False)
    i, j = df["source"].to_numpy(), df["target"].to_numpy()
    ro, co = m.orders_[rel.source], m.orders_[rel.target]
    pr = order_to_pos(ro)[i] / (len(ro) - 1)
    pc = order_to_pos(co)[j] / (len(co) - 1)
    out = {"crossing ratio": df["ratio"].to_numpy(), "crossing contribution": df["crossings"].to_numpy(),
           "distance from diagonal": np.abs(pr - pc)}
    cl = cells.segment(m, s)
    lr, lc = cl.labels[rel.source], cl.labels[rel.target]
    k = int(max(lr.max(), lc.max())) + 1
    dens = np.zeros((k, k))
    for a in range(k):
        for b in range(k):
            ra, cb = lr == a, lc == b
            if ra.any() and cb.any():
                dens[a, b] = (w[np.ix_(ra, cb)] != 0).mean()
    out["block residual"] = 1 - dens[np.maximum(lr[i], 0), np.maximum(lc[j], 0)]
    r, c, n = (w != 0).sum(1), (w != 0).sum(0), (w != 0).sum()
    out["independence residual"] = 1 - r[i] * c[j] / n
    return out, i, j


def ranked(v: np.ndarray, seed: int) -> np.ndarray:
    """Indices by decreasing score, ties broken at random (reproducibly)."""
    return np.lexsort((np.random.default_rng(seed).random(len(v)), -v))


def blocks_instance(exc: float, seed: int):
    s, t = datasets.make_cell_formation(24, 48, 4, voids=0.15, exceptional=exc, random_state=seed)
    planted = set(map(tuple, t["exceptional"]))
    return s, planted, t


def banded_instance(n_anom: int, seed: int):
    a, _ = datasets.bipartite_pattern("banded", 40, 50, k=5, random_state=seed, shuffle=False)
    rng = np.random.default_rng(seed)
    a = a.copy()
    n, m = a.shape
    x, y = np.arange(n) / (n - 1), np.arange(m) / (m - 1)
    far = np.argwhere((np.abs(x[:, None] - y[None, :]) > 0.35) & (a == 0))
    pick = far[rng.choice(len(far), n_anom, replace=False)]
    a[pick[:, 0], pick[:, 1]] = 1
    pr, pc = rng.permutation(n), rng.permutation(m)
    a = a[np.ix_(pr, pc)]
    inv_r, inv_c = np.argsort(pr), np.argsort(pc)
    planted = {(int(inv_r[p]), int(inv_c[q])) for p, q in pick}
    s = Schema()
    s.add_set("row", [f"r{i + 1}" for i in range(n)])
    s.add_set("col", [f"c{j + 1}" for j in range(m)])
    s.add_relation("row", "col", a, name="band")
    return s, planted


# ------------------------------------------------------------------ 1 running example
def num_running() -> None:
    s = rx.schema()
    ro, co = rx.planted_orders()
    orders = {"machines": ro, "parts": co}
    sc = anomaly.link_scores(s, orders)
    row = sc[(sc.source_label == "M4") & (sc.target_label == "P6")].iloc[0]
    num("ch13_run_exc_cross", row.crossings)
    num("ch13_run_exc_exp", row.expected)
    num("ch13_run_exc_ratio", row.ratio, 2)
    num("ch13_run_exc_rank", int(sc.index[(sc.source_label == "M4") & (sc.target_label == "P6")][0]) + 1)
    top = sc.iloc[0]
    num("ch13_run_top", f"{top.source_label}--{top.target_label}")
    num("ch13_run_top_cross", top.crossings)
    num("ch13_run_top_exp", top.expected)
    num("ch13_run_top_ratio", top.ratio, 2)
    num("ch13_run_links", len(sc))
    w, _, _ = rx.table()
    r, c, d, contrib = anomaly.link_crossings(w, ro, co)
    num("ch13_run_total", contrib.sum() / 2)
    rnd = np.random.default_rng(0)
    rr, cc = rnd.permutation(6), rnd.permutation(7)
    sr = anomaly.link_scores(s, {"machines": rr, "parts": cc})
    num("ch13_run_rand_mean", sr.ratio.mean(), 2)
    num("ch13_run_planted_mean", sc.ratio.mean(), 2)
    es = anomaly.element_scores(s, orders, "machines")
    num("ch13_run_el_top", es.label.iloc[0])
    num("ch13_run_el_top_ratio", es.ratio.iloc[0], 2)


def fig_running() -> None:
    s = rx.schema()
    w, mach, parts = rx.table()
    ro, co = rx.planted_orders()
    sc = anomaly.link_scores(s, {"machines": ro, "parts": co}, sort=False)
    pr, pc = order_to_pos(ro), order_to_pos(co)
    grid = np.full((6, 7), np.nan)
    cr = np.full((6, 7), np.nan)
    for _, r in sc.iterrows():
        grid[pr[r.source], pc[r.target]] = r.ratio
        cr[pr[r.source], pc[r.target]] = r.crossings
    es_m = anomaly.element_scores(s, {"machines": ro, "parts": co}, "machines").set_index("element")
    es_p = anomaly.element_scores(s, {"machines": ro, "parts": co}, "parts").set_index("element")
    fig, ax = plt.subplots(figsize=width(0.7, 0.72), layout="constrained")
    cmap = plt.get_cmap("Oranges").copy()
    cmap.set_bad("#F4F6F8")
    im = ax.imshow(grid, cmap=cmap, vmin=0, vmax=1)
    for a in range(6):
        for b in range(7):
            if not np.isnan(cr[a, b]):
                ax.text(b, a, f"{cr[a, b]:.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if grid[a, b] > 0.6 else INK)
    ax.set_xticks(range(7))
    ax.set_xticklabels([parts[k] for k in co], fontsize=7)
    ax.set_yticks(range(6))
    ax.set_yticklabels([mach[k] for k in ro], fontsize=7)
    ax.xaxis.tick_top()
    for b in range(7):
        ax.text(b, 6.1, f"{es_p.loc[co[b], 'ratio']:.2f}", ha="center", va="top", fontsize=6.5, color=GRAY)
    for a in range(6):
        ax.text(6.65, a, f"{es_m.loc[ro[a], 'ratio']:.2f}", ha="left", va="center", fontsize=6.5, color=GRAY)
    ax.text(6.65, 6.1, "element\nratio", ha="left", va="top", fontsize=6, color=GRAY)
    ax.add_patch(plt.Rectangle((pc[5] - 0.5, pr[3] - 0.5), 1, 1, fill=False, ec=VERM, lw=1.6))
    ax.set_xlim(-0.5, 7.4)
    ax.set_ylim(6.9, -0.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
    cb.set_label("crossing ratio of the link", fontsize=7)
    cb.ax.tick_params(labelsize=6.5)
    save(fig, "ch13_running")


# ------------------------------------------------------------------ 2 planted exceptions
def fig_planted_heatmap() -> None:
    s, planted, t = blocks_instance(0.03, 0)
    m = CoCross(random_state=0).fit(s)
    sc = anomaly.link_scores(s, m)
    k = len(planted)
    top = list(zip(sc.source[:k], sc.target[:k]))
    hit = sum(p in planted for p in top)
    rel = s.relations[0]
    pr, pc = order_to_pos(m.orders_[rel.source]), order_to_pos(m.orders_[rel.target])
    fig, ax = plt.subplots(figsize=width(1.0, 0.56), layout="constrained")
    viz.heatmap(m, ax=ax, colorbar=False, highlight_exceptions=False, title="")
    for t_ in ("left", "center", "right"):
        ax.set_title("", loc=t_)
    for a, b in planted:
        ax.add_patch(plt.Rectangle((pc[b] - 0.5, pr[a] - 0.5), 1, 1, fill=False, ec=VERM, lw=1.1))
    for a, b in top:
        ax.plot(pc[b], pr[a], "o", ms=7, mfc="none", mec=GREEN, mew=1.2)
    save(fig, "ch13_planted_heatmap")
    num("ch13_ph_k", k)
    num("ch13_ph_hit", hit)
    num("ch13_ph_prec", hit / k, 2)
    num("ch13_ph_base", k / len(sc), 2)
    num("ch13_ph_links", len(sc))
    cl = cells.segment(m, s)
    exc = cl.exceptional[rel.name]
    found = set(zip(exc.source, exc.target))
    num("ch13_ph_cells", cl.n_cells)
    num("ch13_ph_cellexc", len(found))
    num("ch13_ph_cellhit", len(found & planted))


def _pr_curve(y: np.ndarray, v: np.ndarray, seed: int, grid: np.ndarray) -> np.ndarray:
    o = ranked(v, seed)
    yy = y[o]
    tp = np.cumsum(yy)
    prec = tp / np.arange(1, len(yy) + 1)
    rec = tp / max(yy.sum(), 1)
    # interpolated precision: best precision at recall >= r
    best = np.maximum.accumulate(prec[::-1])[::-1]
    return np.array([best[np.searchsorted(rec, r)] if r <= rec[-1] else 0.0 for r in grid])


def _scenario(kind: str, seeds=range(8)):
    curves = {nm: [] for nm in SCORE_NAMES}
    patk = {nm: [] for nm in SCORE_NAMES}
    grid = np.linspace(0.02, 1, 50)
    for seed in seeds:
        if kind == "blocks":
            s, planted, _ = blocks_instance(0.03, seed)
        else:
            s, planted = banded_instance(10, seed)
        m = CoCross(random_state=0).fit(s)
        sc, i, j = all_scores(s, m)
        y = np.array([(int(a), int(b)) in planted for a, b in zip(i, j)])
        k = int(y.sum())
        for nm, v in sc.items():
            curves[nm].append(_pr_curve(y, v, seed, grid))
            patk[nm].append(y[ranked(v, seed)[:k]].mean())
    return grid, {nm: np.mean(c, axis=0) for nm, c in curves.items()}, {nm: np.mean(p) for nm, p in patk.items()}


def fig_pr_curves() -> None:
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.44), layout="constrained", sharey=True)
    rows = []
    store = {}
    for ax, kind, ttl in zip(axes, ("blocks", "banded"),
                             ("four cells, 3 % exceptional links", "a band, 10 far links")):
        grid, curves, patk = _scenario(kind)
        store[kind] = patk
        for nm in SCORE_NAMES:
            ax.plot(grid, curves[nm], color=SCORE_COLOURS[nm], lw=1.5 if "crossing" in nm else 1.1,
                    ls="--" if nm == "crossing contribution" else "-", label=nm)
        ax.set_title(ttl, fontsize=7.5, loc="left")
        ax.set_xlabel("recall")
        ax.set_ylim(-0.02, 1.04)
    axes[0].set_ylabel("precision")
    axes[1].legend(frameon=False, fontsize=6.5, loc="lower left")
    save(fig, "ch13_pr_curves")
    for kind in ("blocks", "banded"):
        for nm in SCORE_NAMES:
            num(f"ch13_patk_{kind}_{nm.split()[0]}", store[kind][nm], 2)
    for nm in SCORE_NAMES:
        rows.append([nm, store["blocks"][nm], store["banded"][nm]])
    save_table("ch13_patk", latex_table(rows, ["score", "cells, 3 \\% exceptions", "band, 10 far links"],
                                        fmt="{:.2f}"))


def fig_share() -> None:
    shares = (0.01, 0.02, 0.04, 0.06, 0.08, 0.1)
    res = {nm: [] for nm in ("crossing ratio", "distance from diagonal", "block residual",
                             "independence residual")}
    base, planted_n = [], []
    for exc in shares:
        vals = {nm: [] for nm in res}
        bb, nn = [], []
        for seed in range(6):
            s, planted, _ = blocks_instance(exc, seed)
            if not planted:
                continue
            m = CoCross(random_state=0).fit(s)
            sc, i, j = all_scores(s, m)
            y = np.array([(int(a), int(b)) in planted for a, b in zip(i, j)])
            k = int(y.sum())
            for nm in res:
                vals[nm].append(y[ranked(sc[nm], seed)[:k]].mean())
            bb.append(k / len(y))
            nn.append(k)
        for nm in res:
            res[nm].append(np.mean(vals[nm]))
        base.append(np.mean(bb))
        planted_n.append(np.mean(nn))
    fig, ax = plt.subplots(figsize=width(1.0, 0.42), layout="constrained")
    x = 100 * np.array(shares)
    for nm, v in res.items():
        ax.plot(x, v, color=SCORE_COLOURS[nm], marker="o", ms=3, lw=1.5 if "crossing" in nm else 1.1,
                label=nm)
    ax.plot(x, base, color=INK, lw=0.8, ls=":", label="random guess")
    ax.set_xlabel("exceptional links (% of the entries outside the cells)")
    ax.set_ylabel("precision at k")
    ax.set_ylim(-0.02, 1.04)
    ax.legend(frameon=False, fontsize=6.5, loc="center left", bbox_to_anchor=(1.01, 0.5))
    save(fig, "ch13_share")
    num("ch13_share_lo", res["crossing ratio"][0], 2)
    num("ch13_share_hi", res["crossing ratio"][-1], 2)
    num("ch13_share_base_lo", base[0], 3)
    num("ch13_share_n_lo", planted_n[0], 1)
    num("ch13_share_n_hi", planted_n[-1], 1)
    num("ch13_share_block_min", min(res["block residual"]), 2)


# ------------------------------------------------------------------ 3 elements
def corrupted_instance(seed: int):
    s, t = datasets.make_cell_formation(24, 48, 4, voids=0.15, exceptional=0.02, random_state=seed)
    w = s.relations[0].matrix.toarray()
    rng = np.random.default_rng(seed)
    lab_r = np.asarray(t["labels"]["machine"])
    lab_c = np.asarray(t["labels"]["part"])
    deg = int(w[0].sum())
    w[0] = 0
    w[0, rng.choice(48, deg, replace=False)] = 1  # a row entered at random: a data error
    own = np.flatnonzero(w[1])
    other = (lab_r[1] + 2) % 4
    cand = np.flatnonzero((lab_c == other) & (w[1] == 0))
    half = own[: len(own) // 2]
    w[1, half] = 0
    w[1, rng.choice(cand, len(half), replace=False)] = 1  # a machine shared by two cells
    s2 = Schema()
    s2.add_set("machine", s.sets["machine"].labels)
    s2.add_set("part", s.sets["part"].labels)
    s2.add_relation("machine", "part", w, name="routing")
    return s2


def fig_elements() -> None:
    s = corrupted_instance(0)
    m = CoCross(random_state=0).fit(s)
    es = anomaly.element_scores(s, m, "machine")
    ranks_rand, ranks_split = [], []
    for seed in range(10):
        si = corrupted_instance(seed)
        mi = CoCross(random_state=0).fit(si)
        e = anomaly.element_scores(si, mi, "machine")
        pos = {el: r for r, el in enumerate(e.element)}
        ranks_rand.append(pos[0] + 1)
        ranks_split.append(pos[1] + 1)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=width(1.0, 0.4), layout="constrained",
                                 gridspec_kw={"width_ratios": [2.2, 1]})
    order = m.orders_["machine"]
    ratio = es.set_index("element").loc[order, "ratio"].to_numpy()
    cols = [VERM if e == 0 else (PURPLE if e == 1 else "#9AA5B1") for e in order]
    a1.bar(np.arange(len(order)), ratio, color=cols)
    a1.set_xticks(np.arange(len(order)))
    a1.set_xticklabels([s.sets["machine"].labels[e] for e in order], rotation=90, fontsize=6)
    a1.set_ylabel("element crossing ratio")
    a1.set_xlabel("machines in the co-ordered order")
    from matplotlib.patches import Patch
    a1.legend(handles=[Patch(color=VERM, label="random row"),
                       Patch(color=PURPLE, label="machine shared by two cells")],
              frameon=False, fontsize=6.5, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    rng = np.random.default_rng(1)
    a2.scatter(np.zeros(10) + rng.uniform(-0.12, 0.12, 10), ranks_rand, color=VERM, s=14)
    a2.scatter(np.ones(10) + rng.uniform(-0.12, 0.12, 10), ranks_split, color=PURPLE, s=14)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["random\nrow", "shared\nmachine"], fontsize=7)
    a2.set_ylabel("rank among 24 machines")
    a2.set_ylim(25, 0)
    a2.set_xlim(-0.5, 1.5)
    save(fig, "ch13_elements")
    num("ch13_el_rand_top", int(np.sum(np.array(ranks_rand) == 1)))
    num("ch13_el_rand_med", float(np.median(ranks_rand)))
    num("ch13_el_split_med", float(np.median(ranks_split)))
    num("ch13_el_ratio0", es.set_index("element").loc[0, "ratio"], 2)
    num("ch13_el_ratio_med", float(np.median(es.ratio)), 2)


# ------------------------------------------------------------------ 4 star schema
def star_instance(seed: int, n_err: int = 12):
    s, t = datasets.make_star(40, (30, 25, 20), n_blocks=4, density=0.5, noise=0.0, random_state=seed,
                              names=["product", "supplier", "plant", "customer"])
    bad = s.relations[1]
    a = bad.matrix.toarray()
    rng = np.random.default_rng(seed)
    lr, lc = np.asarray(t["labels"][bad.source]), np.asarray(t["labels"][bad.target])
    cand = np.argwhere((lr[:, None] != lc[None, :]) & (a == 0))
    pick = cand[rng.choice(len(cand), n_err, replace=False)]
    a[pick[:, 0], pick[:, 1]] = 1
    s2 = Schema()
    short = {"product": "pr", "supplier": "su", "plant": "pl", "customer": "cu"}
    for nm, st in s.sets.items():
        s2.add_set(nm, [f"{short[nm]}{i + 1}" for i in range(st.n)])
    for r in s.relations:
        s2.add_relation(r.source, r.target, a if r.name == bad.name else r.matrix, name=r.name)
    return s2, bad.name, {(int(p), int(q)) for p, q in pick}


def fig_star() -> None:
    s, bad, planted = star_instance(0)
    m = CoCross(random_state=0).fit(s)
    sc = anomaly.link_scores(s, m)
    top = sc.head(30)
    rel_names = [r.name for r in s.relations]
    cmap = {nm: c for nm, c in zip(rel_names, [BLUE, VERM, GREEN])}
    fig, ax = plt.subplots(figsize=width(1.0, 0.38), layout="constrained")
    x = np.arange(len(top))
    is_pl = [(r == bad) and ((a, b) in planted) for r, a, b in zip(top.relation, top.source, top.target)]
    ax.bar(x, top.ratio, color=[cmap[r] for r in top.relation],
           edgecolor=[INK if p else "none" for p in is_pl], linewidth=1.0)
    from matplotlib.patches import Patch
    hand = [Patch(color=cmap[nm], label=nm) for nm in rel_names]
    hand.append(Patch(facecolor="white", edgecolor=INK, label="planted error"))
    ax.legend(handles=hand, frameon=False, fontsize=6.5, ncol=4, loc="upper right")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{a}-{b}" for a, b in zip(top.source_label, top.target_label)], rotation=90,
                       fontsize=6.5)
    ax.set_ylim(0, top.ratio.max() * 1.25)
    ax.set_ylabel("link crossing ratio")
    save(fig, "ch13_star")
    num("ch13_star_bad", bad)
    num("ch13_star_nerr", len(planted))
    num("ch13_star_top12_bad", int((sc.head(12).relation == bad).sum()))
    num("ch13_star_top12_hit", int(sum(is_pl[:12])))
    num("ch13_star_top30_hit", int(sum(is_pl)))
    num("ch13_star_top5_hit", int(sum(is_pl[:5])))
    num("ch13_star_first_clean", int(next(i for i, p in enumerate(is_pl) if not p)) + 1)
    prec = []
    for seed in range(6):
        si, b, pl = star_instance(seed)
        mi = CoCross(random_state=0).fit(si)
        sci = anomaly.link_scores(si, mi).head(len(pl))
        prec.append(np.mean([(r == b) and ((p, q) in pl) for r, p, q in zip(sci.relation, sci.source,
                                                                           sci.target)]))
    num("ch13_star_prec", float(np.mean(prec)), 2)
    num("ch13_star_links", len(sc))


# ------------------------------------------------------------------ 5 structure test
def fig_null() -> None:
    s1, _ = datasets.make_star(30, (24,), n_blocks=3, density=0.45, noise=0.12, random_state=1)
    a = s1.relations[0].matrix.toarray()
    dens = a.mean()
    flat = (np.random.default_rng(0).random(a.shape) < dens).astype(float)
    r1 = anomaly.structure_test(a, n_perm=99, random_state=0)
    r2 = anomaly.structure_test(flat, n_perm=99, random_state=0)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.38), layout="constrained", sharey=True)
    for ax, r, ttl in zip(axes, (r1, r2), ("three weak blocks", "no structure")):
        ax.hist(r.null, bins=16, color="#B8C4D0")
        ax.axvline(r.statistic, color=VERM, lw=1.6)
        ax.set_title(f"{ttl}: p = {r.p_value:.2f}", fontsize=7.5, loc="left")
        ax.set_xlabel("crossing ratio after co-ordering")
    axes[0].set_ylabel("shuffled tables")
    lo = min(r1.statistic, r1.null.min(), r2.statistic, r2.null.min()) - 0.02
    hi = max(r1.null.max(), r2.null.max()) + 0.02
    for ax in axes:
        ax.set_xlim(lo, hi)
    save(fig, "ch13_null")
    num("ch13_null_perm", len(r1.null))
    num("ch13_null_obs", r1.statistic, 3)
    num("ch13_null_mean", r1.null.mean(), 3)
    num("ch13_null_min", r1.null.min(), 3)
    num("ch13_null_p", r1.p_value, 3)
    num("ch13_null_z", r1.z, 2)
    num("ch13_null_effect", r1.effect, 3)
    num("ch13_flat_obs", r2.statistic, 3)
    num("ch13_flat_mean", r2.null.mean(), 3)
    num("ch13_flat_p", r2.p_value, 2)
    num("ch13_flat_effect", r2.effect, 3)
    num("ch13_null_density", dens, 2)
    ps = []
    for seed in range(20):
        f = (np.random.default_rng(seed).random((30, 24)) < 0.25).astype(float)
        ps.append(anomaly.structure_test(f, n_perm=39, random_state=seed).p_value)
    num("ch13_calib_n", len(ps))
    num("ch13_calib_rej", int(np.sum(np.array(ps) <= 0.05)))
    num("ch13_calib_mean", float(np.mean(ps)), 2)


def power_study() -> dict:
    path = CACHE / "ch13_power.npz"
    insides = np.array([0.15, 0.2, 0.3, 0.4, 0.5, 0.6])
    sizes = np.array([30, 60])
    reps, n_perm = 16, 29
    if path.exists():
        d = np.load(path)
        if d["p"].shape == (len(sizes), len(insides), reps):
            return {k: d[k] for k in d.files}
    p = np.zeros((len(sizes), len(insides), reps))
    eff = np.zeros_like(p)
    for a, n in enumerate(sizes):
        for b, ins in enumerate(insides):
            for r in range(reps):
                s, _ = datasets.make_star(int(n), (int(n) // 2,), n_blocks=3, density=float(ins), noise=0.15,
                                          random_state=100 * r + b)
                res = anomaly.structure_test(s.relations[0], n_perm=n_perm, random_state=r)
                p[a, b, r] = res.p_value
                eff[a, b, r] = res.effect
    np.savez(path, p=p, eff=eff, insides=insides, sizes=sizes, n_perm=n_perm)
    return {"p": p, "eff": eff, "insides": insides, "sizes": sizes, "n_perm": np.array(n_perm)}


def fig_power() -> None:
    d = power_study()
    p, eff, insides, sizes = d["p"], d["eff"], d["insides"], d["sizes"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=width(1.0, 0.38), layout="constrained")
    for a, (n, col) in enumerate(zip(sizes, (SKY, BRAND))):
        a1.plot(insides, (p[a] <= 0.05).mean(axis=1), marker="o", ms=3, color=col, label=f"{n} objects")
        a2.plot(insides, eff[a].mean(axis=1), marker="o", ms=3, color=col, label=f"{n} objects")
    a1.axhline(0.05, color=GRAY, lw=0.8, ls=":")
    a1.set_ylabel("share of tests rejecting at 5 %")
    a2.axhline(1.0, color=GRAY, lw=0.8, ls=":")
    a2.set_ylabel("effect (observed / mean of null)")
    for ax in (a1, a2):
        ax.set_xlabel("link probability inside the blocks")
        ax.axvline(0.15, color=GRAY, lw=0.6, ls="--")
    a1.legend(frameon=False, fontsize=6.5)
    a1.set_ylim(-0.03, 1.03)
    save(fig, "ch13_power")
    num("ch13_pow_perm", int(d["n_perm"]))
    num("ch13_pow_reps", p.shape[2])
    num("ch13_pow_null_rej", float((p[:, 0] <= 0.05).mean()), 2)
    ins = [round(float(x), 2) for x in insides]
    for a, n in enumerate(sizes):
        for b, v in enumerate(ins):
            num(f"ch13_pow_{n}_{int(round(100 * v))}", float((p[a, b] <= 0.05).mean()), 2)
            num(f"ch13_eff_{n}_{int(round(100 * v))}", float(eff[a, b].mean()), 2)
    num("ch13_pow_minp", float(1 / (1 + int(d["n_perm"]))), 3)


# ------------------------------------------------------------------ TikZ body written from data
def table_quadrant_tikz() -> None:
    """The running example in its planted order: the quadrants of link M4-P6 and its crossings."""
    w, mach, parts = rx.table()
    ro, co = rx.planted_orders()
    a = w[np.ix_(ro, co)]
    rl, cl = [mach[k] for k in ro], [parts[k] for k in co]
    i0, j0 = rl.index("M4"), cl.index("P6")
    out = []
    d = 0.52  # cell size in cm
    # (a) the matrix
    out.append(r"\begin{scope}")
    out.append(r"\node[font=\small\sffamily\bfseries, anchor=west] at (-0.9,1.0) {(a) quadrants of the link M4--P6};")
    for jj, lab in enumerate(cl):
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily] at ({jj * d:.2f},0.52) {{{lab}}};")
    for ii, lab in enumerate(rl):
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily, anchor=east] at (-0.3,{-ii * d:.2f}) {{{lab}}};")
    # shaded quadrants
    out.append(rf"\fill[fcverm!12] ({(j0 + 0.5) * d:.2f},{0.5 * d:.2f}) rectangle ({(7 - 0.5) * d:.2f},{-(i0 - 0.5) * d:.2f});")
    out.append(rf"\fill[fcverm!12] ({-0.5 * d:.2f},{-(i0 + 0.5) * d:.2f}) rectangle ({(j0 - 0.5) * d:.2f},{-(5 + 0.5) * d:.2f});")
    for ii in range(6):
        for jj in range(7):
            x, y = jj * d, -ii * d
            if a[ii, jj]:
                in_q = (ii < i0 and jj > j0) or (ii > i0 and jj < j0)
                style = "cell1, fill=fcverm" if (ii, jj) == (i0, j0) else ("cell1, fill=fcbrand!75" if not in_q
                                                                            else "cell1, fill=fcorange")
                out.append(rf"\node[{style}, minimum size=4.9mm] at ({x:.2f},{y:.2f}) {{}};")
            else:
                out.append(rf"\draw[fcgray!30, line width=0.3pt] ({x - d / 2 + 0.02:.2f},{y - d / 2 + 0.02:.2f})"
                           rf" rectangle ({x + d / 2 - 0.02:.2f},{y + d / 2 - 0.02:.2f});")
    out.append(rf"\draw[fcgray, dashed, line width=0.4pt] ({-0.5 * d:.2f},{-i0 * d:.2f}) -- ({6.5 * d:.2f},{-i0 * d:.2f});")
    out.append(rf"\draw[fcgray, dashed, line width=0.4pt] ({j0 * d:.2f},{0.5 * d:.2f}) -- ({j0 * d:.2f},{-5.5 * d:.2f});")
    out.append(rf"\node[font=\scriptsize\sffamily, text=fcverm, anchor=west] at ({6.7 * d:.2f},{0.1:.2f}) {{rows above,}};")
    out.append(rf"\node[font=\scriptsize\sffamily, text=fcverm, anchor=west] at ({6.7 * d:.2f},{-0.25:.2f}) {{columns right}};")
    out.append(rf"\node[font=\scriptsize\sffamily, text=fcverm, anchor=north] at ({2 * d:.2f},{-5.7 * d:.2f}) {{rows below, columns left}};")
    out.append(r"\end{scope}")
    # (b) the two-layer drawing
    x0, x1, top, hy = 6.6, 9.8, 0.0, 0.5
    out.append(r"\begin{scope}")
    out.append(rf"\node[font=\small\sffamily\bfseries, anchor=west] at ({x0 - 0.8:.2f},1.0) {{(b) its two crossings}};")
    ry = [top - ii * hy * 7 / 6 for ii in range(6)]
    cy = [top - jj * hy for jj in range(7)]
    links = [(ii, jj) for ii in range(6) for jj in range(7) if a[ii, jj]]
    for ii, jj in links:
        if (ii, jj) == (i0, j0):
            continue
        cross = (ii < i0 and jj > j0) or (ii > i0 and jj < j0)
        style = "lnk={1.0pt}, draw=fcorange" if cross else "lnk={0.6pt}, draw=fcbrand!35"
        out.append(rf"\draw[{style}] ({x0:.2f},{ry[ii]:.2f}) -- ({x1:.2f},{cy[jj]:.2f});")
    out.append(rf"\draw[hilnk] ({x0:.2f},{ry[i0]:.2f}) -- ({x1:.2f},{cy[j0]:.2f});")
    for ii, jj in links:
        if (ii < i0 and jj > j0) or (ii > i0 and jj < j0):
            # intersection of the two segments
            ya0, ya1 = ry[i0], cy[j0]
            yb0, yb1 = ry[ii], cy[jj]
            t = (yb0 - ya0) / ((ya1 - ya0) - (yb1 - yb0))
            out.append(rf"\node[xdot, minimum size=4.2pt] at ({x0 + t * (x1 - x0):.2f},{ya0 + t * (ya1 - ya0):.2f}) {{}};")
    for ii, lab in enumerate(rl):
        out.append(rf"\node[rown] at ({x0:.2f},{ry[ii]:.2f}) {{{lab}}};")
    for jj, lab in enumerate(cl):
        out.append(rf"\node[coln] at ({x1:.2f},{cy[jj]:.2f}) {{{lab}}};")
    out.append(r"\end{scope}")
    save_table("ch13_quadrant_tikz", "\n".join(out) + "\n")
