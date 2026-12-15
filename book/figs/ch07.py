"""Figures, tables and numbers of chapter 7: weights, signs and uncertainty."""

from __future__ import annotations

import numpy as np
from scipy.stats import spearmanr

import running_example as rx
from _common import (BLUE, GRAY, GREEN, ORANGE, PURPLE, VERM, SKY, latex_table, num, plt,
                     save, save_table, width)
from cocross import CoCross, Schema, context, datasets, metrics, order, rank, seriate, viz, weights

SCHEMES = ["none", "inverse_size", "equal_mass", "balanced"]
SCHEME_LABEL = {"none": "none", "inverse_size": "inverse size", "equal_mass": "equal mass",
                "balanced": "balanced tension"}
TICK_LABEL = {"none": "none", "inverse_size": "inverse\nsize", "equal_mass": "equal\nmass",
              "balanced": "balanced\ntension"}


# ---------------------------------------------------------------------------------------------
# 1. Three places for a weight: the running example
# ---------------------------------------------------------------------------------------------

def fig_running() -> None:
    """Binary table vs counts with element weights, both co-ordered (bipartite drawings)."""
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.6))
    sb = rx.schema("binary", element_weights=False)
    mb = CoCross(random_state=0).fit(sb)
    viz.bipartite(mb, ax=axs[0], title="", weights=None)
    sc = rx.schema("counts", element_weights=True)
    mc = CoCross(random_state=0).fit(sc)
    viz.bipartite(mc, ax=axs[1], title="")
    nb = metrics.crossings(sb.relations[0].matrix, mb.orders_['machines'], mb.orders_['parts'], weighted=False)
    axs[0].set_xlabel(f"(a) binary links, no element weights:\n{nb:.0f} crossings", fontsize=7.5)
    axs[1].set_xlabel(f"(b) link counts, capacities and volumes:\n{mc.crossings_['uses']:.0f} weighted crossings",
                      fontsize=7.5)
    fig.tight_layout()
    save(fig, "ch07_running")
    num("ch07_run_bin_cross", metrics.crossings(sb.relations[0].matrix, mb.orders_["machines"],
                                                mb.orders_["parts"], weighted=False))
    num("ch07_run_cnt_cross", mc.crossings_["uses"])
    num("ch07_run_cnt_unw", metrics.crossings(sc.relations[0].matrix, mc.orders_["machines"],
                                              mc.orders_["parts"], weighted=False))
    same = (np.array_equal(mb.orders_["machines"], mc.orders_["machines"])
            or np.array_equal(mb.orders_["machines"], mc.orders_["machines"][::-1]))
    num("ch07_run_same_machine_order", "the same" if same else "a different")
    lab = sc.sets["parts"].labels
    num("ch07_run_cnt_parts", ", ".join(lab[j] for j in mc.orders_["parts"]))
    num("ch07_run_bin_parts", ", ".join(lab[j] for j in mb.orders_["parts"]))


# ---------------------------------------------------------------------------------------------
# 2. Relation weights: a star with a dominant table
# ---------------------------------------------------------------------------------------------

def hand_star() -> Schema:
    """Four machines, ten parts (heavy, dense) and three operators (light) for the hand example."""
    uses = np.zeros((4, 10))
    uses[0, [0, 1, 2]] = 5
    uses[1, [1, 2, 3, 4]] = 5
    uses[2, [5, 6, 7]] = 5
    uses[3, [6, 7, 8, 9]] = 5
    uses[1, 9] = 5
    uses[2, 0] = 5
    uses[3, 3] = 5
    uses[0, 5] = 5
    runs = np.zeros((4, 3))
    runs[0, 2] = 1
    runs[1, 0] = 1
    runs[2, 1] = 1
    runs[3, 2] = 1
    s = Schema()
    s.add_set("machine", labels=["M1", "M2", "M3", "M4"])
    s.add_set("part", labels=[f"P{j + 1}" for j in range(10)])
    s.add_set("operator", labels=["O1", "O2", "O3"])
    s.add_relation("machine", "part", uses, name="uses")
    s.add_relation("machine", "operator", runs, name="runs")
    return s


def num_hand_pull() -> None:
    """Barycentre of machine M1 under the three relation weightings (hand example)."""
    s = hand_star()
    x = {"machine": np.linspace(0, 1, 4), "part": np.linspace(0, 1, 10), "operator": np.linspace(0, 1, 3)}
    for how in ("none", "inverse_size", "equal_mass"):
        key = how.replace("_", "")
        for r in s.relations:
            num(f"ch07_hand_lam_{key}_{r.name}", order.relation_scale(r, s, how), 3)
        nm, de = order.set_pull(s, "machine", x, how)
        num(f"ch07_hand_b_{key}", nm[0] / de[0], 3)
    num("ch07_hand_parts_total", s.relation("uses").matrix.sum())
    num("ch07_hand_runs_total", s.relation("runs").matrix.sum())


def dominant_star(seed: int = 3) -> tuple[Schema, dict]:
    """A star around 30 machines: a big dense count table and two small binary tables.

    The dense machine--part table groups the machines one way (labels ``gA``), the two small
    tables (operators, tools) group them another way (``gB``).
    """
    rng = np.random.default_rng(seed)
    nc = 30
    g_a = np.repeat(np.arange(3), 10)
    g_b = np.tile(np.arange(3), 10)

    def table(groups, ncol, dens_in, dens_out, counts):
        colg = np.repeat(np.arange(3), int(np.ceil(ncol / 3)))[:ncol]
        p = np.where(groups[:, None] == colg[None, :], dens_in, dens_out)
        m = (rng.random((len(groups), ncol)) < p).astype(float)
        if counts:
            m *= rng.integers(1, 30, size=m.shape)
        return m

    w_a = table(g_a, 90, 0.75, 0.2, True)
    w_b = table(g_b, 9, 0.9, 0.05, False)
    w_c = table(g_b, 12, 0.8, 0.05, False)
    perm = rng.permutation(nc)
    s = Schema()
    s.add_set("machine", labels=[f"M{i + 1}" for i in range(nc)])
    s.add_relation("machine", "part", w_a[perm], name="uses")
    s.add_relation("machine", "operator", w_b[perm], name="runs")
    s.add_relation("machine", "tool", w_c[perm], name="needs")
    return s, {"gA": g_a[perm], "gB": g_b[perm]}


_DOM: dict = {}


def _dominant_models() -> dict:
    if _DOM:
        return _DOM
    s, truth = dominant_star()
    _DOM["schema"], _DOM["truth"] = s, truth
    _DOM["none"] = CoCross(relation_weighting="none", objective="weighted", random_state=0).fit(s)
    _DOM["inverse_size"] = CoCross(relation_weighting="inverse_size", objective="weighted",
                                   random_state=0).fit(s)
    _DOM["equal_mass"] = CoCross(random_state=0).fit(s)
    hist_w, hist_t = [], []
    cur = s
    m = _DOM["equal_mass"]
    hist_w.append({r.name: r.weight for r in cur.relations})
    hist_t.append(context.tension(cur, m.orders_))
    for _ in range(4):
        cur = context.balance_weights(cur, n_iter=1, random_state=0)
        m = CoCross(random_state=0).fit(cur)
        hist_w.append({r.name: r.weight for r in cur.relations})
        hist_t.append(context.tension(cur, m.orders_))
    bal = context.balance_weights(s, n_iter=3, random_state=0)
    _DOM["balanced_schema"] = bal
    _DOM["balanced"] = CoCross(random_state=0).fit(bal)
    _DOM["hist_w"], _DOM["hist_t"] = hist_w, hist_t
    # each table alone
    alone = {}
    for r in s.relations:
        s1 = Schema()
        s1.add_set("machine", labels=s.sets["machine"].labels)
        s1.add_relation("machine", r.target, r.matrix.toarray(), name=r.name)
        alone[r.name] = CoCross(random_state=0).fit(s1)
    _DOM["alone"] = alone
    return _DOM


def fig_dominant_heat() -> None:
    """3 x 3 heat maps: rows = weighting scheme, columns = relation."""
    d = _dominant_models()
    s = d["schema"]
    rels = ["uses", "runs", "needs"]
    ncols = [s.sets[s.relation(r).target].n for r in rels]
    fig, axs = plt.subplots(3, 3, figsize=width(1.0, 0.84), gridspec_kw={"width_ratios": ncols, "wspace": 0.08,
                                                                     "hspace": 0.32})
    for i, sch in enumerate(["none", "equal_mass", "balanced"]):
        m = d[sch]
        for j, r in enumerate(rels):
            ax = axs[i, j]
            viz.heatmap(m, relation=r, ax=ax, colorbar=False, labels=False, highlight_exceptions=False,
                        title="")
            ax.set_aspect("auto")
            ax.set_ylabel(SCHEME_LABEL[sch] if j == 0 else "", fontsize=8)
            if i == 0:
                ax.set_title(r, fontsize=8)
            ax.set_xlabel(f"{m.crossing_ratios_[r]:.2f}", fontsize=7.5, labelpad=2)
            ax.set_xticks([])
            ax.set_yticks([])
    save(fig, "ch07_dominant_heat")


def fig_dominant_ratios() -> None:
    """Per-relation crossing ratios and agreement with each table's own order, four schemes."""
    d = _dominant_models()
    s, truth = d["schema"], d["truth"]
    rels = ["uses", "runs", "needs"]
    cols = [BLUE, ORANGE, GREEN]
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.45))
    xs = np.arange(len(SCHEMES))
    for k, r in enumerate(rels):
        vals = [d[sch].crossing_ratios_[r] for sch in SCHEMES]
        axs[0].bar(xs + (k - 1) * 0.26, vals, 0.26, color=cols[k], label=r)
        alone = d["alone"][r].crossing_ratios_[r]
        axs[0].hlines(alone, -0.5, len(SCHEMES) - 0.5, colors=cols[k], linestyles=":", lw=0.9)
    axs[0].set_xticks(xs, [TICK_LABEL[x] for x in SCHEMES], fontsize=7)
    axs[0].set_ylabel("crossing ratio")
    axs[0].set_ylim(0, 1)
    axs[0].legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.16))
    for k, r in enumerate(rels):
        vals = [1 - metrics.kendall_distance(d[sch].orders_["machine"], d["alone"][r].orders_["machine"],
                                             undirected=True) for sch in SCHEMES]
        axs[1].plot(xs, vals, "o-", color=cols[k], label=r, ms=4)
    axs[1].set_xticks(xs, [TICK_LABEL[x] for x in SCHEMES], fontsize=7)
    axs[1].set_ylabel("agreement with the order\nthe table gives alone")
    axs[1].set_ylim(0.4, 1.02)
    fig.tight_layout()
    save(fig, "ch07_dominant_ratios")
    for sch in SCHEMES:
        key = sch.replace("_", "")
        for r in rels:
            num(f"ch07_dom_{key}_{r}", d[sch].crossing_ratios_[r])
        o = d[sch].orders_["machine"]
        num(f"ch07_dom_{key}_contA", datasets.block_contiguity(o, truth["gA"]), 2)
        num(f"ch07_dom_{key}_contB", datasets.block_contiguity(o, truth["gB"]), 2)
        t = context.tension(d.get("balanced_schema") if sch == "balanced" else s, d[sch].orders_)
        for r in rels:
            num(f"ch07_dom_{key}_t_{r}", t[r], 2)
    for r in rels:
        num(f"ch07_dom_alone_{r}", d["alone"][r].crossing_ratios_[r])
    tot = {r.name: float(r.matrix.sum()) for r in s.relations}
    num("ch07_dom_mass_uses", tot["uses"])
    num("ch07_dom_mass_runs", tot["runs"])
    num("ch07_dom_mass_needs", tot["needs"])
    num("ch07_dom_mass_factor", tot["uses"] / tot["runs"], 0)
    bw = {r.name: r.weight for r in d["balanced_schema"].relations}
    for r in rels:
        num(f"ch07_dom_balw_{r}", bw[r], 2)


def fig_balance() -> None:
    """balance_weights step by step: relation weights and tensions."""
    d = _dominant_models()
    rels = ["uses", "runs", "needs"]
    cols = [BLUE, ORANGE, GREEN]
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    steps = np.arange(len(d["hist_w"]))
    for k, r in enumerate(rels):
        axs[0].plot(steps, [h[r] for h in d["hist_w"]], "o-", color=cols[k], label=r, ms=4)
        axs[1].plot(steps, [h[r] for h in d["hist_t"]], "o-", color=cols[k], label=r, ms=4)
    axs[0].set_ylabel("relation weight")
    axs[1].set_ylabel("tension")
    axs[1].axhline(1, color=GRAY, lw=0.6, ls=":")
    for ax in axs:
        ax.set_xlabel("balancing step")
        ax.set_xticks(steps)
    axs[0].legend(frameon=False)
    fig.tight_layout()
    save(fig, "ch07_balance")
    spread = [max(h.values()) - min(h.values()) for h in d["hist_t"]]
    num("ch07_bal_spread0", spread[0], 2)
    num("ch07_bal_spread_end", spread[-1], 2)
    num("ch07_bal_steps", len(spread) - 1)


def table_weighting_grid() -> None:
    """Relation weighting x objective: ratios of the three relations."""
    s, _ = dominant_star()
    rows = []
    for how in ("none", "inverse_size", "equal_mass"):
        for obj in ("weighted", "normalized"):
            m = CoCross(relation_weighting=how, objective=obj, random_state=0).fit(s)
            r = m.crossing_ratios_
            rows.append([SCHEME_LABEL[how], obj, f"{r['uses']:.2f}", f"{r['runs']:.2f}", f"{r['needs']:.2f}",
                         str(int(np.argmin(m.history_)) + 1), str(m.n_iter_)])
            if how == "none" and obj == "normalized":
                num("ch07_grid_none_norm_uses", r["uses"])
                num("ch07_grid_none_norm_runs", r["runs"])
                num("ch07_grid_none_norm_best", int(np.argmin(m.history_)) + 1)
    save_table("ch07_weighting_grid", latex_table(
        rows, ["weighting", "objective", "uses", "runs", "needs", "best sweep", "sweeps"],
        align="llrrrrr"))


# ---------------------------------------------------------------------------------------------
# 3. Transforms and correspondence analysis
# ---------------------------------------------------------------------------------------------

def heavy_table(seed: int = 1):
    """Noisy 3-block count table with a few huge entries (heavy tail)."""
    mat, truth = datasets.bipartite_pattern("blocks", 24, 30, k=3, noise=0.15, weights="counts",
                                            random_state=seed)
    rng = np.random.default_rng(seed)
    m = np.asarray(mat, float).copy()
    nz = np.argwhere(m > 0)
    pick = nz[rng.choice(len(nz), 6, replace=False)]
    for i, j in pick:
        m[i, j] = 60 + rng.integers(0, 60)
    return m, truth


TRANSFORMS = ["none", "log1p", "sqrt", "rank", "binary", "chi2"]


def fig_transforms() -> None:
    """The same heavy-tailed table seriated after six transforms."""
    m, truth = heavy_table()
    fig, axs = plt.subplots(2, 3, figsize=width(1.0, 0.74))
    rows = []
    rl, cl = truth["row_labels"], truth["col_labels"]
    for ax, how in zip(axs.ravel(), TRANSFORMS):
        res = seriate.seriate(m, "barycenter", weighting=None if how == "none" else how, random_state=0)
        viz.heatmap(np.log1p(m), res.row_order, res.col_order, ax=ax, colorbar=False, labels=False,
                    highlight_exceptions=False, title="")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel("")
        ax.set_ylabel("")
        c = (datasets.block_contiguity(res.row_order, np.asarray(rl))
             + datasets.block_contiguity(res.col_order, np.asarray(cl))) / 2
        ax.set_title(f"{how}\nratio {res.crossing_ratio:.2f}, contiguity {c:.2f}", fontsize=7)
        rows.append((how, res.crossing_ratio, c))
        num(f"ch07_tr_{how}_ratio", res.crossing_ratio)
        num(f"ch07_tr_{how}_cont", c, 2)
    fig.tight_layout()
    save(fig, "ch07_transforms")
    num("ch07_tr_max", m.max())
    num("ch07_tr_median", float(np.median(m[m > 0])))


def table_transform_compare() -> None:
    """seriate.compare with weighting variants on the heavy table."""
    m, _ = heavy_table()
    specs = {how: {"method": "barycenter", "weighting": None if how == "none" else how} for how in TRANSFORMS}
    specs["ra (chi2 scores)"] = {"method": "ra"}
    df = seriate.compare(m, specs, random_state=0, n_repeats=1)
    rows = [[k, f"{df.loc[k, 'crossings']:.0f}", f"{df.loc[k, 'ratio']:.3f}", f"{df.loc[k, 'bond_energy']:.0f}",
             f"{df.loc[k, 'morans_i']:.3f}"] for k in df.index]
    save_table("ch07_transform_table", latex_table(
        rows, ["weighting", "crossings", "ratio", "bond energy", "Moran's I"], align="lrrrr"))


def fig_ca() -> None:
    """Reciprocal averaging (first CA axis) vs barycentre positions: a band and blocks."""
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.5))
    for ax, kind, key in zip(axs, ["banded", "blocks"], ["band", "blocks"]):
        mat, truth = datasets.bipartite_pattern(kind, 40, 50, k=4, noise=0.08, weights="counts",
                                                random_state=2)
        ra = seriate.seriate(mat, "ra")
        bc = seriate.seriate(mat, "barycenter", random_state=0)
        p_ra = np.argsort(ra.row_order)
        p_bc = np.argsort(bc.row_order)
        rho = spearmanr(p_ra, p_bc).statistic
        if rho < 0:
            p_bc = len(p_bc) - 1 - p_bc
            rho = -rho
        rl = np.asarray(truth["row_labels"])
        ax.scatter(p_ra, p_bc, c=[PALETTE_K[g % len(PALETTE_K)] for g in rl], s=12)
        ax.set_xlabel("position by reciprocal averaging")
        ax.set_ylabel("position by barycentre")
        ax.set_title(f"{kind}: Spearman {rho:.2f}\nratio {ra.crossing_ratio:.2f} (RA), {bc.crossing_ratio:.2f} (barycentre)",
                     fontsize=7)
        ax.set_aspect("equal")
        num(f"ch07_ca_{key}_rho", rho, 2)
        num(f"ch07_ca_{key}_ra_ratio", ra.crossing_ratio)
        num(f"ch07_ca_{key}_bc_ratio", bc.crossing_ratio)
        num(f"ch07_ca_{key}_ra_cont", datasets.block_contiguity(ra.row_order, rl), 2)
        num(f"ch07_ca_{key}_bc_cont", datasets.block_contiguity(bc.row_order, rl), 2)
    fig.tight_layout()
    save(fig, "ch07_ca")


PALETTE_K = [BLUE, VERM, GREEN, ORANGE, PURPLE, SKY]


# ---------------------------------------------------------------------------------------------
# 4. Signed tables
# ---------------------------------------------------------------------------------------------

def signed_actors(seed: int = 3):
    """24 actors in three camps, interaction scale -3..+3 (SDG style)."""
    s, truth = datasets.make_signed(n_rows=18, n_cols=18, n_blocks=3, one_mode=True, density=0.5,
                                    negative=0.5, random_state=seed, names=("goal", "goal"))
    r = s.relations[0]
    rng = np.random.default_rng(0)
    m = r.matrix.toarray()
    mag = rng.integers(1, 4, size=m.shape)
    mag = np.triu(mag) + np.triu(mag, 1).T
    m = m * mag
    s2 = Schema()
    s2.add_set("goal", labels=[f"G{i + 1}" for i in range(m.shape[0])])
    s2.add_relation("goal", "goal", m, name="interaction")
    return s2, truth


def fig_signed_onemode() -> None:
    """Redo of the old fig. 5.3: one signed one-mode table, one order on both axes (two PDFs)."""
    s, truth = signed_actors()
    m = CoCross(random_state=0).fit(s)
    W = s.relations[0].matrix
    n = W.shape[0]
    ident = np.arange(n)
    r0 = metrics.crossing_ratio(W, ident, ident, signed=True)
    r1 = m.crossing_ratios_["interaction"]
    fig, ax = plt.subplots(figsize=(2.4, 2.4))
    viz.heatmap(s, ax=ax, colorbar=False, title="")
    ax.set_xlabel("")
    ax.set_ylabel("")
    save(fig, "ch07_signed_onemode_a")
    fig, ax = plt.subplots(figsize=(2.75, 2.4))
    viz.heatmap(m, ax=ax, colorbar=True, title="")
    ax.set_xlabel("")
    ax.set_ylabel("")
    save(fig, "ch07_signed_onemode_b")
    num("ch07_sg_n", n)
    num("ch07_sg_ratio0", r0)
    num("ch07_sg_ratio1", r1)
    num("ch07_sg_neg_share", weights.negative_share(W), 2)
    lab = np.asarray(truth["labels"][list(truth["labels"])[0]])
    num("ch07_sg_cont", datasets.block_contiguity(m.orders_["goal"], lab), 2)
    num("ch07_sg_order", " ".join(s.sets["goal"].labels[i] for i in m.orders_["goal"]))


def fig_signed_bipartite() -> None:
    """A small signed two-mode table as a bipartite drawing, recorded and co-ordered."""
    s, truth = datasets.make_signed(n_rows=7, n_cols=8, n_blocks=2, density=0.6, negative=0.5, noise=0.0,
                                    random_state=4, names=("factor", "outcome"))
    r = s.relations[0]
    m = CoCross(random_state=0).fit(s)
    W = r.matrix.toarray()
    n0, n1 = W.shape
    import pandas as pd
    df = pd.DataFrame(W, index=pd.Index([f"F{i + 1}" for i in range(n0)], name="factors"),
                      columns=pd.Index([f"Y{j + 1}" for j in range(n1)], name="outcomes"))
    fig = viz.bipartite_compare(df, {"as recorded": (np.arange(n0), np.arange(n1)),
                                     "co-ordered": (m.orders_["factor"], m.orders_["outcome"])},
                                ncols=2, title="")
    fig.set_size_inches(width(1.0, 0.5))
    save(fig, "ch07_signed_bipartite")
    num("ch07_sb_c0", metrics.crossings(W, np.arange(n0), np.arange(n1), signed=True))
    num("ch07_sb_c1", metrics.crossings(W, m.orders_["factor"], m.orders_["outcome"], signed=True))
    num("ch07_sb_neg", int((W < 0).sum()))
    Wp = np.clip(W, 0, None)
    num("ch07_sb_pp0", metrics.crossings(Wp, np.arange(n0), np.arange(n1)))
    num("ch07_sb_pp1", metrics.crossings(Wp, m.orders_["factor"], m.orders_["outcome"]))
    num("ch07_sb_pos", int((W > 0).sum()))


def _qfd_variant(role: str):
    s, truth = datasets.traceability_qfd(random_state=0)
    s2 = s.copy()
    for r in s2.relations:
        if r.name == "roof":
            if role == "core":
                r.role, r.coupling = "core", 1.0
            elif role == "supplementary":
                r.role = "supplementary"
    return s2, truth


def fig_qfd() -> None:
    """The signed roof inside the QFD chain: house and roof in one characteristic order."""
    s, truth = _qfd_variant("context")
    m = CoCross(random_state=0).fit(s)
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.72), gridspec_kw={"width_ratios": [1, 1], "wspace": 1.0})
    viz.heatmap(m, relation="qfd", ax=axs[0], colorbar=False, title="", highlight_exceptions=False)
    viz.heatmap(m, relation="roof", ax=axs[1], colorbar=True, title="", highlight_exceptions=False)
    axs[0].set_title(f"house: requirement x characteristic\nratio {m.crossing_ratios_['qfd']:.2f}", fontsize=7.5)
    axs[1].set_title(f"roof: characteristic x characteristic\nsigned ratio {m.crossing_ratios_['roof']:.2f}",
                     fontsize=7.5)
    for ax in axs:
        ax.set_xlabel("")
        ax.set_ylabel("")
    save(fig, "ch07_qfd")


def table_qfd_roles() -> None:
    """Crossing ratios of the chain relations with the roof ignored, as context, as core."""
    rows = []
    for role, lab in (("supplementary", "supplementary"), ("context", "context (0.5)"), ("core", "core")):
        s, truth = _qfd_variant(role)
        m = CoCross(random_state=0).fit(s)
        r = m.crossing_ratios_
        roof = s.relation("roof").matrix.toarray()
        o = m.orders_["characteristic"]
        pos = np.argsort(o)
        # mean distance of conflicting (negative) pairs vs synergies, in positions
        neg = np.argwhere(np.triu(roof) < 0)
        posl = np.argwhere(np.triu(roof) > 0)
        dneg = float(np.mean([abs(pos[i] - pos[j]) for i, j in neg]))
        dpos = float(np.mean([abs(pos[i] - pos[j]) for i, j in posl]))
        rows.append([lab, f"{r['qfd']:.2f}", f"{r['roof']:.2f}", f"{r['allocation']:.2f}",
                     f"{r['realisation']:.2f}", f"{dpos:.1f}", f"{dneg:.1f}"])
        k = role[:4]
        num(f"ch07_qfd_{k}_qfd", r["qfd"])
        num(f"ch07_qfd_{k}_roof", r["roof"])
        num(f"ch07_qfd_{k}_dneg", dneg, 2)
        num(f"ch07_qfd_{k}_dpos", dpos, 2)
    save_table("ch07_qfd_roles", latex_table(
        rows, ["roof as", "house", "roof", "allocation", "realisation", "gap $+$", "gap $-$"],
        align="lrrrrrr"))
    s, _ = _qfd_variant("context")
    roof = s.relation("roof").matrix.toarray()
    num("ch07_qfd_nneg", int((np.triu(roof) < 0).sum()))
    num("ch07_qfd_npos", int((np.triu(roof) > 0).sum()))
    num("ch07_qfd_nchar", roof.shape[0])


# ---------------------------------------------------------------------------------------------
# 5. Ordinal and missing values
# ---------------------------------------------------------------------------------------------

def likert(seed: int = 0, n=40, m=16):
    """Respondents x items on a 1..5 scale with two latent groups of respondents and items."""
    rng = np.random.default_rng(seed)
    t = np.linspace(-1.5, 1.5, n)
    u = np.linspace(-1.5, 1.5, m)
    lat = -np.abs(t[:, None] - u[None, :]) * 1.6 + 1.2
    val = np.clip(np.round(3 + lat + rng.normal(0, 0.7, (n, m))), 1, 5)
    pr, pc = rng.permutation(n), rng.permutation(m)
    truth_r = np.argsort(pr)
    return val[np.ix_(pr, pc)], truth_r, np.argsort(pc)


def fig_missing() -> None:
    """Agreement with the complete-data order when answers go missing: two treatments."""
    val, tr, tc = likert()
    shares = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    full = weights.to_signed(val, center="row")
    ref = seriate.seriate(full, "barycenter", random_state=0).row_order
    res = {"zero": [], "neutral": [], "rank": []}
    reps = 5
    for p in shares:
        acc = {k: [] for k in res}
        for rep in range(reps):
            rng = np.random.default_rng(100 + rep)
            miss = rng.random(val.shape) < p
            a = np.where(miss, 0.0, val)
            sz = weights.to_signed(a, center="row")
            b = np.where(miss, np.nan, val)
            sn = np.where(miss, 0.0, b - np.nanmean(b, axis=1, keepdims=True))
            rk = np.asarray(weights.transform_matrix(np.where(miss, 0.0, val), "rank"))
            for key, mat in (("zero", sz), ("neutral", sn), ("rank", rk)):
                o = seriate.seriate(mat, "barycenter", random_state=0).row_order
                acc[key].append(1 - metrics.kendall_distance(o, ref, undirected=True))
        for k in res:
            res[k].append(float(np.mean(acc[k])))
    fig = plt.figure(figsize=width(1.0, 0.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 2.1], wspace=0.6)
    ax0 = fig.add_subplot(gs[0, 0])
    rng = np.random.default_rng(100)
    miss = rng.random(val.shape) < 0.3
    b = np.where(miss, np.nan, val)
    sn = np.where(miss, 0.0, b - np.nanmean(b, axis=1, keepdims=True))
    res_o = seriate.seriate(sn, "barycenter", random_state=0)
    viz.heatmap(b, res_o.row_order, res_o.col_order, ax=ax0, colorbar=False, labels=False,
                highlight_exceptions=False, title="")
    ax0.set_xticks([])
    ax0.set_yticks([])
    ax0.set_xlabel("items", fontsize=7)
    ax0.set_ylabel("respondents", fontsize=7)
    ax = fig.add_subplot(gs[0, 1])
    ax.plot(shares, res["neutral"], "o-", color=BLUE, label="missing = neutral\n(centred on observed)", ms=4)
    ax.plot(shares, res["zero"], "s-", color=VERM, label="missing = 0 (centred on all)", ms=4)
    ax.set_xlabel("share of missing answers")
    ax.set_ylabel("agreement with the\ncomplete-data order")
    ax.set_ylim(0.5, 1.01)
    ax.legend(frameon=False, loc="lower left", fontsize=6.5)
    save(fig, "ch07_missing")
    for k in ("zero", "neutral"):
        num(f"ch07_miss_{k}_30", res[k][3], 2)
        num(f"ch07_miss_{k}_50", res[k][5], 2)
    num("ch07_miss_n", val.shape[0])
    num("ch07_miss_m", val.shape[1])
    num("ch07_miss_reps", reps)


def num_ordinal() -> None:
    """Ordinal answers: raw values, rank transform and a threshold, against the latent order."""
    val, tr, tc = likert()
    for how in ("none", "rank", "binary"):
        thr = 3.5 if how == "binary" else None
        mat = val if how == "none" else np.asarray(weights.transform_matrix(val, how, threshold=thr))
        o = seriate.seriate(mat, "barycenter", random_state=0).row_order
        num(f"ch07_ord_{how}", 1 - metrics.kendall_distance(o, tr, undirected=True), 2)
    sg = weights.to_signed(val, center="row")
    o = seriate.seriate(sg, "barycenter", random_state=0).row_order
    num("ch07_ord_signed", 1 - metrics.kendall_distance(o, tr, undirected=True), 2)


# ---------------------------------------------------------------------------------------------
# 6. Element weights: volumes in tool assignment
# ---------------------------------------------------------------------------------------------

_TA: dict = {}


def _tool_models():
    if _TA:
        return _TA
    s, truth = datasets.tool_assignment(random_state=0)
    _TA["schema"], _TA["truth"] = s, truth
    _TA["w"] = CoCross(random_state=0).fit(s)
    _TA["u"] = CoCross(random_state=0, element_weights=False).fit(s)
    return _TA


def fig_elements() -> None:
    """Volumes as element weights: change of per-product crossings and the trade-off curve."""
    d = _tool_models()
    s = d["schema"]
    vol = np.asarray(s.sets["product"].weights, float)
    vn = vol / vol.mean()
    W = s.relation("uses").matrix
    rc = {}
    for key in ("u", "w"):
        m = d[key]
        rc[key], _ = metrics.per_element_crossings(W, m.orders_["product"], m.orders_["tool"], weighted=False)
    fig, axs = plt.subplots(1, 2, figsize=width(1.0, 0.46))
    delta = rc["w"] - rc["u"]
    axs[0].scatter(vol, delta, s=10, color=[BLUE if x < 0 else VERM for x in delta])
    axs[0].axhline(0, color=GRAY, lw=0.6)
    axs[0].set_xscale("log")
    from matplotlib.ticker import NullFormatter
    axs[0].xaxis.set_minor_formatter(NullFormatter())
    axs[0].set_xlabel("product volume (log scale)")
    axs[0].set_ylabel("change of the product's crossings\n(weighted minus unweighted fit)")
    plain, volw = [], []
    powers = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]
    for power in powers:
        if power == 0:
            m = d["u"]
        else:
            sw = weights.apply_element_weights(s, sets=["product"], power=power, normalize=True)
            m = CoCross(random_state=0, element_weights=False).fit(sw)
        po, to = m.orders_["product"], m.orders_["tool"]
        plain.append(metrics.crossing_ratio(W, po, to))
        volw.append(metrics.crossing_ratio(W, po, to, row_weights=vn))
    axs[1].plot(plain, volw, "o-", color=BLUE, ms=4)
    for p_, x_, y_ in zip(powers, plain, volw):
        axs[1].annotate(f"{p_:g}", (x_, y_), textcoords="offset points", xytext=(4, 3), fontsize=6.5)
    axs[1].set_xlabel("plain crossing ratio")
    axs[1].set_ylabel("volume-weighted crossing ratio")
    fig.tight_layout()
    save(fig, "ch07_elements")
    heavy = vol >= np.quantile(vol, 0.8)
    light = vol <= np.quantile(vol, 0.2)
    num("ch07_el_heavy_delta", float(delta[heavy].mean()), 0)
    num("ch07_el_light_delta", float(delta[light].mean()), 0)
    num("ch07_el_heavy_better", int((delta[heavy] < 0).sum()))
    num("ch07_el_nheavy", int(heavy.sum()))
    num("ch07_el_nprod", len(vol))
    num("ch07_el_ntool", s.sets["tool"].n)
    num("ch07_el_volmax", vol.max())
    num("ch07_el_volmin", vol.min())


def table_element_power() -> None:
    """Power of the volume weights: plain vs volume-weighted crossings of the product--tool table."""
    d = _tool_models()
    s = d["schema"]
    W = s.relation("uses").matrix
    vol = np.asarray(s.sets["product"].weights, float)
    vn = vol / vol.mean()
    rows = []
    for power in (0.0, 0.5, 1.0, 2.0):
        if power == 0:
            m = CoCross(random_state=0, element_weights=False).fit(s)
        else:
            sw = weights.apply_element_weights(s, sets=["product"], power=power, normalize=True)
            m = CoCross(random_state=0, element_weights=False).fit(sw)
        po, to = m.orders_["product"], m.orders_["tool"]
        plain = metrics.crossing_ratio(W, po, to)
        volw = metrics.crossing_ratio(W, po, to, row_weights=vn)
        top = np.argsort(-vol)[: len(vol) // 5]
        rc, _ = metrics.per_element_crossings(W, po, to, weighted=False)
        rows.append([f"{power:g}", f"{plain:.3f}", f"{volw:.3f}", f"{rc[top].sum():.0f}"])
        num(f"ch07_pow_{int(power * 10)}_plain", plain)
        num(f"ch07_pow_{int(power * 10)}_vol", volw)
    save_table("ch07_element_table", latex_table(
        rows, ["power", "plain ratio", "volume-weighted ratio", "crossings, top 20\\%"], align="rrrr"))


# ---------------------------------------------------------------------------------------------
# 7. Uncertain weights
# ---------------------------------------------------------------------------------------------

def uncertain_schema():
    s, truth = datasets.make_star(n_centre=24, leaf_sizes=(30, 16), n_blocks=3, density=0.55, noise=0.08,
                                  weights="counts", random_state=5, names=("unit", "indicator", "resource"))
    return s, truth


def fig_intervals() -> None:
    """Rank intervals of the centre set from 60 perturbed co-orderings."""
    s, truth = uncertain_schema()
    df = rank.rank_intervals(s, "unit", n_boot=60, scale=0.3, random_state=0, n_init=2)
    fig = viz.rank_intervals(df, labels=[str(x).replace("unit_", "U") for x in df["label"]], title="",
                             figsize=width(1.0, 0.66))
    fig.axes[0].set_title("", loc="left")
    if fig._suptitle is not None:
        fig._suptitle.set_text("")
    save(fig, "ch07_intervals")
    num("ch07_int_n", len(df))
    num("ch07_int_boot", 60)
    num("ch07_int_mean_width", float(df["width"].mean()), 2)
    num("ch07_int_max_width", float(df["width"].max()))
    num("ch07_int_zero", int((df["width"] == 0).sum()))


def fig_stability() -> None:
    """Stability of the orders against the noise level, for four kinds of uncertainty."""
    s, truth = uncertain_schema()
    scales = [0.1, 0.2, 0.4, 0.8]
    res = {}
    n = 16
    for how in ("lognormal", "interval", "fuzzy"):
        res[how] = []
        for sc in scales:
            ss = weights.sample_weights(s, n=n, scale=sc, how=how, rng=1)
            ords = [CoCross(random_state=0, n_init=2).fit(x).orders_["unit"] for x in ss]
            res[how].append(metrics.stability(ords, undirected=True))
    ss = weights.sample_weights(s, n=n, how="bootstrap", rng=1)
    ords = [CoCross(random_state=0, n_init=2).fit(x).orders_["unit"] for x in ss]
    boot = metrics.stability(ords, undirected=True)
    fig, ax = plt.subplots(figsize=width(0.75, 0.62))
    for how, col, mk in (("lognormal", BLUE, "o"), ("interval", ORANGE, "s"), ("fuzzy", GREEN, "^")):
        ax.plot(scales, res[how], marker=mk, color=col, label=how, ms=4)
    ax.axhline(boot, color=VERM, ls="--", lw=0.9, label="bootstrap of links")
    ax.set_xlabel("noise level (scale)")
    ax.set_ylabel("stability of the unit order")
    ax.set_ylim(0.5, 1.01)
    ax.legend(frameon=False, loc="lower left")
    save(fig, "ch07_stability")
    for how in res:
        num(f"ch07_stab_{how}_01", res[how][0], 2)
        num(f"ch07_stab_{how}_08", res[how][-1], 2)
    num("ch07_stab_boot", boot, 2)
    num("ch07_stab_n", n)


def num_alpha_cut() -> None:
    """Alpha cut of a triangular fuzzy number (1, 2, 4)."""
    lo, hi = weights.alpha_cut(np.array([1.0]), np.array([2.0]), np.array([4.0]), 0.5)
    num("ch07_alpha_lo", float(lo[0]), 2)
    num("ch07_alpha_hi", float(hi[0]), 2)
