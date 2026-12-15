"""Chapter 11 -- Crossings as conflicts in decisions: figures, tables and numbers.

The running decision of the chapter: four machine-tool offers A--D judged on price (a cost),
throughput, precision and service, with the rounded AHP weights 0.47, 0.28, 0.16, 0.09.
Every method of ``cocross.mcdm`` is computed on it first; the larger problems are a purchase
decision with 20 offers and 8 criteria (two groups of criteria in conflict), a decision
chain with four stakeholders, a chain of three houses of quality and a DEMATEL table.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from _common import (BLUE, BRAND, GRAY, GREEN, INK, ORANGE, PALETTE, SKY, VERM, latex_table,
                     num, plt, save, save_table, width)
from cocross import CoCross, datasets, mcdm, rank, viz

# ------------------------------------------------------------------ the running decision
ALTS = ["A", "B", "C", "D"]
CRIT = ["price", "throughput", "precision", "service"]
X = pd.DataFrame([[120, 40, 7, 6], [150, 55, 8, 7], [90, 30, 5, 8], [135, 50, 9, 5]],
                 index=ALTS, columns=CRIT)
MAX = [False, True, True, True]
W = np.array([0.47, 0.28, 0.16, 0.09])
PAIRWISE = np.array([[1, 2, 3, 4], [1 / 2, 1, 2, 3], [1 / 3, 1 / 2, 1, 2], [1 / 4, 1 / 3, 1 / 2, 1]])

# ANP feedback: importance of the criteria given each alternative (columns A..D)
W_CA = np.array([[0.40, 0.50, 0.30, 0.40],
                 [0.30, 0.20, 0.40, 0.30],
                 [0.20, 0.20, 0.20, 0.10],
                 [0.10, 0.10, 0.10, 0.20]])

# DEMATEL: four barriers to introducing the new machine
BARRIERS = ["skills", "maintenance", "downtime", "scrap"]
DIRECT = np.array([[0, 2, 3, 3], [1, 0, 3, 1], [0, 1, 0, 2], [0, 0, 2, 0]], float)

# QFD: one house of quality
NEEDS = ["high output", "accurate parts", "low running cost"]
CHARS = ["spindle speed", "rigidity", "tool change", "energy use"]
IMPORTANCE = np.array([5, 4, 3], float)
HOUSE = np.array([[9, 1, 9, 0], [1, 9, 0, 0], [3, 0, 1, 9]], float)
ROOF = np.array([[0, 1, 0, -1], [1, 0, 0, 0], [0, 0, 0, 0], [-1, 0, 0, 0]], float)
PARTS = ["spindle unit", "frame", "tool changer", "drive"]
HOUSE2 = np.array([[9, 1, 0, 3], [1, 9, 0, 0], [0, 1, 9, 1], [3, 0, 1, 9]], float)

# purchase decision with 20 offers and 8 criteria
BIG_CRIT = ["price", "running cost", "delivery time", "throughput", "precision",
            "reliability", "service", "warranty"]
BIG_MAX = [False, False, False, True, True, True, True, True]


def _untitle(fig) -> None:
    """Drop the in-figure title of a cocross view (the caption is in LaTeX)."""
    if getattr(fig, "_suptitle", None) is not None:
        fig._suptitle.set_text("")
    for ax in fig.axes:
        for loc in ("left", "center"):
            t = ax.get_title(loc=loc)
            if t.startswith(("Conflict map", "Rank changes", "Multipartite", "4 relations", "Chain")):
                ax.set_title("", loc=loc)


def _retitle(ax, text: str) -> None:
    """Replace the title a cocross view wrote on an axes by a short one."""
    for loc in ("left", "center", "right"):
        if ax.get_title(loc=loc):
            ax.set_title("", loc=loc)
    ax.set_title(text, loc="left", fontsize=7.5, pad=16)


def purchase_problem(n: int = 20, rho: float = 0.8, seed: int = 3) -> pd.DataFrame:
    """Offers with a latent class: better machines are also dearer (a real trade-off)."""
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n)
    e = rng.standard_normal((n, 8))
    s = np.sqrt(1 - rho**2)
    cols = {
        "price": 100 + 25 * (rho * z + s * e[:, 0]),
        "running cost": 10 + 2 * (rho * z + s * e[:, 1]),
        "delivery time": 12 + 3 * e[:, 2],
        "throughput": 50 + 8 * (rho * z + s * e[:, 3]),
        "precision": 7 + 1.2 * (rho * z + s * e[:, 4]),
        "reliability": 90 + 3 * (rho * z + s * e[:, 5]),
        "service": 6 + 1.5 * e[:, 6],
        "warranty": 24 + 6 * e[:, 7],
    }
    df = pd.DataFrame(cols, index=[f"O{i + 1:02d}" for i in range(n)]).round(1)
    return df


def random_problem(n: int, m: int, rho: float, seed: int) -> np.ndarray:
    """Criteria sharing a common factor of strength ``rho`` (benefit criteria)."""
    rng = np.random.default_rng(seed)
    common = rng.standard_normal((n, 1))
    return rho * common + np.sqrt(1 - rho**2) * rng.standard_normal((n, m))


# ------------------------------------------------------------------ 1 decision matrix
def num_matrix() -> None:
    ch = mcdm.decision_chain(W[None, :], X, maximise=MAX, stakeholders=["buyer"])
    nrm = ch.relation("performance").matrix.toarray().T
    saw = nrm @ W
    for i, a in enumerate(ALTS):
        num(f"ch11_saw_{a}", saw[i])
        for k, c in enumerate(CRIT):
            num(f"ch11_norm_{a}_{k}", nrm[i, k], 2)
    o = np.argsort(-saw)
    num("ch11_saw_order", ", ".join(ALTS[i] for i in o))
    # sensitivity of the weighted sum to the weight of price
    best = []
    for wp in np.linspace(0, 1, 101):
        ww = np.r_[wp, (1 - wp) * W[1:] / W[1:].sum()]
        best.append(ALTS[int(np.argmax(nrm @ ww))])
    sw = [round(x, 2) for x, a, b in zip(np.linspace(0, 1, 101)[1:], best[1:], best[:-1]) if a != b]
    num("ch11_saw_switch", ", ".join(f"{x:.2f}" for x in sw))


# ------------------------------------------------------------------ 2 AHP
def num_ahp() -> None:
    we, cr = mcdm.ahp_priorities(PAIRWISE)
    wg, _ = mcdm.ahp_priorities(PAIRWISE, method="geometric")
    lam = float(np.max(np.linalg.eigvals(PAIRWISE).real))
    gm = np.exp(np.log(PAIRWISE).mean(axis=1))
    for k in range(4):
        num(f"ch11_ahp_e{k}", we[k])
        num(f"ch11_ahp_g{k}", wg[k])
        num(f"ch11_ahp_gm{k}", gm[k])
    num("ch11_ahp_gmsum", gm.sum())
    num("ch11_ahp_lambda", lam)
    num("ch11_ahp_ci", (lam - 4) / 3, 4)
    num("ch11_ahp_cr", cr, 4)
    num("ch11_ri4", mcdm.RANDOM_INDEX[4])
    # power iteration by hand: one step from equal weights
    v1 = PAIRWISE @ np.ones(4)
    for k in range(4):
        num(f"ch11_ahp_pow{k}", (v1 / v1.sum())[k])
    # inconsistent variant: precision preferred to price
    bad = PAIRWISE.copy()
    bad[0, 2], bad[2, 0] = 1 / 3, 3
    wb, crb = mcdm.ahp_priorities(bad)
    num("ch11_ahp_bad_cr", crb)
    num("ch11_ahp_bad_w0", wb[0])
    num("ch11_ahp_bad_w2", wb[2])


SAATY = [1 / 9, 1 / 5, 1 / 3, 1, 3, 5, 9]
SAATY_LBL = ["1/9", "1/5", "1/3", "1", "3", "5", "9"]


def fig_ahp_cr() -> None:
    vals = np.array([1 / 9, 1 / 8, 1 / 7, 1 / 6, 1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 2, 3, 4, 5, 6, 7, 8, 9])
    cr, we, wg = [], [], []
    for v in vals:
        a = PAIRWISE.copy()
        a[0, 2], a[2, 0] = v, 1 / v
        e, c = mcdm.ahp_priorities(a)
        g, _ = mcdm.ahp_priorities(a, method="geometric")
        cr.append(c)
        we.append(e)
        wg.append(g)
    we, wg = np.array(we), np.array(wg)
    x = np.log(vals)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=width(1.0, 0.36), layout="constrained")
    a1.plot(x, cr, color=BRAND, lw=1.6, marker="o", ms=3)
    a1.axhline(0.1, color=VERM, lw=0.9, ls="--")
    a1.text(np.log(3) + 0.08, 0.115, "Saaty's limit 0.1", color=VERM, fontsize=7, va="bottom")
    a1.axvline(np.log(3), color=GRAY, lw=0.7, ls=":")
    a1.text(np.log(3) + 0.08, max(cr) * 0.92, "recorded\njudgement 3", color=GRAY, fontsize=6.5, va="top")
    a1.set_ylabel("consistency ratio")
    a1.set_xlabel("judgement price vs precision")
    for k, (c, col) in enumerate(zip(CRIT, [BLUE, VERM, GREEN, ORANGE])):
        a2.plot(x, we[:, k], color=col, lw=1.6, label=c)
        a2.plot(x, wg[:, k], color=col, lw=1.0, ls="--")
    a2.axvline(np.log(3), color=GRAY, lw=0.7, ls=":")
    a2.set_ylabel("priority")
    a2.set_xlabel("judgement price vs precision")
    a2.legend(frameon=False, fontsize=6.5, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              handlelength=1.2, columnspacing=0.8)
    for a in (a1, a2):
        a.set_xticks(np.log(SAATY))
        a.set_xticklabels(SAATY_LBL)
    save(fig, "ch11_ahp_cr")
    num("ch11_ahp_cr_max", max(cr))
    num("ch11_ahp_cr_at_9", cr[-1])
    num("ch11_ahp_maxdiff", float(np.abs(we - wg).max()))
    ok = vals[np.array(cr) <= 0.1]
    num("ch11_ahp_ok_lo", f"{ok.min():.2g}" if ok.min() >= 1 else f"1/{1 / ok.min():.0f}")
    num("ch11_ahp_ok_hi", f"{ok.max():.0f}")


def local_priorities() -> np.ndarray:
    """Local priorities of A--D under every criterion from ratio comparison matrices."""
    loc = []
    for k, c in enumerate(CRIT):
        g = X[c].to_numpy(float)
        g = 1 / g if not MAX[k] else g
        loc.append(mcdm.ahp_priorities(g[:, None] / g[None, :])[0])
    return np.array(loc)  # criteria x alternatives


def num_tree() -> None:
    loc = local_priorities()
    for k in range(4):
        for i, a in enumerate(ALTS):
            num(f"ch11_loc_{k}_{a}", loc[k, i])
    num("ch11_loc_min", loc.min(), 2)
    num("ch11_loc_max", loc.max(), 2)
    glob = mcdm.ahp_global_priorities([W[None, :], loc])
    for i, a in enumerate(ALTS):
        num(f"ch11_glob_{a}", glob[i])
    num("ch11_glob_order", ", ".join(ALTS[i] for i in np.argsort(-glob)))
    tree = mcdm.ahp_tree([W[None, :], loc], labels={"criterion": CRIT, "alternative": ALTS})
    num("ch11_tree_kind", tree.kind())


# ------------------------------------------------------------------ 3 ANP
def anp_blocks() -> tuple[dict, dict]:
    clusters = {"criterion": CRIT, "alternative": ALTS}
    blocks = {("alternative", "criterion"): local_priorities().T, ("criterion", "alternative"): W_CA}
    return clusters, blocks


def num_anp() -> None:
    clusters, blocks = anp_blocks()
    lim = mcdm.anp_limit_priorities(clusters, blocks)
    for i, a in enumerate(ALTS):
        num(f"ch11_anp_{a}", lim["alternative"][i])
    for k in range(4):
        num(f"ch11_anp_c{k}", lim["criterion"][k])
    num("ch11_anp_order", ", ".join(ALTS[i] for i in np.argsort(-lim["alternative"])))
    s = mcdm.anp_supermatrix(clusters, blocks)
    num("ch11_anp_kind", s.kind())


def fig_anp_powers() -> None:
    clusters, blocks = anp_blocks()
    n = 8
    sup = np.zeros((n, n))
    sup[4:, :4] = blocks[("alternative", "criterion")]
    sup[:4, 4:] = blocks[("criterion", "alternative")]
    x = np.zeros(n)
    x[0] = 1.0  # all weight on price at the start
    raw = [x.copy()]
    for _ in range(14):
        x = sup @ x
        raw.append(x.copy())
    raw = np.array(raw)
    ts = np.arange(1, 15)
    ces = np.array([mcdm.anp_limit_priorities(clusters, blocks, max_power=t, tol=0.0)["alternative"]
                    for t in ts])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=width(1.0, 0.36), layout="constrained", sharey=False)
    cols = [BLUE, VERM, GREEN, ORANGE]
    for i, a in enumerate(ALTS):
        a1.plot(np.arange(len(raw)), raw[:, 4 + i], color=cols[i], lw=1.2, marker="o", ms=2.5, label=a)
        a2.plot(ts, ces[:, i], color=cols[i], lw=1.4, marker="o", ms=2.5, label=a)
    a1.set_xlabel("power of the supermatrix")
    a1.set_ylabel("weight of the alternative")
    a1.legend(frameon=False, ncol=4, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              handlelength=1.2, columnspacing=0.8)
    a2.set_xticks(ts[1::3])
    a2.set_xlabel("number of powers averaged")
    a2.set_ylabel("share within the alternatives")
    save(fig, "ch11_anp_powers")


# ------------------------------------------------------------------ 4 DEMATEL
def num_dematel() -> None:
    sc = max(DIRECT.sum(1).max(), DIRECT.sum(0).max())
    num("ch11_dem_s", sc)
    xx = DIRECT / sc
    t = xx @ np.linalg.inv(np.eye(4) - xx)
    _, tab = mcdm.dematel(DIRECT, labels=BARRIERS)
    for i, b in enumerate(BARRIERS):
        for c in ("D", "R", "D+R", "D-R"):
            num(f"ch11_dem_{c.replace('+', 'p').replace('-', 'm')}_{i}", tab[c].iloc[i])
        for j in range(4):
            num(f"ch11_dem_t{i}{j}", t[i, j], 2)
    num("ch11_dem_x02", xx[0, 2], 4)
    num("ch11_dem_path2", (xx @ xx)[0, 2], 4)
    num("ch11_dem_causes", ", ".join(tab.index[tab["group"] == "cause"]))
    num("ch11_dem_effects", ", ".join(tab.index[tab["group"] == "effect"]))
    num("ch11_dem_top", tab["D+R"].idxmax())


def fig_dematel_map() -> None:
    sch, tab = mcdm.dematel(DIRECT, labels=BARRIERS)
    t = sch.relation("total").matrix.toarray()
    fig, ax = plt.subplots(figsize=width(0.62, 0.62), layout="constrained")
    x, y = tab["D+R"].to_numpy(), tab["D-R"].to_numpy()
    thr = t[t > 0].mean()
    for i in range(4):
        for j in range(4):
            if i != j and t[i, j] >= thr:
                ax.annotate("", xy=(x[j], y[j]), xytext=(x[i], y[i]),
                            arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.4 + 2.5 * t[i, j],
                                            shrinkA=9, shrinkB=9, connectionstyle="arc3,rad=0.15"))
    cols = [BLUE if v > 0 else VERM for v in y]
    ax.scatter(x, y, s=170, c=cols, zorder=3, edgecolor="white")
    for i, b in enumerate(BARRIERS):
        ax.annotate(b, (x[i], y[i]), xytext=(9, 6), textcoords="offset points", ha="left",
                    fontsize=7.5, color=INK)
    ax.axhline(0, color=GRAY, lw=0.7)
    ax.set_xlabel("prominence D + R")
    ax.set_ylabel("relation D - R")
    ax.text(0.02, 0.97, "causes", transform=ax.transAxes, ha="left", va="top", color=BLUE, fontsize=7.5)
    ax.text(0.02, 0.03, "effects", transform=ax.transAxes, ha="left", va="bottom", color=VERM,
            fontsize=7.5)
    lo, hi = x.min(), x.max()
    ax.set_xlim(lo - 0.15 * (hi - lo), hi + 0.15 * (hi - lo))
    ylo, yhi = y.min(), y.max()
    ax.set_ylim(ylo - 0.25 * (yhi - ylo), yhi + 0.15 * (yhi - ylo))
    save(fig, "ch11_dematel_map")
    num("ch11_dem_thr", thr, 2)


# ------------------------------------------------------------------ 5 PROMETHEE
def fig_pref_functions() -> None:
    d = np.linspace(-0.5, 3.0, 351)
    q, p = 0.5, 1.5
    fig, axes = plt.subplots(2, 3, figsize=width(1.0, 0.45), layout="constrained", sharex=True,
                             sharey=True)
    names = {"usual": "usual", "u-shape": "U-shape (q)", "v-shape": "V-shape (p)",
             "level": "level (q, p)", "linear": "linear (q, p)", "gaussian": "Gaussian (s)"}
    for ax, kind in zip(axes.ravel(), mcdm.PREFERENCE_FUNCTIONS):
        g = np.c_[d, np.zeros_like(d)].T  # two alternatives at a time is slow; use the matrix trick
        perf = np.r_[d, 0.0][:, None]
        pm = mcdm.preference_matrix(perf, preference=kind, q=q, p=p, s=1.0)
        ax.plot(d, pm[:-1, -1], color=BRAND, lw=1.6, drawstyle="steps-post"
                if kind in ("usual", "u-shape", "level") else "default")
        ax.set_title(names[kind], fontsize=7.5)
        for v, lab in ((q, "q"), (p, "p")):
            if (kind in ("u-shape", "level", "linear") and lab == "q") or \
               (kind in ("v-shape", "level", "linear") and lab == "p"):
                ax.axvline(v, color=GRAY, lw=0.6, ls=":")
                ax.text(v, 1.12, lab, color=GRAY, fontsize=7, ha="center")
        if kind == "gaussian":
            ax.axvline(1.0, color=GRAY, lw=0.6, ls=":")
            ax.text(1.0, 1.12, "s", color=GRAY, fontsize=7, ha="center")
        ax.set_ylim(-0.05, 1.32)
        del g
    for ax in axes[1]:
        ax.set_xlabel("difference d")
    for ax in axes[:, 0]:
        ax.set_ylabel("preference P(d)")
    save(fig, "ch11_pref_functions")


def num_promethee() -> None:
    pi = mcdm.preference_matrix(X, W, maximise=MAX)
    for i, a in enumerate(ALTS):
        for j, b in enumerate(ALTS):
            num(f"ch11_pi_{a}{b}", pi[i, j], 2)
    fl = mcdm.promethee_flows(X, W, maximise=MAX)
    for a in ALTS:
        num(f"ch11_phip_{a}", fl.loc[a, "phi_plus"])
        num(f"ch11_phim_{a}", fl.loc[a, "phi_minus"])
        num(f"ch11_phi_{a}", fl.loc[a, "phi"])
        num(f"ch11_phiabs_{a}", abs(fl.loc[a, "phi"]))
        num(f"ch11_phipos_{a}", int(fl.loc[a, "phi"] > 0))
    num("ch11_prom_order", ", ".join(fl.sort_values("rank").index))
    # V-shape with thresholds in criterion units
    p = np.array([30, 15, 2, 2], float)
    flv = mcdm.promethee_flows(X, W, preference="v-shape", p=p, maximise=MAX)
    num("ch11_promv_order", ", ".join(flv.sort_values("rank").index))
    for a in ALTS:
        num(f"ch11_phiv_{a}", flv.loc[a, "phi"])


def fig_prom_types() -> None:
    perf = purchase_problem(12, rho=0.6, seed=5)
    p = perf.std().to_numpy()
    q = 0.25 * p
    orders = {}
    for kind in mcdm.PREFERENCE_FUNCTIONS:
        fl = mcdm.promethee_flows(perf, None, preference=kind, q=q, p=p, s=0.5 * p, maximise=BIG_MAX)
        orders[kind] = np.lexsort((np.arange(len(fl)), -fl["phi"].round(12).to_numpy()))
    fig = viz.rank_bump(orders, labels=list(perf.index), highlight=5, figsize=width(0.9, 0.5))
    _untitle(fig)
    save(fig, "ch11_prom_types")
    o = list(orders.values())
    dist = [rank.kendall_tau_distance(x, y) for x in o for y in o]
    num("ch11_promtypes_maxdist", max(dist))
    num("ch11_promtypes_pairs", 12 * 11 // 2)
    tops = {perf.index[x[0]] for x in o}
    num("ch11_promtypes_ntop", len(tops))
    num("ch11_promtypes_top", ", ".join(sorted(tops)))


# ------------------------------------------------------------------ 6 TOPSIS
def num_topsis() -> None:
    t = mcdm.topsis(X, W, maximise=MAX)
    for a in ALTS:
        num(f"ch11_top_dp_{a}", t.loc[a, "d_plus"])
        num(f"ch11_top_dm_{a}", t.loc[a, "d_minus"])
        num(f"ch11_top_cl_{a}", t.loc[a, "closeness"])
    num("ch11_top_order", ", ".join(t.sort_values("rank").index))
    nrm = np.sqrt((X.to_numpy(float) ** 2).sum(0))
    for k in range(4):
        num(f"ch11_top_norm{k}", nrm[k], 4)
    num("ch11_top_vC0", W[0] * X.loc["C", "price"] / nrm[0], 3)


def fig_topsis_geometry() -> None:
    sub = X[["price", "throughput"]]
    wts = np.array([0.6, 0.4])
    t = mcdm.topsis(sub, wts, maximise=[False, True])
    x = sub.to_numpy(float)
    v = wts * x / np.sqrt((x**2).sum(0))  # the weighted normalised values TOPSIS works with
    ideal = np.array([v[:, 0].min(), v[:, 1].max()])
    anti = np.array([v[:, 0].max(), v[:, 1].min()])
    fig, ax = plt.subplots(figsize=width(0.62, 0.7), layout="constrained")
    for i, a in enumerate(ALTS):
        ax.plot([v[i, 0], ideal[0]], [v[i, 1], ideal[1]], color=GREEN, lw=0.8, ls="--")
        ax.plot([v[i, 0], anti[0]], [v[i, 1], anti[1]], color=VERM, lw=0.8, ls=":")
    ax.scatter(v[:, 0], v[:, 1], s=120, color=INK, zorder=3, edgecolor="white")
    for i, a in enumerate(ALTS):
        ax.annotate(f"{a}  {t.loc[a, 'closeness']:.2f}", v[i], xytext=(8, -3), textcoords="offset points",
                    fontsize=7.5)
    ax.scatter(*ideal, marker="*", s=180, color=GREEN, zorder=4)
    ax.annotate("ideal", ideal, xytext=(7, 4), textcoords="offset points", ha="left", color=GREEN,
                fontsize=7.5)
    ax.scatter(*anti, marker="X", s=90, color=VERM, zorder=4)
    ax.annotate("anti-ideal", anti, xytext=(6, -10), textcoords="offset points", color=VERM, fontsize=7.5)
    ax.set_xlabel("weighted normalised price (lower is better)")
    ax.set_ylabel("weighted normalised throughput")
    ax.margins(0.18)
    save(fig, "ch11_topsis_geometry")
    num("ch11_topgeo_order", ", ".join(t.sort_values("rank").index))


# ------------------------------------------------------------------ 7 QFD
def num_qfd() -> None:
    imp = mcdm.qfd_propagate(IMPORTANCE, [HOUSE, HOUSE2])
    raw = IMPORTANCE @ HOUSE
    for k in range(4):
        num(f"ch11_qfd_raw{k}", raw[k])
        num(f"ch11_qfd_c{k}", imp[1][k])
        num(f"ch11_qfd_p{k}", imp[2][k])
    num("ch11_qfd_rawsum", raw.sum())
    sch = mcdm.qfd_houses([HOUSE, HOUSE2], roof=ROOF)
    num("ch11_qfd_kind", sch.kind())


# ------------------------------------------------------------------ 8 conflicts
def num_conflict_small() -> None:
    cm = mcdm.conflict_matrix(X, maximise=MAX)
    for k in range(4):
        for l in range(4):
            num(f"ch11_cm_{k}{l}", cm.iloc[k, l])
    num("ch11_ci_small", mcdm.conflict_index(X, W, maximise=MAX))
    o, c = mcdm.axis_order(cm)
    num("ch11_axis_small", ", ".join(CRIT[i] for i in o))
    num("ch11_axis_small_cost", c)
    num("ch11_axis_rec_cost", cm.iloc[0, 1] + cm.iloc[1, 2] + cm.iloc[2, 3])
    tp = mcdm.trade_off_pairs(X, W, maximise=MAX)
    num("ch11_tp_a", tp.loc[0, "a"])
    num("ch11_tp_b", tp.loc[0, "b"])
    num("ch11_tp_strength", tp.loc[0, "strength"])
    num("ch11_tp_ca", tp.loc[0, "criteria_a"])
    num("ch11_tp_cb", tp.loc[0, "criteria_b"])


def fig_conflict_map() -> None:
    perf = purchase_problem()
    cm = mcdm.conflict_matrix(perf, maximise=BIG_MAX, normalized=True)
    o, _ = mcdm.axis_order(cm)
    fig = viz.conflict_map(cm, labels=BIG_CRIT, order=o, figsize=width(0.82, 0.8))
    _untitle(fig)
    save(fig, "ch11_conflict_map")
    n = len(perf)
    num("ch11_big_n", n)
    num("ch11_big_m", len(BIG_CRIT))
    num("ch11_big_pairs", n * (n - 1) // 2)
    cmr = mcdm.conflict_matrix(perf, maximise=BIG_MAX)
    num("ch11_big_price_prec", cmr.loc["price", "precision"])
    num("ch11_big_price_run", cmr.loc["price", "running cost"])
    num("ch11_big_serv_war", cmr.loc["service", "warranty"])
    num("ch11_big_ci", mcdm.conflict_index(perf, maximise=BIG_MAX))
    num("ch11_big_axis", ", ".join(BIG_CRIT[i] for i in o))
    tp = mcdm.trade_off_pairs(perf, maximise=BIG_MAX, top=3)
    num("ch11_big_tp", f"{tp.loc[0, 'a']}--{tp.loc[0, 'b']}")
    num("ch11_big_tp_a", tp.loc[0, "criteria_a"])
    num("ch11_big_tp_b", tp.loc[0, "criteria_b"])


def _parallel(ax, perf: pd.DataFrame, maximise, order, title: str, hl=None) -> int:
    g = perf.to_numpy(float).copy()
    mx = np.asarray(maximise, bool)
    g[:, ~mx] = -g[:, ~mx]
    r = (g - g.min(0)) / np.where(np.ptp(g, 0) > 0, np.ptp(g, 0), 1)
    r = r[:, order]
    n, m = r.shape
    total = 0
    for k in range(m - 1):
        a, b = r[:, k], r[:, k + 1]
        for i in range(n):
            for j in range(i + 1, n):
                if (a[i] - a[j]) * (b[i] - b[j]) < 0:
                    total += 1
                    t = (a[j] - a[i]) / ((b[i] - a[i]) - (b[j] - a[j]))
                    ax.plot(k + t, a[i] + t * (b[i] - a[i]), "o", ms=1.6, color=VERM, zorder=3,
                            alpha=0.7)
    for i in range(n):
        col = PALETTE[hl.index(i)] if hl and i in hl else "#9AA5B1"
        ax.plot(np.arange(m), r[i], color=col, lw=1.1 if hl and i in hl else 0.6, zorder=2)
    for k in range(m):
        ax.axvline(k, color=INK, lw=0.6)
    names = [perf.columns[i] for i in order]
    ax.set_xticks(np.arange(m))
    ax.set_xticklabels([s.replace(" ", "\n") for s in names], fontsize=6.5)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["worst", "best"], fontsize=6.5)
    ax.set_xlim(-0.15, m - 0.85)
    ax.set_title(f"{title}: {total} crossings", fontsize=7.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    return total


def fig_axes() -> None:
    perf = purchase_problem()
    cm = mcdm.conflict_matrix(perf, maximise=BIG_MAX)
    o, cost = mcdm.axis_order(cm)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=width(1.0, 0.66), layout="constrained")
    t1 = _parallel(a1, perf, BIG_MAX, np.arange(8), "recorded axis order")
    t2 = _parallel(a2, perf, BIG_MAX, o, "axis order with the fewest crossings")
    save(fig, "ch11_axes")
    num("ch11_axes_rec", t1)
    num("ch11_axes_opt", t2)
    num("ch11_axes_cost", cost)


def fig_conflict_rho() -> None:
    rhos = np.linspace(-0.95, 0.95, 20)
    ci, cimin, cimax, kend = [], [], [], []
    for rho in rhos:
        vals = []
        for seed in range(20):
            if rho >= 0:
                g = random_problem(15, 6, rho, seed)
            else:  # two opposed groups of criteria
                g = random_problem(15, 6, -rho, seed)
                g[:, 3:] = -g[:, 3:]
            vals.append(mcdm.conflict_index(g))
        ci.append(np.mean(vals))
        cimin.append(np.percentile(vals, 10))
        cimax.append(np.percentile(vals, 90))
    fig, ax = plt.subplots(figsize=width(0.62, 0.62), layout="constrained")
    ax.fill_between(rhos, cimin, cimax, color=SKY, alpha=0.35, lw=0)
    ax.plot(rhos, ci, color=BRAND, lw=1.6, marker="o", ms=3)
    ax.axhline(1.0, color=GRAY, lw=0.8, ls="--")
    ax.axvline(0.0, color=GRAY, lw=0.6, ls=":")
    ax.text(0.02, 1.02, "unrelated criteria", color=GRAY, fontsize=7, va="bottom")
    ax.text(-0.93, 0.62, "two opposed\ngroups", color=GRAY, fontsize=6.5, va="bottom")
    ax.text(0.9, 0.22, "one agreeing\ngroup", color=GRAY, fontsize=6.5, va="bottom", ha="right")
    ax.set_xlabel("strength of the common factor")
    ax.set_ylabel("conflict index")
    save(fig, "ch11_conflict_rho")
    num("ch11_rho_ci_0", ci[int(np.argmin(np.abs(rhos)))])
    num("ch11_rho_ci_hi", ci[-1])
    num("ch11_rho_ci_neg", ci[0])


# ------------------------------------------------------------------ 9 decision chain
STAKE = ["production", "finance", "maintenance", "quality"]
STAKE_W = np.array([
    [0.05, 0.05, 0.25, 0.40, 0.10, 0.10, 0.05, 0.00],
    [0.40, 0.25, 0.00, 0.05, 0.00, 0.05, 0.05, 0.20],
    [0.00, 0.20, 0.00, 0.00, 0.05, 0.35, 0.30, 0.10],
    [0.05, 0.00, 0.05, 0.05, 0.50, 0.30, 0.05, 0.00],
])


def fig_chain() -> None:
    perf = purchase_problem(12, rho=0.8, seed=3)
    full = mcdm.decision_chain(STAKE_W, perf, stakeholders=STAKE, criteria=BIG_CRIT, maximise=BIG_MAX)
    rel = full.relation("performance")
    # keep the strong links only: weights of at least 0.1, performances in the top 30 % of the range
    ch = mcdm.decision_chain(np.where(STAKE_W >= 0.1, STAKE_W, 0.0), perf, stakeholders=STAKE,
                             criteria=BIG_CRIT, maximise=BIG_MAX)
    from cocross import Schema
    sp = Schema()
    for nm in ("stakeholder", "criterion", "alternative"):
        sp.add_set(nm, ch.sets[nm].labels)
    sp.add_relation("stakeholder", "criterion", ch.relation("weights").matrix, name="weights")
    pm = ch.relation("performance").matrix.toarray()
    sp.add_relation("criterion", "alternative", np.where(pm >= 0.7, pm, 0.0), name="performance")
    ch = sp
    m = CoCross(random_state=0).fit(ch)
    fig = viz.multipartite(m, layers=["stakeholder", "criterion", "alternative"], figsize=width(1.0, 0.6))
    _untitle(fig)
    save(fig, "ch11_chain")
    num("ch11_chain_crit", ", ".join(m.labels("criterion")))
    num("ch11_chain_alt", ", ".join(m.labels("alternative")))
    num("ch11_chain_stake", ", ".join(m.labels("stakeholder")))
    for r in ch.relations:
        num(f"ch11_chain_ratio_{r.name}", m.crossing_ratios_[r.name])
    # per stakeholder: weighted sum winner
    nrm = rel.matrix.toarray()  # criterion x alternative
    sc = STAKE_W @ nrm
    for i, s in enumerate(STAKE):
        num(f"ch11_chain_best_{i}", perf.index[int(np.argmax(sc[i]))])


# ------------------------------------------------------------------ 10 PROMETHEE and LOP
def num_lop_small() -> None:
    c = mcdm.promethee_vs_crossing(X, W, maximise=MAX)
    num("ch11_lop_nf", ", ".join(ALTS[i] for i in c.net_flow_order))
    num("ch11_lop_opt", ", ".join(ALTS[i] for i in c.crossing_order))
    num("ch11_lop_nfcost", c.net_flow_cost)
    num("ch11_lop_optcost", c.crossing_cost)
    num("ch11_lop_kendall", c.kendall_distance)
    for i, a in enumerate(ALTS):
        num(f"ch11_lop_rowsum_{a}", c.net_preference[i].sum())
        for j, b in enumerate(ALTS):
            num(f"ch11_c_{a}{b}", c.cost[i, j], 2)
    num("ch11_lop_lb", sum(min(c.cost[i, j], c.cost[j, i]) for i in range(4) for j in range(i + 1, 4)))


def table_lop_study() -> None:
    rows = []
    rhos = (0.0, 0.3, 0.6, 0.9)
    store = {}
    for rho in rhos:
        conf, same, dist, gap = [], 0, [], []
        for seed in range(40):
            g = random_problem(8, 6, rho, seed)
            w = np.random.default_rng(100 + seed).dirichlet(np.ones(6))
            cmp = mcdm.promethee_vs_crossing(g, w)
            conf.append(mcdm.conflict_index(g, w))
            same += cmp.kendall_distance == 0
            dist.append(cmp.kendall_distance)
            gap.append(100 * (cmp.net_flow_cost - cmp.crossing_cost) / cmp.crossing_cost)
        rows.append([f"{rho:.1f}", np.mean(conf), f"{same / 40:.2f}", np.mean(dist), f"{np.max(dist):.0f}",
                     f"{np.mean(gap):.1f}"])
        store[rho] = (np.mean(conf), same / 40, np.mean(dist), np.mean(gap))
    tex = latex_table(rows, ["factor", "conflict index", "same ranking", "Kendall, mean",
                             "Kendall, max", r"gap (\%)"], fmt="{:.2f}")
    save_table("ch11_lop_study", tex)
    num("ch11_lop_same_0", store[0.0][1])
    num("ch11_lop_same_9", store[0.9][1])
    num("ch11_lop_gap_0", store[0.0][3], 2)
    num("ch11_lop_gap_9", store[0.9][3], 2)
    num("ch11_lop_ci_0", store[0.0][0])
    num("ch11_lop_ci_9", store[0.9][0])


def fig_lop_big() -> None:
    perf = purchase_problem()
    c = mcdm.promethee_vs_crossing(perf, maximise=BIG_MAX, exact_max_n=10)
    fl = mcdm.promethee_flows(perf, maximise=BIG_MAX)
    n = len(perf)
    pos_nf = np.empty(n, int)
    pos_nf[c.net_flow_order] = np.arange(n)
    pos_co = np.empty(n, int)
    pos_co[c.crossing_order] = np.arange(n)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=width(1.0, 0.42), layout="constrained",
                                 gridspec_kw={"width_ratios": [1, 1.25]})
    for i in range(n):
        moved = pos_nf[i] != pos_co[i]
        a1.plot([0, 1], [pos_nf[i], pos_co[i]], color=VERM if moved else "#9AA5B1",
                lw=1.2 if moved else 0.7)
        a1.text(-0.04, pos_nf[i], perf.index[i], ha="right", va="center", fontsize=6)
        a1.text(1.04, pos_co[i], perf.index[i], ha="left", va="center", fontsize=6)
    a1.set_xlim(-0.35, 1.35)
    a1.invert_yaxis()
    a1.set_xticks([0, 1])
    a1.set_xticklabels(["net flow", "fewest\ndisagreements"], fontsize=7)
    a1.set_yticks([])
    for s in ("left", "bottom"):
        a1.spines[s].set_visible(False)
    a1.tick_params(length=0)
    # net preference matrix in the crossing-optimal order
    o = c.crossing_order
    a = c.net_preference[np.ix_(o, o)]
    lim = np.abs(a).max()
    from _common import DIV
    im = a2.imshow(-a, cmap=DIV, vmin=-lim, vmax=lim)
    a2.set_xticks(range(n))
    a2.set_yticks(range(n))
    a2.set_xticklabels([perf.index[i] for i in o], rotation=90, fontsize=6)
    a2.set_yticklabels([perf.index[i] for i in o], fontsize=6)
    cb = fig.colorbar(im, ax=a2, shrink=0.8)
    cb.set_label("net preference of row over column", fontsize=6.5)
    cb.ax.tick_params(labelsize=6)
    save(fig, "ch11_lop_big")
    num("ch11_lopbig_kendall", c.kendall_distance)
    num("ch11_lopbig_nfcost", c.net_flow_cost, 3)
    num("ch11_lopbig_optcost", c.crossing_cost, 3)
    num("ch11_lopbig_exact", c.exact)
    num("ch11_lopbig_moved", int((pos_nf != pos_co).sum()))
    num("ch11_lopbig_gap", 100 * (c.net_flow_cost - c.crossing_cost) / c.crossing_cost, 2)
    del fl


# ------------------------------------------------------------------ 11 QFD chain
def qfd_chain_data():
    s, truth = datasets.make_chain((10, 12, 14, 9), n_blocks=3, density=0.55, noise=0.06, random_state=4,
                                   names=["need", "characteristic", "part", "process"])
    rng = np.random.default_rng(4)
    mats = []
    for r in s.relations:
        a = r.matrix.toarray()
        a = np.where(a > 0, rng.choice([1, 3, 9], size=a.shape, p=[0.3, 0.4, 0.3]), 0.0)
        pre = {"need": "N", "characteristic": "C", "part": "P", "process": "R"}
        ri = [f"{pre[r.source]}{i + 1}" for i in range(a.shape[0])]
        ci = [f"{pre[r.target]}{j + 1}" for j in range(a.shape[1])]
        mats.append(pd.DataFrame(a, index=ri, columns=ci))
    lab = np.asarray(truth["labels"]["characteristic"])
    n = len(lab)
    roof = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            if lab[i] == lab[j] and rng.random() < 0.5:
                roof[i, j] = roof[j, i] = 1
            elif {lab[i], lab[j]} == {0, 2} and rng.random() < 0.4:
                roof[i, j] = roof[j, i] = -1
    return mats, roof, truth


def fig_qfd_chain() -> None:
    mats, roof, truth = qfd_chain_data()
    sch = mcdm.qfd_houses(mats, roof=roof, names=["need", "characteristic", "part", "process"])
    m = CoCross(random_state=0).fit(sch)
    fig, axes = plt.subplots(2, 2, figsize=width(1.0, 0.86), layout="constrained")
    for ax, rel, ttl in zip(axes.ravel(), ["house1", "roof", "house2", "house3"],
                            ["house 1", "roof", "house 2", "house 3"]):
        viz.heatmap(m, relation=rel, ax=ax, colorbar=False, title=ttl)
        _retitle(ax, ttl)
    save(fig, "ch11_qfd_chain")
    for r in sch.relations:
        num(f"ch11_qfdc_ratio_{r.name}", m.crossing_ratios_[r.name])
    agree = [datasets.block_contiguity(m.orders_[k], np.asarray(truth["labels"][k]))
             for k in ("need", "characteristic", "part", "process")]
    num("ch11_qfdc_contig", np.mean(agree))
    num("ch11_qfdc_neg", int((roof < 0).sum() // 2))
    num("ch11_qfdc_pos", int((roof > 0).sum() // 2))
    imp = mcdm.qfd_propagate(np.ones(10), mats)
    num("ch11_qfdc_topchar", mats[0].columns[int(np.argmax(imp[1]))])
    num("ch11_qfdc_planted", truth["n_blocks"])


# ------------------------------------------------------------------ 12 DEMATEL as one-mode table
def dematel_big():
    """Twelve barriers in three groups of four: strong mutual influence inside a group,
    one-way influence from group g to group g + 1 (organisation -> technology -> operation)."""
    rng = np.random.default_rng(2)
    n, g = 12, 4
    lab = np.repeat(np.arange(3), g)
    a = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if lab[i] == lab[j] and rng.random() < 0.75:
                a[i, j] = rng.integers(2, 5)
            elif lab[j] == lab[i] + 1 and rng.random() < 0.45:
                a[i, j] = rng.integers(1, 4)
            elif rng.random() < 0.06:
                a[i, j] = 1
    perm = rng.permutation(n)
    a, lab = a[np.ix_(perm, perm)], lab[perm]
    names = [f"B{i + 1:02d}" for i in range(n)]
    return a, names, lab


def fig_dematel_tables() -> None:
    a, names, lab = dematel_big()
    sch, tab = mcdm.dematel(a, labels=names, name="barrier", threshold="mean")
    t = sch.relation("total").matrix.toarray()
    m = CoCross(random_state=0).fit(sch)
    o_co = m.orders_["barrier"]
    o_dr = np.argsort(-tab["D-R"].to_numpy(), kind="stable")
    tfull = a / max(a.sum(1).max(), a.sum(0).max())
    tfull = tfull @ np.linalg.inv(np.eye(len(a)) - tfull)
    cost = tfull.T.copy()
    np.fill_diagonal(cost, 0)
    o_lop = rank.kemeny_exact(cost, max_n=12)
    net = tfull - tfull.T
    fig, axes = plt.subplots(1, 3, figsize=width(1.0, 0.46), layout="constrained")
    viz.heatmap(sch, relation="total", ax=axes[0], colorbar=False, title="recorded")
    viz.heatmap(sch, o_co, o_co, relation="total", ax=axes[1], colorbar=False, title="co-ordered")
    _retitle(axes[0], "recorded")
    _retitle(axes[1], "co-ordered")
    from _common import DIV
    lim = np.abs(net).max()
    axes[2].imshow(net[np.ix_(o_lop, o_lop)], cmap=DIV, vmin=-lim, vmax=lim)
    axes[2].set_xticks(range(len(a)))
    axes[2].set_yticks(range(len(a)))
    axes[2].set_xticklabels([names[i] for i in o_lop], rotation=90, fontsize=6)
    axes[2].set_yticklabels([names[i] for i in o_lop], fontsize=6)
    axes[2].set_title("net influence, causal order", fontsize=7.5, loc="left", pad=16)
    save(fig, "ch11_dematel_tables")
    up = lambda o: float(np.triu(tfull[np.ix_(o, o)], 1).sum() / (tfull.sum() - np.trace(tfull)))
    num("ch11_dembig_n", len(a))
    num("ch11_dembig_fwd_rec", up(np.arange(len(a))))
    num("ch11_dembig_fwd_dr", up(o_dr))
    num("ch11_dembig_fwd_lop", up(o_lop))
    num("ch11_dembig_kendall", rank.kendall_tau_distance(o_dr, o_lop))
    num("ch11_dembig_ratio", m.crossing_ratios_["total"])
    num("ch11_dembig_lop", ", ".join(names[i] for i in o_lop))
    num("ch11_dembig_ncause", int((tab["group"] == "cause").sum()))
    if lab is not None:
        num("ch11_dembig_contig", datasets.block_contiguity(o_co, lab))


# ------------------------------------------------------------------ TikZ bodies written from data
def table_parallel_tikz() -> None:
    """The four offers on four criterion axes with every crossing dotted (TikZ body)."""
    ch = mcdm.decision_chain(W[None, :], X, maximise=MAX)
    r = ch.relation("performance").matrix.toarray().T  # offers x criteria in [0, 1]
    dx, h = 2.0, 3.0
    cols = ["fcblue", "fcverm", "fcgreen", "fcorange"]
    out = []
    for k, c in enumerate(CRIT):
        out.append(rf"\draw[fcink, line width=0.7pt] ({k * dx:.2f},0) -- ({k * dx:.2f},{h:.2f});")
        out.append(rf"\node[font=\scriptsize\sffamily, anchor=north] at ({k * dx:.2f},-0.12) {{{c}}};")
        if k < 3:
            kk = int(mcdm.conflict_matrix(X, maximise=MAX).iloc[k, k + 1])
            out.append(rf"\node[font=\scriptsize\sffamily, text=fcverm] at ({(k + 0.5) * dx:.2f},{h + 0.3:.2f}) "
                       rf"{{{kk} {'crossing' if kk == 1 else 'crossings'}}};")
    out.append(r"\node[posl, anchor=east] at (-0.1,0) {worst};")
    out.append(rf"\node[posl, anchor=east] at (-0.1,{h:.2f}) {{best}};")
    for i, a in enumerate(ALTS):
        pts = " -- ".join(f"({k * dx:.2f},{r[i, k] * h:.2f})" for k in range(4))
        out.append(rf"\draw[{cols[i]}, line width=1.1pt] {pts};")
        out.append(rf"\node[font=\scriptsize\sffamily\bfseries, text={cols[i]}, anchor=east] "
                   rf"at (-0.12,{r[i, 0] * h:.2f}) {{{a}}};" if False else "")
        out.append(rf"\node[font=\scriptsize\sffamily\bfseries, text={cols[i]}, anchor=west] "
                   rf"at ({3 * dx + 0.1:.2f},{r[i, 3] * h:.2f}) {{{a}}};")
    for k in range(3):
        for i in range(4):
            for j in range(i + 1, 4):
                a0, a1 = r[i, k], r[i, k + 1]
                b0, b1 = r[j, k], r[j, k + 1]
                if (a0 - b0) * (a1 - b1) < 0:
                    t = (b0 - a0) / ((a1 - a0) - (b1 - b0))
                    out.append(rf"\node[xdot, minimum size=4pt] at ({(k + t) * dx:.2f},{(a0 + t * (a1 - a0)) * h:.2f}) {{}};")
    for i in range(4):
        for k in range(4):
            out.append(rf"\fill[white] ({k * dx:.2f},{r[i, k] * h:.2f}) circle (1.9pt);"
                       rf"\draw[{cols[i]}, line width=0.8pt] ({k * dx:.2f},{r[i, k] * h:.2f}) circle (1.9pt);")
    save_table("ch11_parallel_tikz", "\n".join(x for x in out if x) + "\n")
