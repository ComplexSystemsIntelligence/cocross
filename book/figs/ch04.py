"""Figures, tables and numbers of chapter 4, Crossings and barycentric coordinates.

Every count, matrix and order comes from ``cocross``; the didactic drawings of
the chapter are TikZ figures in the .tex file, and the numbers written on them
are recorded here (``num_*``) so that the text and the figures agree.
"""

from __future__ import annotations

import itertools
import time

import numpy as np
import pandas as pd

import running_example as rx
from _common import (BLUE, BRAND, CMAP, DIV, GRAY, GREEN, INK, ORANGE, VERM, latex_table,
                     num, plt, save, save_table, width)
from cocross import CoCross, Schema, datasets, exact, metrics, seriate, viz
from cocross import order as corder

# a 5 x 6 table whose optimal one-sided row order differs for each pair rule
# (found by a search over random tables; columns fixed in their given order)
PAIR_TABLE = np.array([
    [0, 0, 1, 5, 1, 0],
    [0, 1, 0, 0, 5, 0],
    [0, 2, 1, 0, 0, 0],
    [0, 0, 0, 2, 0, 1],
    [1, 0, 0, 1, 1, 2],
], dtype=float)
PAIR_ROWS = ["a", "b", "c", "d", "e"]
PAIR_COLS = ["1", "2", "3", "4", "5", "6"]
RULES = ("product", "min", "max", "unit")

# the small design structure matrix of the one-mode figure (elements a..e)
DSM = np.array([
    [0, 1, 1, 0, 0],
    [1, 0, 1, 0, 0],
    [1, 1, 0, 1, 0],
    [0, 0, 1, 0, 1],
    [0, 0, 0, 1, 0],
], dtype=float)


def _exact_orders():
    """Proved optimal two-sided orders of the running example."""
    w, _, _ = rx.table()
    r = seriate.seriate(w, "exact")
    return r.row_order, r.col_order, r


def _lbl(labels, order):
    return " ".join(labels[i] for i in order)


# ----------------------------------------------------------------------------------------
# 1. hand count
# ----------------------------------------------------------------------------------------

def num_running() -> None:
    """Crossings of the running example in its recorded, planted and optimal orders."""
    w, m, p = rx.table()
    pr, pc = rx.planted_orders()
    ro, co, res = _exact_orders()
    num("ch04_rec_cross", metrics.crossings(w))
    num("ch04_planted_cross", metrics.crossings(w, pr, pc))
    num("ch04_opt_cross", res.crossings)
    num("ch04_opt_proved", bool(res.info.get("optimal", False)))
    num("ch04_opt_rows", _lbl(m, ro))
    num("ch04_opt_cols", _lbl(p, co))
    num("ch04_n_links", int((w != 0).sum()))
    num("ch04_planted_rows", _lbl(m, pr))
    num("ch04_planted_cols", _lbl(p, pc))
    # the sequence of column positions read in row order (planted order), 1-based
    pw = w[np.ix_(pr, pc)]
    seq = [j + 1 for i in range(pw.shape[0]) for j in range(pw.shape[1]) if pw[i, j]]
    num("ch04_inv_seq", " ".join(map(str, seq)))
    num("ch04_inv_total", metrics.weighted_inversions(np.array(seq, float)))
    s = CoCross(random_state=0).fit(rx.schema())
    num("ch04_cocross_cross", s.crossings_["uses"])
    num("ch04_brute_check", metrics.crossings_bruteforce(w, pr, pc))


def fig_per_element() -> None:
    """Per-element crossings in the recorded and in the optimal order."""
    w, m, p = rx.table()
    ro, co, _ = _exact_orders()
    rr, rc = metrics.per_element_crossings(w)
    orr, orc = metrics.per_element_crossings(w, ro, co)
    s = rx.schema(element_weights=False)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.58))
    viz.bipartite(s, None, None, annotate="crossings", ax=axes[0],
                  title=f"recorded: {metrics.crossings(w):.0f} crossings")
    viz.bipartite(s, ro, co, annotate="crossings", ax=axes[1],
                  title=f"optimal: {metrics.crossings(w, ro, co):.0f} crossings")
    fig.subplots_adjust(wspace=0.9)
    save(fig, "ch04_per_element")
    k = int(np.argmax(rr))
    num("ch04_pe_rec_row", m[k])
    num("ch04_pe_rec_row_val", rr[k])
    k = int(np.argmax(rc))
    num("ch04_pe_rec_col", p[k])
    num("ch04_pe_rec_col_val", rc[k])
    num("ch04_pe_rec_sum", rr.sum())
    num("ch04_pe_opt_sum", orr.sum())
    k = int(np.argmax(orr))
    num("ch04_pe_opt_row", m[k])
    num("ch04_pe_opt_row_val", orr[k])
    k = int(np.argmax(orc))
    num("ch04_pe_opt_col", p[k])
    num("ch04_pe_opt_col_val", orc[k])
    pr_, pc_ = rx.planted_orders()
    plr, _ = metrics.per_element_crossings(w, pr_, pc_)
    num("ch04_pe_pl_M4", plr[m.index("M4")])
    num("ch04_pe_pl_M5", plr[m.index("M5")])
    num("ch04_pe_opt_zero", ", ".join(m[i] for i in range(6) if orr[i] == 0) or "none")


def fig_timing() -> None:
    """Time of the fast count and of the brute force against the number of links."""
    rng = np.random.default_rng(4)
    sizes = [100, 200, 500, 1000, 2000, 5000, 10_000, 30_000, 100_000]
    fast, brute, ns = [], [], []
    for e in sizes:
        n = int(np.sqrt(e / 0.05))
        r = rng.integers(0, n, e)
        c = rng.integers(0, n, e)
        import scipy.sparse as sp
        w = sp.coo_matrix((rng.integers(1, 5, e).astype(float), (r, c)), shape=(n, n)).tocsr()
        w.sum_duplicates()
        e_true = w.nnz
        ns.append(e_true)
        reps = 3 if e <= 10_000 else 1
        t = []
        for _ in range(reps):
            t0 = time.perf_counter()
            metrics.crossings(w)
            t.append(time.perf_counter() - t0)
        fast.append(min(t))
        if e <= 2000:
            t0 = time.perf_counter()
            metrics.crossings_bruteforce(w)
            brute.append(time.perf_counter() - t0)
    fig, ax = plt.subplots(figsize=width(0.62, 0.62))
    ax.loglog(ns, fast, "o-", color=BLUE, label="sort and count inversions")
    ax.loglog(ns[:len(brute)], brute, "s--", color=VERM, label="all pairs of links")
    ax.set_xlabel("number of links")
    ax.set_ylabel("time (s)")
    ax.grid(True, which="major", color="#e5e5e5", lw=0.5)
    ax.legend(frameon=False, loc="lower right")
    save(fig, "ch04_timing")
    num("ch04_time_fast_1e5", fast[-1], 2)
    num("ch04_time_fast_2000", fast[sizes.index(2000)] * 1000, 2)
    num("ch04_time_brute_2000", brute[-1] * 1000, 1)
    num("ch04_time_speedup_2000", brute[-1] / fast[sizes.index(2000)], 0)


# ----------------------------------------------------------------------------------------
# 3. pair rules
# ----------------------------------------------------------------------------------------

def _one_sided_best(w: np.ndarray, rule: str) -> tuple[np.ndarray, float]:
    cols = np.arange(w.shape[1])
    best = None
    for perm in itertools.permutations(range(w.shape[0])):
        c = metrics.crossings(w, np.array(perm), cols, pair=rule)
        if best is None or c < best[1]:
            best = (np.array(perm), c)
    assert best is not None
    return best


def num_pair_running() -> None:
    """The four pair rules on the count table of the running example."""
    wc, _, _ = rx.table("counts")
    pr, pc = rx.planted_orders()
    ro, co, _ = _exact_orders()
    for rule in RULES:
        num(f"ch04_pair_{rule}_rec", metrics.crossings(wc, pair=rule))
        num(f"ch04_pair_{rule}_opt", metrics.crossings(wc, ro, co, pair=rule))
        num(f"ch04_pair_{rule}_exp", metrics.expected_crossings(wc, pair=rule))
        num(f"ch04_pair_{rule}_ratio", metrics.crossing_ratio(wc, ro, co, pair=rule))
    num("ch04_pair_avg_planted", metrics.crossings(wc, pr, pc) / metrics.crossings(wc, pr, pc,
                                                                                   pair="unit"), 2)
    num("ch04_pair_avg_random", metrics.expected_crossings(wc) /
        metrics.expected_crossings(wc, pair="unit"), 2)
    # is the optimal one-sided machine order the same under all four rules?
    same = len({tuple(_one_sided_best(wc[:, co], r)[0]) for r in RULES}) == 1
    num("ch04_pair_running_same", "the same" if same else "different")


def fig_pair_orders() -> None:
    """The optimal one-sided order of one table under each pair rule."""
    w = PAIR_TABLE
    best = {r: _one_sided_best(w, r) for r in RULES}
    cols = np.arange(w.shape[1])
    fig, axes = plt.subplots(2, 2, figsize=width(0.92, 0.9))
    for ax, rule in zip(axes.ravel(), RULES):
        o, c = best[rule]
        viz.bipartite(w, o, cols, ax=ax, row_labels=PAIR_ROWS, col_labels=PAIR_COLS,
                      weights="width", title=f"{rule} (cost {c:.0f})")
    fig.subplots_adjust(wspace=0.75, hspace=0.45)
    save(fig, "ch04_pair_orders")
    rows = []
    for r_order in RULES:
        o = best[r_order][0]
        rows.append([f"best for {r_order} ({_lbl(PAIR_ROWS, o)})"]
                    + [f"{metrics.crossings(w, o, cols, pair=r):.0f}" for r in RULES])
    tex = latex_table(rows, ["row order", *RULES], align="lrrrr")
    save_table("ch04_pair_table", tex)
    for rule in RULES:
        num(f"ch04_pt_{rule}_order", _lbl(PAIR_ROWS, best[rule][0]))
        num(f"ch04_pt_{rule}_cost", best[rule][1])
    num("ch04_pt_links", int((w != 0).sum()))
    # how much each rule loses with the product-optimal order
    o = best["product"][0]
    num("ch04_pt_unit_of_product", metrics.crossings(w, o, cols, pair="unit"))


def num_signed() -> None:
    """A signed toy: one negative link, crossings with the mirror rule."""
    w = np.array([[1, 0, -1], [0, 1, 0], [1, 0, 0]], float)
    num("ch04_signed_plain", metrics.crossings(np.abs(w)))
    num("ch04_signed_mirror", metrics.crossings(w, signed=True))


# ----------------------------------------------------------------------------------------
# 4. crossing matrix and LOP
# ----------------------------------------------------------------------------------------

LOP_TABLE = np.array([      # four free rows u, v, x, y against seven fixed columns 1..7
    [0, 1, 1, 0, 0, 0, 1],
    [0, 0, 1, 0, 1, 1, 1],
    [0, 0, 1, 1, 0, 0, 0],
    [1, 0, 0, 1, 1, 0, 0],
], dtype=float)
LOP_ROWS = ["u", "v", "x", "y"]


def num_lop_small() -> None:
    """Crossing matrix of the four-row example drawn by hand, its optimum and bound."""
    w = LOP_TABLE
    cols = np.arange(w.shape[1])
    c = exact.crossing_matrix(w, cols, side="row")
    for a in range(4):
        for b in range(4):
            if a != b:
                num(f"ch04_lop_c_{LOP_ROWS[a]}{LOP_ROWS[b]}", c[a, b])
    o, cost = exact.one_sided_bruteforce(w, cols)
    num("ch04_lop_opt_order", _lbl(LOP_ROWS, o))
    num("ch04_lop_opt_cost", cost)
    num("ch04_lop_ident_cost", exact.order_cost(np.arange(4), c))
    low = sum(min(c[a, b], c[b, a]) for a in range(4) for b in range(a + 1, 4))
    num("ch04_lop_bound", low)
    o2, cost2, ok = exact.solve_lop(c)
    num("ch04_lop_solve_cost", cost2)
    num("ch04_lop_solve_ok", bool(ok))
    bary = seriate.one_sided(w, cols, "barycenter")
    num("ch04_lop_bary_order", _lbl(LOP_ROWS, bary))
    num("ch04_lop_bary_cost", metrics.crossings(w, bary, cols))
    # count orders that reach the optimum
    perms = list(itertools.permutations(range(4)))
    costs = [exact.order_cost(np.array(p), c) for p in perms]
    num("ch04_lop_n_opt", int(sum(1 for x in costs if x == cost)))
    num("ch04_lop_opt_all", "; ".join(_lbl(LOP_ROWS, p) for p, x in zip(perms, costs) if x == cost))
    for a in range(4):
        num(f"ch04_lop_bary_{LOP_ROWS[a]}", float(w[a] @ (cols + 1)) / w[a].sum(), 2)
    num("ch04_lop_worst", max(costs))


def fig_cmatrix() -> None:
    """Crossing matrix of the machines in recorded and optimal order; a larger net matrix."""
    w, m, _ = rx.table()
    ro, co, _ = _exact_orders()
    c = exact.crossing_matrix(w, co, side="row")
    fig, axes = plt.subplots(1, 3, figsize=width(1.0, 0.36),
                             gridspec_kw={"width_ratios": [1, 1, 1.25]})
    vmax = c[~np.eye(6, dtype=bool)].max()
    for ax, order, name in ((axes[0], np.arange(6), "recorded order"),
                            (axes[1], ro, "optimal order")):
        sub = c[np.ix_(order, order)].astype(float)
        np.fill_diagonal(sub, np.nan)
        ax.imshow(sub, cmap=CMAP, vmin=0, vmax=vmax * 1.15)
        for a in range(6):
            for b in range(6):
                if a != b:
                    v = sub[a, b]
                    ax.text(b, a, f"{v:.0f}", ha="center", va="center", fontsize=6.5,
                            color="white" if v > 0.55 * vmax else INK)
        labs = [m[i] for i in order]
        ax.set_xticks(range(6), labs)
        ax.set_yticks(range(6), labs)
        ax.tick_params(length=0, labelsize=6.5)
        ax.xaxis.tick_top()
        for sp_ in ax.spines.values():
            sp_.set_visible(False)
        up = sum(sub[a, b] for a in range(6) for b in range(a + 1, 6))
        ax.set_title(f"{name}\nabove the diagonal: {up:.0f}", fontsize=7.5, pad=16)
    # a larger table: net matrix in the optimal one-sided order
    big, _ = datasets.bipartite_pattern("blocks", 16, 24, k=3, noise=0.08, random_state=3)
    cols = seriate.seriate(big, "barycenter", random_state=0).col_order
    cb = exact.crossing_matrix(big, cols, side="row")
    ob, costb = exact.one_sided_exact(big, cols)
    net = cb - cb.T
    sub = net[np.ix_(ob, ob)].astype(float)
    np.fill_diagonal(sub, np.nan)
    lim = np.nanmax(np.abs(sub))
    div = DIV.reversed()
    div.set_bad("white")
    im = axes[2].imshow(sub, cmap=div, vmin=-lim, vmax=lim)
    axes[2].set_xticks([])
    axes[2].set_yticks([])
    axes[2].set_title("16 rows in optimal order\nnet cost, row before column",
                      fontsize=7.5, pad=16)
    cbar = fig.colorbar(im, ax=axes[2], fraction=0.045, pad=0.03)
    cbar.ax.tick_params(labelsize=6)
    fig.subplots_adjust(wspace=0.5)
    save(fig, "ch04_cmatrix")
    up = np.triu(np.nan_to_num(sub), 1)
    num("ch04_cm_big_pos_above", int((up > 0).sum()))
    num("ch04_cm_big_pairs", 16 * 15 // 2)
    num("ch04_cm_big_cost", costb)
    bound = sum(min(cb[a, b], cb[b, a]) for a in range(16) for b in range(a + 1, 16))
    num("ch04_cm_big_bound", bound)
    num("ch04_cm_rec_upper", sum(c[a, b] for a in range(6) for b in range(a + 1, 6)))
    num("ch04_cm_opt_upper", sum(c[ro[a], ro[b]] for a in range(6) for b in range(a + 1, 6)))
    k = ro
    num("ch04_cm_m2m6", c[k[0], k[1]])
    num("ch04_cm_m6m2", c[k[1], k[0]])


# ----------------------------------------------------------------------------------------
# 5. barycentres
# ----------------------------------------------------------------------------------------

def _barycentres(values: str, col_order: np.ndarray) -> np.ndarray:
    """Barycentres (1-based positions) of the machines with the parts in ``col_order``."""
    s = rx.schema(values, element_weights=False)
    n = len(col_order)
    x_parts = np.empty(n)
    x_parts[col_order] = np.arange(n) / (n - 1)
    x = {"parts": x_parts, "machines": np.zeros(6)}
    numr, den = corder.set_pull(s, "machines", x)
    return 1 + (n - 1) * numr / den


def fig_bary_running() -> None:
    """Barycentres of the machines on the part line, binary and with counts."""
    w, m, p = rx.table()
    wc, _, _ = rx.table("counts")
    pr, pc = rx.planted_orders()
    b_bin = _barycentres("binary", pc)
    b_cnt = _barycentres("counts", pc)
    pos = np.empty(7, int)
    pos[pc] = np.arange(1, 8)
    fig, ax = plt.subplots(figsize=width(0.9, 0.5))
    order_rows = pr
    for y, i in enumerate(order_rows[::-1]):
        for j in range(7):
            if wc[i, j]:
                ax.scatter(pos[j], y, s=12 * wc[i, j] + 6, color=BRAND, alpha=0.35, lw=0)
        ax.plot([1, 7], [y, y], color="#dddddd", lw=0.6, zorder=0)
        ax.scatter(b_bin[i], y, marker="|", s=160, color=VERM, lw=1.6, zorder=3)
        ax.scatter(b_cnt[i], y, marker="v", s=36, color=GREEN, zorder=4)
        ax.text(7.45, y, f"{b_bin[i]:.2f}", va="center", fontsize=7, color=VERM)
        ax.text(8.25, y, f"{b_cnt[i]:.2f}", va="center", fontsize=7, color=GREEN)
    ax.set_yticks(range(6), [m[i] for i in order_rows[::-1]])
    ax.set_xticks(range(1, 8), [f"{k}\n{p[j]}" for k, j in zip(range(1, 8), pc)])
    ax.set_xlim(0.6, 8.9)
    ax.set_ylim(-0.6, 6.0)
    ax.text(7.45, 5.55, "binary", fontsize=7, color=VERM)
    ax.text(8.25, 5.55, "counts", fontsize=7, color=GREEN)
    ax.set_xlabel("position of the part (planted order)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "ch04_bary_running")
    for i in range(6):
        num(f"ch04_bary_bin_{m[i]}", b_bin[i], 2)
        num(f"ch04_bary_cnt_{m[i]}", b_cnt[i], 2)
    new = np.argsort(b_bin, kind="stable")
    num("ch04_bary_bin_order", _lbl(m, new))
    num("ch04_bary_bin_cross", metrics.crossings(w, new, pc))
    newc = np.argsort(b_cnt, kind="stable")
    num("ch04_bary_cnt_order", _lbl(m, newc))
    num("ch04_bary_cnt_cross", metrics.crossings(wc, newc, pc))
    num("ch04_bary_cnt_planted_cross", metrics.crossings(wc, pr, pc))


def num_median_example() -> None:
    """Barycentre and median of the outlier example drawn in TikZ (positions 1, 2, 2, 3, 7)."""
    pos = np.array([1, 2, 2, 3, 7], float)
    num("ch04_med_bary", pos.mean(), 2)
    num("ch04_med_median", np.median(pos), 2)
    num("ch04_med_bary_no", pos[:4].mean(), 2)
    num("ch04_med_median_no", np.median(pos[:4]), 2)


def num_bary_study() -> None:
    """Barycentre and median against the exact one-sided optimum on small random tables."""
    rng = np.random.default_rng(11)
    gaps = {"barycenter": [], "median": []}
    hits = {"barycenter": 0, "median": 0}
    n_trials = 300
    for _ in range(n_trials):
        w = (rng.random((8, 10)) < 0.3).astype(float)
        cols = np.arange(10)
        c = exact.crossing_matrix(w, cols)
        _, opt = exact.one_sided_exact(w, cols)
        for meth in gaps:
            ob = seriate.one_sided(w, cols, meth)
            cb = exact.order_cost(ob, c)
            gaps[meth].append((cb - opt) / max(opt, 1))
            hits[meth] += cb == opt
    num("ch04_study_trials", n_trials)
    for meth, key in (("barycenter", "bary"), ("median", "med")):
        num(f"ch04_study_{key}_hit", 100 * hits[meth] / n_trials, 0)
        num(f"ch04_study_{key}_gap", 100 * float(np.mean(gaps[meth])), 1)
        num(f"ch04_study_{key}_max", 100 * float(np.max(gaps[meth])), 0)


# ----------------------------------------------------------------------------------------
# 6. energy
# ----------------------------------------------------------------------------------------

def fig_energy_curves() -> None:
    """Squared and absolute energy of machine M4 as a function of its coordinate."""
    wc, m, p = rx.table("counts")
    pr, pc = rx.planted_orders()
    pos = np.empty(7)
    pos[pc] = np.arange(1, 8)
    i = m.index("M4")
    nb = np.nonzero(wc[i])[0]
    xs, ws = pos[nb], wc[i, nb]
    grid = np.linspace(0.5, 7.5, 701)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    for ax, ww, ls, lab in ((axes, np.ones_like(ws), "--", "binary"), (axes, ws, "-", "counts")):
        e2 = ((grid[:, None] - xs[None, :]) ** 2 * ww).sum(1)
        e1 = (np.abs(grid[:, None] - xs[None, :]) * ww).sum(1)
        col = VERM if lab == "binary" else BLUE
        axes[0].plot(grid, e2, ls, color=col, lw=1.2, label=lab)
        axes[1].plot(grid, e1, ls, color=col, lw=1.2, label=lab)
        b = (ww * xs).sum() / ww.sum()
        axes[0].plot([b], [((b - xs) ** 2 * ww).sum()], "o", color=col, ms=4)
        # weighted median interval: minimisers of the absolute energy
        e1min = e1.min()
        flat = grid[np.isclose(e1, e1min, atol=1e-9)]
        axes[1].plot([flat.min(), flat.max()], [e1min, e1min], color=col, lw=3, alpha=0.6)
    for ax, ttl in ((axes[0], "squared distances"),
                    (axes[1], "absolute distances")):
        for x, wv in zip(xs, ws):
            ax.axvline(x, color=GRAY, lw=0.5, ls=":")
        ax.set_xticks(range(1, 8), [f"{k}\n{p[j]}" for k, j in zip(range(1, 8), pc)])
        ax.set_xlabel("coordinate of M4")
        ax.set_title(ttl, fontsize=7.5)
        ax.legend(frameon=False, fontsize=6.5, loc="upper center", ncol=2,
                  bbox_to_anchor=(0.5, 1.0))
    axes[0].set_ylabel("energy of the links of M4")
    fig.subplots_adjust(wspace=0.3)
    save(fig, "ch04_energy_curves")
    num("ch04_en_m4_parts", ", ".join(f"{p[j]} ({pos[j]:.0f})" for j in nb[np.argsort(pos[nb])]))
    num("ch04_en_m4_bary_bin", xs.mean(), 2)
    num("ch04_en_m4_bary_cnt", (ws * xs).sum() / ws.sum(), 2)


def fig_ra() -> None:
    """Barycentres iterated without ranks: collapse, and reciprocal averaging."""
    big, truth = datasets.bipartite_pattern("banded", 20, 26, k=3, noise=0.0, random_state=5)
    s = Schema()
    s.add_set("rows", labels=[f"r{i}" for i in range(big.shape[0])])
    s.add_set("cols", labels=[f"c{j}" for j in range(big.shape[1])])
    s.add_relation("rows", "cols", big, name="t")
    rng = np.random.default_rng(2)
    n_it = 25
    x0 = rng.random(big.shape[1])

    def run(normalise: bool) -> np.ndarray:
        xc = x0.copy()
        xr = np.zeros(big.shape[0])
        hist = []
        for _ in range(n_it):
            num_, den = corder.set_pull(s, "rows", {"rows": xr, "cols": xc})
            xr = num_ / den
            if normalise:
                xr = (xr - xr.mean()) / xr.std()
            num_, den = corder.set_pull(s, "cols", {"rows": xr, "cols": xc})
            xc = num_ / den
            if normalise:
                xc = (xc - xc.mean()) / xc.std()
            hist.append(xr.copy())
        return np.array(hist)

    h_raw = run(False)
    h_ra = run(True)
    # colour = planted position of the row along the band (light = first, dark = last)
    planted_pos = np.empty(big.shape[0])
    planted_pos[truth["row_order"]] = np.arange(big.shape[0])
    cmap = plt.get_cmap("viridis")
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.38))
    for ax, h, ttl in ((axes[0], h_raw, "plain averaging"),
                       (axes[1], h_ra, "reciprocal averaging")):
        for i in range(h.shape[1]):
            ax.plot(range(1, n_it + 1), h[:, i], color=cmap(planted_pos[i] / big.shape[0]),
                    lw=0.8, alpha=0.9)
        ax.set_xlabel("iteration")
        ax.set_title(ttl, fontsize=7.5)
    axes[0].set_ylabel("coordinate of each row")
    fig.subplots_adjust(wspace=0.28)
    save(fig, "ch04_ra")
    spread = h_raw[-1].max() - h_raw[-1].min()
    num("ch04_ra_spread_end", spread, 4)
    num("ch04_ra_spread_start", h_raw[0].max() - h_raw[0].min(), 3)
    final = np.argsort(h_ra[-1], kind="stable")
    ra = seriate.seriate(big, "ra")
    num("ch04_ra_planted_kendall",
        metrics.kendall_distance(final, truth["row_order"], undirected=True), 3)
    k = metrics.kendall_distance(final, ra.row_order, undirected=True)
    num("ch04_ra_kendall", k, 3)
    num("ch04_ra_iters", n_it)


def fig_fiedler() -> None:
    """Spectral relaxation: Fiedler coordinates of a noisy block table and the optimal order."""
    big, truth = datasets.bipartite_pattern("blocks", 24, 32, k=3, noise=0.08, random_state=8)
    s = Schema()
    s.add_set("rows", labels=[f"r{i}" for i in range(big.shape[0])])
    s.add_set("cols", labels=[f"c{j}" for j in range(big.shape[1])])
    s.add_relation("rows", "cols", big, name="t")
    a, offs = s.block_matrix()
    # the coordinates behind order.spectral_orders (order.spectral_coordinates)
    f = corder._component_fiedler(abs(a).tocsr(), 0)
    fr = f[offs["rows"][0]:offs["rows"][1]]
    fc = f[offs["cols"][0]:offs["cols"][1]]
    spec = corder.spectral_orders(s)
    best = seriate.seriate(big, "barycenter", n_init=8, random_state=0)
    gr = truth.get("row_labels", np.zeros(big.shape[0], int))
    gc = truth.get("col_labels", np.zeros(big.shape[1], int))
    cols_ = [BLUE, VERM, GREEN, ORANGE]
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.4),
                             gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axes[0]
    for y, (vals, g, mk, name) in enumerate(((fr, gr, "o", "rows"), (fc, gc, "s", "columns"))):
        jitter = np.random.default_rng(1).uniform(-0.12, 0.12, len(vals))
        for v, gg, jj in zip(vals, g, jitter):
            ax.scatter(v, 1 - y + jj, marker=mk, s=16, color=cols_[int(gg) % 4], lw=0)
    ax.set_yticks([1, 0], ["rows", "columns"])
    ax.set_ylim(-0.5, 1.5)
    ax.set_xlabel("Fiedler coordinate (scaled to [0, 1])")
    ax.set_title("Fiedler coordinates", fontsize=7.5)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax = axes[1]
    pos_spec = np.empty(big.shape[0], int)
    pos_spec[spec["rows"]] = np.arange(big.shape[0])
    pos_best = np.empty(big.shape[0], int)
    pos_best[best.row_order] = np.arange(big.shape[0])
    for i in range(big.shape[0]):
        ax.scatter(pos_spec[i] + 1, pos_best[i] + 1, s=14, color=cols_[int(gr[i]) % 4], lw=0)
    ax.plot([1, big.shape[0]], [1, big.shape[0]], color=GRAY, lw=0.5, ls=":")
    ax.set_xlabel("position, sorted Fiedler vector")
    ax.set_ylabel("position after sweeps")
    ax.set_title("two row orders", fontsize=7.5)
    fig.subplots_adjust(wspace=0.35)
    save(fig, "ch04_fiedler")
    num("ch04_fd_spec_cross", metrics.crossings(big, spec["rows"], spec["cols"]))
    num("ch04_fd_bary_cross", best.crossings)
    num("ch04_fd_spec_ratio", metrics.crossing_ratio(big, spec["rows"], spec["cols"]), 3)
    num("ch04_fd_bary_ratio", best.crossing_ratio, 3)
    rand = np.random.default_rng(0)
    num("ch04_fd_rand_ratio", metrics.crossing_ratio(big, rand.permutation(24), rand.permutation(32)), 3)
    # running example: spectral start
    w, m, p = rx.table()
    sp_ = corder.spectral_orders(rx.schema(element_weights=False))
    num("ch04_fd_running_cross", metrics.crossings(w, sp_["machines"], sp_["parts"]))


# ----------------------------------------------------------------------------------------
# 7. expected crossings
# ----------------------------------------------------------------------------------------

def fig_null() -> None:
    """Crossings under random orders: the running example and a 30 x 40 table."""
    w, _, _ = rx.table()
    pr, pc = rx.planted_orders()
    ro, co, _ = _exact_orders()
    rng = np.random.default_rng(0)
    n_s = 20000
    vals = np.array([metrics.crossings(w, rng.permutation(6), rng.permutation(7))
                     for _ in range(n_s)])
    big, _ = datasets.bipartite_pattern("blocks", 30, 40, k=4, noise=0.05, weights="counts",
                                        random_state=2)
    n_b = 4000
    vb = np.array([metrics.crossings(big, rng.permutation(30), rng.permutation(40))
                   for _ in range(n_b)])
    ordered = seriate.seriate(big, "barycenter", random_state=0)
    eb = metrics.expected_crossings(big)
    e = metrics.expected_crossings(w)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    ax = axes[0]
    bins = np.arange(vals.min() - 0.5, vals.max() + 1.5)
    ax.hist(vals, bins=bins, color="#9CC3E6", lw=0)
    ax.axvline(e, color=BRAND, lw=1.2)
    ax.text(e + 1, ax.get_ylim()[1] * 0.92, f"expected {e:g}", color=BRAND, fontsize=6.5)
    top = ax.get_ylim()[1]
    for v, lab, col, y in ((metrics.crossings(w), "recorded", GRAY, 0.80),
                           (metrics.crossings(w, pr, pc), "planted", GREEN, 0.62),
                           (metrics.crossings(w, ro, co), "optimal", VERM, 0.44)):
        ax.axvline(v, color=col, lw=1, ls="--")
        ax.text(v + (1 if lab != "recorded" else -1), top * y, f"{lab} {v:.0f}", color=col,
                fontsize=6.5, ha="left" if lab != "recorded" else "right")
    ax.set_xlabel("crossings (running example)")
    ax.set_ylabel("random order pairs")
    ax.set_xlim(0, vals.max() + 3)
    ax = axes[1]
    ax.hist(vb / eb, bins=np.linspace(0.8, 1.2, 41), color="#9CC3E6", lw=0)
    ax.axvline(1.0, color=BRAND, lw=1.2)
    ax.axvline(ordered.crossing_ratio, color=VERM, lw=1, ls="--")
    ax.text(ordered.crossing_ratio + 0.02, ax.get_ylim()[1] * 0.85,
            f"ordered {ordered.crossing_ratio:.2f}", color=VERM, fontsize=6.5)
    ax.set_xlabel("crossings / expected (30 x 40 table)")
    ax.set_ylabel("random order pairs")
    ax.set_xlim(0, 1.25)
    fig.subplots_adjust(wspace=0.38)
    save(fig, "ch04_null")
    num("ch04_null_n", n_s)
    num("ch04_null_nb", n_b)
    num("ch04_null_exp", e)
    num("ch04_null_mc", vals.mean(), 2)
    num("ch04_null_sd", vals.std(), 1)
    num("ch04_null_min", vals.min())
    num("ch04_null_le13_pct", 100 * float(np.mean(vals <= 13)), 2)
    num("ch04_null_le11_pct", 100 * float(np.mean(vals <= 11)), 3)
    num("ch04_null_big_exp", eb, 0)
    num("ch04_null_big_mc", vb.mean(), 0)
    num("ch04_null_big_relerr", 100 * abs(vb.mean() - eb) / eb, 3)
    num("ch04_null_big_sd_pct", 100 * vb.std() / vb.mean(), 1)
    num("ch04_null_big_ratio", ordered.crossing_ratio, 3)
    num("ch04_rec_ratio", metrics.crossing_ratio(w), 3)
    num("ch04_opt_ratio", metrics.crossing_ratio(w, ro, co), 3)
    num("ch04_planted_ratio", metrics.crossing_ratio(w, pr, pc), 3)


def fig_ratio_size() -> None:
    """Crossing ratio after ordering against table size, random and block tables."""
    sizes = [8, 12, 20, 32, 50, 80, 120]
    out = {"random": [], "blocks": []}
    for n in sizes:
        for kind in out:
            vals = []
            for seed in range(3):
                t, _ = datasets.bipartite_pattern(kind, n, int(1.33 * n), k=4, noise=0.05,
                                                  random_state=seed)
                vals.append(seriate.seriate(t, "barycenter", n_init=3, random_state=seed)
                            .crossing_ratio)
            out[kind].append(np.mean(vals))
    fig, ax = plt.subplots(figsize=width(0.62, 0.62))
    ax.axhline(1.0, color=GRAY, lw=0.8, ls=":")
    ax.text(sizes[0], 1.02, "random orders", fontsize=6.5, color=GRAY)
    ax.plot(sizes, out["random"], "o-", color=ORANGE, label="random table, ordered")
    ax.plot(sizes, out["blocks"], "s-", color=BLUE, label="noisy blocks, ordered")
    ax.set_xscale("log")
    ax.set_xticks(sizes, [str(s) for s in sizes])
    ax.minorticks_off()
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("number of rows (columns = 1.33 x rows)")
    ax.set_ylabel("crossing ratio")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "ch04_ratio_size")
    num("ch04_rs_rand_small", out["random"][0], 2)
    num("ch04_rs_rand_large", out["random"][-1], 2)
    num("ch04_rs_block_small", out["blocks"][0], 2)
    num("ch04_rs_block_large", out["blocks"][-1], 2)
    num("ch04_rs_n_small", sizes[0])
    num("ch04_rs_n_large", sizes[-1])


def num_expected_toy() -> None:
    """Expected crossings of the running example and of the min/max rules."""
    w, _, _ = rx.table()
    r = w.sum(1)
    c = w.sum(0)
    s_ = w.sum()
    num("ch04_exp_S", s_)
    num("ch04_exp_rows_sq", float((r ** 2).sum()))
    num("ch04_exp_cols_sq", float((c ** 2).sum()))
    num("ch04_exp_self", float((w ** 2).sum()))
    num("ch04_exp_value", metrics.expected_crossings(w))


# ----------------------------------------------------------------------------------------
# 8. beyond two layers
# ----------------------------------------------------------------------------------------

def num_onemode() -> None:
    """The five-element design structure matrix of the one-mode figure."""
    o = np.arange(5)
    num("ch04_om_ident", metrics.crossings(DSM, o, o))
    num("ch04_om_other", metrics.crossings(DSM, o, o) - np.triu(DSM, 1).sum())
    num("ch04_om_links", int(np.triu(DSM, 1).sum()))
    perms = [np.array(p) for p in itertools.permutations(range(5))]
    vals = np.array([metrics.crossings(DSM, p, p) for p in perms])
    num("ch04_om_best", vals.min())
    num("ch04_om_worst", vals.max())
    num("ch04_om_mean", vals.mean(), 2)
    num("ch04_om_closed", metrics.expected_crossings(DSM), 2)
    num("ch04_om_n_best", int((vals == vals.min()).sum()))
    s = Schema()
    s.add_set("e", labels=list("abcde"))
    s.add_relation("e", "e", DSM, name="dsm")
    num("ch04_om_rel", metrics.relation_crossings(s.relations[0], {"e": o}))


def num_paths() -> None:
    """Path crossings of the chain operators -- machines -- parts -- materials."""
    s = rx.chain_schema()
    m = CoCross(random_state=0).fit(s)
    o = m.orders_
    num("ch04_path_cross", metrics.path_crossings(s, o, ["operators", "machines", "parts"]))
    num("ch04_path_cross4", metrics.path_crossings(s, o, ["operators", "machines", "parts",
                                                          "materials"]))
    num("ch04_path_rel_sum", sum(metrics.relation_crossings(r, o) for r in s.relations))
    num("ch04_path_total_obj", metrics.total_objective(s, o), 3)
    for r in s.relations:
        num(f"ch04_path_rel_{r.name}", metrics.relation_crossings(r, o))


def fig_prob() -> None:
    """Probabilistic links: sampled tables against the closed form."""
    w, m, p = rx.table()
    ro, co, _ = _exact_orders()
    prob = np.where(w > 0, 0.9, 0.0)
    # three uncertain links suggested by a model (between the groups)
    extra = [(m.index("M2"), p.index("P1")), (m.index("M3"), p.index("P2")),
             (m.index("M5"), p.index("P7"))]
    for i, j in extra:
        prob[i, j] = 0.3
    e = metrics.probabilistic_crossings(prob, ro, co)
    rng = np.random.default_rng(3)
    n_s = 20000
    vals = np.array([metrics.crossings((rng.random(prob.shape) < prob).astype(float), ro, co)
                     for _ in range(n_s)])
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.48),
                             gridspec_kw={"width_ratios": [1, 1.25]})
    viz.bipartite(prob, ro, co, ax=axes[0], weights="shade", highlight=None,
                  row_labels=m, col_labels=p, title="link probabilities")
    axes[0].title.set_fontsize(7.5)
    ax = axes[1]
    bins = np.arange(vals.min() - 0.5, vals.max() + 1.5)
    ax.hist(vals, bins=bins, color="#9CC3E6", lw=0)
    ax.axvline(e, color=VERM, lw=1.2)
    ax.text(e + 0.4, ax.get_ylim()[1] * 0.9, f"expected {e:.2f}", color=VERM, fontsize=6.5)
    ax.set_xlabel("crossings of a sampled table")
    ax.set_ylabel("samples")
    fig.subplots_adjust(wspace=0.6)
    save(fig, "ch04_prob")
    num("ch04_prob_exp", e, 2)
    num("ch04_prob_mc", vals.mean(), 2)
    num("ch04_prob_n", n_s)
    num("ch04_prob_det", metrics.crossings(w, ro, co))
    num("ch04_prob_det_all", metrics.crossings((prob > 0).astype(float), ro, co))


def num_hyper() -> None:
    """Records as polylines: the three-axis example of the hyperedge figure."""
    rec = pd.DataFrame({"case": [0, 1, 2, 3], "activity": [1, 0, 2, 0],
                        "resource": [0, 2, 1, 1]})
    orders = {"case": np.arange(4), "activity": np.arange(3), "resource": np.arange(3)}
    gaps = metrics.hyperedge_crossings(rec, orders, axes=["case", "activity", "resource"],
                                       per_gap=True)
    vals = list(gaps.values())
    num("ch04_hyp_gap1", vals[0])
    num("ch04_hyp_gap2", vals[1])
    num("ch04_hyp_total", metrics.hyperedge_crossings(rec, orders,
                                                      axes=["case", "activity", "resource"]))
    best = None
    for pa in itertools.permutations(range(3)):
        for pr_ in itertools.permutations(range(3)):
            o = {"case": np.arange(4), "activity": np.array(pa), "resource": np.array(pr_)}
            v = metrics.hyperedge_crossings(rec, o, axes=["case", "activity", "resource"])
            if best is None or v < best[0]:
                best = (v, pa, pr_)
    assert best is not None
    num("ch04_hyp_best", best[0])
    acts = ["receive", "check", "ship"]
    res = ["Ann", "Bob", "Cyd"]
    num("ch04_hyp_best_act", " ".join(acts[i] for i in best[1]))
    num("ch04_hyp_best_res", " ".join(res[i] for i in best[2]))


def fig_exact_time() -> None:
    """Time of the exact one-sided solver and of barycentre against the number of free rows."""
    rng = np.random.default_rng(6)
    ns = [6, 10, 15, 20, 30, 40, 60, 80]
    t_ex, t_ba, gap = [], [], []
    for n in ns:
        te, tb, g = [], [], []
        for _ in range(3):
            w = (rng.random((n, 30)) < 0.25).astype(float)
            cols = np.arange(30)
            t0 = time.perf_counter()
            _, opt = exact.one_sided_exact(w, cols, time_limit=60)
            te.append(time.perf_counter() - t0)
            t0 = time.perf_counter()
            ob = seriate.one_sided(w, cols, "barycenter")
            tb.append(time.perf_counter() - t0)
            g.append(100 * (metrics.crossings(w, ob, cols) - opt) / opt)
        t_ex.append(np.median(te))
        t_ba.append(np.median(tb))
        gap.append(np.mean(g))
    fig, ax = plt.subplots(figsize=width(0.62, 0.62))
    ax.semilogy(ns, t_ex, "o-", color=VERM, label="exact (linear ordering, MILP)")
    ax.semilogy(ns, t_ba, "s-", color=BLUE, label="barycentre")
    for n, t, g in zip(ns, t_ba, gap):
        if n >= 20:
            ax.text(n, t * 1.8, f"+{g:.1f}%", fontsize=6, color=BLUE, ha="center")
    ax.set_xlabel("free rows (30 fixed columns, density 0.25)")
    ax.set_ylabel("time (s)")
    ax.legend(frameon=False, loc="center right")
    ax.grid(True, which="major", color="#e5e5e5", lw=0.5)
    save(fig, "ch04_exact_time")
    num("ch04_et_n_max", ns[-1])
    num("ch04_et_time_max", t_ex[-1], 1)
    num("ch04_et_time_20", t_ex[ns.index(20)], 2)
    num("ch04_et_gap_max", max(gap), 1)
    num("ch04_et_gap_80", gap[-1], 1)


def num_path_toy() -> None:
    """The three-layer toy of the path figure: relation crossings against path crossings."""
    s = Schema()
    s.add_set("A", labels=["a1", "a2"])
    s.add_set("B", labels=["b1", "b2"])
    s.add_set("C", labels=["c1", "c2"])
    s.add_relation("A", "B", np.array([[0, 1], [1, 0]], float), name="ab")
    s.add_relation("B", "C", np.array([[1, 1], [0, 1]], float), name="bc")
    o = {"A": np.arange(2), "B": np.arange(2), "C": np.arange(2)}
    num("ch04_pth_rel", sum(metrics.relation_crossings(r, o) for r in s.relations))
    num("ch04_pth_path", metrics.path_crossings(s, o, ["A", "B", "C"]))
    o2 = {"A": np.array([1, 0]), "B": np.arange(2), "C": np.arange(2)}
    num("ch04_pth_rel2", sum(metrics.relation_crossings(r, o2) for r in s.relations))
    num("ch04_pth_path2", metrics.path_crossings(s, o2, ["A", "B", "C"]))


def num_signsize() -> None:
    """Two rows against fixed columns 1..7: a = {1, 2, 7}, b = {3}."""
    w = np.zeros((2, 7))
    w[0, [0, 1, 6]] = 1
    w[1, 2] = 1
    cols = np.arange(7)
    c = exact.crossing_matrix(w, cols)
    num("ch04_ss_cab", c[0, 1])
    num("ch04_ss_cba", c[1, 0])
    num("ch04_ss_bary_a", float(w[0] @ (cols + 1)) / 3, 2)
    num("ch04_ss_bary_b", 3)
    ob = seriate.one_sided(w, cols, "barycenter")
    om = seriate.one_sided(w, cols, "median")
    num("ch04_ss_bary_order", " ".join("ab"[i] for i in ob))
    num("ch04_ss_bary_cost", metrics.crossings(w, ob, cols))
    num("ch04_ss_med_order", " ".join("ab"[i] for i in om))
    num("ch04_ss_med_cost", metrics.crossings(w, om, cols))
