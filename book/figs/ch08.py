"""Figures, tables and numbers of chapter 8: context, anchors and time."""

from __future__ import annotations

import numpy as np
from scipy.stats import kendalltau

from _common import (BLUE, GRAY, GREEN, ORANGE, PURPLE, SKY, VERM, latex_table, num, plt, save,
                     save_table, width)
from cocross import CoCross, Schema, context, datasets, dynamic, metrics, seriate, viz

KAPPAS = [0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
PCOL = [BLUE, VERM, GREEN, ORANGE, PURPLE, SKY]


# ---------------------------------------------------------------------------------------------
# The university case: core performance, context profile, supplementary stakeholder weights
# ---------------------------------------------------------------------------------------------

_U: dict = {}


def uni():
    if not _U:
        s, t = datasets.university_ranking()
        _U["s"], _U["t"] = s, t
    return _U["s"], _U["t"]


def with_coupling(s: Schema, name: str, kappa: float) -> Schema:
    """A copy of the schema with relation ``name`` supplementary (0), context (0..1) or core (1)."""
    from dataclasses import replace
    s2 = s.copy()  # shallow: relations are shared, so replace the one that changes
    if kappa <= 0:
        role, cpl = "supplementary", 1.0
    elif kappa >= 1:
        role, cpl = "core", 1.0
    else:
        role, cpl = "context", float(kappa)
    s2.relations = [replace(r, role=role, coupling=cpl) if r.name == name else r for r in s2.relations]
    return s2


def num_uni_facts() -> None:
    s, t = uni()
    num("ch08_uni_n", s.sets["university"].n)
    num("ch08_uni_ind", s.sets["indicator"].n)
    num("ch08_uni_fields", s.sets["field"].n)
    num("ch08_uni_stake", s.sets["stakeholder"].n)
    num("ch08_uni_periods", len(t["periods"]))


_SWEEP: dict = {}


def _coupling_sweep():
    if _SWEEP:
        return _SWEEP
    s, t = uni()
    np.asarray(t["labels"]["university"])
    for k in KAPPAS:
        m = CoCross(random_state=0).fit(with_coupling(s, "profile", k))
        _SWEEP[k] = m
    return _SWEEP


def fig_coupling_sweep() -> None:
    """Crossing ratios of the core and the context table against the coupling."""
    sw = _coupling_sweep()
    perf = [sw[k].crossing_ratios_["performance"] for k in KAPPAS]
    prof = [sw[k].crossing_ratios_["profile"] for k in KAPPAS]
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    axs[0].plot(KAPPAS, perf, "o-", color=BLUE, ms=4, label="performance (core)")
    axs[0].plot(KAPPAS, prof, "s-", color=ORANGE, ms=4, label="profile (context)")
    axs[0].set_xlabel("coupling of the profile table")
    axs[0].set_ylabel("crossing ratio")
    axs[0].legend(frameon=False, fontsize=6.5)
    axs[1].plot(perf, prof, "o-", color=GRAY, ms=4)
    for k, x, y in zip(KAPPAS, perf, prof):
        axs[1].annotate(f"{k:g}", (x, y), textcoords="offset points", xytext=(4, 2), fontsize=6.5)
    axs[1].set_xlabel("ratio of the core table")
    axs[1].set_ylabel("ratio of the context table")
    fig.tight_layout()
    save(fig, "ch08_coupling_sweep")
    for k in (0.0, 0.3, 0.5, 1.0):
        key = str(k).replace(".", "")
        num(f"ch08_cp_perf_{key}", sw[k].crossing_ratios_["performance"])
        num(f"ch08_cp_prof_{key}", sw[k].crossing_ratios_["profile"])
    num("ch08_cp_prof_gain03", 100 * (1 - sw[0.3].crossing_ratios_["profile"] / sw[0.0].crossing_ratios_["profile"]), 0)
    num("ch08_cp_perf_loss03", 100 * (sw[0.3].crossing_ratios_["performance"] / sw[0.0].crossing_ratios_["performance"] - 1), 0)


def fig_coupling_heat() -> None:
    """Performance and profile tables at three couplings."""
    sw = _coupling_sweep()
    ks = [0.0, 0.3, 1.0]
    fig, axs = plt.subplots(1, 6, figsize=width(1.0, 0.62),
                            gridspec_kw={"width_ratios": [9, 5] * 3, "wspace": 0.12})
    for c, k in enumerate(ks):
        m = sw[k]
        for j, rel in enumerate(["performance", "profile"]):
            ax = axs[2 * c + j]
            viz.heatmap(m, relation=rel, ax=ax, colorbar=False, labels=False, highlight_exceptions=False,
                        title="")
            ax.set_aspect("auto")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_ylabel("")
            ax.set_xlabel(f"{m.crossing_ratios_[rel]:.2f}", fontsize=7)
            if j == 0:
                ax.set_title(f"coupling {k:g}", fontsize=7.5, loc="left")
    save(fig, "ch08_coupling_heat")


# ---------------------------------------------------------------------------------------------
# Supplementary tables
# ---------------------------------------------------------------------------------------------

SHORT_REGION = {"Central and Eastern Europe": "C and E Europe", "Western Europe": "W Europe",
                "Northern Europe": "N Europe", "North America": "N America", "East Asia": "E Asia"}


def _uni_supplementary():
    """The university schema plus two supplementary tables: university type and region."""
    s, t = uni()
    s2 = s.copy()
    n = s.sets["university"].n
    types = ["comprehensive", "technical", "medical", "social"]
    lab = np.asarray(t["labels"]["university"])
    T = np.array([[1.0 if lab[i] == k else 0.0 for k in range(len(types))] for i in range(n)])
    regions = sorted(set(t["region"]))
    R = np.array([[1.0 if t["region"][i] == r else 0.0 for r in regions] for i in range(n)])
    s2.add_set("type", labels=types)
    s2.add_relation("university", "type", T, name="is of type", role="supplementary")
    s2.add_set("region", labels=[SHORT_REGION.get(r, r) for r in regions])
    s2.add_relation("university", "region", R, name="located in", role="supplementary")
    return s2, T, R


def fig_supplementary() -> None:
    """Stakeholder weights, type and region placed in the finished orders, and a random-order test."""
    s2, T, R = _uni_supplementary()
    m = CoCross(random_state=0).fit(s2)
    fig = plt.figure(figsize=width(1.0, 0.7))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.6, wspace=0.6, width_ratios=[1, 1.25])
    ax0 = fig.add_subplot(gs[0, 0])
    viz.heatmap(m, relation="stakeholder weights", ax=ax0, colorbar=False, title="", highlight_exceptions=False,
                annotate=False)
    ax0.set_xlabel("")
    ax0.set_ylabel("")
    uo = m.orders_["university"]
    sub = gs[0, 1].subgridspec(2, 1, height_ratios=[4, 5], hspace=0.15)
    for k, (M, rel, setn) in enumerate(((T, "is of type", "type"), (R, "located in", "region"))):
        ax = fig.add_subplot(sub[k, 0])
        co = m.orders_[setn]
        ax.imshow(M[np.ix_(uo, co)].T, aspect="auto", cmap="Blues", vmin=0, vmax=1.3, interpolation="nearest")
        ax.set_yticks(range(len(co)), [s2.sets[setn].labels[i] for i in co], fontsize=6)
        ax.set_xticks([])
        if k == 1:
            ax.set_xlabel("universities in the co-ordered order", fontsize=7)
    rng = np.random.default_rng(0)
    n_rand = 300
    for k, (M, key, lab) in enumerate(((T, "ty", "type"), (R, "rg", "region"))):
        setn = "type" if key == "ty" else "region"
        obs = metrics.crossing_ratio(M, uo, m.orders_[setn])
        vals = []
        for _ in range(n_rand):
            u = rng.permutation(M.shape[0])
            cols = seriate.one_sided(M, u, side="col")
            vals.append(metrics.crossing_ratio(M, u, cols))
        ax = fig.add_subplot(gs[1, k])
        ax.hist(vals, bins=20, color=SKY, edgecolor="white")
        ax.axvline(obs, color=VERM, lw=1.2)
        ax.set_xlabel(f"crossing ratio of the {lab} table", fontsize=7)
        ax.set_ylabel("random orders", fontsize=7)
        num(f"ch08_sup_{key}_obs", obs)
        num(f"ch08_sup_{key}_rand", float(np.mean(vals)))
        num(f"ch08_sup_{key}_p", float((np.sum(np.asarray(vals) <= obs) + 1) / (len(vals) + 1)), 3)
        num(f"ch08_sup_{key}_cont", datasets.block_contiguity(uo, M.argmax(axis=1)), 2)
    save(fig, "ch08_supplementary")
    num("ch08_sup_nrand", n_rand)
    base = _coupling_sweep()[0.5]
    same = all(np.array_equal(m.orders_[k], base.orders_[k]) for k in ("university", "indicator", "field"))
    num("ch08_sup_core_same", "the same" if same else "different")
    num("ch08_sup_stake_order", ", ".join(s2.sets["stakeholder"].labels[i] for i in m.orders_["stakeholder"]))
    num("ch08_sup_ind_order", ", ".join(s2.sets["indicator"].labels[i] for i in m.orders_["indicator"]).replace("_", r"\_"))


# ---------------------------------------------------------------------------------------------
# Anchors
# ---------------------------------------------------------------------------------------------

MUS = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0]
_ANC: dict = {}


def _anchor_models():
    if _ANC:
        return _ANC
    s, t = uni()
    imp = np.asarray(t["impact"][-1])
    _ANC["imp"] = imp
    for mu in MUS + ["fixed"]:
        s2 = s.copy()
        if mu == "fixed":
            s2.anchor("university", target=-imp, fixed=True)
        elif mu > 0:
            s2.anchor("university", target=-imp, strength=mu)
        m = CoCross(random_state=0).fit(s2)
        _ANC[mu] = (s2, m)
    return _ANC


def fig_anchor_sweep() -> None:
    """Agreement with the goal and crossing ratios against the anchor strength."""
    d = _anchor_models()
    imp = d["imp"]
    tau = [kendalltau(d[mu][1].positions_["university"], -imp).statistic for mu in MUS]
    perf = [d[mu][1].crossing_ratios_["performance"] for mu in MUS]
    prof = [d[mu][1].crossing_ratios_["profile"] for mu in MUS]
    cost = [metrics.anchor_cost(d[mu][0], d[mu][1].orders_) if mu > 0 else 0.0 for mu in MUS]
    xs = np.arange(len(MUS))
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    axs[0].plot(xs, tau, "o-", color=PURPLE, ms=4)
    ft = kendalltau(d["fixed"][1].positions_["university"], -imp).statistic
    axs[0].axhline(ft, color=GRAY, ls=":", lw=0.8)
    axs[0].text(0, ft - 0.04, "fixed anchor", fontsize=6.5, color=GRAY)
    axs[0].set_ylabel("Kendall's tau with the impact order")
    axs[1].plot(xs, perf, "o-", color=BLUE, ms=4, label="performance (core)")
    axs[1].plot(xs, prof, "s-", color=ORANGE, ms=4, label="profile (context)")
    axs[1].set_ylabel("crossing ratio")
    axs[1].legend(frameon=False, fontsize=6.5)
    for ax in axs:
        ax.set_xticks(xs, [f"{m:g}" for m in MUS])
        ax.set_xlabel("anchor strength")
    fig.tight_layout()
    save(fig, "ch08_anchor_sweep")
    for mu, tv, pf, pr in zip(MUS, tau, perf, prof):
        key = str(mu).replace(".", "")
        num(f"ch08_an_tau_{key}", tv, 2)
        num(f"ch08_an_perf_{key}", pf)
        num(f"ch08_an_prof_{key}", pr)
    num("ch08_an_tau_fixed", ft, 2)
    num("ch08_an_perf_fixed", d["fixed"][1].crossing_ratios_["performance"])
    num("ch08_an_prof_fixed", d["fixed"][1].crossing_ratios_["profile"])
    num("ch08_an_cost_1", cost[MUS.index(1.0)], 3)
    num("ch08_an_cost_01", cost[MUS.index(0.1)], 3)


def fig_anchor_heat() -> None:
    """The performance table with the impact strip at three anchor settings."""
    d = _anchor_models()
    imp = d["imp"]
    keys = [0.0, 1.0, "fixed"]
    fig, axs = plt.subplots(1, 6, figsize=width(1.0, 0.6),
                            gridspec_kw={"width_ratios": [9, 1.2] * 3, "wspace": 0.08})
    for c, mu in enumerate(keys):
        m = d[mu][1]
        ax = axs[2 * c]
        viz.heatmap(m, relation="performance", ax=ax, colorbar=False, labels=False, highlight_exceptions=False,
                    title="")
        ax.set_aspect("auto")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_ylabel("")
        lab = "no anchor" if mu == 0 else ("fixed anchor" if mu == "fixed" else f"strength {mu:g}")
        ax.set_title(lab, fontsize=7.5, loc="left")
        tau = kendalltau(m.positions_["university"], -imp).statistic
        ax.set_xlabel(f"ratio {m.crossing_ratios_['performance']:.2f}, tau {tau:.2f}", fontsize=6.5)
        sx = axs[2 * c + 1]
        sx.imshow(imp[m.orders_["university"]][:, None], aspect="auto", cmap="Purples", interpolation="nearest")
        sx.set_xticks([])
        sx.set_yticks([])
        sx.set_xlabel("impact", fontsize=6.5)
    save(fig, "ch08_anchor_heat")


# ---------------------------------------------------------------------------------------------
# Contextual orders
# ---------------------------------------------------------------------------------------------

CCS = [0.0, 0.025, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5]
_CTX: dict = {}


def _contextual():
    if _CTX:
        return _CTX
    s, t = uni()
    base = s.copy()
    for c in CCS:
        _CTX[c] = context.contextual_orders(base, coupling=c, random_state=0)
    return _CTX


def fig_contextual() -> None:
    """Bending of the university order and crossing ratios of the two tables against the coupling."""
    d = _contextual()
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    for rel, col, mk in (("performance", BLUE, "o"), ("profile", ORANGE, "s")):
        axs[0].plot(CCS, [d[c].bending[rel]["university"] for c in CCS], marker=mk, color=col, ms=4, label=rel)
        axs[1].plot(CCS, [d[c].crossing_ratios[rel] for c in CCS], marker=mk, color=col, ms=4, label=rel)
    axs[0].set_ylabel("bending of the university order")
    axs[1].set_ylabel("crossing ratio, local orders")
    for ax in axs:
        ax.set_xlabel("coupling to the consensus")
    axs[0].legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    save(fig, "ch08_contextual")
    for c in (0.0, 0.05, 0.1, 0.2):
        key = str(c).replace(".", "")
        for rel in ("performance", "profile"):
            num(f"ch08_ctx_bend_{rel[:4]}_{key}", d[c].bending[rel]["university"], 2)
            num(f"ch08_ctx_ratio_{rel[:4]}_{key}", d[c].crossing_ratios[rel])


def fig_contextual_alluvial() -> None:
    """Local performance order, consensus and local profile order of the universities (coupling 0.05)."""
    s, t = uni()
    co = _contextual()[0.05]
    lab = s.sets["university"].labels
    seq = [co.local["performance"]["university"], co.consensus["university"], co.local["profile"]["university"]]
    pos = [np.argsort(o) for o in seq]
    disp = np.abs(pos[0] - pos[2])
    top = list(np.argsort(-disp)[:3])
    orders = [[lab[i] for i in o] for o in seq]
    fig = viz.alluvial(orders, highlight=[lab[i] for i in top],
                       names=["performance (local)", "consensus", "profile (local)"], title="",
                       figsize=width(1.0, 1.25))
    save(fig, "ch08_contextual_alluvial")
    num("ch08_ctx_top", ", ".join(lab[i] for i in top))
    num("ch08_ctx_top_disp", int(disp[top[0]]))
    num("ch08_ctx_swaps_pc", dynamic.temporal_crossings(seq[0], seq[1]))
    num("ch08_ctx_swaps_cp", dynamic.temporal_crossings(seq[1], seq[2]))


def num_tension() -> None:
    s, t = uni()
    m = _coupling_sweep()[0.5]
    tt = context.tension(s, m.orders_)
    for k, v in tt.items():
        num(f"ch08_tension_{k.split()[0]}", v, 2)


# ---------------------------------------------------------------------------------------------
# Derived relations
# ---------------------------------------------------------------------------------------------

DER = [0.0, 0.25, 0.5, 1.0]
_DER: dict = {}


def _derived():
    if _DER:
        return _DER
    base, truth = datasets.flavour_network_synthetic(random_state=0)
    _DER["base"], _DER["truth"] = base, truth
    for c in DER:
        s = base.copy()
        role = "supplementary" if c == 0 else ("core" if c == 1 else "context")
        kw = {} if role != "context" else {"coupling": c}
        context.add_derived(s, "recipe", "ingredient", "compound", name="recipe-compound", role=role, **kw)
        _DER[c] = (s, CoCross(random_state=0).fit(s))
    return _DER


def fig_derived() -> None:
    """Recipe--ingredient table and the derived recipe--compound table, supplementary and as context."""
    d = _derived()
    fig, axs = plt.subplots(1, 4, figsize=width(1.0, 0.5),
                            gridspec_kw={"width_ratios": [33, 18, 33, 18], "wspace": 0.15})
    for c, (k, lab) in enumerate(((0.0, "derived table supplementary"), (0.5, "derived table as context 0.5"))):
        s, m = d[k]
        for j, rel in enumerate(["recipe-ingredient", "recipe-compound"]):
            ax = axs[2 * c + j]
            viz.heatmap(m, relation=rel, ax=ax, colorbar=False, labels=False, highlight_exceptions=False, title="")
            ax.set_aspect("auto")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_ylabel("")
            ax.set_xlabel(f"{rel.split('-')[1]}: {m.crossing_ratios_[rel]:.2f}", fontsize=6.5)
            if j == 0:
                ax.set_title(lab, fontsize=7.5, loc="left")
    save(fig, "ch08_derived")


def table_derived() -> None:
    d = _derived()
    truth = d["truth"]
    rows = []
    for c in DER:
        s, m = d[c]
        r = m.crossing_ratios_
        cont = datasets.block_contiguity(m.orders_["recipe"], np.asarray(truth["labels"]["recipe"]))
        lab = "supplementary" if c == 0 else ("core" if c == 1 else f"context {c:g}")
        rows.append([lab, f"{r['recipe-ingredient']:.3f}", f"{r['ingredient-compound']:.3f}",
                     f"{r['recipe-compound']:.3f}", f"{cont:.2f}"])
        key = str(c).replace(".", "")
        num(f"ch08_der_ri_{key}", r["recipe-ingredient"])
        num(f"ch08_der_ic_{key}", r["ingredient-compound"])
        num(f"ch08_der_rc_{key}", r["recipe-compound"])
        num(f"ch08_der_cont_{key}", cont, 2)
    save_table("ch08_derived_table", latex_table(
        rows, ["derived table as", "rec.--ingr.", "ingr.--comp.", "rec.--comp.", "cuisines"], align="lrrrr"))
    base = d["base"]
    num("ch08_der_nrec", base.sets["recipe"].n)
    num("ch08_der_ning", base.sets["ingredient"].n)
    num("ch08_der_ncomp", base.sets["compound"].n)
    dm = context.derived_relation(base, "recipe", "ingredient", "compound")
    num("ch08_der_density", dm.nnz / (dm.shape[0] * dm.shape[1]), 2)
    num("ch08_der_maxval", dm.max())


# ---------------------------------------------------------------------------------------------
# Time: the supplier timeline
# ---------------------------------------------------------------------------------------------

MU_T = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0]
_T: dict = {}


def timeline():
    if not _T:
        ss, truth = datasets.supplier_timeline(random_state=0)
        _T["ss"], _T["truth"] = ss, truth
        _T["fits"] = {}
        for mu in MU_T:
            if mu == 0:
                _T["fits"][mu] = [CoCross(random_state=0).fit(s) for s in ss]
            else:
                _T["fits"][mu] = dynamic.fit_sequence(ss, temporal_coupling=mu, random_state=0)
    return _T


def slabel(lab: str) -> str:
    return "S" + str(int(lab.split("_")[1]) + 1)


def oriented_positions(models, set_name="supplier"):
    """Positions per period, each period turned to agree with the previous one."""
    out, prev = [], None
    for m in models:
        o = m.orders_[set_name]
        pos = np.empty(len(o))
        pos[o] = np.arange(len(o))
        if prev is not None and np.corrcoef(pos, prev)[0, 1] < 0:
            pos = len(o) - 1 - pos
        out.append(pos)
        prev = pos
    return np.array(out)


def num_timeline_facts() -> None:
    d = timeline()
    ss, truth = d["ss"], d["truth"]
    num("ch08_t_periods", len(ss))
    num("ch08_t_sup", ss[0].sets["supplier"].n)
    num("ch08_t_parts", ss[0].sets["part"].n)
    num("ch08_t_fam", truth["n_families"])
    num("ch08_t_break", truth["break_period"] + 1)
    num("ch08_t_switched", slabel(ss[0].sets["supplier"].labels[int(truth["switched"][0])]))
    num("ch08_t_from", truth["from_family"] + 1)
    num("ch08_t_to", truth["to_family"] + 1)
    num("ch08_t_links", int(np.mean([s.relations[0].matrix.nnz for s in ss])))
    rr = [m.crossing_ratios_["supplies"] for m in d["fits"][0.0]]
    num("ch08_t_ind_min", min(rr), 2)
    num("ch08_t_ind_max", max(rr), 2)


def fig_time_independent() -> None:
    d = timeline()
    fig = viz.small_multiples(d["fits"][0.0], relation="supplies",
                              names=[f"period {t + 1}" for t in range(len(d["ss"]))], ncols=3, title="",
                              figsize=width(1.0, 0.62))
    save(fig, "ch08_time_independent")


def fig_time_coupled() -> None:
    d = timeline()
    fig = viz.small_multiples(d["fits"][0.25], relation="supplies",
                              names=[f"period {t + 1}" for t in range(len(d["ss"]))], ncols=3, title="",
                              figsize=width(1.0, 0.62))
    save(fig, "ch08_time_coupled")


def _alluvial(mu: float, name: str) -> None:
    d = timeline()
    ss, truth = d["ss"], d["truth"]
    models = d["fits"][mu]
    P = oriented_positions(models)
    lab0 = ss[0].sets["supplier"].labels
    orders = [[slabel(lab0[i]) for i in np.argsort(p)] for p in P]
    sw = slabel(lab0[int(truth["switched"][0])])
    fig = viz.alluvial(orders, highlight=[sw], names=[f"period {t + 1}" for t in range(len(ss))], title="",
                       figsize=width(1.0, 0.78))
    save(fig, name)


def fig_time_alluvial_independent() -> None:
    _alluvial(0.0, "ch08_time_alluvial_a")


def fig_time_alluvial_coupled() -> None:
    _alluvial(0.25, "ch08_time_alluvial_b")


def fig_time_drift() -> None:
    """Drift between consecutive periods: independent (directed, undirected) and coupled fits."""
    d = timeline()
    ind, cpl = d["fits"][0.0], d["fits"][0.25]
    dd = dynamic.temporal_drift(ind, "supplier")
    du = dynamic.temporal_drift(ind, "supplier", undirected=True)
    dc = dynamic.temporal_drift(cpl, "supplier", undirected=True)
    xs = np.arange(len(dd))
    fig, ax = plt.subplots(figsize=width(0.8, 0.5))
    ax.bar(xs - 0.27, dd, 0.27, color=GRAY, label="independent, direction kept")
    ax.bar(xs, du, 0.27, color=SKY, label="independent, direction ignored")
    ax.bar(xs + 0.27, dc, 0.27, color=BLUE, label="coupled (0.25)")
    ax.set_xticks(xs, [f"{t + 1}-{t + 2}" for t in xs])
    ax.set_xlabel("pair of periods")
    ax.set_ylabel("drift of the supplier order")
    ax.legend(frameon=False, fontsize=6.5)
    save(fig, "ch08_time_drift")
    num("ch08_dr_flip", float(dd.max()), 2)
    num("ch08_dr_flip_at", f"{int(np.argmax(dd)) + 1} and {int(np.argmax(dd)) + 2}")
    num("ch08_dr_und_max", float(du.max()), 2)
    num("ch08_dr_und_mean", float(du.mean()), 3)
    num("ch08_dr_cpl_mean", float(dc.mean()), 3)
    num("ch08_dr_cpl_max", float(dc.max()), 3)


def fig_time_tradeoff() -> None:
    """Temporal crossings against the mean within-period ratio, and the break signal, over the coupling."""
    d = timeline()
    _ss, truth = d["ss"], d["truth"]
    sw = int(truth["switched"][0])
    b = truth["break_period"] - 1  # index of the transition into the break period
    tc, ratio, jump, other = [], [], [], []
    for mu in MU_T:
        ms = d["fits"][mu]
        P = oriented_positions(ms)
        tc.append(sum(dynamic.temporal_crossings(np.argsort(P[t]), np.argsort(P[t + 1])) for t in range(len(ms) - 1)))
        ratio.append(float(np.mean([m.crossing_ratios_["supplies"] for m in ms])))
        J = np.abs(np.diff(P, axis=0))
        jump.append(J[b, sw])
        other.append(np.max(np.delete(J, sw, axis=1)))
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    axs[0].plot(ratio, tc, "o-", color=BLUE, ms=4)
    seen = set()
    for mu, x, y in zip(MU_T, ratio, tc):
        key = (round(x, 3), y)
        txt = f"{mu:g}" if key not in seen else None
        if txt is None:
            continue
        same = [f"{m:g}" for m, xx, yy in zip(MU_T, ratio, tc) if (round(xx, 3), yy) == key]
        seen.add(key)
        axs[0].annotate(", ".join(same), (x, y), textcoords="offset points", xytext=(-4, 5), fontsize=6.5,
                        ha="right" if x > np.mean(ratio) else "left")
    axs[0].set_xlabel("mean crossing ratio within periods")
    axs[0].set_ylabel("temporal crossings (swaps)")
    xs = np.arange(len(MU_T))
    axs[1].bar(xs - 0.2, jump, 0.4, color=VERM, label="switching supplier, at the break")
    axs[1].bar(xs + 0.2, other, 0.4, color=GRAY, label="largest jump of any other")
    axs[1].set_xticks(xs, [f"{m:g}" for m in MU_T])
    axs[1].set_xlabel("temporal coupling")
    axs[1].set_ylabel("jump in positions")
    axs[1].set_ylim(0, max(max(jump), max(other)) * 1.45)
    axs[1].legend(frameon=False, fontsize=6.5, loc="upper right")
    fig.tight_layout()
    save(fig, "ch08_time_tradeoff")
    for mu, a, r, j, o in zip(MU_T, tc, ratio, jump, other):
        key = str(mu).replace(".", "")
        num(f"ch08_to_tc_{key}", a)
        num(f"ch08_to_ratio_{key}", r)
        num(f"ch08_to_jump_{key}", j)
        num(f"ch08_to_other_{key}", o)


def fig_time_break() -> None:
    """Jump of every supplier between consecutive periods (coupled fit)."""
    d = timeline()
    ss, truth = d["ss"], d["truth"]
    P = oriented_positions(d["fits"][0.25])
    J = np.abs(np.diff(P, axis=0))
    lab0 = ss[0].sets["supplier"].labels
    order = np.argsort(P[0])
    fig, ax = plt.subplots(figsize=width(1.0, 0.36))
    im = ax.imshow(J[:, order], aspect="auto", cmap="Reds", interpolation="nearest")
    ax.set_xticks(range(len(order)), [slabel(lab0[i]) for i in order], rotation=90, fontsize=6)
    ax.set_yticks(range(J.shape[0]), [f"{t + 1}-{t + 2}" for t in range(J.shape[0])], fontsize=6.5)
    ax.set_ylabel("periods")
    ax.set_xlabel("suppliers in the order of period 1")
    sw = int(truth["switched"][0])
    k = int(np.where(order == sw)[0][0])
    ax.add_patch(plt.Rectangle((k - 0.5, -0.5), 1, J.shape[0], fill=False, ec=BLUE, lw=1.2))
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("jump", fontsize=6.5)
    cb.ax.tick_params(labelsize=6)
    save(fig, "ch08_time_break")
    b = truth["break_period"] - 1
    num("ch08_br_jump", J[b, sw])
    num("ch08_br_second", float(np.sort(J[b])[-2]))
    num("ch08_br_rank", int((J[b] > J[b, sw]).sum()) + 1)


# ---------------------------------------------------------------------------------------------
# New elements arriving
# ---------------------------------------------------------------------------------------------

def _holdout(k: int, seed: int = 0):
    d = timeline()
    s = d["ss"][-1]
    W = s.relations[0].matrix.toarray()
    labs = s.sets["supplier"].labels
    rng = np.random.default_rng(seed)
    hold = np.sort(rng.choice(W.shape[0], k, replace=False))
    keep = np.setdiff1d(np.arange(W.shape[0]), hold)
    s_old = Schema()
    s_old.add_set("supplier", labels=[labs[i] for i in keep])
    s_old.add_set("part", labels=s.sets["part"].labels)
    s_old.add_relation("supplier", "part", W[keep], name="supplies")
    m = CoCross(random_state=0).fit(s_old)
    new = dynamic.insert_elements(m, "supplier", {"supplies": W[hold]}, labels=[labs[i] for i in hold],
                                  inplace=True)
    full = CoCross(random_state=0).fit(s)
    ins_labels = [m.schema_.sets["supplier"].labels[i] for i in new]
    ref_labels = [labs[i] for i in full.orders_["supplier"]]
    idx = {lab: i for i, lab in enumerate(ref_labels)}
    a = np.array([idx[lab] for lab in ins_labels])
    agree = 1 - metrics.kendall_distance(np.argsort(a), np.arange(len(a)), undirected=True)
    return m, full, hold, labs, agree


def fig_insert() -> None:
    """Four suppliers inserted into a fitted order, and a sweep over the number of new suppliers."""
    m, full, hold, labs, agree = _holdout(4)
    fig = plt.figure(figsize=width(1.0, 0.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1], wspace=0.35)
    ax0 = fig.add_subplot(gs[0, 0])
    W = m.schema_.relation("supplies").matrix
    rl = [slabel(x) for x in m.schema_.sets["supplier"].labels]
    o_r, o_c = m.orders_["supplier"], m.orders_["part"]
    viz.heatmap(W, o_r, o_c, ax=ax0, colorbar=False, title="", highlight_exceptions=False,
                row_labels=rl, col_labels=[""] * W.shape[1], labels=True)
    newl = {slabel(labs[i]) for i in hold}
    for tl in ax0.get_yticklabels():
        if tl.get_text() in newl:
            tl.set_color(VERM)
            tl.set_fontweight("bold")
    ax0.set_xticks([])
    ax0.set_xlabel("")
    ax0.set_ylabel("")
    num("ch08_ins_ratio", m.crossing_ratios_["supplies"])
    num("ch08_ins_ref", full.crossing_ratios_["supplies"])
    num("ch08_ins_agree", agree, 2)
    num("ch08_ins_new", ", ".join(slabel(labs[i]) for i in hold))
    ks = [1, 2, 4, 6, 8, 10, 12]
    ri, rf, ag = [], [], []
    for k in ks:
        vals = [_holdout(k, seed) for seed in range(3)]
        ri.append(np.mean([v[0].crossing_ratios_["supplies"] for v in vals]))
        rf.append(np.mean([v[1].crossing_ratios_["supplies"] for v in vals]))
        ag.append(np.mean([v[4] for v in vals]))
    ax1 = fig.add_subplot(gs[0, 1])
    ax1.plot(ks, ri, "o-", color=VERM, ms=4, label="inserted")
    ax1.plot(ks, rf, "s-", color=BLUE, ms=4, label="full refit")
    ax1.set_xticks(ks)
    ax1.set_xlabel("number of new suppliers")
    ax1.set_ylabel("crossing ratio")
    ax1.legend(frameon=False, fontsize=6.5)
    save(fig, "ch08_insert")
    num("ch08_ins_ratio_12", ri[-1])
    num("ch08_ins_ref_12", rf[-1])
    num("ch08_ins_agree_12", ag[-1], 2)
    num("ch08_ins_ratio_4m", ri[2])
