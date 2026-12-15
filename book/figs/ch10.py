"""Chapter 10 -- Orders as rankings: figures, tables and numbers.

Everything is computed with ``cocross.rank`` (``aggregate``, ``compare_aggregations``,
``kendall_tau_distance``, ``linear_ordering_cost``, ``oriented``, ``rank_intervals``,
``leagues``, ``serialrank``, ``srd``, ``srd_random``), ``cocross.cells.segment`` and
``cocross.mcdm.axis_order``; views from ``cocross.viz`` where one fits.
"""

from __future__ import annotations

import numpy as np

from _common import (BRAND, GRAY, GREEN, ORANGE, PURPLE, SKY, VERM, latex_table,
                     num, plt, save, save_table, width)
from cocross import CoCross, Schema, cells, datasets, mcdm, rank, viz

ITEMS = list("ABCDEF")
# five judges, best first (A = 0, ..., F = 5)
PROFILE = [[0, 3, 1, 2, 5, 4],
           [0, 4, 2, 1, 3, 5],
           [1, 0, 5, 4, 2, 3],
           [1, 0, 5, 2, 3, 4],
           [1, 3, 0, 4, 2, 5]]
METHODS = ["borda", "copeland", "median", "mc4", "kemeny", "serialrank"]
NAMES = {"borda": "Borda", "copeland": "Copeland", "median": "median rank", "mc4": "MC4",
         "kemeny": "Kemeny", "serialrank": "SerialRank", "coorder": "co-ordering"}


def _s(order) -> str:
    return "".join(ITEMS[i] for i in order)


def _positions() -> np.ndarray:
    """Position (0-based) of every item for every judge, shape (judges, items)."""
    return np.array([np.argsort(p) for p in PROFILE])


def _pairwise() -> np.ndarray:
    """P[a, b] = number of judges that put a before b."""
    pos = _positions()
    return (pos[:, :, None] < pos[:, None, :]).sum(0)


def _coorder_consensus(refine: str | None = "sifting") -> np.ndarray:
    """Co-ordering consensus: items x places, one relation per judge, places anchored."""
    s = Schema()
    s.add_set("item", labels=ITEMS)
    s.add_set("place", labels=[str(k + 1) for k in range(6)])
    for j, p in enumerate(PROFILE):
        m = np.zeros((6, 6))
        m[p, np.arange(6)] = 1
        s.add_relation("item", "place", m, name=f"judge {j + 1}")
    s.anchor("place", order=np.arange(6), fixed=True)
    model = CoCross(random_state=0, refine=refine).fit(s)
    return np.asarray(model.orders_["item"])


def _all_orders() -> dict[str, np.ndarray]:
    df = rank.compare_aggregations(PROFILE)
    out = {k: np.asarray(v) for k, v in df.attrs["orders"].items()}
    out["coorder"] = _coorder_consensus()
    return out


# ------------------------------------------------------------------ the profile by hand
def table_profile() -> None:
    """The profile: positions per judge, Borda points, median position."""
    pos = _positions() + 1  # 1-based
    borda = rank.aggregate(PROFILE, "borda").scores
    med = rank.aggregate(PROFILE, "median").scores
    rows = []
    for i, it in enumerate(ITEMS):
        rows.append([it] + [int(v) for v in pos[:, i]] + [int(sum(6 - pos[:, i])),
                                                         f"{borda[i]:.1f}", int(np.median(pos[:, i])),
                                                         f"{med[i]:g}"])
    header = ["item", "J1", "J2", "J3", "J4", "J5", "points", "Borda", "median pos.", "score"]
    save_table("ch10_profile", latex_table(rows, header, align="lrrrrrrrrr"))
    rows2 = [[f"J{j + 1}"] + [ITEMS[i] for i in p] for j, p in enumerate(PROFILE)]
    save_table("ch10_judges", latex_table(rows2, ["judge", "1st", "2nd", "3rd", "4th", "5th",
                                                  "6th"], align="lcccccc"))
    for i, it in enumerate(ITEMS):
        num(f"ch10_borda_{it}", borda[i], 2)
        num(f"ch10_points_{it}", int(sum(6 - pos[:, i])))
        num(f"ch10_medpos_{it}", int(np.median(pos[:, i])))
    P = _pairwise()
    for a in range(6):
        for b in range(6):
            if a != b:
                num(f"ch10_P_{ITEMS[a]}{ITEMS[b]}", int(P[a, b]))
    cop = rank.aggregate(PROFILE, "copeland").scores
    for i, it in enumerate(ITEMS):
        num(f"ch10_copeland_{it}", int(cop[i]))
    num("ch10_kendall_J1_J3", int(rank.kendall_tau_distance(PROFILE[0], PROFILE[2])))
    num("ch10_kendall_J3_J4", int(rank.kendall_tau_distance(PROFILE[2], PROFILE[3])))
    kem = rank.aggregate(PROFILE, "kemeny").order
    num("ch10_kendall_J1_kemeny", int(rank.kendall_tau_distance(PROFILE[0], kem)))


def table_compare() -> None:
    """compare_aggregations on the profile, plus the co-ordering consensus."""
    df = rank.compare_aggregations(PROFILE)
    orders = _all_orders()
    P = _pairwise()
    cost = P.T.astype(float)  # cost[a, b]: judges that put b before a
    rows = []
    for k in METHODS + ["coorder"]:
        o = orders[k]
        kc = rank.linear_ordering_cost(o, cost)
        dists = [rank.kendall_tau_distance(o, p) for p in PROFILE]
        rows.append([NAMES[k], _s(o), int(kc), f"{np.mean(dists):.1f}", int(np.max(dists)),
                     int(rank.kendall_tau_distance(o, orders["kemeny"]))])
        num(f"ch10_cost_{k}", int(kc))
        num(f"ch10_order_{k}", _s(o))
        num(f"ch10_kmax_{k}", int(np.max(dists)))
        num(f"ch10_kmean_{k}", float(np.mean(dists)), 2)
        num(f"ch10_tokemeny_{k}", int(rank.kendall_tau_distance(o, orders["kemeny"])))
    assert int(df.loc["kemeny", "kemeny_cost"]) == int(rank.linear_ordering_cost(orders["kemeny"],
                                                                                 cost))
    save_table("ch10_compare", latex_table(rows, ["method", "order", "Kemeny cost",
                                                  "mean dist.", "max dist.", "to Kemeny"],
                                           align="llrrrr"))
    num("ch10_n_pairs", 15)
    plain = _coorder_consensus(refine=None)
    num("ch10_cost_coorder_plain", int(rank.linear_ordering_cost(plain, cost)))
    num("ch10_order_coorder_plain", _s(plain))
    num("ch10_cost_floor", int(np.minimum(P, P.T)[np.triu_indices(6, 1)].sum()))
    mc = rank.aggregate(PROFILE, "mc4").scores
    for i, it in enumerate(ITEMS):
        num(f"ch10_mc4_{it}", mc[i], 3)
    sr = rank.aggregate(PROFILE, "serialrank").scores
    for i, it in enumerate(ITEMS):
        num(f"ch10_sr_{it}", sr[i], 2)


def fig_majority() -> None:
    """The pairwise majority matrix and the majority graph with its cycle."""
    P = _pairwise()
    fig, axes = plt.subplots(1, 2, figsize=width(0.95, 0.45),
                             gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axes[0]
    ax.imshow(P, cmap="Blues", vmin=0, vmax=5)
    for a in range(6):
        for b in range(6):
            if a != b:
                ax.text(b, a, str(P[a, b]), ha="center", va="center", fontsize=8,
                        color="white" if P[a, b] >= 4 else "black",
                        fontweight="bold" if P[a, b] >= 3 else "normal")
    ax.set_xticks(range(6), ITEMS)
    ax.set_yticks(range(6), ITEMS)
    ax.set_xlabel("item $b$")
    ax.set_ylabel("item $a$")
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("(a) judges putting $a$ before $b$", loc="left", fontsize=8)
    ax = axes[1]
    ang = np.pi / 2 - np.arange(6) * 2 * np.pi / 6
    xy = np.c_[np.cos(ang), np.sin(ang)]
    cyc = {(2, 3), (3, 4), (4, 2)}
    for a in range(6):
        for b in range(6):
            if P[a, b] > P[b, a]:
                strong = P[a, b] - P[b, a] >= 3
                col = VERM if (a, b) in cyc else (BRAND if strong else SKY)
                ax.annotate("", xy=xy[b] * 0.82, xytext=xy[a] * 0.82,
                            arrowprops=dict(arrowstyle="-|>", color=col,
                                            lw=1.6 if strong or (a, b) in cyc else 0.9,
                                            shrinkA=9, shrinkB=9, mutation_scale=9))
    for i, it in enumerate(ITEMS):
        ax.scatter(*xy[i] * 0.82, s=260, color="#1F2A36", zorder=3)
        ax.text(*xy[i] * 0.82, it, color="white", ha="center", va="center", fontsize=8,
                fontweight="bold", zorder=4)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("(b) majority graph", loc="left", fontsize=8)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=BRAND, lw=1.6, label="majority 4:1 or 5:0"),
                       Line2D([], [], color=SKY, lw=0.9, label="majority 3:2"),
                       Line2D([], [], color=VERM, lw=1.6, label="cycle C, D, E")],
              loc="lower center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False,
              fontsize=6.5, handlelength=1.6, columnspacing=0.8)
    fig.tight_layout()
    save(fig, "ch10_majority")


def fig_bump() -> None:
    """Five judges and seven aggregations as a bump chart."""
    orders = _all_orders()
    lists = [np.asarray(p) for p in PROFILE] + [orders[k] for k in METHODS + ["coorder"]]
    names = [f"J{j + 1}" for j in range(5)] + [NAMES[k] for k in METHODS + ["coorder"]]
    fig = viz.rank_bump(lists, labels=ITEMS, names=names, highlight=[0, 1], title="",
                        figsize=width(1.0, 0.42))
    _no_title(fig)
    for ax in fig.axes:
        ax.axvline(4.5, color=GRAY, lw=0.8, ls=":")
        if len(ax.get_xticklabels()) == len(names):
            # full method names, rotated, instead of the view's shortened labels
            ax.set_xticks(ax.get_xticks())
            ax.set_xticklabels(names, rotation=40, ha="left", rotation_mode="anchor", fontsize=6.5)
    save(fig, "ch10_bump")


def fig_method_distances() -> None:
    """Kendall distances between the seven aggregations and the five judges."""
    orders = _all_orders()
    keys = METHODS + ["coorder"]
    allk = keys + [f"J{j + 1}" for j in range(5)]
    allo = [orders[k] for k in keys] + [np.asarray(p) for p in PROFILE]
    n = len(allo)
    D = np.array([[rank.kendall_tau_distance(allo[a], allo[b]) for b in range(n)]
                  for a in range(n)])
    labels = [NAMES.get(k, k) for k in allk]
    fig, ax = plt.subplots(figsize=width(0.75, 0.95))
    ax.imshow(D, cmap="Blues", vmin=0, vmax=D.max())
    for a in range(n):
        for b in range(n):
            ax.text(b, a, f"{int(D[a, b])}", ha="center", va="center", fontsize=6.5,
                    color="white" if D[a, b] > 0.6 * D.max() else "black")
    ax.set_xticks(range(n), labels, rotation=45, ha="right")
    ax.set_yticks(range(n), labels)
    ax.axhline(len(keys) - 0.5, color=VERM, lw=0.8)
    ax.axvline(len(keys) - 0.5, color=VERM, lw=0.8)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.tight_layout()
    save(fig, "ch10_method_distances")
    num("ch10_dist_borda_kemeny", int(D[0, 4]))
    num("ch10_dist_max_methods", int(D[:len(keys), :len(keys)].max()))
    num("ch10_dist_max_judges", int(D[len(keys):, len(keys):].max()))


def fig_coorder() -> None:
    """Judges as relations to fixed places: the item x place frequency table, co-ordered."""
    F = np.zeros((6, 6))
    for p in PROFILE:
        F[p, np.arange(6)] += 1
    s = Schema()
    s.add_set("item", labels=ITEMS)
    s.add_set("place", labels=[str(k + 1) for k in range(6)])
    s.add_relation("item", "place", F, name="judges")
    o = _coorder_consensus()
    fig, axes = plt.subplots(1, 2, figsize=width(0.8, 0.45))
    viz.heatmap(s, np.arange(6), np.arange(6), ax=axes[0], annotate=True, colorbar=False,
                title="")
    viz.heatmap(s, o, np.arange(6), ax=axes[1], annotate=True, colorbar=False, title="")
    axes[0].set_title("(a) items alphabetically", loc="left", fontsize=8)
    axes[1].set_title("(b) co-ordered, places fixed", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, "ch10_coorder")
    from cocross import metrics
    num("ch10_coorder_cross_alpha", metrics.crossings(F))
    num("ch10_coorder_cross", metrics.crossings(F[o]))


def fig_noise() -> None:
    """How far each aggregation lies from a planted truth as the judges get noisier."""
    rng = np.random.default_rng(1)
    n, judges, trials = 10, 7, 25
    truth = np.arange(n)
    noises = [0.5, 1.0, 2.0, 3.0, 4.0]
    res = {k: [] for k in METHODS}
    res_cost = {k: [] for k in METHODS}
    res_judge = []
    for sd in noises:
        acc = {k: [] for k in METHODS}
        accc = {k: [] for k in METHODS}
        jud = []
        for _ in range(trials):
            prof = [np.argsort(-(-truth + sd * rng.standard_normal(n))) for _ in range(judges)]
            df = rank.compare_aggregations(prof)
            best = df["kemeny_cost"].min()
            for k in METHODS:
                acc[k].append(rank.kendall_tau_distance(df.attrs["orders"][k], truth,
                                                        normalized=True))
                accc[k].append(df.loc[k, "kemeny_cost"] - best)
            jud.append(np.mean([rank.kendall_tau_distance(p, truth, normalized=True)
                                for p in prof]))
        for k in METHODS:
            res[k].append(np.mean(acc[k]))
            res_cost[k].append(np.mean(accc[k]))
        res_judge.append(np.mean(jud))
    cols = {"borda": BRAND, "copeland": ORANGE, "median": GREEN, "mc4": PURPLE,
            "kemeny": VERM, "serialrank": SKY}
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.48))
    axes[0].plot(noises, res_judge, ":", color=GRAY, lw=1.3, label="a single judge")
    for k in METHODS:
        axes[0].plot(noises, res[k], "-o", ms=2.5, lw=1.2, color=cols[k], label=NAMES[k])
        axes[1].plot(noises, res_cost[k], "-o", ms=2.5, lw=1.2, color=cols[k], label=NAMES[k])
    axes[0].set_ylabel("distance to the truth")
    axes[1].set_ylabel("Kemeny cost above the best")
    for ax, t in zip(axes, "ab"):
        ax.set_xlabel("noise of the judges")
        ax.grid(alpha=0.25, lw=0.5)
        ax.set_title(f"({t})", loc="left", fontsize=8)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, fontsize=6.5, ncol=4, loc="lower center",
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    save(fig, "ch10_noise")
    i = noises.index(2.0)
    for k in METHODS:
        num(f"ch10_noise_{k}", res[k][i])
        num(f"ch10_noisecost_{k}", res_cost[k][i], 2)
    num("ch10_noise_judge", res_judge[i])
    num("ch10_noise_items", n)
    num("ch10_noise_judges", judges)
    num("ch10_noise_trials", trials)


# ------------------------------------------------------------------ intervals, leagues
def _university():
    s, t = datasets.university_ranking(random_state=0)
    perf = s.relation("performance").matrix.toarray()
    return s, t, perf


def _no_title(fig) -> None:
    if getattr(fig, "_suptitle", None) is not None:
        fig._suptitle.set_text("")
    for ax in fig.axes:
        for loc in ("left", "center", "right"):
            if ax.get_title(loc).startswith(("Rank", "rank")):
                ax.set_title("", loc=loc)


def _ranking_order(perf):
    """Universities sorted by their mean indicator value (a ranking, best first)."""
    return np.argsort(-perf.mean(axis=1), kind="stable")


def _league_table():
    s, t, perf = _university()
    model = CoCross(random_state=0).fit(s)
    orders = {"university": _ranking_order(perf), "indicator": model.orders_["indicator"]}
    c = cells.segment(orders, s, on="university", relation="performance", objective="msr",
                      min_size=4)
    return rank.leagues(c, orders, reference=perf.mean(axis=1))


def fig_intervals() -> None:
    """Rank intervals of the universities under perturbed weights."""
    s, t, perf = _university()
    ref = perf.mean(axis=1)
    ri = rank.rank_intervals(s, "university", n_boot=40, scale=0.1, reference=ref,
                             random_state=0)
    top = ri.head(20).set_index("label")
    lg = _league_table()
    league_of = dict(zip(lg["label"], lg["league"]))
    fig = viz.rank_intervals(top[["lower", "upper", "median"]], title="", figsize=width(0.8, 0.95))
    _no_title(fig)
    fig.tight_layout()
    save(fig, "ch10_intervals")
    num("ch10_iv_n", len(ri))
    num("ch10_iv_boot", 40)
    num("ch10_iv_width_mean", ri["width"].mean(), 1)
    num("ch10_iv_width_top10", ri.head(10)["width"].mean(), 1)
    num("ch10_iv_width_max", ri["width"].max(), 1)
    w = ri.sort_values("width")
    num("ch10_iv_first", ri.iloc[0]["label"])
    num("ch10_iv_first_lo", ri.iloc[0]["lower"], 0)
    num("ch10_iv_first_hi", ri.iloc[0]["upper"], 0)
    num("ch10_iv_second", ri.iloc[1]["label"])
    num("ch10_iv_second_lo", ri.iloc[1]["lower"], 0)
    num("ch10_iv_second_hi", ri.iloc[1]["upper"], 0)
    num("ch10_iv_narrow", w.iloc[0]["label"])
    num("ch10_iv_n_indicators", perf.shape[1])
    stab = ri.attrs.get("stability", None)
    if stab is not None:
        num("ch10_iv_stability", stab)


def fig_leagues() -> None:
    """Leagues: the ranking of the universities cut into cells of comparable profiles."""
    s, t, perf = _university()
    model = CoCross(random_state=0).fit(s)
    o = _ranking_order(perf)
    lg = _league_table()
    s2 = Schema()
    s2.add_set("university", labels=s.sets["university"].labels)
    s2.add_set("indicator", labels=[x.replace("_", " ") for x in s.sets["indicator"].labels])
    s2.add_relation("university", "indicator", perf, name="performance")
    ind = model.orders_["indicator"]
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.75),
                             gridspec_kw={"width_ratios": [1.1, 1]})
    viz.heatmap(s2, o, ind, ax=axes[0], labels="auto", colorbar=False, title="")
    league_of = dict(zip(lg["element"], lg["league"]))
    seq = [league_of[i] for i in o]
    for p in range(1, len(seq)):
        if seq[p] != seq[p - 1]:
            axes[0].axhline(p - 0.5, color=VERM, lw=1.1)
    axes[0].set_title("(a) ranking by mean value with league boundaries", loc="left", fontsize=8)
    k = int(lg["league"].max())
    prof = np.array([perf[lg.loc[lg["league"] == L, "element"].to_numpy()].mean(0)
                     for L in range(1, k + 1)])
    ax = axes[1]
    ax.imshow(prof[:, ind], cmap="Blues", aspect="auto")
    ax.set_yticks(range(k), [f"league {L}" for L in range(1, k + 1)])
    ax.set_xticks(range(len(ind)), [s2.sets["indicator"].labels[i] for i in ind], rotation=60,
                  ha="right")
    for a in range(k):
        for b in range(len(ind)):
            ax.text(b, a, f"{100 * prof[a, ind[b]]:.0f}", ha="center", va="center", fontsize=6,
                    color="white" if prof[a, ind[b]] > 0.6 * prof.max() else "black")
    ax.set_title("(b) mean profile of every league (x 100)", loc="left", fontsize=8)
    ax.tick_params(length=0)
    fig.tight_layout()
    save(fig, "ch10_leagues")
    num("ch10_lg_n", k)
    sizes = lg.groupby("league").size().tolist()
    num("ch10_lg_sizes", ", ".join(str(x) for x in sizes))
    num("ch10_lg_top", lg.iloc[0]["label"])
    num("ch10_lg_top_size", sizes[0])
    means = prof.mean(axis=1)
    num("ch10_lg_monotone", str(bool(np.all(np.diff(means) <= 1e-9))).lower())
    # the seriation (co-ordered) order cut the same way gives profile groups instead
    c2 = cells.segment(model, on="university", relation="performance", objective="msr")
    lg2 = rank.leagues(c2, model, reference=perf.mean(axis=1))
    k2 = int(lg2["league"].max())
    m2 = [perf[lg2.loc[lg2["league"] == L, "element"].to_numpy()].mean() for L in range(1, k2 + 1)]
    num("ch10_lg_ser_n", k2)
    num("ch10_lg_ser_monotone", str(bool(np.all(np.diff(m2) <= 1e-9))).lower())


def fig_srd() -> None:
    """SRD of the indicators and of two aggregations against the mean, with the random
    reference distribution."""
    s, t, perf = _university()
    names = list(s.sets["indicator"].labels)
    borda = rank.aggregate(perf.T, "borda").scores
    kem = rank.aggregate(perf.T, "kemeny").scores
    X = np.column_stack([perf, borda, kem])
    allnames = names + ["Borda", "Kemeny"]
    tab = rank.srd(X, reference="mean", names=allnames, n_random=2000, random_state=0)
    rnd = rank.srd_random(perf.shape[0], n_random=5000, random_state=0)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.4), gridspec_kw={"width_ratios": [3, 2]})
    ax = axes[0]
    tab_sorted = tab.sort_values("srd_normalized")
    cols = [VERM if n in ("Borda", "Kemeny") else BRAND for n in tab_sorted.index]
    ax.barh(range(len(tab_sorted)), tab_sorted["srd_normalized"], color=cols)
    ax.set_yticks(range(len(tab_sorted)), [x.replace("_", " ") for x in tab_sorted.index])
    ax.invert_yaxis()
    q05 = np.percentile(rnd, 5)
    ax.axvline(q05, color=GRAY, ls="--", lw=0.9, label="5th percentile of random")
    ax.legend(frameon=False, fontsize=6.5, loc="upper right")
    ax.set_xlabel("SRD (percent of the largest possible)")
    ax.set_title("(a) distance to the mean ranking", loc="left", fontsize=8)
    ax = axes[1]
    ax.hist(rnd, bins=40, color=SKY, alpha=0.8)
    for v, n in zip(tab["srd_normalized"], tab.index):
        ax.axvline(v, color=VERM if n in ("Borda", "Kemeny") else BRAND, lw=0.7)
    ax.set_xlabel("SRD")
    ax.set_ylabel("random rankings")
    ax.set_title("(b) the random reference", loc="left", fontsize=8)
    fig.tight_layout()
    save(fig, "ch10_srd")
    num("ch10_srd_q05", q05, 1)
    num("ch10_srd_rnd_mean", rnd.mean(), 1)
    num("ch10_srd_borda", tab.loc["Borda", "srd_normalized"], 1)
    num("ch10_srd_kemeny", tab.loc["Kemeny", "srd_normalized"], 1)
    worst = tab["srd_normalized"].idxmax()
    num("ch10_srd_worst", worst.replace("_", " "))
    num("ch10_srd_worst_v", tab.loc[worst, "srd_normalized"], 1)
    best_ind = tab.loc[names, "srd_normalized"].idxmin()
    num("ch10_srd_best_ind", best_ind.replace("_", " "))
    num("ch10_srd_best_ind_v", tab.loc[best_ind, "srd_normalized"], 1)
    num("ch10_srd_borda_p", tab.loc["Borda", "p_random"], 3)
    pcol = [c for c in tab.columns if c.startswith("p")]
    if pcol:
        num("ch10_srd_worst_p", tab.loc[worst, pcol[0]], 3)
    num("ch10_srd_n_above", int((tab["srd_normalized"] > q05).sum()))
    num("ch10_srd_n_methods", len(tab))
    save_table("ch10_srd_cols", ", ".join(tab.columns))


def fig_axis() -> None:
    """Axis order of parallel coordinates: given order against the order with fewest
    crossings between neighbouring axes."""
    s, t, perf = _university()
    names = list(s.sets["indicator"].labels)
    C = mcdm.conflict_matrix(perf)
    order, cost = mcdm.axis_order(C)
    Cv = np.asarray(C)
    given = np.arange(len(names))
    cost_given = sum(Cv[given[i], given[i + 1]] for i in range(len(given) - 1))
    top = np.argsort(-perf.mean(1))[:20]
    X = perf[top]
    X = (X - X.min(0)) / np.maximum(X.max(0) - X.min(0), 1e-12)
    fig, axes = plt.subplots(2, 1, figsize=width(1.0, 0.62), sharex=True)
    cmap = plt.get_cmap("viridis")
    for ax, ordr, ttl, c in zip(axes, [given, order], ["(a) recorded axis order",
                                                      "(b) fewest crossings between neighbours"],
                                [cost_given, cost]):
        for r in range(X.shape[0]):
            ax.plot(range(len(ordr)), X[r, ordr], color=cmap(r / X.shape[0]), lw=0.8, alpha=0.85)
        for k in range(len(ordr)):
            ax.axvline(k, color=GRAY, lw=0.6)
        for k in range(len(ordr) - 1):
            ax.text(k + 0.5, 1.07, f"{Cv[ordr[k], ordr[k + 1]]:.0f}", ha="center", fontsize=6,
                    color=VERM)
        ax.set_xticks(range(len(ordr)), [names[i].replace("_", " ") for i in ordr], fontsize=6.5,
                      rotation=25, ha="right")
        ax.set_yticks([])
        ax.set_ylim(-0.05, 1.18)
        ax.set_title(f"{ttl}: {c:.0f} crossings between neighbours", loc="left", fontsize=8)
        for sp in ("left",):
            ax.spines[sp].set_visible(False)
    fig.tight_layout()
    save(fig, "ch10_axis")
    num("ch10_axis_given", cost_given, 0)
    num("ch10_axis_best", cost, 0)
    num("ch10_axis_n", len(names))
    num("ch10_axis_top", 20)


def fig_serial() -> None:
    """SerialRank: the similarity of win-loss records, seriated."""
    rng = np.random.default_rng(4)
    n = 14
    truth = rng.permutation(n)  # truth[k] = item at true place k
    place = np.argsort(truth)
    M = np.zeros((n, n))
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < 0.6:  # compared
                win = place[a] < place[b]
                if rng.random() < 0.15:
                    win = not win
                M[a, b] = 1 if win else -1
                M[b, a] = -M[a, b]
    order, scores = rank.serialrank(M, return_scores=True)
    S = (n + M @ M.T) / 2.0
    fig, axes = plt.subplots(1, 2, figsize=width(0.9, 0.45))
    lab = [f"T{i + 1}" for i in range(n)]
    for ax, o, ttl in zip(axes, [np.arange(n), order], ["(a) recorded order",
                                                        "(b) SerialRank order"]):
        ax.imshow(S[np.ix_(o, o)], cmap="Blues")
        ax.set_xticks(range(n), [lab[i] for i in o], rotation=90, fontsize=6)
        ax.set_yticks(range(n), [lab[i] for i in o], fontsize=6)
        ax.set_title(ttl, loc="left", fontsize=8)
        ax.tick_params(length=0)
    fig.tight_layout()
    save(fig, "ch10_serial")
    num("ch10_sr_n", n)
    num("ch10_sr_compared", int((M[np.triu_indices(n, 1)] != 0).sum()))
    num("ch10_sr_pairs", n * (n - 1) // 2)
    num("ch10_sr_dist", rank.kendall_tau_distance(order, truth, normalized=True), 3)
    num("ch10_sr_dist_rev", rank.kendall_tau_distance(order[::-1], truth, normalized=True), 3)


def num_orientation() -> None:
    """Orientation: a co-ordered order and its reverse have the same crossings."""
    from cocross import metrics
    s, t, perf = _university()
    model = CoCross(random_state=0).fit(s)
    o = np.asarray(model.orders_["university"])
    ind = np.asarray(model.orders_["indicator"])
    num("ch10_or_cross", metrics.crossings(perf, o, ind))
    num("ch10_or_cross_rev", metrics.crossings(perf, o[::-1], ind[::-1]))
    ref = perf.mean(1)
    oo = rank.oriented(o, reference=ref)
    num("ch10_or_flipped", str(bool(oo[0] != o[0])).lower())
    num("ch10_or_first", s.sets["university"].labels[oo[0]])
