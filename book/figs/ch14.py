"""Figures, tables and numbers of chapter 14, Case studies.

Seven cases, each computed with ``cocross`` only: tool assignment, V-model traceability with a
house of quality, a university ranking, a product knowledge graph read from RDF, Les Miserables,
a signed interaction table in the style of the SDG interactions, and supplier-part tables over
time.
"""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from _common import (BLUE, GRAY, GREEN, ORANGE, PURPLE, VERM, latex_table, num, plt,
                     save_table)
from _common import save as _save

from cocross import CoCross, Schema, cells, datasets, mcdm, metrics, rank, refine, seriate, viz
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


def _tx(text: str) -> str:
    """Escape underscores of labels quoted in the text."""
    return str(text).replace("_", "\\_")


def _dense(m):
    return m.toarray() if hasattr(m, "toarray") else np.asarray(m, float)


def _short(s: Schema, names: dict | None = None) -> Schema:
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


# =================================================================== 1. tool assignment

def _tools():
    s, truth = datasets.tool_assignment(random_state=0)
    m = CoCross(random_state=0).fit(s)
    return s, truth, m


def fig_tools_mosaic() -> None:
    s, truth, m = _tools()
    c = cells.segment(m, on="product", capacity=truth["magazine"], capacity_relation="uses")
    fig = viz.mosaic(m, figsize=(4.98, 2.37))
    save(fig, "ch14_tools_mosaic")
    num("ch14_tools_np", s.sets["product"].n)
    num("ch14_tools_nt", s.sets["tool"].n)
    num("ch14_tools_nm", s.sets["machine"].n)
    num("ch14_tools_magazine", truth["magazine"])
    num("ch14_tools_families", truth["params"]["n_families"])
    num("ch14_tools_links", int((_dense(s.relations[0].matrix) > 0).sum()))
    num("ch14_tools_ratio_uses", m.crossing_ratios_["uses"])
    num("ch14_tools_ratio_fits", m.crossing_ratios_["fits"])
    num("ch14_tools_coupling", s.relations[1].coupling)
    num("ch14_tools_cells", c.n_cells)
    U = _dense(s.relations[0].matrix)
    loads = [int((U[c.members(k)].sum(0) > 0).sum()) for k in range(c.n_cells)]
    num("ch14_tools_maxload", max(loads))
    num("ch14_tools_minload", min(loads))
    num("ch14_tools_totalload", sum(loads))
    num("ch14_tools_common", int((U.sum(0) >= 0.5 * U.shape[0]).sum()))


def fig_tools_cells() -> None:
    s, truth, m = _tools()
    c = cells.segment(m, on="product", capacity=truth["magazine"], capacity_relation="uses")
    fig = viz.heatmap(m, relation="uses", cells=c, figsize=(4.98, 2.69))
    save(fig, "ch14_tools_cells")


def fig_tools_pareto() -> None:
    s, truth, m = _tools()
    pf = cells.pareto_front(m, on="product", capacity_relation="uses", max_cells=20)
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 1.98))
    p = pf[pf["pareto"]]
    axes[0].step(pf["n_cells"], pf["min_capacity"], where="post", color=GRAY, lw=0.8)
    axes[0].plot(p["n_cells"], p["min_capacity"], "o", color=BLUE, ms=4, label="Pareto optimal")
    axes[0].plot(pf.loc[~pf["pareto"], "n_cells"], pf.loc[~pf["pareto"], "min_capacity"], "o",
                 mfc="white", color=GRAY, ms=4, label="dominated")
    mag = truth["magazine"]
    axes[0].axhline(mag, color=VERM, lw=0.8, ls="--")
    axes[0].text(19.5, mag + 2, f"magazine {mag}", color=VERM, ha="right", fontsize=7)
    axes[0].set_xlabel("number of product groups")
    axes[0].set_ylabel("smallest feasible magazine")
    axes[0].legend(frameon=False, fontsize=7)
    axes[1].plot(pf["n_cells"], pf["extra_load"], "o-", color=ORANGE, ms=3)
    axes[1].set_xlabel("number of product groups")
    axes[1].set_ylabel("tools loaded more than once")
    for ax in axes:
        ax.set_xticks(range(0, 21, 4))
    fig.tight_layout()
    save(fig, "ch14_tools_pareto")
    feas = pf[pf["min_capacity"] <= mag]
    k = int(feas["n_cells"].min())
    num("ch14_tools_pareto_k", k)
    num("ch14_tools_pareto_extra", int(feas.loc[feas["n_cells"] == k, "extra_load"].iloc[0]))
    num("ch14_tools_cap1", int(pf.loc[pf["n_cells"] == 2, "min_capacity"].iloc[0]))
    rows = [[int(r.n_cells), int(r.min_capacity), int(r.total_load), int(r.extra_load),
             "yes" if r.pareto else "no"] for r in pf.head(10).itertuples()]
    save_table("ch14_tools_pareto_table", latex_table(
        rows, ["groups", "smallest magazine", "tools loaded", "duplicated", "Pareto"]))


def _tool_orders(s, truth, m):
    rng = np.random.default_rng(0)
    coh = cells.cohesive_order(m, on="product", objective="modularity", random_state=0)
    return {
        "recorded": np.arange(s.sets["product"].n),
        "random (mean of 20)": [rng.permutation(s.sets["product"].n) for _ in range(20)],
        "planted families": np.asarray(truth["orders"]["product"]),
        "co-ordered": m.orders_["product"],
        "cell-preserving": coh.orders_["product"],
    }


def fig_tools_switches() -> None:
    s, truth, m = _tools()
    U = _dense(s.relations[0].matrix)
    orders = _tool_orders(s, truth, m)
    caps = [30, 40, 50, 60]
    res = {}
    for name, o in orders.items():
        vals = []
        for cap in caps:
            if isinstance(o, list):
                vals.append(np.mean([cells.tool_switches(U[oo], capacity=cap)["switches"]
                                     for oo in o]))
            else:
                vals.append(cells.tool_switches(U[o], capacity=cap)["switches"])
        res[name] = vals
    fig, ax = plt.subplots(figsize=(4.4, 2.6))
    cols = [GRAY, "#BBBBBB", GREEN, BLUE, PURPLE]
    for (name, vals), col, mk in zip(res.items(), cols, "osD^v"):
        ax.plot(caps, vals, marker=mk, color=col, ms=4, lw=1, label=name)
    ax.set_xlabel("magazine capacity (tools)")
    ax.set_ylabel("tool switches (KTNS)")
    ax.set_xticks(caps)
    ax.legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    save(fig, "ch14_tools_switches")
    rows = []
    for name, o in orders.items():
        r = [name]
        for cap in (30, 40):
            v = res[name][caps.index(cap)]
            r.append(f"{v:.0f}")
        if isinstance(o, list):
            br = np.mean([cells.tool_switches(U[oo], capacity=40)["breaks"] for oo in o])
        else:
            br = cells.tool_switches(U[o], capacity=40)["breaks"]
        r.append(f"{br:.0f}")
        rows.append(r)
    save_table("ch14_tools_switch_table", latex_table(
        rows, ["product sequence", "switches, 30", "switches, 40", "tool runs broken"]))
    for key, name in [("rec", "recorded"), ("rand", "random (mean of 20)"),
                      ("plant", "planted families"), ("co", "co-ordered"),
                      ("coh", "cell-preserving")]:
        num(f"ch14_sw40_{key}", res[name][1], digits=0)
        num(f"ch14_sw30_{key}", res[name][0], digits=0)
    num("ch14_sw_lower40", s.sets["tool"].n - 40)


def table_tools_seeds() -> None:
    rows = []
    vals = []
    for seed in range(5):
        s, truth = datasets.tool_assignment(random_state=seed)
        m = CoCross(random_state=0).fit(s)
        U = _dense(s.relations[0].matrix)
        c = cells.segment(m, on="product", capacity=truth["magazine"], capacity_relation="uses")
        lab = np.asarray(truth["labels"]["product"])
        cont = datasets.block_contiguity(m.orders_["product"], lab)
        sw = cells.tool_switches(U[m.orders_["product"]], capacity=truth["magazine"])["switches"]
        sw0 = cells.tool_switches(U, capacity=truth["magazine"])["switches"]
        coh = cells.cohesive_order(m, on="product", objective="modularity", random_state=0)
        cont2 = datasets.block_contiguity(coh.orders_["product"], lab)
        rows.append([seed, c.n_cells, sw0, sw, f"{cont:.2f}", f"{cont2:.2f}",
                     f"{m.crossing_ratios_['uses']:.2f}", f"{coh.crossing_ratios_['uses']:.2f}"])
        vals.append((sw0, sw, cont, cont2))
    save_table("ch14_tools_seeds", latex_table(
        rows, ["seed", "groups", "sw. recorded", "sw. co-ordered", "contig.", "contig. cells",
               "ratio", "ratio cells"]))
    v = np.array(vals, float)
    num("ch14_tools_seed_saving", float(np.mean(1 - v[:, 1] / v[:, 0]) * 100), digits=0)
    num("ch14_tools_seed_cont", float(np.mean(v[:, 2])))
    num("ch14_tools_seed_cont_coh", float(np.mean(v[:, 3])))
    ng = [r[1] for r in rows]
    num("ch14_tools_seed_gmin", min(ng))
    num("ch14_tools_seed_gmax", max(ng))
    num("ch14_tools_seed_atbound", int(sum(1 for r in rows if r[3] == s.sets["tool"].n
                                           - truth["magazine"])))


# =================================================================== 2. traceability

def _trace():
    s, truth = datasets.traceability_qfd(random_state=0)
    s = _short(s)
    m = CoCross(method="median", random_state=0).fit(s)
    return s, truth, m


def fig_trace_block() -> None:
    s, truth, m = _trace()
    c = cells.joint_segment(m, on="component", n_cells=4)
    ss = _short(s, {"requirement": "req", "characteristic": "char", "function": "func",
                    "component": "comp", "test": "test"})
    mm = CoCross(method="median", random_state=0).fit(ss)
    fig = viz.block_matrix(mm, figsize=(4.98, 4.98))
    save(fig, "ch14_trace_block")
    for r, v in m.crossing_ratios_.items():
        num(f"ch14_trace_ratio_{r}", v)
    for k in ["requirement", "characteristic", "function", "component", "test"]:
        num(f"ch14_trace_n_{k}", s.sets[k].n)
    num("ch14_trace_untested", truth["untested_requirements"][0])
    num("ch14_trace_untested_comp", truth["untested_components"][0])
    num("ch14_trace_orphan", truth["orphan_tests"][0])
    num("ch14_trace_cells", c.n_cells)


def fig_trace_chain() -> None:
    s, truth, m = _trace()
    c = cells.joint_segment(m, on="component", n_cells=4)
    fig = viz.chain(m, path=["requirement", "characteristic"], cells=None)
    plt.close(fig)
    fig = viz.multipartite(m, layers=["requirement", "function", "component", "test"],
                           cells={"component": c.labels["component"]}, figsize=(4.98, 3.8))
    save(fig, "ch14_trace_layers")
    names = s.sets["component"].labels
    cl = np.asarray(c.labels["component"])
    order = m.orders_["component"]
    groups = []
    for k in range(c.n_cells):
        groups.append(", ".join(names[i] for i in order if cl[i] == k))
    num("ch14_trace_cell_list", "; ".join(groups))


def fig_trace_gaps() -> None:
    s, truth, m = _trace()
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.69))
    r_alloc = "allocation"
    viz.heatmap(m, relation=r_alloc, ax=axes[0], colorbar=False, title="(a) allocation")
    viz.heatmap(m, relation="verification", ax=axes[1], colorbar=False,
                title="(b) verification")
    fig.tight_layout()
    save(fig, "ch14_trace_gaps")
    A = _dense(next(r for r in s.relations if r.name == "allocation").matrix)
    R = _dense(next(r for r in s.relations if r.name == "realisation").matrix)
    V = _dense(next(r for r in s.relations if r.name == "verification").matrix)
    kl = s.sets["component"].labels
    k15 = kl.index("K15")
    num("ch14_trace_k15_tests", int(V[k15].sum()))
    t15 = s.sets["test"].labels.index("T15")
    comps = [kl[i] for i in np.flatnonzero(V[:, t15])]
    num("ch14_trace_t15_comps", ", ".join(comps) if comps else "none")
    num("ch14_trace_t15_comp_functions", int(sum(R[:, kl.index(c)].sum() for c in comps)))
    r11 = s.sets["requirement"].labels.index("R11")
    fl = s.sets["function"].labels
    f_r11 = [fl[j] for j in np.flatnonzero(A[r11])]
    num("ch14_trace_r11_functions", ", ".join(f_r11))
    c_r11 = sorted({kl[i] for j in np.flatnonzero(A[r11]) for i in np.flatnonzero(R[j])})
    num("ch14_trace_r11_components", ", ".join(c_r11))
    reach = (A @ R @ V) > 0
    lab = s.sets["requirement"].labels
    no_test = [lab[i] for i in range(len(lab)) if not reach[i].any()]
    num("ch14_trace_found_untested", ", ".join(no_test) if no_test else "none")
    tl = s.sets["test"].labels
    orphan = [tl[j] for j in range(len(tl)) if V[:, j].sum() == 0 or
              all(R[:, i].sum() == 0 for i in np.flatnonzero(V[:, j]))]
    num("ch14_trace_found_orphan", ", ".join(orphan) if orphan else "none")


def fig_trace_dsm() -> None:
    s, truth, m = _trace()
    coh = cells.cohesive_order(m, on="component", objective="modularity", random_state=0)
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.61))
    viz.heatmap(m, relation="interfaces", ax=axes[0], colorbar=False,
                title="(a) co-ordered")
    viz.heatmap(coh, relation="interfaces", cells=coh.cells_["component"], ax=axes[1],
                colorbar=False, title="(b) cell-preserving, modularity")
    fig.tight_layout()
    save(fig, "ch14_trace_dsm")
    num("ch14_trace_dsm_ratio_co", m.crossing_ratios_["interfaces"])
    num("ch14_trace_dsm_ratio_coh", coh.crossing_ratios_["interfaces"])
    num("ch14_trace_dsm_cells", coh.cells_["component"].n_cells)
    bus = coh.buses_.get("component", np.array([], int))
    num("ch14_trace_bus", ", ".join(s.sets["component"].labels[i] for i in bus) or "none")


def fig_trace_qfd() -> None:
    s, truth, m = _trace()
    Q = _dense(next(r for r in s.relations if r.name == "qfd").matrix)
    imp = np.asarray(s.sets["requirement"].weights, float)
    prop = mcdm.qfd_propagate(imp, [Q])
    tech = prop[-1] if len(prop) > 1 else prop[0]
    order = m.orders_["characteristic"]
    lab = s.sets["characteristic"].labels
    fig, ax = plt.subplots(figsize=(4.6, 2.3))
    ax.bar(range(len(order)), tech[order] / tech.max(), color=BLUE)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([lab[i] for i in order], fontsize=7)
    ax.set_ylabel("technical importance\n(largest = 1)")
    ax.set_xlabel("characteristic, in the co-ordered order")
    fig.tight_layout()
    save(fig, "ch14_trace_qfd")
    top3 = np.argsort(-tech)[:3]
    num("ch14_trace_qfd_top", lab[top3[0]])
    num("ch14_trace_qfd_2", lab[top3[1]])
    num("ch14_trace_qfd_3", lab[top3[2]])
    full = datasets.traceability_qfd(random_state=0)[0].sets["characteristic"].labels
    names = {x.split()[0]: " ".join(x.split()[1:]).lower() for x in full}
    for k, i in zip(("top", "2", "3"), top3):
        num(f"ch14_trace_qfd_{k}_name", names[lab[i]])
    num("ch14_trace_qfd_2_val", float(tech[top3[1]] / tech.max()))


def table_trace_alone() -> None:
    """The price of one order per set: every relation ordered alone against the co-ordering."""
    import itertools
    s, truth, m = _trace()
    alone, orders_from = {}, {k: {} for k in s.sets}
    for r in s.relations:
        sc = Schema()
        for k in dict.fromkeys([r.source, r.target]):
            sc.add_set(k, labels=s.sets[k].labels, weights=s.sets[k].weights)
        sc.add_relation(r.source, r.target, r.matrix, name=r.name, signed=r.signed)
        mm = CoCross(method="median", random_state=0).fit(sc)
        alone[r.name] = mm.crossing_ratios_[r.name]
        for k in dict.fromkeys([r.source, r.target]):
            orders_from[k][r.name] = mm.orders_[k]
    rows = [[r.name, r.role, f"{alone[r.name]:.3f}", f"{m.crossing_ratios_[r.name]:.3f}"]
            for r in s.relations]
    save_table("ch14_trace_alone", latex_table(
        rows, ["relation", "role", "ratio alone", "ratio co-ordered"], align="llrr"))
    for r in s.relations:
        num(f"ch14_trace_alone_{r.name}", alone[r.name])
    rng = np.random.default_rng(0)

    def folded(a, b):
        x = rank.kendall_tau_distance(a, b, normalized=True)
        return min(x, 1 - x)

    comp = orders_from["component"]
    d = [folded(comp[a], comp[b]) for a, b in itertools.combinations(comp, 2)]
    num("ch14_trace_alone_comp_dmin", min(d))
    num("ch14_trace_alone_comp_dmax", max(d))
    n = s.sets["component"].n
    rnd = np.mean([folded(rng.permutation(n), rng.permutation(n)) for _ in range(2000)])
    num("ch14_trace_alone_rand_d", float(rnd))
    num("ch14_trace_alone_req_d", folded(*orders_from["requirement"].values()))


def table_trace_eval() -> None:
    """Cells of the components against the planted subsystems, and stability."""
    from sklearn.metrics import adjusted_rand_score as ari
    s, truth, m = _trace()
    lab = np.asarray(truth["labels"]["component"])

    def cl(c):
        return np.asarray(c.labels["component"])

    rows = []
    joint = cells.joint_segment(m, on="component", n_cells=4)
    rows.append(["joint, all relations", joint.n_cells, ari(lab, cl(joint))])
    num("ch14_trace_ari_joint", ari(lab, cl(joint)))
    for rel, name in [("realisation", "realisation alone"), ("verification", "verification alone"),
                      ("interfaces", "interfaces alone")]:
        c = cells.segment(m, on="component", relation=rel, n_cells=4)
        rows.append([name, c.n_cells, ari(lab, cl(c))])
        num(f"ch14_trace_ari_{rel}", ari(lab, cl(c)))
    coh = cells.cohesive_order(m, on="component", objective="modularity", random_state=0)
    cc = coh.cells_["component"]
    rows.append(["cell-preserving order, modularity", cc.n_cells, ari(lab, cl(cc))])
    num("ch14_trace_ari_coh", ari(lab, cl(cc)))
    num("ch14_trace_coh_cells", cc.n_cells)
    save_table("ch14_trace_ari", latex_table(
        [[r[0], r[1], f"{r[2]:.2f}"] for r in rows], ["component cells", "cells", "ARI"]))
    # the planted bus
    comps = s.sets["component"].labels
    inter = _dense(next(r for r in s.relations if r.name == "interfaces").matrix)
    h = comps.index("K12")  # the wiring harness, planted as a bus
    nb = np.flatnonzero(inter[h] != 0)
    deg = (inter != 0).sum(1)
    num("ch14_trace_harness_deg", int(len(nb)))
    num("ch14_trace_harness_rank", int((deg > deg[h]).sum()) + 1)
    num("ch14_trace_harness_subsystems", int(len(set(lab[nb]))))
    num("ch14_trace_harness_cells", int(len(set(cl(cc)[nb]))))
    # stability over presentation orders of the data
    rr, aa = [], []
    for seed in range(5):
        s2, t2 = datasets.traceability_qfd(random_state=seed)
        m2 = CoCross(method="median", random_state=0).fit(s2)
        c2 = cells.joint_segment(m2, on="component", n_cells=4)
        rr.append(m2.crossing_ratios_["realisation"])
        aa.append(ari(np.asarray(t2["labels"]["component"]), np.asarray(c2.labels["component"])))
    num("ch14_trace_seed_real_min", min(rr))
    num("ch14_trace_seed_real_max", max(rr))
    num("ch14_trace_seed_ari_min", min(aa))
    num("ch14_trace_seed_ari_max", max(aa))


# =================================================================== 3. university ranking

def _uni():
    s, truth = datasets.university_ranking(random_state=0)
    m = CoCross(random_state=0).fit(s)
    return s, truth, m


def fig_rank_heat() -> None:
    s, truth, m = _uni()
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 3.48), gridspec_kw={"width_ratios": [9, 5]})
    viz.heatmap(m, relation="performance", ax=axes[0], colorbar=False, title="(a) performance")
    viz.heatmap(m, relation="profile", ax=axes[1], colorbar=False,
                title="(b) publication profile (context)")
    fig.tight_layout()
    save(fig, "ch14_rank_heat")
    num("ch14_rank_n", s.sets["university"].n)
    num("ch14_rank_k", s.sets["indicator"].n)
    num("ch14_rank_periods", len(truth["schemas"]))
    num("ch14_rank_ratio", m.crossing_ratios_["performance"])
    num("ch14_rank_ratio_profile", m.crossing_ratios_["profile"])
    o = m.orders_["university"]
    pos = np.empty(len(o))
    pos[o] = np.arange(len(o))
    P = _dense(s.relations[0].matrix)
    from scipy.stats import spearmanr
    ind = list(s.sets["indicator"].labels)
    rho = {k: spearmanr(pos, P[:, ind.index(k)]).correlation for k in ind}
    num("ch14_rank_rho_P", rho["P"])
    num("ch14_rank_rho_OA", rho["PP_OA"])
    num("ch14_rank_rho_ind", rho["PP_industry"])
    num("ch14_rank_rho_top10", rho["PP_top10"])
    prof = np.asarray(truth["profiles"])
    num("ch14_rank_profiles", ", ".join(sorted(set(prof.tolist()))) if prof.dtype.kind in "US"
        else len(set(prof.tolist())))


def fig_rank_conflict() -> None:
    s, truth, m = _uni()
    perf = pd.DataFrame(_dense(s.relations[0].matrix), columns=s.sets["indicator"].labels)
    cm = mcdm.conflict_matrix(perf, normalized=True)
    fig = viz.conflict_map(cm, figsize=(4.4, 4.0))
    save(fig, "ch14_rank_conflict")
    v = cm.to_numpy().copy()
    np.fill_diagonal(v, -1)
    i, j = np.unravel_index(np.argmax(v), v.shape)
    num("ch14_rank_max_pair", _tx(f"{cm.index[i]} and {cm.columns[j]}"))
    num("ch14_rank_max_conflict", float(v[i, j]) * 100, digits=0)
    v[v < 0] = 9
    i, j = np.unravel_index(np.argmin(v), v.shape)
    num("ch14_rank_min_pair", _tx(f"{cm.index[i]} and {cm.columns[j]}"))
    num("ch14_rank_min_conflict", float(v[i, j]) * 100, digits=0)
    num("ch14_rank_cindex", mcdm.conflict_index(perf))
    ax_order, cost = mcdm.axis_order(cm)
    num("ch14_rank_axis_order", _tx(", ".join(cm.index[k] for k in ax_order)))


def fig_rank_stakeholders() -> None:
    s, truth, m = _uni()
    perf = _dense(s.relations[0].matrix)
    W = np.asarray(truth["stakeholder_weights"], float)
    names = list(s.sets["stakeholder"].labels)
    lab = s.sets["university"].labels
    orders = [np.argsort(-(perf @ w), kind="stable") for w in W]
    D = np.array([[rank.kendall_tau_distance(a, b, normalized=True) for b in orders]
                  for a in orders])
    mean_d = (D.sum(1)) / (len(orders) - 1)
    num("ch14_rank_most_disagree", names[int(np.argmax(mean_d))])
    num("ch14_rank_most_disagree_d", float(mean_d.max()))
    num("ch14_rank_least_disagree_d", float(mean_d.min()))
    places = np.array([np.argsort(o) + 1 for o in orders])
    mv = places.max(0) - places.min(0)
    num("ch14_rank_max_move", int(mv.max()))
    num("ch14_rank_movers30", int((mv >= 30).sum()))
    fig = viz.rank_bump(orders, labels=lab, names=names, highlight=5, figsize=(4.98, 3.7))
    save(fig, "ch14_rank_bump")
    comp = rank.compare_aggregations(orders, methods=["borda", "copeland", "median", "mc4",
                                                      "kemeny", "serialrank"])
    rows = [[k, f"{r.kemeny_cost:.0f}", f"{r.kendall_mean:.1f}", f"{r.kendall_max:.0f}",
             lab[int(r.top)], f"{r.to_kemeny:.0f}"] for k, r in comp.iterrows()]
    num("ch14_rank_kemeny_cost", comp.loc["kemeny", "kemeny_cost"])
    num("ch14_rank_borda_cost", comp.loc["borda", "kemeny_cost"])
    num("ch14_rank_median_cost", comp.loc["median", "kemeny_cost"])
    num("ch14_rank_top", lab[int(comp.loc["kemeny", "top"])])
    num("ch14_rank_pairs", len(lab) * (len(lab) - 1) // 2)
    save_table("ch14_rank_aggregation", latex_table(
        rows, ["method", "Kemeny cost", "mean Kendall", "max Kendall", "first", "to Kemeny"]))
    num("ch14_rank_best_method", comp["kemeny_cost"].idxmin())


def fig_rank_intervals() -> None:
    s, truth, m = _uni()
    path = CACHE / "ch14_uni_intervals.pkl"
    if path.exists():
        iv = pd.read_pickle(path)
    else:
        iv = rank.rank_intervals(s, "university", n_boot=40, random_state=0, n_init=2)
        iv.to_pickle(path)
    c = cells.segment(m, on="university", relation="performance", n_cells=5, objective="msr")
    lg = rank.leagues(c, m, reference=_dense(s.relations[0].matrix).mean(1))
    ce = cells.segment(m, on="university", relation="performance", n_cells=5)
    num("ch14_rank_eff_sizes", ", ".join(str(len(ce.members(k))) for k in range(ce.n_cells)))
    num("ch14_rank_msr_sizes", ", ".join(str(len(c.members(k))) for k in range(c.n_cells)))
    raw = dict(zip(lg["element"], lg["league"]))
    med = {g: np.median(iv.loc[iv["element"].isin([e for e, x in raw.items() if x == g]), "rank"])
           for g in set(raw.values())}
    renum = {g: k + 1 for k, g in enumerate(sorted(med, key=med.get))}
    league_of = {e: renum[g] for e, g in raw.items()}
    top = iv.sort_values("rank").head(30).reset_index(drop=True)
    fig = viz.rank_intervals(top, leagues=[league_of[e] for e in top["element"]],
                             figsize=(4.98, 3.7))
    save(fig, "ch14_rank_intervals")
    num("ch14_rank_iv_median", float(np.median(iv["width"])))
    num("ch14_rank_iv_top10_median", float(np.median(top["width"].head(10))))
    num("ch14_rank_leagues", c.n_cells)


def fig_rank_truth() -> None:
    """Every ranking against the latent impact that the generator planted."""
    from scipy.stats import kendalltau
    s, truth, m = _uni()
    perf = _dense(s.relations[0].matrix)
    imp = np.asarray(truth["impact"][-1])
    ind = list(s.sets["indicator"].labels)
    n = perf.shape[0]

    def place(o):
        p = np.empty(n)
        p[np.asarray(o)] = np.arange(n) + 1
        return p

    def tau(o):
        return float(kendalltau(-place(o), imp)[0])

    W = np.asarray(truth["stakeholder_weights"], float)
    names = list(s.sets["stakeholder"].labels)
    orders = [np.argsort(-(perf @ w), kind="stable") for w in W]
    rows = []
    for nm in ("PP_top10", "PP_top1", "P_top1", "P"):
        o = np.argsort(-perf[:, ind.index(nm)], kind="stable")
        rows.append(["indicator " + nm, tau(o)])
        num(f"ch14_rank_tau_{nm.replace('_', '')}", tau(o))
    for nm, o in zip(names, orders):
        rows.append(["stakeholder: " + nm, tau(o)])
    tau_st = [tau(o) for o in orders]
    num("ch14_rank_tau_st_min", min(tau_st))
    num("ch14_rank_tau_st_max", max(tau_st))
    num("ch14_rank_tau_st_best", names[int(np.argmax(tau_st))])
    num("ch14_rank_tau_st_worst", names[int(np.argmin(tau_st))])
    agg = {}
    for meth in ("borda", "kemeny", "median"):
        agg[meth] = np.asarray(rank.aggregate(orders, method=meth).order)
        rows.append([f"consensus: {meth}", tau(agg[meth])])
        num(f"ch14_rank_tau_{meth}", tau(agg[meth]))
    co = rank.oriented(m.orders_["university"], reference=perf.mean(1))
    rows.append(["co-ordered order, oriented", tau(co)])
    num("ch14_rank_tau_co", tau(co))
    save_table("ch14_rank_truth", latex_table(
        [[r[0], f"{r[1]:.2f}"] for r in rows], ["ranking", "Kendall $\\tau$ with the latent impact"]))
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.2), sharey=True)
    pk = place(agg["kemeny"])
    pt = place(np.argsort(-perf[:, ind.index("PP_top10")], kind="stable"))
    for ax, p, ttl in [(axes[0], pt, "(a) by PP_top10 alone"),
                       (axes[1], pk, "(b) Kemeny consensus of the stakeholders")]:
        ax.scatter(p, imp, s=9, color=BLUE)
        ax.set_xlabel("place (1 = first)")
        ax.set_title(ttl, fontsize=8, loc="left")
        ax.grid(alpha=0.3, lw=0.5)
    axes[0].set_ylabel("latent impact")
    fig.tight_layout()
    save(fig, "ch14_rank_truth")


def fig_rank_alluvial() -> None:
    s, truth, m = _uni()
    schemas = truth["schemas"]
    models = [CoCross(random_state=0, n_init=2).fit(sc) for sc in schemas]
    lab = schemas[0].sets["university"].labels
    perf = [_dense(next(r for r in sc.relations if r.name == "performance").matrix)
            for sc in schemas]
    orders = {}
    for t, (mm, P) in enumerate(zip(models, perf)):
        o = rank.oriented(mm.orders_["university"], reference=P.mean(1))
        orders[str(truth["periods"][t])] = o[:15]
    fig = viz.alluvial({k: [lab[i] for i in v] for k, v in orders.items()}, highlight=None,
                       figsize=(4.98, 2.37))
    save(fig, "ch14_rank_alluvial")
    full = [rank.oriented(mm.orders_["university"], reference=P.mean(1))
            for mm, P in zip(models, perf)]
    dr = temporal_drift([{"university": o} for o in full], set_name="university")
    num("ch14_rank_drift_mean", float(np.mean(dr)))


# =================================================================== 4. knowledge graph

def _kg():
    kg = datasets.product_knowledge_graph()
    m = CoCross(random_state=0).fit(kg)
    return kg, m


def fig_kg_schema() -> None:
    kg, m = _kg()
    pos = {"Product": (0.0, 1.0), "Standard": (-1.3, 0.0), "Market": (-1.3, 2.0),
           "Component": (1.5, 1.0), "Material": (3.0, 2.0), "Supplier": (3.0, 0.0)}
    fig = viz.schema_graph(m, pos=pos, figsize=(4.98, 2.9))
    save(fig, "ch14_kg_schema")
    trip = datasets.product_knowledge_graph(as_triples=True)
    num("ch14_kg_triples", len(trip[0]) if isinstance(trip, tuple) else len(trip))
    for k, es in kg.sets.items():
        num(f"ch14_kg_n_{k}", es.n)
    for r in kg.relations:
        num(f"ch14_kg_ratio_{r.name}", m.crossing_ratios_[r.name])
    num("ch14_kg_kind", kg.kind())


def fig_kg_mosaic() -> None:
    kg, m = _kg()
    fig = viz.mosaic(m, figsize=(4.98, 5.53))
    save(fig, "ch14_kg_mosaic")


def fig_kg_layers() -> None:
    kg, m = _kg()
    fig = viz.multipartite(m, layers=["Market", "Product", "Component"],
                           figsize=(4.98, 4.6))
    save(fig, "ch14_kg_layers")


def table_kg_families() -> None:
    kg, m = _kg()
    fam = kg.meta["families"]
    rows = []
    rng = np.random.default_rng(0)
    for k in kg.sets:
        lab = np.asarray(fam[k])
        keep = lab >= 0
        if keep.sum() < 2:
            continue
        o = m.orders_[k]
        o2 = o[keep[o]]
        lab2 = lab
        co = datasets.block_contiguity(o2, lab2)
        rec = datasets.block_contiguity(np.flatnonzero(keep), lab2)
        rnd = np.mean([datasets.block_contiguity(rng.permutation(np.flatnonzero(keep)), lab2)
                       for _ in range(50)])
        rows.append([k, kg.sets[k].n, int((~keep).sum()), f"{rec:.2f}", f"{rnd:.2f}", f"{co:.2f}"])
        num(f"ch14_kg_cont_{k}", co)
    save_table("ch14_kg_families", latex_table(
        rows, ["class", "elements", "shared", "file order", "random", "co-ordered"]))


def _kg_contiguity(kg, mm) -> dict:
    fam = kg.meta["families"]
    out = {}
    for k in kg.sets:
        lab = np.asarray(fam[k])
        keep = lab >= 0
        if keep.sum() < 2:
            continue
        o = mm.orders_[k]
        out[k] = datasets.block_contiguity(o[keep[o]], lab)
    return out


def fig_kg_seeds() -> None:
    """Default fits and single random starts: objective against family contiguity."""
    kg, m = _kg()
    default, single = [], []
    for seed in range(10):
        mm = CoCross(random_state=seed).fit(kg)
        c = _kg_contiguity(kg, mm)
        default.append((mm.objective_, float(np.mean(list(c.values()))), min(c.values()), c))
        m1 = CoCross(random_state=seed, n_init=1, init="random").fit(kg)
        c1 = _kg_contiguity(kg, m1)
        single.append((m1.objective_, float(np.mean(list(c1.values())))))
    fig, ax = plt.subplots(figsize=(4.4, 2.5))
    ax.scatter([d[0] for d in single], [d[1] for d in single], s=22, color=ORANGE,
               label="one random start", zorder=3)
    ax.scatter([d[0] for d in default], [d[1] for d in default], s=26, color=BLUE,
               marker="s", label="default: spectral start, eight starts", zorder=4)
    whole_pts = [d for d in default if d[2] >= 0.999]
    if whole_pts:
        ax.annotate(f"{len(whole_pts)} of {len(default)} seeds", (whole_pts[0][0], whole_pts[0][1]),
                    xytext=(8, -2), textcoords="offset points", fontsize=6.5, color=BLUE)
    for d in default:
        if d[2] < 0.999:
            ax.annotate("lowest objective,\nfamilies split", (d[0], d[1]), xytext=(2, -24),
                        textcoords="offset points", fontsize=6.5, color=BLUE)
    ax.set_xlabel("objective (sum of the crossing ratios)")
    ax.set_ylabel("mean contiguity of the families")
    ax.set_ylim(0.5, 1.05)
    ax.legend(frameon=False, fontsize=6.5, loc="lower left")
    ax.grid(alpha=0.3, lw=0.5)
    fig.tight_layout()
    save(fig, "ch14_kg_seeds")
    whole = [d for d in default if d[2] >= 0.999]
    broken = [d for d in default if d[2] < 0.999]
    num("ch14_kg_seed_whole", len(whole))
    num("ch14_kg_seed_n", len(default))
    num("ch14_kg_seed_obj_whole", float(np.median([d[0] for d in whole])))
    if broken:
        b = min(broken, key=lambda d: d[0])
        num("ch14_kg_seed_obj_broken", b[0])
        num("ch14_kg_seed_broken_comp", b[3]["Component"])
        num("ch14_kg_seed_broken_min", b[2])
    num("ch14_kg_single_obj_min", min(d[0] for d in single))
    num("ch14_kg_single_obj_max", max(d[0] for d in single))
    num("ch14_kg_single_cont_min", min(d[1] for d in single))
    num("ch14_kg_single_cont_max", max(d[1] for d in single))


def table_kg_tests() -> None:
    """Structure test of every relation alone, and crossing scores of the cross-family links."""
    from cocross import anomaly
    kg, m = _kg()
    rows = []
    for r in kg.relations:
        st = anomaly.structure_test(r, n_perm=99, random_state=0)
        eff = "--" if not np.isfinite(st.effect) else f"{st.effect:.2f}"
        rows.append([r.name, int((_dense(r.matrix) != 0).sum()),
                     f"{m.crossing_ratios_[r.name]:.3f}", f"{st.statistic:.3f}",
                     f"{st.p_value:.2f}", eff])
        num(f"ch14_kg_test_{r.name}_p", st.p_value)
        num(f"ch14_kg_test_{r.name}_stat", st.statistic)
        if np.isfinite(st.effect):
            num(f"ch14_kg_test_{r.name}_effect", st.effect)
    save_table("ch14_kg_tests", latex_table(
        rows, ["relation", "links", "ratio in the schema", "ratio alone", "$p$", "effect"]))
    fam = kg.meta["families"]
    rel = {r.name: r for r in kg.relations}
    sc = anomaly.link_scores(kg, m).reset_index(drop=True)
    cross = []
    for _, row in sc.iterrows():
        R = rel[row["relation"]]
        a = int(np.asarray(fam[R.source])[row["source"]])
        b = int(np.asarray(fam[R.target])[row["target"]])
        cross.append(a >= 0 and b >= 0 and a != b)
    sc["cross"] = cross
    k = int(sc["cross"].sum())
    num("ch14_kg_cross_links", k)
    num("ch14_kg_links_total", len(sc))
    num("ch14_kg_cross_topk", int(sc["cross"][:k].sum()))
    top = sc[sc["cross"]].head(2)
    num("ch14_kg_cross_top1", _tx(f"{top.iloc[0]['source_label']}--{top.iloc[0]['target_label']}"))
    num("ch14_kg_cross_top1_ratio", float(top.iloc[0]["ratio"]))
    num("ch14_kg_cross_top2", _tx(f"{top.iloc[1]['source_label']}--{top.iloc[1]['target_label']}"))
    num("ch14_kg_cross_top2_ratio", float(top.iloc[1]["ratio"]))
    num("ch14_kg_cross_zero", int(((sc["ratio"] < 0.05) & sc["cross"]).sum()))


# =================================================================== 5. Les Miserables

def _lesmis():
    s = datasets.les_miserables()
    m = CoCross(random_state=0).fit(s)
    return s, m


def fig_lesmis_heat() -> None:
    s, m = _lesmis()
    k = list(s.sets)[0]
    rec = s.meta.get("recorded_order", np.arange(s.sets[k].n))
    rec = np.asarray(rec[k] if isinstance(rec, dict) else rec)
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.69))
    viz.heatmap((s, {k: rec}), ax=axes[0], colorbar=False, labels=False,
                title="(a) order of first appearance")
    viz.heatmap(m, ax=axes[1], colorbar=False, labels=False, title="(b) co-ordered")
    fig.tight_layout()
    save(fig, "ch14_lesmis_heat")
    W = _dense(s.relations[0].matrix)
    num("ch14_lm_n", s.sets[k].n)
    num("ch14_lm_pairs", int((np.triu(W, 1) > 0).sum()))
    num("ch14_lm_rec", metrics.crossings(W, rec, rec))
    num("ch14_lm_co", m.crossings_[s.relations[0].name])
    num("ch14_lm_ratio", m.crossing_ratios_[s.relations[0].name])
    num("ch14_lm_ratio_rec", metrics.crossing_ratio(W, rec, rec))


def table_lesmis_methods() -> None:
    s, m = _lesmis()
    W = _dense(s.relations[0].matrix)
    path = CACHE / "ch14_lesmis_compare.pkl"
    if path.exists():
        cmp = pd.read_pickle(path)
    else:
        cmp = seriate.compare(W, methods=["identity", "degree", "spectral", "ra", "bea", "olo",
                                          "barycenter", "sifting"], n_repeats=1, random_state=0)
        cmp.to_pickle(path)
    rows = [[k, f"{r.crossings:.0f}", f"{r.ratio:.3f}", f"{r.bond_energy:.0f}",
             f"{r.morans_i:.3f}", f"{r.time_s:.2f}"] for k, r in cmp.iterrows()]
    save_table("ch14_lesmis_methods", latex_table(
        rows, ["method", "crossings", "ratio", "bond energy", "Moran's I", "time (s)"]))
    best = cmp["crossings"].idxmin()
    num("ch14_lm_best", best)
    num("ch14_lm_best_ratio", cmp.loc[best, "ratio"])
    num("ch14_lm_olo_ratio", cmp.loc["olo", "ratio"])
    num("ch14_lm_spectral_ratio", cmp.loc["spectral", "ratio"])
    num("ch14_lm_bea_be", cmp.loc["bea", "bond_energy"])
    num("ch14_lm_bary_be", cmp.loc["barycenter", "bond_energy"])


def fig_lesmis_cells() -> None:
    s, m = _lesmis()
    k = list(s.sets)[0]
    coh = cells.cohesive_order(m, objective="modularity", random_state=0)
    c = coh.cells_[k]
    fig = viz.heatmap(coh, cells=c, figsize=(4.98, 4.98), colorbar=False)
    save(fig, "ch14_lesmis_cells")
    met = cells.cell_metrics(coh, c)
    num("ch14_lm_cells", c.n_cells)
    num("ch14_lm_modularity", met["modularity"])
    num("ch14_lm_coh_ratio", coh.crossing_ratios_[s.relations[0].name])
    lab = s.sets[k].labels
    o = coh.orders_[k]
    cl = np.asarray(c.labels[k])
    sizes = [int((cl == g).sum()) for g in range(c.n_cells)]
    num("ch14_lm_largest_cell", max(sizes))
    vj = lab.index("Valjean") if "Valjean" in lab else 0
    num("ch14_lm_valjean_cell_size", int((cl == cl[vj]).sum()))
    del o


def fig_lesmis_bridges() -> None:
    s, m = _lesmis()
    k = list(s.sets)[0]
    ec = refine.element_crossings(s, m.orders_)[k]
    W = _dense(s.relations[0].matrix)
    deg = (W > 0).sum(1)
    lab = s.sets[k].labels
    top = np.argsort(-ec)[:14]
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.21), gridspec_kw={"width_ratios": [1.3, 1]})
    axes[0].barh(range(len(top))[::-1], ec[top], color=BLUE)
    axes[0].set_yticks(range(len(top))[::-1])
    axes[0].set_yticklabels([lab[i] for i in top], fontsize=6.5)
    axes[0].set_xlabel("crossings of the character's links")
    axes[1].scatter(deg, ec, s=8, color=GRAY)
    for i in top[:6]:
        axes[1].annotate(lab[i], (deg[i], ec[i]), fontsize=6, xytext=(3, 0),
                         textcoords="offset points")
    axes[1].set_xlabel("number of co-appearing characters")
    axes[1].set_ylabel("crossings")
    fig.tight_layout()
    save(fig, "ch14_lesmis_bridges")
    num("ch14_lm_top_bridge", lab[top[0]])
    num("ch14_lm_top_bridge2", lab[top[1]])
    num("ch14_lm_top_bridge3", lab[top[2]])
    num("ch14_lm_corr", float(np.corrcoef(deg, ec)[0, 1]))
    b = np.polyfit(deg, ec, 1)
    res = ec - np.polyval(b, deg)
    up = np.argsort(-res)[:2]
    num("ch14_lm_above1", lab[up[0]])
    num("ch14_lm_above2", lab[up[1]])


def table_lesmis_eval() -> None:
    """Contiguous cells against unconstrained modularity communities; q-measure; stability."""
    import networkx as nx
    from sklearn.metrics import adjusted_rand_score as ari

    from cocross import anomaly
    s, m = _lesmis()
    k = list(s.sets)[0]
    W = _dense(s.relations[0].matrix)
    n = W.shape[0]
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for i, j in zip(*np.nonzero(np.triu(W, 1))):
        G.add_edge(int(i), int(j), weight=float(W[i, j]))

    def labels_of(parts):
        lab = np.empty(n, int)
        for g, part in enumerate(parts):
            lab[list(part)] = g
        return lab

    def modularity(lab):
        return nx.community.modularity(G, [set(np.flatnonzero(lab == g)) for g in np.unique(lab)],
                                       weight="weight")

    coh = cells.cohesive_order(m, objective="modularity", random_state=0)
    cl = np.asarray(coh.cells_[k].labels[k])
    greedy = labels_of(nx.community.greedy_modularity_communities(G, weight="weight"))
    louv = labels_of(nx.community.louvain_communities(G, weight="weight", seed=0))
    o = coh.orders_[k]
    rows = []
    for name, lab, key in [("cell-preserving cells", cl, "coh"),
                           ("greedy modularity", greedy, "greedy"),
                           ("Louvain", louv, "louvain")]:
        q = modularity(lab)
        a = ari(cl, lab)
        cont = datasets.block_contiguity(o, lab)
        rows.append([name, len(np.unique(lab)), f"{q:.3f}", f"{a:.2f}", f"{cont:.2f}"])
        num(f"ch14_lm_eval_{key}_groups", len(np.unique(lab)))
        num(f"ch14_lm_eval_{key}_q", q)
        num(f"ch14_lm_eval_{key}_ari", a)
        num(f"ch14_lm_eval_{key}_cont", cont)
    save_table("ch14_lesmis_eval", latex_table(
        rows, ["partition", "groups", "modularity", "ARI with cells", "contiguity"],
        align="lrrrr"))
    vj = s.sets[k].labels.index("Valjean")
    num("ch14_lm_eval_valjean_greedy", int((greedy == greedy[vj]).sum()))
    rec = np.arange(n)
    for key, oo in [("rec", rec), ("co", m.orders_[k]), ("coh", o)]:
        num(f"ch14_lm_q_{key}", metrics.q_measure(W, oo, oo))
    ratios, same = [], 0
    for seed in range(10):
        mm = CoCross(random_state=seed).fit(s)
        cc = cells.cohesive_order(mm, objective="modularity", random_state=seed)
        ratios.append(mm.crossing_ratios_[s.relations[0].name])
        same += int(ari(cl, np.asarray(cc.cells_[k].labels[k])) > 0.999)
    num("ch14_lm_seed_ratio_min", min(ratios))
    num("ch14_lm_seed_ratio_max", max(ratios))
    num("ch14_lm_seed_same", same)
    st = anomaly.structure_test(s.relations[0], n_perm=99, random_state=0)
    num("ch14_lm_test_p", st.p_value)
    num("ch14_lm_test_effect", st.effect)
    num("ch14_lm_test_nullmin", float(np.min(st.null)))


# =================================================================== 6. signed SDG-style table

def _sdg():
    s0, truth = datasets.make_signed(n_rows=17, one_mode=True, n_blocks=3, density=0.6,
                                     weights="lognormal", random_state=0)
    W = _dense(s0.relations[0].matrix)
    a = np.abs(W[W != 0])
    q1, q2 = np.quantile(a, [1 / 3, 2 / 3])
    S = np.sign(W) * np.where(np.abs(W) <= q1, 1, np.where(np.abs(W) <= q2, 2, 3))
    S[W == 0] = 0
    lab = [f"G{k + 1:02d}" for k in range(17)]
    s = Schema()
    s.add_set("goal", labels=lab)
    s.add_relation("goal", "goal", S, name="interaction")
    return s, truth, S


def fig_sdg_heat() -> None:
    s, truth, S = _sdg()
    m = CoCross(random_state=0).fit(s)
    s_abs = Schema()
    s_abs.add_set("goal", labels=s.sets["goal"].labels)
    s_abs.add_relation("goal", "goal", np.abs(S), name="interaction")
    m_abs = CoCross(random_state=0).fit(s_abs)
    fig, axes = plt.subplots(1, 3, figsize=(4.98, 2.06))
    n = S.shape[0]
    viz.heatmap((s, {"goal": np.arange(n)}), ax=axes[0], colorbar=False, title="(a) goal number")
    viz.heatmap((s, m_abs.orders_), ax=axes[1], colorbar=False, title="(b) signs ignored")
    viz.heatmap(m, ax=axes[2], colorbar=False, title="(c) mirror rule")
    fig.tight_layout()
    save(fig, "ch14_sdg_heat")
    num("ch14_sdg_pos", int((np.triu(S, 1) > 0).sum()))
    num("ch14_sdg_neg", int((np.triu(S, 1) < 0).sum()))
    lab = np.asarray(truth["labels"]["row"]) if "row" in truth.get("labels", {}) else None
    for key, mm in [("signed", m), ("abs", m_abs)]:
        o = mm.orders_["goal"]
        pos = np.empty(n)
        pos[o] = np.arange(n)
        iu = np.triu_indices(n, 1)
        d = np.abs(pos[:, None] - pos[None, :])[iu]
        v = S[iu]
        num(f"ch14_sdg_{key}_dpos", float(d[v > 0].mean()))
        num(f"ch14_sdg_{key}_dneg", float(d[v < 0].mean()))
        if lab is not None:
            num(f"ch14_sdg_{key}_cont", datasets.block_contiguity(o, lab))
        num(f"ch14_sdg_{key}_cross", metrics.crossings(S, o, o, signed=True))


def fig_sdg_layers() -> None:
    s, truth, S = _sdg()
    m = CoCross(random_state=0).fit(s)
    fig = viz.bipartite(m, orientation="vertical", figsize=(3.6, 3.8))
    save(fig, "ch14_sdg_bipartite")


def table_sdg_cells() -> None:
    s, truth, S = _sdg()
    m = CoCross(random_state=0).fit(s)
    rows = []
    for k in (2, 3, 4, 5):
        c = cells.segment(m, on="goal", n_cells=k)
        met = cells.cell_metrics(m, c)
        rows.append([k, met["links_inside"], met["exceptional"], f"{met['density']:.2f}",
                     f"{met['grouping_efficacy']:.2f}", f"{met['weighted_grouping_efficacy']:.2f}",
                     f"{met['modularity']:.2f}"])
        num(f"ch14_sdg_k{k}_density", met["density"])
        num(f"ch14_sdg_k{k}_efficacy", met["grouping_efficacy"])
        num(f"ch14_sdg_k{k}_modularity", met["modularity"])
    c = cells.segment(m, on="goal")
    num("ch14_sdg_auto_cells", c.n_cells)
    save_table("ch14_sdg_cells", latex_table(
        rows, ["cells", "inside", "exceptional", "density", "efficacy", "weighted",
               "modularity"]))


def _sdg_instance(seed: int, noise: float):
    s0, truth = datasets.make_signed(n_rows=17, one_mode=True, n_blocks=3, density=0.6,
                                     noise=noise, weights="lognormal", random_state=seed)
    W = _dense(s0.relations[0].matrix)
    a = np.abs(W[W != 0])
    q1, q2 = np.quantile(a, [1 / 3, 2 / 3])
    S = np.sign(W) * np.where(np.abs(W) <= q1, 1, np.where(np.abs(W) <= q2, 2, 3))
    S[W == 0] = 0
    return S, np.asarray(truth["labels"]["row"])


def fig_sdg_sensitivity() -> None:
    """Mirror rule against ignoring the signs over instances and noise levels."""
    noises = [0.0, 0.03, 0.1, 0.2]
    res = {key: {"dneg": [], "dpos": [], "cont": []} for key in ("signed", "abs")}
    for noise in noises:
        acc = {key: {"dneg": [], "dpos": [], "cont": []} for key in res}
        for seed in range(8):
            S, lab = _sdg_instance(seed, noise)
            n = S.shape[0]
            for key, T in (("signed", S), ("abs", np.abs(S))):
                sc = Schema()
                sc.add_set("goal", labels=[f"G{i + 1:02d}" for i in range(n)])
                sc.add_relation("goal", "goal", T, name="interaction")
                o = CoCross(random_state=0).fit(sc).orders_["goal"]
                pos = np.empty(n)
                pos[o] = np.arange(n)
                iu = np.triu_indices(n, 1)
                d = np.abs(pos[:, None] - pos[None, :])[iu] / (n - 1)
                v = S[iu]
                acc[key]["dneg"].append(d[v < 0].mean())
                acc[key]["dpos"].append(d[v > 0].mean())
                acc[key]["cont"].append(datasets.block_contiguity(o, lab))
        for key in res:
            for q in res[key]:
                res[key][q].append((np.mean(acc[key][q]), np.std(acc[key][q])))
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(1, 2, figsize=(4.98, 2.45))
    style = {"signed": (BLUE, "o", "mirror rule"), "abs": (VERM, "s", "signs ignored")}
    se = np.sqrt(8)
    for key, (col, mk, name) in style.items():
        mn = [x[0] for x in res[key]["dneg"]]
        sd = [x[1] / se for x in res[key]["dneg"]]
        axes[0].errorbar(noises, mn, yerr=sd, color=col, marker=mk, ms=4, capsize=2, lw=1.2)
        mp = [x[0] for x in res[key]["dpos"]]
        axes[0].plot(noises, mp, color=col, marker=mk, ms=3, lw=0.8, ls=":", mfc="white")
        mc = [x[0] for x in res[key]["cont"]]
        sc_ = [x[1] / se for x in res[key]["cont"]]
        axes[1].errorbar(noises, mc, yerr=sc_, color=col, marker=mk, ms=4, capsize=2, lw=1.2)
    axes[0].set_xlabel("noise")
    axes[0].set_ylabel("mean distance of a pair")
    axes[0].set_ylim(0, 0.85)
    axes[1].set_xlabel("noise")
    axes[1].set_ylabel("contiguity of the groups")
    axes[1].set_ylim(0, 1.05)
    for ax, ttl in zip(axes, ["(a) distances", "(b) groups"]):
        ax.set_title(ttl, fontsize=8, loc="left")
        ax.set_xticks(noises)
        ax.set_xticklabels(["0", "0.03", "0.1", "0.2"])
    handles = [Line2D([], [], color=BLUE, marker="o", ms=4, lw=1.2, label="mirror rule"),
               Line2D([], [], color=VERM, marker="s", ms=4, lw=1.2, label="signs ignored"),
               Line2D([], [], color=GRAY, lw=1.2, label="negative pairs"),
               Line2D([], [], color=GRAY, lw=0.8, ls=":", label="positive pairs")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=6.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "ch14_sdg_sensitivity")
    for key in res:
        dn = [x[0] for x in res[key]["dneg"]]
        dp = [x[0] for x in res[key]["dpos"]]
        ct = [x[0] for x in res[key]["cont"]]
        num(f"ch14_sdg_sens_{key}_dneg_min", min(dn))
        num(f"ch14_sdg_sens_{key}_dneg_max", max(dn))
        num(f"ch14_sdg_sens_{key}_dpos_max", max(dp))
        num(f"ch14_sdg_sens_{key}_cont_min", min(ct))
        num(f"ch14_sdg_sens_{key}_cont_max", max(ct))


# =================================================================== 7. suppliers over time

def _sup():
    schemas, truth = datasets.supplier_timeline(random_state=1)
    return schemas, truth


def fig_sup_multiples() -> None:
    schemas, truth = _sup()
    ind = [CoCross(random_state=0, n_init=2).fit(sc) for sc in schemas]
    cpl = fit_sequence(schemas, temporal_coupling=0.2, random_state=0, n_init=2)
    names = [f"period {t + 1}" for t in range(len(schemas))]
    fig = viz.small_multiples(ind, names=names, ncols=3, figsize=(4.98, 3.65))
    save(fig, "ch14_sup_independent")
    fig = viz.small_multiples(cpl, names=names, ncols=3, figsize=(4.98, 3.65))
    save(fig, "ch14_sup_coupled")
    num("ch14_sup_periods", len(schemas))
    num("ch14_sup_ns", schemas[0].sets["supplier"].n)
    num("ch14_sup_np", schemas[0].sets["part"].n)
    num("ch14_sup_break", int(truth["break_period"]) + 1)
    sw = truth["switched"]
    sw = list(sw)[0] if hasattr(sw, "__iter__") and not isinstance(sw, str) else sw
    lab = schemas[0].sets["supplier"].labels
    num("ch14_sup_switched", _tx(lab[int(sw)] if not isinstance(sw, str) else sw))
    for key, ms in [("ind", ind), ("cpl", cpl)]:
        dr = temporal_drift([mm.orders_ for mm in ms], set_name="supplier")
        num(f"ch14_sup_drift_{key}", float(np.mean(dr)))
        du = temporal_drift([mm.orders_ for mm in ms], set_name="supplier", undirected=True)
        num(f"ch14_sup_udrift_{key}", float(np.mean(du)))
        num(f"ch14_sup_ratio_{key}", float(np.mean([mm.crossing_ratios_["supplies"] for mm in ms])))


def fig_sup_alluvial() -> None:
    schemas, truth = _sup()
    cpl = fit_sequence(schemas, temporal_coupling=0.2, random_state=0, n_init=2)
    lab = schemas[0].sets["supplier"].labels
    sw = truth["switched"]
    sw = int(list(sw)[0]) if hasattr(sw, "__iter__") else int(sw)
    orders = {f"t{t + 1}": mm.orders_["supplier"] for t, mm in enumerate(cpl)}
    fam = np.asarray(truth["labels"][0]["supplier"]) if isinstance(truth["labels"], list) else None
    fig = viz.alluvial(orders, labels=lab, highlight=[sw], figsize=(4.98, 2.85))
    save(fig, "ch14_sup_alluvial")
    pos = [int(np.flatnonzero(mm.orders_["supplier"] == sw)[0]) + 1 for mm in cpl]
    num("ch14_sup_pos_list", ", ".join(map(str, pos)))
    from cocross.dynamic import temporal_crossings
    sw_counts = [temporal_crossings(a.orders_["supplier"], b.orders_["supplier"])
                 for a, b in zip(cpl[:-1], cpl[1:])]
    num("ch14_sup_swaps", ", ".join(map(str, sw_counts)))
    num("ch14_sup_swaps_max_period", int(np.argmax(sw_counts)) + 2)
    moves = np.array([[int(np.flatnonzero(mm.orders_["supplier"] == e)[0]) for mm in cpl]
                      for e in range(len(lab))])
    jump = np.abs(np.diff(moves, axis=1)).max(1)
    num("ch14_sup_other_max_jump", int(np.delete(jump, sw).max()))
    del fam


def fig_sup_coupling() -> None:
    schemas, truth = _sup()
    path = CACHE / "ch14_sup_coupling2.npz"
    taus = np.array([0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8])
    if path.exists():
        z = np.load(path)
        drift, ratio, udrift = z["drift"], z["ratio"], z["udrift"]
    else:
        drift, ratio, udrift = [], [], []
        for tc in taus:
            ms = fit_sequence(schemas, temporal_coupling=float(tc), random_state=0, n_init=2)
            drift.append(np.mean(temporal_drift([mm.orders_ for mm in ms], set_name="supplier")))
            udrift.append(np.mean(temporal_drift([mm.orders_ for mm in ms], set_name="supplier",
                                                 undirected=True)))
            ratio.append(np.mean([mm.crossing_ratios_["supplies"] for mm in ms]))
        drift, ratio, udrift = np.array(drift), np.array(ratio), np.array(udrift)
        np.savez(path, drift=drift, ratio=ratio, udrift=udrift)
    fig, ax = plt.subplots(figsize=(4.4, 2.5))
    ax.plot(taus, drift, "o-", color=BLUE, ms=4, label="order change")
    ax.plot(taus, udrift, "o:", color=BLUE, mfc="white", ms=4, label="ignoring direction")
    ax.legend(frameon=False, fontsize=6.5, loc="upper center")
    ax.set_xlabel("temporal coupling")
    ax.set_ylabel("mean drift (share of pairs)", color=BLUE)
    ax2 = ax.twinx()
    ax2.plot(taus, ratio, "s--", color=VERM, ms=4, label="crossing ratio")
    ax2.set_ylabel("mean crossing ratio", color=VERM)
    ax2.spines["right"].set_visible(True)
    fig.tight_layout()
    save(fig, "ch14_sup_coupling")
    for tc, d, r, u in zip(taus, drift, ratio, udrift):
        k = f"{tc:.2f}".replace(".", "")
        num(f"ch14_sup_tc{k}_drift", float(d))
        num(f"ch14_sup_tc{k}_udrift", float(u))
        num(f"ch14_sup_tc{k}_ratio", float(r))


def table_sup_detection() -> None:
    """Find the switching supplier and the break period on six timelines of the generator."""
    from cocross.dynamic import temporal_crossings
    rows, hits_s, hits_p, others = [], 0, 0, []
    for rs in range(1, 7):
        schemas, truth = datasets.supplier_timeline(random_state=rs)
        cpl = fit_sequence(schemas, temporal_coupling=0.2, random_state=0, n_init=2)
        n = schemas[0].sets["supplier"].n
        lab = schemas[0].sets["supplier"].labels
        pos = np.array([[int(np.flatnonzero(mm.orders_["supplier"] == e)[0]) for mm in cpl]
                        for e in range(n)])
        jump = np.abs(np.diff(pos, axis=1)).max(1)
        sw = truth["switched"]
        sw = int(list(sw)[0]) if hasattr(sw, "__iter__") else int(sw)
        swaps = [temporal_crossings(a.orders_["supplier"], b.orders_["supplier"])
                 for a, b in zip(cpl[:-1], cpl[1:])]
        found_p = int(np.argmax(swaps)) + 2
        true_p = int(truth["break_period"]) + 1
        top = int(np.argmax(jump))
        hits_s += int(top == sw)
        hits_p += int(found_p == true_p)
        other = int(np.delete(jump, sw).max())
        others.append(other)
        rows.append([rs, lab[sw].replace("supplier_", "S"), lab[top].replace("supplier_", "S"),
                     int(jump[sw]), other, true_p, found_p, max(swaps)])
    save_table("ch14_sup_detection", latex_table(
        rows, ["timeline", "switched", "top mover", "jump", "next", "break", "found",
               "swaps"], align="rllrrrrr"))
    num("ch14_sup_det_n", len(rows))
    num("ch14_sup_det_supplier_hits", hits_s)
    num("ch14_sup_det_period_hits", hits_p)
    num("ch14_sup_det_jump_min", min(r[3] for r in rows))
    num("ch14_sup_det_jump_max", max(r[3] for r in rows))
    num("ch14_sup_det_other_max", max(others))
