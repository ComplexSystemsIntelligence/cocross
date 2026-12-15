"""Figures, tables and numbers of chapter 1, "Seeing structure by ordering".

The chapter meets the running example of Part I (six machines, seven parts; see
``running_example.py``) for the first time: as a table, as a two-layer drawing, in several
orders, with link values and element weights, as the core of a star schema, in one
barycentre sweep and cut into cells. It closes with a first real table, Davis' Southern Women.
Everything is computed with ``cocross``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import running_example as rx
from _common import TEXTWIDTH_IN, latex_table, num, plt, save, save_table, width

import cocross as cx
from cocross import cells, datasets, metrics, seriate, viz

M_LAB, P_LAB = rx.MACHINES, rx.PARTS


def _frame(w, rows="machines", cols="parts", row_labels=M_LAB, col_labels=P_LAB):
    """The table as a DataFrame, so that the views name the two sets."""
    return pd.DataFrame(w, index=pd.Index(list(row_labels), name=rows),
                        columns=pd.Index(list(col_labels), name=cols))


def _drop_title(fig):
    """Hide the explanatory title that some views draw: the caption belongs to LaTeX."""
    prefixes = ("Rank flows", "Multipartite drawing", "Star around", "Barycentre sweep")
    texts = list(fig.texts) + [t for ax in fig.axes for t in ax.texts]
    if fig._suptitle is not None:
        texts.append(fig._suptitle)
    for t in texts:
        if t.get_text().startswith(prefixes):
            t.set_visible(False)
    for ax in fig.axes:
        for loc in ("left", "center", "right"):
            if ax.get_title(loc=loc).startswith(prefixes):
                ax.set_title("", loc=loc)
    return fig


def _save(fig, name, print_frac=1.0):
    """Save a figure and report the smallest text size it will have in print (>= 6 pt)."""
    import matplotlib.text

    scale = TEXTWIDTH_IN * print_frac / fig.get_size_inches()[0]
    sizes = [t.get_fontsize() for t in fig.findobj(matplotlib.text.Text)
             if t.get_visible() and t.get_text().strip()]
    smallest = min(sizes) * scale if sizes else 0.0
    print(f"  {name}: {fig.get_size_inches()[0]:.2f} in, printed at {print_frac:.2f} textwidth, "
          f"smallest text {smallest:.1f} pt" + ("  <-- TOO SMALL" if smallest < 6 else ""))
    save(fig, name)


def _names(order, labels):
    return " ".join(labels[i] for i in order)


def _model(schema, seed=0):
    return cx.CoCross(random_state=seed).fit(schema)


# ----------------------------------------------------------------------------- 1.1
def _bertin_table():
    """A 12 x 15 machine--part table with three groups and three exceptional entries."""
    rng = np.random.default_rng(7)
    rows = np.repeat([0, 1, 2], 4)
    cols = np.repeat([0, 1, 2], 5)
    w = ((rows[:, None] == cols[None, :]) & (rng.random((12, 15)) < 0.8)).astype(float)
    for i, j in ((1, 12), (6, 3), (10, 9)):
        w[i, j] = 1.0
    perm_r = rng.permutation(12)
    perm_c = rng.permutation(15)
    return w[np.ix_(perm_r, perm_c)]


def fig_bertin():
    w = _bertin_table()
    ml = [f"M{i + 1}" for i in range(w.shape[0])]
    pl = [f"P{j + 1}" for j in range(w.shape[1])]
    s = cx.Schema()
    s.add_set("machines", labels=ml)
    s.add_set("parts", labels=pl)
    s.add_relation("machines", "parts", w, name="uses")
    model = _model(s)
    ro, co = model.orders_["machines"], model.orders_["parts"]
    num("ch01_bertin_rows", w.shape[0])
    num("ch01_bertin_cols", w.shape[1])
    num("ch01_bertin_links", int(w.sum()))
    num("ch01_bertin_cross_before", metrics.crossings(w))
    num("ch01_bertin_cross_after", metrics.crossings(w, ro, co))
    num("ch01_bertin_ratio_before", metrics.crossing_ratio(w), 2)
    num("ch01_bertin_ratio_after", metrics.crossing_ratio(w, ro, co), 2)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.42))
    viz.heatmap(w, ax=axes[0], row_labels=ml, col_labels=pl, colorbar=False,
                highlight_exceptions=False, title="as recorded")
    viz.heatmap(w, ro, co, ax=axes[1], row_labels=ml, col_labels=pl, colorbar=False,
                highlight_exceptions=False, title="co-ordered")
    for ax in axes:
        ax.set_xlabel("parts")
    axes[0].set_ylabel("machines")
    _save(fig, "ch01_bertin")


# ----------------------------------------------------------------------------- 1.2
PATTERNS = [("blocks", "blocks", 3), ("banded", "band", 3), ("nested", "nested", 3),
            ("checkerboard", "checkerboard", 4)]


def fig_patterns():
    fig, axes = plt.subplots(2, 4, figsize=width(1.0, 0.56))
    for k, (kind, name, nk) in enumerate(PATTERNS):
        w, truth = datasets.bipartite_pattern(kind, 20, 28, k=nk, noise=0.03, random_state=1)
        res = seriate.seriate(w, "barycenter", random_state=0)
        num(f"ch01_pattern_{kind}_before", metrics.crossing_ratio(w), 2)
        num(f"ch01_pattern_{kind}_after", res.crossing_ratio, 2)
        viz.heatmap(w, ax=axes[0, k], labels=False, colorbar=False, highlight_exceptions=False,
                    title="")
        viz.heatmap(w, res.row_order, res.col_order, ax=axes[1, k], labels=False, colorbar=False,
                    highlight_exceptions=False, title="")
        axes[0, k].set_title(name, fontsize=8, fontweight="bold")
    axes[0, 0].set_ylabel("shuffled", fontsize=8)
    axes[1, 0].set_ylabel("ordered", fontsize=8)
    fig.tight_layout(h_pad=0.6, w_pad=0.6)
    _save(fig, "ch01_patterns")


# ----------------------------------------------------------------------------- 1.3
def num_running():
    w, m, p = rx.table()
    r, c = rx.planted_orders()
    num("ch01_rx_links", int(w.sum()))
    num("ch01_rx_cross_recorded", metrics.crossings(w))
    num("ch01_rx_expected", metrics.expected_crossings(w), 1)
    num("ch01_rx_ratio_recorded", metrics.crossing_ratio(w), 2)
    num("ch01_rx_cross_planted", metrics.crossings(w, r, c))
    num("ch01_rx_ratio_planted", metrics.crossing_ratio(w, r, c), 2)
    num("ch01_rx_planted_rows", _names(r, m))
    num("ch01_rx_planted_cols", _names(c, p))
    # one adjacent swap in the planted order: machines M3 and M1 (positions 4 and 5)
    r2 = r.copy()
    r2[3], r2[4] = r2[4], r2[3]
    num("ch01_rx_cross_swap", metrics.crossings(w, r2, c))
    num("ch01_rx_swap_gain", metrics.crossings(w, r, c) - metrics.crossings(w, r2, c))
    ex = seriate.seriate(w, "exact")
    num("ch01_rx_cross_opt", ex.crossings)
    num("ch01_rx_opt_proved", bool(ex.info.get("optimal", False)))
    num("ch01_rx_swap_is_opt", bool(metrics.crossings(w, r2, c) == ex.crossings))
    model = _model(rx.schema(element_weights=False))
    num("ch01_rx_cross_cocross", model.crossings_["uses"])
    num("ch01_rx_n_pairs", int(w.sum() * (w.sum() - 1) / 2))
    n_orders = int(np.prod(np.arange(1, 7)) * np.prod(np.arange(1, 8)))
    num("ch01_rx_n_orders", f"{n_orders:,}".replace(",", "\\,"))
    # crossings between the links of the two swapped machines only (M3 and M1)
    m3, m1 = 2, 0
    num("ch01_swap_31", metrics.crossings(w[[m3, m1]][:, c]))
    num("ch01_swap_13", metrics.crossings(w[[m1, m3]][:, c]))


# ----------------------------------------------------------------------------- 1.4
def _sweep(w, n_steps):
    """Orders after each half-step of the didactic barycentre sweep of ``viz.sweep_steps``.

    Positions are 1-based, ties keep the current order (as in the view), rows move first. The
    crossings after every half-step are checked against the titles of ``viz.sweep_steps``.
    """
    ro, co = np.arange(w.shape[0]), np.arange(w.shape[1])
    out = [(ro, co)]
    for step in range(n_steps):
        if step % 2 == 0:
            pos = np.empty(len(co))
            pos[co] = np.arange(1, len(co) + 1)
            b = (w @ pos) / w.sum(1)
            ro = ro[np.argsort(b[ro], kind="stable")]
        else:
            pos = np.empty(len(ro))
            pos[ro] = np.arange(1, len(ro) + 1)
            b = (w.T @ pos) / w.sum(0)
            co = co[np.argsort(b[co], kind="stable")]
        out.append((ro.copy(), co.copy()))
    fig = viz.sweep_steps(w, n_steps=n_steps)
    titles = [ax.get_title() for ax in fig.axes if "crossings" in ax.get_title()]
    plt.close(fig)
    for (r, c), t in zip(out, titles):
        shown = int(t.split("crossings")[0].split()[-1])
        if shown != int(metrics.crossings(w, r, c)):
            raise RuntimeError(f"sweep differs from viz.sweep_steps: {t!r}")
    return out


def _orders():
    """Six orders of the running example: name -> (row order, col order)."""
    w, m, p = rx.table()
    rng = np.random.default_rng(4)
    rec = (np.arange(6), np.arange(7))
    rnd = (rng.permutation(6), rng.permutation(7))
    deg = (np.argsort(-w.sum(1), kind="stable"), np.argsort(-w.sum(0), kind="stable"))
    planted = rx.planted_orders()
    bary = _sweep(w, 4)[-1]
    ex = seriate.seriate(w, "exact")
    return {"recorded": rec, "random": rnd, "by degree": deg, "planted groups": planted,
            "barycentre sweep": bary, "optimal": (ex.row_order, ex.col_order)}


def fig_orders_drawings():
    w, m, p = rx.table()
    orders = _orders()
    fig = viz.bipartite_compare(_frame(w), orders, ncols=3)
    _save(fig, "ch01_orders_drawings")


def fig_orders_heatmaps():
    w, m, p = rx.table()
    orders = _orders()
    fig, axes = plt.subplots(2, 3, figsize=width(1.0, 0.72))
    axes = axes.ravel()
    for ax, (name, (ro, co)) in zip(axes, orders.items()):
        viz.heatmap(w, ro, co, ax=ax, row_labels=m, col_labels=p, colorbar=False,
                    highlight_exceptions=False, title="")
        ax.set_title(f"{name}\n{metrics.crossings(w, ro, co):.0f} crossings", fontsize=7,
                     fontweight="bold", pad=14)
    fig.tight_layout(w_pad=0.8)
    _save(fig, "ch01_orders_heatmaps")


def table_orders():
    w, m, p = rx.table()
    rows = []
    for name, (ro, co) in _orders().items():
        key = name.split()[0]
        cr = metrics.crossings(w, ro, co)
        num(f"ch01_order_{key}_cross", cr)
        num(f"ch01_order_{key}_ratio", metrics.crossing_ratio(w, ro, co), 2)
        rows.append([name, _names(ro, m), _names(co, p), int(cr),
                     f"{metrics.crossing_ratio(w, ro, co):.2f}"])
    save_table("ch01_orders_table", latex_table(
        rows, ["order", "machines", "parts", "crossings", "ratio"], align="lllrr"))


# ----------------------------------------------------------------------------- 1.5
def fig_weights():
    """The count table with link widths and element weights as node sizes."""
    s = rx.schema("counts", element_weights=True)
    model = _model(s)
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.5), gridspec_kw={"width_ratios": [1.15, 1]})
    viz.heatmap(model, ax=axes[0], title="")
    viz.bipartite(model, ax=axes[1], title="")
    for ax in axes:
        ax.set_title("")
    fig.tight_layout(w_pad=2.5)
    for k in (1, 4):
        num(f"ch01_vol_P{k + 1}", rx.PART_VOLUME[k])
    num("ch01_weights_cocross_rows", _names(model.orders_["machines"], M_LAB))
    num("ch01_weights_cocross_cnt", model.crossings_["uses"])
    _save(fig, "ch01_weights")


def fig_weighted_orders():
    """Binary optimum vs count optimum: same binary crossings, different weighted crossings."""
    wb, m, p = rx.table()
    wc, _, _ = rx.table("counts")
    eb = seriate.seriate(wb, "exact")
    ec = seriate.seriate(wc, "exact")
    num("ch01_w_bin_opt_bin", metrics.crossings(wb, eb.row_order, eb.col_order))
    num("ch01_w_bin_opt_cnt", metrics.crossings(wc, eb.row_order, eb.col_order))
    num("ch01_w_cnt_opt_bin", metrics.crossings(wb, ec.row_order, ec.col_order))
    num("ch01_w_cnt_opt_cnt", metrics.crossings(wc, ec.row_order, ec.col_order))
    num("ch01_w_cnt_rec", metrics.crossings(wc))
    # the direction of an order is free: show the count optimum in the direction of the other
    er, ecc = ec.row_order, ec.col_order
    if _oriented(er, eb.row_order) is not er:
        er, ecc = er[::-1], ecc[::-1]
    num("ch01_w_cnt_opt_rows", _names(er, m))
    num("ch01_w_cnt_opt_cols", _names(ecc, p))
    num("ch01_w_bin_opt_rows", _names(eb.row_order, m))
    num("ch01_w_bin_opt_cols", _names(eb.col_order, p))
    fig = viz.bipartite_compare(
        _frame(wc), {"a": (eb.row_order, eb.col_order), "b": (er, ecc)}, ncols=2)
    fig.set_size_inches(*width(0.85, 0.5))
    for ax, name, o in zip(fig.axes, ["best order for 0/1 links", "best order for the counts"],
                           [(eb.row_order, eb.col_order), (er, ecc)]):
        ax.set_title(f"{name}\n{metrics.crossings(wb, *o):.0f} crossings, "
                     f"weighted {metrics.crossings(wc, *o):.0f}", fontsize=8, fontweight="bold",
                     pad=16)
    _save(fig, "ch01_weighted_orders", 0.88)


def num_tie():
    """The tiny tie of fig:seeing:tie: rows A, B; columns 1, 2, 3; A-1, A-3, B-2."""
    w = np.array([[1, 0, 1], [0, 1, 0]], float)
    wh = np.array([[1, 0, 3], [0, 1, 0]], float)
    ab, ba = np.array([0, 1]), np.array([1, 0])
    cols = np.arange(3)
    num("ch01_tie_ab", metrics.crossings(w, ab, cols))
    num("ch01_tie_ba", metrics.crossings(w, ba, cols))
    num("ch01_tie_heavy_ab", metrics.crossings(wh, ab, cols))
    num("ch01_tie_heavy_ba", metrics.crossings(wh, ba, cols))
    pos = np.arange(1, 4, dtype=float)
    num("ch01_tie_bary_a", float(wh[0] @ pos / wh[0].sum()), 2)
    num("ch01_tie_bary_b", float(wh[1] @ pos / wh[1].sum()), 2)


# ----------------------------------------------------------------------------- 1.6
STAR_RELATIONS = [("uses", "parts"), ("runs", "operators"), ("needs", "tools")]


def _star():
    s = rx.star_schema()
    model = _model(s)
    return s, model


def _dense(rel):
    m = rel.matrix
    return m.toarray() if hasattr(m, "toarray") else np.asarray(m)


def _alone_orders(s):
    """The machine order that each table of the star asks for when it is ordered alone."""
    out = {}
    for name, other in STAR_RELATIONS:
        rel = next(r for r in s.relations if r.name == name)
        res = seriate.seriate(_dense(rel), "exact")
        out[name] = (res.row_order, res.col_order)
    return out


def _oriented(order, reference):
    """Reverse ``order`` if it runs against ``reference`` (the direction of an order is free)."""
    pos = np.empty(len(order))
    pos[np.asarray(reference)] = np.arange(len(order))
    seq = pos[np.asarray(order)]
    return order if np.corrcoef(seq, np.arange(len(order)))[0, 1] >= 0 else order[::-1]


def fig_star_recorded():
    s, _ = _star()
    fig, axes = plt.subplots(1, 3, figsize=width(1.0, 0.36),
                             gridspec_kw={"width_ratios": [7, 4, 5]})
    for ax, (name, other) in zip(axes, STAR_RELATIONS):
        viz.heatmap(s, relation=name, ax=ax, colorbar=False, highlight_exceptions=False, title="")
        num(f"ch01_star_rec_{name}", metrics.crossings(_dense(next(r for r in s.relations if r.name == name))))
        ax.set_title(f"{name}: {metrics.crossings(_dense(next(r for r in s.relations if r.name == name))):.0f}"
                     " crossings", fontsize=8, fontweight="bold", pad=22)
    fig.tight_layout(w_pad=1.5)
    _save(fig, "ch01_star_recorded")


def fig_star_alone():
    s, model = _star()
    alone = _alone_orders(s)
    ref = model.orders_["machines"]
    orders = [_oriented(alone[n][0], ref) for n, _ in STAR_RELATIONS] + [ref]
    names = ["uses alone", "runs alone", "needs alone", "co-ordered"]
    for (n, _), o in zip(STAR_RELATIONS, orders):
        num(f"ch01_star_alone_{n}", _names(o, M_LAB))
    num("ch01_star_coordered_machines", _names(ref, M_LAB))
    fig = viz.alluvial(orders, labels=M_LAB, names=names, groups=list(rx.GROUP["machines"]),
                       title="")
    _drop_title(fig)
    _save(fig, "ch01_star_alone")


def table_star():
    """Crossings of every table when the machines follow the order of one table (or the co-order)."""
    s, model = _star()
    alone = _alone_orders(s)
    rows = []
    totals = {}
    ref = model.orders_["machines"]
    sources = [(f"{n} alone", _oriented(alone[n][0], ref)) for n, _ in STAR_RELATIONS] + [("co-ordered", ref)]
    for label, mo in sources:
        row = [label, _names(mo, M_LAB)]
        tot = 0.0
        for name, other in STAR_RELATIONS:
            rel = next(r for r in s.relations if r.name == name)
            w = _dense(rel)
            if label == "co-ordered":
                co = model.orders_[other]
            else:
                co = seriate.one_sided(w, mo, "exact", side="col")   # best order of the other set
            c = metrics.crossings(w, mo, co)
            tot += c
            row.append(int(c))
            num(f"ch01_star_{label.split()[0].replace('-', '')}_{name}", c)
        row.append(int(tot))
        totals[label] = tot
        num(f"ch01_star_{label.split()[0].replace('-', '')}_total", tot)
        rows.append(row)
    best = {name: seriate.seriate(_dense(next(r for r in s.relations if r.name == name)), "exact").crossings
            for name, _ in STAR_RELATIONS}
    for name in best:
        num(f"ch01_star_best_{name}", best[name])
    num("ch01_star_best_total", sum(best.values()))
    rows.append(["each table alone", "--", *[int(best[n]) for n, _ in STAR_RELATIONS],
                 int(sum(best.values()))])
    save_table("ch01_star_table", latex_table(
        rows, ["order requested by", "machines", "uses", "runs", "needs", "total"],
        align="llrrrr"))


def fig_star_coordered():
    s, model = _star()
    fig = viz.multipartite(model, layers=["parts", "machines", "operators", "machines", "tools"],
                           title="", figsize=(TEXTWIDTH_IN, 2.5))
    _drop_title(fig)
    _save(fig, "ch01_star_coordered")


def fig_star_mosaic():
    s, model = _star()
    fig = viz.star(model, centre="machines", title="")
    _drop_title(fig)
    _save(fig, "ch01_star_mosaic")


# ----------------------------------------------------------------------------- 1.7
def num_bary():
    """The first half-step of the barycentre sweep by hand (positions 1-based)."""
    w, m, p = rx.table()
    pos = np.arange(1, 8, dtype=float)
    b = (w @ pos) / w.sum(1)
    for i, lab in enumerate(m):
        num(f"ch01_bary_{lab}", b[i], 2)
        num(f"ch01_bary_{lab}_parts", ", ".join(str(int(x)) for x in pos[w[i] > 0]))
    steps = _sweep(w, 2)
    (r1, c1), (r2, c2) = steps[1], steps[2]
    num("ch01_bary_rows", _names(r1, m))
    num("ch01_bary_cross_1", metrics.crossings(w, r1, c1))
    num("ch01_bary_cols", _names(c2, p))
    num("ch01_bary_cross_2", metrics.crossings(w, r2, c2))
    # barycentric coordinates: the same positions scaled to [0, 1] give the same sort
    x = (pos - 1) / (len(pos) - 1)
    bx = (w @ x) / w.sum(1)
    num("ch01_bary_scaled_M4", bx[3], 3)
    num("ch01_bary_scaled_same", bool(np.array_equal(np.argsort(np.round(bx, 9), kind="stable"),
                                                    np.argsort(b, kind="stable"))))
    # weighted barycentre of M4 with the counts
    wc, _, _ = rx.table("counts")
    num("ch01_bary_counts_M4", float(wc[3] @ pos / wc[3].sum()), 2)
    num("ch01_bary_counts_M4_links", ", ".join(f"{int(wc[3, j])}" for j in range(7) if wc[3, j]))


def fig_sweep():
    w, m, p = rx.table()
    fig = viz.sweep_steps(w, n_steps=4, row_labels=m, col_labels=p, ncols=3, title="")
    for k, (ro, co) in enumerate(_sweep(w, 4)):
        num(f"ch01_sweep_cross_{k}", metrics.crossings(w, ro, co))
        num(f"ch01_sweep_rows_{k}", _names(ro, m))
        num(f"ch01_sweep_cols_{k}", _names(co, p))
    _drop_title(fig)
    _save(fig, "ch01_sweep")


# ----------------------------------------------------------------------------- 1.8
def _rx_cells():
    model = _model(rx.schema(element_weights=False))
    return model, cells.segment(model)


def fig_cells():
    model, c = _rx_cells()
    fig = viz.heatmap(model, cells=c, highlight_exceptions="all", title="")
    _save(fig, "ch01_cells", 0.6)


def table_cells():
    model, c = _rx_cells()
    met = cells.cell_metrics(model, c)
    num("ch01_cells_n", c.n_cells)
    num("ch01_cells_efficacy", met["grouping_efficacy"], 2)
    num("ch01_cells_exceptional", met["exceptional"])
    num("ch01_cells_voids", met["voids"])
    num("ch01_cells_links_inside", met["links_inside"])
    num("ch01_cells_density", met["density"], 2)
    frame = c.to_frame()
    rows = []
    for k in range(c.n_cells):
        mach = " ".join(frame[(frame.set == "machines") & (frame.cell == k)].label)
        prt = " ".join(frame[(frame.set == "parts") & (frame.cell == k)].label)
        per = met["cells"].iloc[k]
        rows.append([k + 1, mach, prt, int(per.links), int(per.voids), f"{per.density:.2f}"])
        num(f"ch01_cell{k + 1}_machines", mach)
        num(f"ch01_cell{k + 1}_parts", prt)
    save_table("ch01_cells_table", latex_table(
        rows, ["cell", "machines", "parts", "links", "voids", "density"], align="lllrrr"))


# ----------------------------------------------------------------------------- 1.9
def _davis():
    s = datasets.davis_southern_women()
    rel = s.relations[0]
    w = _dense(rel)
    women = list(s.sets["woman"].labels)
    alpha = np.array(sorted(range(len(women)), key=lambda i: (women[i].split()[1], women[i])))
    model = _model(s)
    return s, w, women, alpha, model


def fig_davis_heatmaps():
    s, w, women, alpha, model = _davis()
    events = list(s.sets["event"].labels)
    ro, co = model.orders_["woman"], model.orders_["event"]
    c = cells.segment(model, n_cells=2)
    num("ch01_davis_women", w.shape[0])
    num("ch01_davis_events", w.shape[1])
    num("ch01_davis_links", int(w.sum()))
    num("ch01_davis_cross_alpha", metrics.crossings(w, alpha, np.arange(w.shape[1])))
    num("ch01_davis_ratio_alpha", metrics.crossing_ratio(w, alpha, np.arange(w.shape[1])), 2)
    num("ch01_davis_cross_davis", metrics.crossings(w))
    num("ch01_davis_ratio_davis", metrics.crossing_ratio(w), 2)
    num("ch01_davis_cross_co", metrics.crossings(w, ro, co))
    num("ch01_davis_ratio_co", metrics.crossing_ratio(w, ro, co), 2)
    num("ch01_davis_events_order", _names(co, events))
    num("ch01_davis_exceptional", int(len(c.exceptional["attends"])))
    groups = s.meta["groups"]["woman"]
    lab = c.labels["woman"]
    events_all = list(s.sets["event"].labels)
    ex = c.exceptional["attends"]
    num("ch01_davis_exc_e789", int(sum(events_all[j] in ("E7", "E8", "E9") for j in ex.target)))
    num("ch01_davis_groups_match", bool(len(set(zip(groups, lab))) == 2))
    num("ch01_davis_cells_efficacy", c.efficacy, 2)
    short = [x.split()[0] for x in women]
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.5))
    viz.heatmap(w, alpha, np.arange(w.shape[1]), ax=axes[0], row_labels=short, col_labels=events,
                colorbar=False, highlight_exceptions=False, title="alphabetical, by date")
    viz.heatmap(_frame(w, "woman", "event", short, events), ro, co, ax=axes[1], cells=c,
                colorbar=False, title="co-ordered, two cells")
    for ax in axes:
        ax.set_xlabel("events")
        ax.set_ylabel("women")
    fig.tight_layout(w_pad=1.5)
    _save(fig, "ch01_davis_heatmaps")


def fig_davis_drawing():
    s, w, women, alpha, model = _davis()
    events = list(s.sets["event"].labels)
    fig = viz.bipartite(_frame(w, "women", "events", [x.split()[0] for x in women], events),
                        model.orders_["woman"], model.orders_["event"], orientation="horizontal",
                        title="", figsize=(TEXTWIDTH_IN, 2.4))
    _save(fig, "ch01_davis_drawing")
