"""Figures, tables and numbers of chapter 6, Co-ordering many tables.

The chapter starts with the star algorithm of Pigler, Fogarassy-Vathy and Abonyi (2016) traced by
hand on the tiny star of the running example (``running_example.star_schema()``): machines at the
centre, parts, operators and tools around them. The figures of that walk-through are TikZ code
generated here, so that every number written on them is computed by ``cocross``. The rest of the
chapter uses the generators of ``cocross.datasets``.
"""

from __future__ import annotations

import time

import numpy as np
import running_example as rx
from _common import (
    BLUE, GRAY, GREEN, INK, ORANGE, PURPLE, SKY, VERM, CMAP, num, plt, save, save_table,
    TEXTWIDTH_IN, latex_table,
)

from cocross import CoCross, Schema, metrics, order, refine, viz
from cocross import cells as cx_cells
from cocross import datasets

FW = TEXTWIDTH_IN  # printed text width of the book (11pt a4 book class: 360 pt = 4.98 in)
SETS = ["machines", "parts", "operators", "tools"]
LEAVES = ["parts", "operators", "tools"]
REL_OF = {"parts": "uses", "operators": "runs", "tools": "needs"}


# ------------------------------------------------------------------ helpers
def _star() -> Schema:
    return rx.star_schema()


def _scaled(o: np.ndarray) -> np.ndarray:
    """Scaled positions x = p / (n - 1) of an order (0-based positions)."""
    n = len(o)
    p = np.empty(n)
    p[np.asarray(o, int)] = np.arange(n)
    return p / max(n - 1, 1)


def _one_relation(s: Schema, name: str) -> Schema:
    t = s.copy()
    t.relations = [r for r in s.relations if r.name == name]
    return t


def _table_barycentres(s: Schema, set_name: str, orders: dict) -> dict[str, np.ndarray]:
    """Barycentre of every element of ``set_name`` in each of its tables (``order.set_pull``)."""
    x = {k: _scaled(v) for k, v in orders.items()}
    out = {}
    for r, _side in s.incident(set_name):
        n, d = order.set_pull(_one_relation(s, r.name), set_name, x, "none")
        out[r.name] = np.where(d > 0, n / np.where(d > 0, d, 1), x[set_name])
    return out


def _sort(values: np.ndarray, current: np.ndarray) -> np.ndarray:
    """Order by values, ties by the current scaled positions (as the package does)."""
    return np.lexsort((current, values))


def _crossings(s: Schema, orders: dict) -> dict[str, float]:
    return {r.name: float(metrics.relation_crossings(r, orders)) for r in s.relations}


def _hand_trace(n_sweeps: int = 2) -> list[dict]:
    """The 2016 star algorithm on the tiny star, one entry per half-step.

    A sweep is a centre update (mean of the per-table barycentres: one vote per table) followed
    by an update of every leaf set from the new centre positions.
    """
    s = _star()
    o = {k: np.arange(v.n) for k, v in s.sets.items()}
    trace = [{"step": "recorded", "orders": {k: v.copy() for k, v in o.items()},
              "crossings": _crossings(s, o)}]
    for sweep in range(1, n_sweeps + 1):
        b_tab = _table_barycentres(s, "machines", o)
        b = np.mean([b_tab[r] for r in ("uses", "runs", "needs")], axis=0)
        cur = _scaled(o["machines"])
        o["machines"] = _sort(b, cur)
        trace.append({"step": f"sweep {sweep}: centre", "orders": {k: v.copy() for k, v in o.items()},
                      "crossings": _crossings(s, o), "b_tables": b_tab, "b": b, "x_before": cur})
        b_leaf = {}
        for leaf in LEAVES:
            bt = _table_barycentres(s, leaf, o)[REL_OF[leaf]]
            b_leaf[leaf] = bt
            o[leaf] = _sort(bt, _scaled(o[leaf]))
        trace.append({"step": f"sweep {sweep}: leaves", "orders": {k: v.copy() for k, v in o.items()},
                      "crossings": _crossings(s, o), "b_leaves": b_leaf})
    return trace


def _fmt(v: float) -> str:
    """Two decimals without the leading zero (.33), 0 and 1 as integers."""
    if abs(v) < 5e-3:
        return "0"
    if abs(v - 1) < 5e-3:
        return "1"
    return f"{v:.2f}".lstrip("0")


def _band_tikz(s: Schema, orders: dict, *, top: bool = True, left: bool = False,
               right: dict | None = None, bottom: dict | None = None, counts: dict | None = None,
               highlight_rows: bool = False, moved: str | None = None, cell: float = 0.42) -> str:
    """TikZ code of the three tables of the tiny star in one row band.

    ``top`` writes the scaled position of every column, ``left`` that of every machine, ``right``
    is a dict ``header -> values per machine`` (in the drawn row order), ``bottom`` a dict
    ``set -> values per element`` written under the columns (in drawn order), ``counts`` the
    crossings written under every block. ``moved`` colours the labels of the re-sorted sets.
    """
    c = cell
    g = 0.55
    mrows = list(orders["machines"])
    mlab = s.sets["machines"].labels
    lines = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    x0 = 0.0
    xend = 0.0
    y_bottom = -(len(mrows) - 1) * c - c / 2
    for leaf in LEAVES:
        rel = s.relation(REL_OF[leaf])
        m = rel.matrix.toarray()
        cols = list(orders[leaf])
        lab = s.sets[leaf].labels
        xs = _scaled(orders[leaf])
        for jj, j in enumerate(cols):
            xc = x0 + jj * c
            for ii, i in enumerate(mrows):
                sty = "cell1" if m[i, j] else "cell0"
                lines.append(rf"\node[{sty}, minimum size={c * 10:.1f}mm] at ({xc:.3f},{-ii * c:.3f}) {{}};")
            col = "fcgreen!70!black" if moved in ("leaves", leaf) else "fcink"
            lines.append(rf"\node[matlbl, text={col}, anchor=south] at ({xc:.3f},{c / 2 + 0.02:.3f}) {{{lab[j]}}};")
            if top:
                lines.append(rf"\node[posl, anchor=south] at ({xc:.3f},{c / 2 + 0.30:.3f}) {{{_fmt(xs[j])}}};")
            if bottom is not None and leaf in bottom:
                vals = bottom[leaf]
                lines.append(rf"\node[bary, font=\tiny\sffamily, anchor=north] at ({xc:.3f},{y_bottom - 0.03:.3f}) {{{_fmt(vals[jj])}}};")
        xmid = x0 + (len(cols) - 1) * c / 2
        ytitle = c / 2 + (0.62 if top else 0.34)
        lines.append(rf"\node[layerlbl, font=\scriptsize\sffamily\bfseries, anchor=south] at ({xmid:.3f},{ytitle:.3f}) {{{rel.name}: {leaf}}};")
        if counts is not None:
            yc = y_bottom - (0.40 if bottom is not None else 0.05)
            lines.append(rf"\node[font=\scriptsize\sffamily, text=fcverm, anchor=north] at ({xmid:.3f},{yc:.3f}) {{{counts[rel.name]:.0f} crossings}};")
        xend = x0 + (len(cols) - 1) * c
        x0 = xend + c + g
    # machine labels and positions
    xm = _scaled(orders["machines"])
    for ii, i in enumerate(mrows):
        col = "fcgreen!70!black" if moved == "machines" else "fcink"
        lines.append(rf"\node[matlbl, text={col}, anchor=east] at ({-c / 2 - 0.02:.3f},{-ii * c:.3f}) {{{mlab[i]}}};")
        if left:
            lines.append(rf"\node[posl, anchor=east] at ({-c / 2 - 0.36:.3f},{-ii * c:.3f}) {{{_fmt(xm[i])}}};")
    if right is not None:
        xr = xend + c / 2 + 0.55
        for k, (head, vals) in enumerate(right.items()):
            xx = xr + k * 0.78
            lines.append(rf"\node[font=\tiny\sffamily\bfseries, text=fcink, anchor=south] at ({xx:.3f},{c / 2 + 0.02:.3f}) {{{head}}};")
            for ii in range(len(mrows)):
                v = vals[ii]
                txt = v if isinstance(v, str) else _fmt(float(v))
                lines.append(rf"\node[bary, font=\tiny\sffamily] at ({xx:.3f},{-ii * c:.3f}) {{{txt}}};")
    lines.append(r"\end{tikzpicture}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ 1 the star algorithm by hand
def fig_hand_recorded() -> None:
    """The tiny star in the recorded order (TikZ band, crossings under the blocks)."""
    s = _star()
    tr = _hand_trace()
    o = tr[0]["orders"]
    save_table("ch06_band_recorded", _band_tikz(s, o, top=False, counts=tr[0]["crossings"], cell=0.36))
    c = tr[0]["crossings"]
    num("ch06_hand_rec_uses", c["uses"])
    num("ch06_hand_rec_runs", c["runs"])
    num("ch06_hand_rec_needs", c["needs"])
    num("ch06_hand_rec_total", sum(c.values()))
    num("ch06_hand_n_links", sum(r.matrix.nnz for r in s.relations))


def fig_hand_centre() -> None:
    """Sweep 1, centre update: per-table barycentres and their mean."""
    s = _star()
    tr = _hand_trace()
    st = tr[1]
    o_before = tr[0]["orders"]
    rows = list(o_before["machines"])
    bt = st["b_tables"]
    b = st["b"]
    new_pos = np.empty(6, int)
    new_pos[st["orders"]["machines"]] = np.arange(6)
    right = {
        r"$b^{\mathrm{uses}}$": [bt["uses"][i] for i in rows],
        r"$b^{\mathrm{runs}}$": [bt["runs"][i] for i in rows],
        r"$b^{\mathrm{needs}}$": [bt["needs"][i] for i in rows],
        r"$b$": [b[i] for i in rows],
        "new": [str(new_pos[i] + 1) for i in rows],
    }
    save_table("ch06_band_centre", _band_tikz(s, o_before, top=True, right=right))
    lab = s.sets["machines"].labels
    for i in range(6):
        k = lab[i].lower()
        num(f"ch06_hand_b_{k}", round(float(b[i]), 2))
        for r in ("uses", "runs", "needs"):
            num(f"ch06_hand_b_{k}_{r}", round(float(bt[r][i]), 2))
    num("ch06_hand_centre_order", ", ".join(lab[i] for i in st["orders"]["machines"]))
    c = st["crossings"]
    num("ch06_hand_c1_uses", c["uses"])
    num("ch06_hand_c1_runs", c["runs"])
    num("ch06_hand_c1_needs", c["needs"])
    num("ch06_hand_c1_total", sum(c.values()))


def fig_hand_leaves() -> None:
    """Sweep 1, leaf update: column barycentres of the new machine positions."""
    s = _star()
    tr = _hand_trace()
    st = tr[1]
    o = st["orders"]
    bl = tr[2]["b_leaves"]
    bottom = {leaf: [bl[leaf][j] for j in o[leaf]] for leaf in LEAVES}
    save_table("ch06_band_leaves", _band_tikz(s, o, top=False, left=True, bottom=bottom,
                                              moved="machines"))
    after = tr[2]["orders"]
    save_table("ch06_band_sweep1", _band_tikz(s, after, top=False, counts=tr[2]["crossings"],
                                              moved="leaves"))
    for leaf in LEAVES:
        lab = s.sets[leaf].labels
        num(f"ch06_hand_order_{leaf}", ", ".join(lab[j] for j in after[leaf]))
    c = tr[2]["crossings"]
    num("ch06_hand_c2_uses", c["uses"])
    num("ch06_hand_c2_runs", c["runs"])
    num("ch06_hand_c2_needs", c["needs"])
    num("ch06_hand_c2_total", sum(c.values()))
    lab = s.sets["parts"].labels
    num("ch06_hand_bp_p1", round(float(bl["parts"][lab.index("P1")]), 2))
    num("ch06_hand_bp_p6", round(float(bl["parts"][lab.index("P6")]), 2))
    # the second sweep changes nothing: a fixed point
    same = all(np.array_equal(tr[2]["orders"][k], tr[4]["orders"][k]) for k in SETS)
    num("ch06_hand_fixed_point", same)
    lab_m = s.sets["machines"].labels
    b2 = tr[3]["b"]
    num("ch06_hand_b2_m6", round(float(b2[lab_m.index("M6")]), 2))
    num("ch06_hand_b2_m5", round(float(b2[lab_m.index("M5")]), 2))


def table_hand_trace() -> None:
    """Crossings per table after every half-step, with the package result as the last row."""
    s = _star()
    tr = _hand_trace(n_sweeps=2)
    m = CoCross(random_state=0).fit(s)
    rows = []
    names = ["recorded order", "sweep 1, centre", "sweep 1, leaves", "sweep 2, centre",
             "sweep 2, leaves"]
    for nm, st in zip(names, tr):
        c = st["crossings"]
        rows.append([nm, int(c["uses"]), int(c["runs"]), int(c["needs"]), int(sum(c.values()))])
    c = m.crossings_
    rows.append(["CoCross defaults", int(c["uses"]), int(c["runs"]), int(c["needs"]),
                 int(sum(c.values()))])
    save_table("ch06_hand_trace", latex_table(rows, ["half-step", "uses", "runs", "needs", "total"]))
    num("ch06_hand_cocross_uses", c["uses"])
    num("ch06_hand_cocross_runs", c["runs"])
    num("ch06_hand_cocross_needs", c["needs"])
    num("ch06_hand_cocross_total", sum(c.values()))
    # the package rule (pooled, balanced) gives the same centre order as one vote per table
    o = {k: np.arange(v.n) for k, v in s.sets.items()}
    same = all(np.array_equal(order.barycenter_update(s, "machines", o, rw), tr[1]["orders"]["machines"])
               for rw in ("none", "equal_mass", "inverse_size"))
    num("ch06_hand_rules_agree", same)
    sched = order.sweep_schedule(s)
    num("ch06_hand_schedule", ", ".join(sched))


def _draw_band(axs, s: Schema, orders: dict, counts: dict | None = None, row_title: str = "",
               show_cols: bool = True, all_rows: bool = False) -> None:
    """Draw the three tables of the tiny star in the given orders (one axes per table)."""
    mlab = s.sets["machines"].labels
    for ax, leaf in zip(axs, LEAVES):
        rel = s.relation(REL_OF[leaf])
        m = rel.matrix.toarray()[np.ix_(orders["machines"], orders[leaf])]
        ax.imshow(m, cmap=CMAP, vmin=0, vmax=1.6, aspect="equal", interpolation="nearest")
        ax.set_xticks(range(m.shape[1]))
        ax.set_xticklabels([s.sets[leaf].labels[j] for j in orders[leaf]] if show_cols else [],
                           fontsize=6, rotation=90)
        ax.set_yticks(range(m.shape[0]))
        ax.set_yticklabels([mlab[i] for i in orders["machines"]] if (all_rows or ax is axs[0]) else [],
                           fontsize=6)
        ax.tick_params(length=0, pad=1.5)
        ax.xaxis.tick_top()
        ax.set_xticks(np.arange(-0.5, m.shape[1]), minor=True)
        ax.set_yticks(np.arange(-0.5, m.shape[0]), minor=True)
        ax.grid(which="minor", color="white", linewidth=0.8)
        ax.tick_params(which="minor", length=0)
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(GRAY)
            sp.set_linewidth(0.5)
        if counts is not None:
            ax.set_xlabel(f"{counts[rel.name]:.0f}", fontsize=7, color=VERM, labelpad=2)
    if row_title:
        axs[0].set_ylabel(row_title, fontsize=7.5, color=INK, labelpad=4)


def fig_hand_sweeps() -> None:
    """The band after every half-step of the hand trace, and the package result."""
    s = _star()
    tr = _hand_trace(n_sweeps=1)
    m = CoCross(random_state=0).fit(s)
    stages = [("recorded", tr[0]["orders"], tr[0]["crossings"]),
              ("centre moved", tr[1]["orders"], tr[1]["crossings"]),
              ("leaves moved", tr[2]["orders"], tr[2]["crossings"]),
              ("CoCross", m.orders_, m.crossings_)]
    fig, axs = plt.subplots(2, 7, figsize=(FW, 2.9),
                            gridspec_kw={"width_ratios": [7, 4, 5, 1.6, 7, 4, 5], "wspace": 0.12,
                                         "hspace": 0.3})
    for ax in axs[:, 3]:
        ax.axis("off")
    for k, (name, o, c) in enumerate(stages):
        r, half = divmod(k, 2)
        row_axes = axs[r, 4 * half: 4 * half + 3]
        _draw_band(row_axes, s, o, c)
        row_axes[1].set_title(f"({'abcd'[k]}) {name}, {sum(c.values()):.0f} crossings", fontsize=7.5,
                              color=INK, pad=17)
    save(fig, "ch06_hand_sweeps")


def fig_star_convergence() -> None:
    """A realistic star: objective after every sweep, 2016 settings against the defaults."""
    s, truth = datasets.make_star(80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0)
    runs = {
        "2016 rule: recorded start, 1/N": CoCross(init="identity", n_init=1, relation_weighting="inverse_size",
                                                  max_iter=30, patience=30, random_state=0),
        "random start, equal mass": CoCross(init="random", n_init=1, max_iter=30, patience=30,
                                            random_state=0),
        "spectral start, equal mass": CoCross(init="spectral", n_init=1, max_iter=30, patience=30,
                                              random_state=0),
    }
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FW, 2.0), gridspec_kw={"wspace": 0.38})
    cols = [ORANGE, GRAY, VERM]
    for (name, est), col in zip(runs.items(), cols):
        est.fit(s)
        h = np.array(est.history_)
        ax.plot(np.arange(len(h)), h, "-o", ms=2.5, lw=1.2, color=col, label=name)
    for k in range(10):
        est = CoCross(init="random", n_init=1, max_iter=30, patience=30, random_state=100 + k).fit(s)
        h = np.array(est.history_)
        ax.plot(np.arange(len(h)), h, "-", lw=0.5, color=GRAY, alpha=0.4, zorder=0)
    planted = metrics.total_objective(s, truth["orders"]) if "orders" in truth else None
    if planted is not None:
        ax.axhline(planted, color=GREEN, lw=0.8, ls="--")
        ax.text(30, planted, "planted orders", color=GREEN, fontsize=6.5, ha="right", va="bottom")
        num("ch06_star_planted", planted)
    ax.set_xlabel("sweep")
    ax.set_ylabel("sum of crossing ratios")
    ax.legend(frameon=False, fontsize=6, loc="upper right", bbox_to_anchor=(1.04, 1.04), handlelength=1.5)
    ax.set_xlim(-0.5, 30.5)
    ax.set_ylim(1.7, 2.25)
    for name, est in runs.items():
        key = {"2016 rule: recorded start, 1/N": "rec", "random start, equal mass": "rand",
               "spectral start, equal mass": "spec"}[name]
        num(f"ch06_star_conv_{key}_start", est.history_[0])
        num(f"ch06_star_conv_{key}_end", min(est.history_))
        num(f"ch06_star_conv_{key}_sweeps", int(np.argmin(est.history_)))
    # time per sweep against the number of links
    sizes = [250, 500, 1000, 2000, 4000]
    links, tps = [], []
    for n in sizes:
        st, _ = datasets.make_star(n, (n // 2, n // 3, n // 2), n_blocks=8, density=min(0.6, 40 / (n // 2)),
                                   noise=2.0 / n, random_state=0)
        est = CoCross(init="identity", n_init=1, max_iter=5, patience=5, relation_weighting="inverse_size",
                      random_state=0)
        t0 = time.perf_counter()
        est.fit(st)
        dt = time.perf_counter() - t0
        links.append(sum(r.matrix.nnz for r in st.relations))
        tps.append(dt / max(est.n_iter_, 1))
    links = np.array(links)
    tps = np.array(tps)
    ax2.loglog(links, tps, "o-", color=BLUE, ms=3, lw=1.2)
    ref = tps[0] * links / links[0]
    ax2.loglog(links, ref, "--", color=GRAY, lw=0.8)
    ax2.text(links[-1], ref[-1], "linear", fontsize=6.5, color=GRAY, ha="right", va="bottom")
    from matplotlib.ticker import NullFormatter
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_xlabel("links in the schema")
    ax2.set_ylabel("seconds per sweep")
    slope = np.polyfit(np.log(links), np.log(tps), 1)[0]
    num("ch06_star_time_slope", round(float(slope), 2))
    num("ch06_star_time_links_max", int(links[-1]))
    num("ch06_star_time_max", round(float(tps[-1]), 3))
    num("ch06_star_n_links", sum(r.matrix.nnz for r in s.relations))
    save(fig, "ch06_star_convergence")


# ------------------------------------------------------------------ 2 from a star to any schema
def _tiny_shape(edges: list[tuple[str, str]]) -> Schema:
    s = Schema()
    rng = np.random.default_rng(0)
    for a, b in edges:
        s.add_relation(a, b, (rng.random((4, 4)) < 0.5).astype(float) + np.eye(4), name=f"{a}{b}")
    return s


SHAPES = {
    "star": ([("C", "L1"), ("C", "L2"), ("C", "L3")],
             {"C": (0, 0), "L1": (-0.95, 0.85), "L2": (0.95, 0.85), "L3": (0, -1.05)}),
    "chain": ([("A", "B"), ("B", "C"), ("C", "D")],
              {"A": (0, 1.2), "B": (0, 0.4), "C": (0, -0.4), "D": (0, -1.2)}),
    "tree": ([("R", "X"), ("R", "Y"), ("X", "Z"), ("X", "W")],
             {"R": (0, 1.05), "X": (-0.55, 0.0), "Y": (0.75, 0.0), "Z": (-1.05, -1.05), "W": (0.0, -1.05)}),
    "cycle": ([("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
              {"A": (-0.65, 0.65), "B": (0.65, 0.65), "C": (0.65, -0.65), "D": (-0.65, -0.65)}),
}


def fig_schedules() -> None:
    """Sweep schedules of a star, a chain, a tree and a cycle (generated TikZ)."""
    parts = []
    for k, (shape, (edges, pos)) in enumerate(SHAPES.items()):
        s = _tiny_shape(edges)
        sched = order.sweep_schedule(s)
        visits: dict[str, list[int]] = {}
        for step, nm in enumerate(sched, start=1):
            visits.setdefault(nm, []).append(step)
        lines = [r"\begin{tikzpicture}[x=0.78cm,y=0.72cm]"]
        for nm, (x, y) in pos.items():
            lines.append(rf"\node[setn, minimum width=6mm, minimum height=4.6mm, inner sep=1.5pt, font=\scriptsize\sffamily] ({nm}) at ({x},{y}) {{{nm}}};")
        for a, b in edges:
            lines.append(rf"\draw[rel] ({a}) -- ({b});")
        for nm, (x, y) in pos.items():
            side = "right" if x >= 0 else "left"
            if shape == "chain":
                side = "right"
            lab = ", ".join(str(v) for v in visits.get(nm, []))
            lines.append(rf"\node[font=\scriptsize\sffamily\bfseries, text=fcverm, {side}=1pt of {nm}] {{{lab}}};")
        lines.append(rf"\node[font=\footnotesize\sffamily, text=fcink] at (0,-1.75) {{{shape}}};")
        lines.append(r"\end{tikzpicture}")
        parts.append("\n".join(lines))
        num(f"ch06_sched_{shape}", ", ".join(sched))
        num(f"ch06_sched_{shape}_len", len(sched))
        num(f"ch06_sched_{shape}_kind", s.kind())
    save_table("ch06_schedules", "\\hfill\n".join(parts) + "\n")


def fig_chain_propagation() -> None:
    """A chain from a random start: crossing ratio of every relation after every update."""
    s, truth = datasets.make_chain((40, 50, 30, 40), n_blocks=4, noise=0.05, random_state=1)
    rng = np.random.default_rng(3)
    o = order.random_orders(s, rng)
    sched = order.sweep_schedule(s)
    ratios = {r.name: [metrics.relation_crossings(r, o, normalized=True)] for r in s.relations}
    ticks = ["start"]
    for _sweep in range(2):
        for nm in sched:
            o[nm] = order.barycenter_update(s, nm, o)
            for r in s.relations:
                ratios[r.name].append(metrics.relation_crossings(r, o, normalized=True))
            ticks.append(nm)
    fig, ax = plt.subplots(figsize=(FW, 2.1))
    cols = [BLUE, VERM, GREEN]
    for (name, vals), col in zip(ratios.items(), cols):
        ax.plot(range(len(vals)), vals, "-o", ms=3, lw=1.2, color=col, label=f"relation {name}")
    ax.axvline(len(sched) + 0.5, color=GRAY, lw=0.6, ls=":")
    ax.text(len(sched) / 2 + 0.5, 1.07, "sweep 1", ha="center", fontsize=7, color=GRAY)
    ax.text(len(sched) * 1.5 + 0.5, 1.07, "sweep 2", ha="center", fontsize=7, color=GRAY)
    ax.set_xticks(range(len(ticks)))
    ax.set_xticklabels(ticks, fontsize=7)
    ax.set_xlabel("set updated at this step")
    ax.set_ylabel("crossing ratio")
    ax.set_ylim(0, 1.15)
    ax.legend(frameon=False, fontsize=7, loc="lower left")
    save(fig, "ch06_chain_propagation")
    names = [r.name for r in s.relations]
    num("ch06_chain_sched", ", ".join(sched))
    for nm in names:
        key = nm.replace("-", "")
        num(f"ch06_chain_{key}_start", ratios[nm][0])
        num(f"ch06_chain_{key}_step1", ratios[nm][1])
        num(f"ch06_chain_{key}_end", ratios[nm][-1])
    num("ch06_chain_relnames", ", ".join(names))


def fig_cycle_damping() -> None:
    """A twisted cycle: objective after every sweep with and without damping."""
    s, truth = datasets.make_cycle((30, 40, 30, 40), twist=True, noise=0.05, random_state=3)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FW, 2.0), gridspec_kw={"wspace": 0.38,
                                                                          "width_ratios": [1.4, 1]})
    cols = {0.0: VERM, 0.3: BLUE, 0.6: GREEN}
    for d, col in cols.items():
        m = CoCross(init="random", n_init=1, damping=d, max_iter=25, patience=25, random_state=3).fit(s)
        h = np.array(m.history_)
        ax.plot(range(len(h)), h, "-o", ms=2.2, lw=1.1, color=col, label=f"damping {d:g}")
        num(f"ch06_cyc_d{int(d * 10)}_best", h.min())
        num(f"ch06_cyc_d{int(d * 10)}_moves", int(np.sum(np.abs(np.diff(h)) > 1e-9)))
    ax.set_xlabel("sweep")
    ax.set_ylabel("sum of crossing ratios")
    ax.set_ylim(1.6, 2.3)
    ax.legend(frameon=False, fontsize=6.5)
    # many seeds: how often do the sweeps still move in the last five sweeps, and where do they end
    res = {d: {"moving": 0, "best": []} for d in cols}
    n_seeds = 20
    for seed in range(n_seeds):
        st, _ = datasets.make_cycle((30, 40, 30, 40), twist=True, noise=0.05, random_state=seed)
        for d in cols:
            m = CoCross(init="random", n_init=1, damping=d, max_iter=25, patience=25,
                        random_state=seed).fit(st)
            h = np.array(m.history_)
            res[d]["moving"] += int(np.any(np.abs(np.diff(h[-6:])) > 1e-9))
            res[d]["best"].append(h.min())
    xs = np.arange(len(cols))
    best = [np.mean(res[d]["best"]) for d in cols]
    ax2.bar(xs, best, 0.55, color=[cols[d] for d in cols], alpha=0.8)
    for x, d, b in zip(xs, cols, best):
        ax2.text(x, b + 0.01, f"{res[d]['moving']}/{n_seeds}", ha="center", va="bottom",
                 fontsize=6.5, color=INK)
    ax2.set_xticks(xs)
    ax2.set_xticklabels([f"{d:g}" for d in cols])
    ax2.set_xlabel("damping")
    ax2.set_ylabel(f"mean best objective, {n_seeds} cycles", fontsize=7)
    ax2.set_ylim(1.6, max(best) + 0.18)
    save(fig, "ch06_cycle_damping")
    for d in cols:
        num(f"ch06_cyc_seeds_d{int(d * 10)}_moving", int(res[d]["moving"]))
        num(f"ch06_cyc_seeds_d{int(d * 10)}_best", float(np.mean(res[d]["best"])))
    num("ch06_cyc_seeds", n_seeds)
    num("ch06_cyc_kind", s.kind())
    num("ch06_cyc_frustrated", bool(truth["frustrated"]))


# ------------------------------------------------------------------ 3 starting points
def fig_spectral_start() -> None:
    """The joint spectral start of a chain: every set in its spectral order, coloured by block."""
    s, truth = datasets.make_chain((40, 50, 30, 40), n_blocks=4, noise=0.05, random_state=1)
    starts = {"random start": order.random_orders(s, np.random.default_rng(0)),
              "joint spectral start": order.spectral_orders(s)}
    fig, axs = plt.subplots(1, 2, figsize=(FW, 1.65), gridspec_kw={"wspace": 0.12})
    pal = [BLUE, VERM, GREEN, ORANGE, PURPLE]
    names = list(s.sets)
    for ax, (title, o) in zip(axs, starts.items()):
        for k, nm in enumerate(names):
            lab = truth["labels"][nm][o[nm]]
            x = np.arange(len(lab)) / max(len(lab) - 1, 1)
            ax.scatter(x, np.full(len(x), -k), c=[pal[v % len(pal)] for v in lab], s=9, marker="s",
                       linewidths=0)
        ax.set_yticks(-np.arange(len(names)))
        ax.set_yticklabels([f"set {nm}" for nm in names] if ax is axs[0] else [])
        ax.set_xlabel("scaled position in the order")
        ax.set_ylim(-len(names) + 0.4, 0.6)
        ax.set_xlim(-0.03, 1.03)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        tot = metrics.total_objective(s, o)
        cont = np.mean([datasets.block_contiguity(o[nm], truth["labels"][nm]) for nm in names])
        ax.set_title(f"{title}: objective {tot:.2f}", fontsize=7.5)
        key = "rand" if "random" in title else "spec"
        num(f"ch06_spec_{key}_obj", tot)
        num(f"ch06_spec_{key}_contig", cont)
    m = CoCross(random_state=0).fit(s)
    num("ch06_spec_final_obj", m.objective_)
    save(fig, "ch06_spectral_start")


def fig_multistart() -> None:
    """Restarts on a noisy star: final objectives of random starts against the spectral start."""
    s, _ = datasets.make_star(80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0)
    n_runs = 40
    finals = np.array([CoCross(init="random", n_init=1, random_state=k).fit(s).objective_
                       for k in range(n_runs)])
    spec = CoCross(init="spectral", n_init=1, random_state=0).fit(s).objective_
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FW, 1.9), gridspec_kw={"wspace": 0.38})
    rng = np.random.default_rng(0)
    ax.scatter(finals, rng.uniform(-0.25, 0.25, n_runs), s=10, color=GRAY, alpha=0.8,
               label="random starts")
    ax.axvline(spec, color=VERM, lw=1.2)
    ax.text(spec + 0.002, 0.42, "spectral start", color=VERM, fontsize=6.5, ha="left")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.5, 0.55)
    ax.set_xlabel("objective after the sweeps")
    # expected best of k random starts (resampling the forty runs)
    ks = np.arange(1, 17)
    exp_best = [np.mean([rng.choice(finals, k, replace=False).min() for _ in range(400)]) for k in ks]
    ax2.plot(ks, exp_best, "-o", ms=2.5, color=GRAY, label="best of k random starts")
    ax2.axhline(spec, color=VERM, lw=1.0, label="one spectral start")
    with_spec = [CoCross(init="spectral", n_init=int(k), random_state=0).fit(s).objective_ for k in (1, 4, 8, 16)]
    ax2.plot([1, 4, 8, 16], with_spec, "D", color=BLUE, ms=3.5, label="CoCross, n_init = k")
    ax2.set_xlabel("number of runs k")
    ax2.set_ylabel("objective")
    ax2.legend(frameon=False, fontsize=6.5)
    save(fig, "ch06_multistart")
    num("ch06_ms_runs", n_runs)
    num("ch06_ms_min", finals.min())
    num("ch06_ms_max", finals.max())
    num("ch06_ms_median", float(np.median(finals)))
    num("ch06_ms_spec", spec)
    num("ch06_ms_best8", float(exp_best[7]))
    num("ch06_ms_share_below_spec", int(np.sum(finals < spec - 1e-9)))
    num("ch06_ms_cocross8", with_spec[2])
    num("ch06_ms_cocross16", with_spec[3])


# ------------------------------------------------------------------ 4 refinement and scale
def _three_shapes(seed: int = 0) -> dict[str, Schema]:
    return {
        "star": datasets.make_star(80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=seed)[0],
        "chain": datasets.make_chain((40, 50, 30, 40), n_blocks=4, noise=0.12, random_state=seed)[0],
        "cycle": datasets.make_cycle((30, 40, 30, 40), twist=True, noise=0.05, random_state=seed)[0],
    }


def fig_refine() -> None:
    """Objective and time of the sweeps alone and with the three refinements, on three shapes."""
    shapes = _three_shapes()
    variants = [None, "adjacent", "sifting", "max"]
    vnames = ["sweeps only", "adjacent", "sifting", "sifting + min-max"]
    obj = np.zeros((len(shapes), len(variants)))
    tim = np.zeros_like(obj)
    worst = np.zeros_like(obj)
    for i, (nm, s) in enumerate(shapes.items()):
        for j, v in enumerate(variants):
            t0 = time.perf_counter()
            m = CoCross(refine=v, random_state=0).fit(s)
            tim[i, j] = time.perf_counter() - t0
            obj[i, j] = m.objective_
            ec = refine.element_crossings(s, m.orders_, normalized=True)
            worst[i, j] = max(float(np.max(v_)) for v_ in ec.values())
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FW, 1.95), gridspec_kw={"wspace": 0.4})
    xs = np.arange(len(shapes))
    cols = [GRAY, SKY, BLUE, VERM]
    wbar = 0.2
    for j in range(len(variants)):
        rel = obj[:, j] / obj[:, 0]
        ax.bar(xs + (j - 1.5) * wbar, 100 * (rel - 1), wbar, color=cols[j], label=vnames[j])
        ax2.bar(xs + (j - 1.5) * wbar, 100 * (worst[:, j] / worst[:, 0] - 1), wbar, color=cols[j])
    for a in (ax, ax2):
        a.set_xticks(xs)
        a.set_xticklabels(list(shapes))
        a.axhline(0, color=INK, lw=0.6)
    ax.set_ylabel("objective change, %")
    ax2.set_ylabel("worst element change, %")
    ax.legend(frameon=False, fontsize=6, loc="lower left", ncol=1)
    save(fig, "ch06_refine")
    rows = []
    for i, nm in enumerate(shapes):
        rows.append([nm] + [f"{obj[i, j]:.3f}" for j in range(len(variants))]
                    + [f"{tim[i, 0]:.2f}", f"{tim[i, 2]:.2f}", f"{tim[i, 3]:.2f}"])
        for j, v in enumerate(variants):
            num(f"ch06_ref_{nm}_{v or 'none'}", obj[i, j])
            num(f"ch06_ref_{nm}_{v or 'none'}_worst", worst[i, j])
            num(f"ch06_ref_{nm}_{v or 'none'}_time", round(tim[i, j], 2))
        num(f"ch06_ref_{nm}_sift_pct", round(100 * (obj[i, 2] / obj[i, 0] - 1), 1))
        num(f"ch06_ref_{nm}_max_worst_pct", round(100 * (worst[i, 3] / worst[i, 2] - 1), 1))
        num(f"ch06_ref_{nm}_max_obj_pct", round(100 * (obj[i, 3] / obj[i, 2] - 1), 1))
    save_table("ch06_refine_table", latex_table(
        rows, ["schema", "sweeps", "adjacent", "sifting", "+ min-max", "t sweeps", "t sifting", "t min-max"],
        align="lrrrrrrr"))


def fig_multilevel() -> None:
    """Time and objective against size for many small blocks: random start, spectral, multilevel."""
    sizes = [400, 800, 1600, 3200]
    res = {k: {"t": [], "obj": []} for k in ("random", "spectral", "multilevel")}
    links = []
    for n in sizes:
        s, _ = datasets.make_chain((n, n, n), n_blocks=n // 25, density=0.5, noise=1.0 / n, random_state=0)
        links.append(sum(r.matrix.nnz for r in s.relations))
        for k, est in (("random", CoCross(init="random", n_init=1, random_state=0)),
                       ("spectral", CoCross(n_init=1, random_state=0)),
                       ("multilevel", CoCross(n_init=1, multilevel=200, random_state=0))):
            t0 = time.perf_counter()
            est.fit(s)
            res[k]["t"].append(time.perf_counter() - t0)
            res[k]["obj"].append(est.objective_ / len(s.relations))
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FW, 1.95), gridspec_kw={"wspace": 0.4})
    cols = {"random": GRAY, "spectral": VERM, "multilevel": BLUE}
    for k, col in cols.items():
        ax.plot(sizes, res[k]["obj"], "-o", ms=3, color=col, label=f"{k} start" if k != "multilevel" else k)
        ax2.loglog(sizes, res[k]["t"], "-o", ms=3, color=col)
    from matplotlib.ticker import NullFormatter, ScalarFormatter
    ax2.yaxis.set_minor_formatter(NullFormatter())
    for a in (ax2,):
        a.xaxis.set_minor_formatter(NullFormatter())
        a.xaxis.set_major_formatter(ScalarFormatter())
        a.set_xticks(sizes)
        a.set_xticklabels([str(v) for v in sizes])
    ax.set_xscale("log")
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xticks(sizes)
    ax.set_xticklabels([str(v) for v in sizes])
    ax.set_xlabel("elements per set")
    ax2.set_xlabel("elements per set")
    ax.set_ylabel("mean crossing ratio")
    ax2.set_ylabel("seconds per fit")
    ax.legend(frameon=False, fontsize=6.5)
    save(fig, "ch06_multilevel")
    for k in cols:
        num(f"ch06_ml_{k}_obj_max", res[k]["obj"][-1])
        num(f"ch06_ml_{k}_obj_min", res[k]["obj"][0])
        num(f"ch06_ml_{k}_t_max", round(res[k]["t"][-1], 2))
    num("ch06_ml_links_max", links[-1])
    num("ch06_ml_blocks_max", sizes[-1] // 25)


# ------------------------------------------------------------------ 5 reading the fitted model
def fig_fitted_star() -> None:
    """The fitted tiny star as a mosaic of its three tables (the view of the package)."""
    s = _star()
    m = CoCross(random_state=0).fit(s)
    fig = viz.mosaic(m, figsize=(FW, 2.3))
    fig.suptitle("")
    for ax in fig.axes:
        if ax.get_title().startswith("3 relations"):
            ax.set_title("")
    save(fig, "ch06_fitted_star")
    num("ch06_fit_objective", m.objective_)
    num("ch06_fit_n_iter", m.n_iter_)
    num("ch06_fit_ratio_uses", m.crossing_ratios_["uses"])
    num("ch06_fit_hist_len", len(m.history_))


# ------------------------------------------------------------------ 6 targeted co-ordering
def _targeted_variants() -> dict[str, Schema]:
    base = _star()
    out = {"all tables core": base}
    s = _star()
    s.relation("needs").role = "context"
    s.relation("needs").coupling = 0.3
    out["tools as context (0.3)"] = s
    s = _star()
    s.relation("runs").role = "supplementary"
    out["operators supplementary"] = s
    s = _star()
    s.anchor("machines", target=-rx.MACHINE_CAPACITY, strength=2.0)
    out["machines anchored by capacity"] = s
    return out


def fig_targeted() -> None:
    """The tiny star under four role settings."""
    variants = _targeted_variants()
    fig, axs = plt.subplots(2, 7, figsize=(FW, 2.9),
                            gridspec_kw={"width_ratios": [7, 4, 5, 1.6, 7, 4, 5], "wspace": 0.12,
                                         "hspace": 0.3})
    for ax in axs[:, 3]:
        ax.axis("off")
    base_c = None
    for k, (name, s) in enumerate(variants.items()):
        m = CoCross(random_state=0).fit(s)
        r, half = divmod(k, 2)
        row_axes = axs[r, 4 * half: 4 * half + 3]
        _draw_band(row_axes, s, m.orders_, m.crossings_)
        tot = sum(m.crossings_.values())
        row_axes[1].set_title(f"({'abcd'[k]}) {name}", fontsize=7.5, color=INK, pad=17)
        key = ["core", "context", "supp", "anchor"][k]
        num(f"ch06_tg_{key}_total", tot)
        for rel in ("uses", "runs", "needs"):
            num(f"ch06_tg_{key}_{rel}", m.crossings_[rel])
        num(f"ch06_tg_{key}_machines", ", ".join(m.labels("machines")))
        if k == 0:
            base_c = tot
    save(fig, "ch06_targeted")


# ------------------------------------------------------------------ 7 keeping modules whole
def _dsm_panel(ax, m: np.ndarray, o: np.ndarray, labels: np.ndarray, cells=None, title: str = "") -> None:
    pal = [BLUE, VERM, GREEN, ORANGE, GRAY]
    mm = m[np.ix_(o, o)]
    ax.imshow(mm, cmap=CMAP, vmin=0, vmax=1.6, interpolation="nearest", aspect="equal")
    n = len(o)
    lab = labels[o]
    for k in range(n):
        ax.add_patch(plt.Rectangle((-2.6, k - 0.5), 1.6, 1, color=pal[lab[k] % len(pal)], clip_on=False, lw=0))
        ax.add_patch(plt.Rectangle((k - 0.5, -2.6), 1, 1.6, color=pal[lab[k] % len(pal)], clip_on=False, lw=0))
    if cells is not None:
        b = cells.boundaries
        for a, z in zip(b[:-1], b[1:]):
            ax.add_patch(plt.Rectangle((a - 0.5, a - 0.5), z - a, z - a, fill=False, ec=VERM, lw=1.0))
    ax.set_xlim(-2.8, n - 0.5)
    ax.set_ylim(n - 0.5, -2.8)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(title, fontsize=7.5, color=INK)


def _dsm(seed: int = 0, buses: int = 2):
    s, truth = datasets.make_dsm(random_state=seed, buses=buses)
    lab = truth["labels"]["component"]
    return s, truth, lab


def fig_dsm_breakup() -> None:
    """A planted DSM in its planted order and in the order of CoCross."""
    s, truth, lab = _dsm(0)
    rel = s.relations[0]
    m = rel.matrix.toarray()
    planted = truth["orders"]["component"]
    model = CoCross(random_state=0).fit(s)
    o = model.orders_["component"]
    fig, axs = plt.subplots(1, 2, figsize=(FW, 2.5), gridspec_kw={"wspace": 0.12})
    obj_p = metrics.total_objective(s, {"component": planted})
    _dsm_panel(axs[0], m, planted, lab, title="(a) planted order")
    _dsm_panel(axs[1], m, o, lab, title=f"(b) CoCross: contiguity {datasets.block_contiguity(o, lab):.2f}")
    save(fig, "ch06_dsm_breakup")
    num("ch06_dsm_n", s.sets["component"].n)
    num("ch06_dsm_links", int(rel.matrix.nnz // 2))
    num("ch06_dsm_planted_ratio", obj_p)
    num("ch06_dsm_cocross_ratio", model.objective_)
    num("ch06_dsm_cocross_contig", datasets.block_contiguity(o, lab))
    num("ch06_dsm_n_buses", len(truth["buses"]))


def fig_cohesive() -> None:
    """Cohesive order with grouping efficacy and with modularity as the cell objective."""
    s, truth, lab = _dsm(0)
    m = s.relations[0].matrix.toarray()
    model = CoCross(random_state=0).fit(s)
    fig, axs = plt.subplots(1, 2, figsize=(FW, 2.5), gridspec_kw={"wspace": 0.12})
    for ax, objv, tag in zip(axs, ("efficacy", "modularity"), "ab"):
        t0 = time.perf_counter()
        res = cx_cells.cohesive_order(model, objective=objv)
        dt = time.perf_counter() - t0
        o = res.orders_["component"]
        contig = datasets.block_contiguity(o, lab)
        _dsm_panel(ax, m, o, lab, cells=res.cells_["component"],
                   title=f"({tag}) {objv}: contiguity {contig:.2f}")
        num(f"ch06_coh_{objv}_ratio", res.objective_)
        num(f"ch06_coh_{objv}_contig", contig)
        num(f"ch06_coh_{objv}_cells", res.cells_["component"].n_cells)
        num(f"ch06_coh_{objv}_buses", len(res.buses_["component"]))
        num(f"ch06_coh_{objv}_time", round(dt, 2))
        num(f"ch06_coh_{objv}_rounds", res.n_iter_)
        if objv == "modularity":
            found = set(int(b) for b in res.buses_["component"])
            num("ch06_coh_buses_exact", found == set(int(b) for b in truth["buses"]))
    save(fig, "ch06_cohesive")


def table_cohesive_seeds() -> None:
    """CoCross against cohesive order on ten DSMs, with and without buses."""
    rows = []
    for buses in (2, 0):
        acc = {k: {"ratio": [], "contig": []} for k in ("planted", "CoCross", "efficacy", "modularity")}
        for seed in range(10):
            s, truth, lab = _dsm(seed, buses=buses)
            planted = truth["orders"]["component"]
            acc["planted"]["ratio"].append(metrics.total_objective(s, {"component": planted}))
            acc["planted"]["contig"].append(1.0)
            model = CoCross(random_state=0).fit(s)
            acc["CoCross"]["ratio"].append(model.objective_)
            acc["CoCross"]["contig"].append(datasets.block_contiguity(model.orders_["component"], lab))
            for objv in ("efficacy", "modularity"):
                res = cx_cells.cohesive_order(model, objective=objv)
                acc[objv]["ratio"].append(res.objective_)
                acc[objv]["contig"].append(datasets.block_contiguity(res.orders_["component"], lab))
        for k, v in acc.items():
            name = {"efficacy": "cohesive, efficacy", "modularity": "cohesive, modularity"}.get(k, k)
            rows.append([f"{buses} buses" if k == "planted" else "", name, f"{np.mean(v['ratio']):.3f}",
                         f"{np.mean(v['contig']):.2f}", f"{np.min(v['contig']):.2f}"])
            num(f"ch06_cs_b{buses}_{k}_ratio", float(np.mean(v["ratio"])))
            num(f"ch06_cs_b{buses}_{k}_contig", float(np.mean(v["contig"])))
            num(f"ch06_cs_b{buses}_{k}_contig_min", float(np.min(v["contig"])))
    save_table("ch06_cohesive_seeds", latex_table(
        rows, ["DSM", "order", "crossing ratio", "contiguity, mean", "contiguity, min"], align="llrrr"))


def fig_minmax() -> None:
    """Min-max refinement on a star: per-element crossings before and after."""
    s, _ = datasets.make_star(80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0)
    model = CoCross(random_state=0).fit(s)
    o_sift = refine.refine_orders(s, model.orders_, method="sifting")
    t0 = time.perf_counter()
    o_max = refine.refine_orders(s, o_sift, method="sifting", objective="max")
    dt = time.perf_counter() - t0
    e0 = refine.element_crossings(s, o_sift, normalized=True)
    e1 = refine.element_crossings(s, o_max, normalized=True)
    fig, axs = plt.subplots(1, 2, figsize=(FW, 1.95), gridspec_kw={"wspace": 0.35, "width_ratios": [1.5, 1]})
    ax = axs[0]
    v0 = np.sort(e0["object"])[::-1]
    v1 = np.sort(e1["object"])[::-1]
    k = 25
    ax.plot(np.arange(1, k + 1), v0[:k], "-o", ms=2.5, color=GRAY, label="after sifting")
    ax.plot(np.arange(1, k + 1), v1[:k], "-o", ms=2.5, color=VERM, label="after min-max")
    ax.set_xlabel("objects, most entangled first")
    ax.set_ylabel("crossings per object")
    ax.legend(frameon=False, fontsize=6.5)
    ax2 = axs[1]
    names = list(s.sets)
    mx0 = [float(np.max(e0[nm])) for nm in names]
    mx1 = [float(np.max(e1[nm])) for nm in names]
    xs = np.arange(len(names))
    ax2.bar(xs - 0.18, mx0, 0.36, color=GRAY, label="sifting")
    ax2.bar(xs + 0.18, mx1, 0.36, color=VERM, label="min-max")
    ax2.set_xticks(xs)
    ax2.set_xticklabels(names, fontsize=6.5)
    ax2.set_ylabel("largest count in the set", fontsize=7)
    save(fig, "ch06_minmax")
    obj0 = metrics.total_objective(s, o_sift)
    obj1 = metrics.total_objective(s, o_max)
    w0 = max(mx0)
    w1 = max(mx1)
    num("ch06_mm_worst_before", w0)
    num("ch06_mm_worst_after", w1)
    num("ch06_mm_worst_pct", round(100 * (w1 / w0 - 1), 1))
    num("ch06_mm_obj_before", obj0)
    num("ch06_mm_obj_after", obj1)
    num("ch06_mm_obj_pct", round(100 * (obj1 / obj0 - 1), 2))
    num("ch06_mm_time", round(dt, 1))
    num("ch06_mm_top10_before", float(v0[:10].mean()))
    num("ch06_mm_top10_after", float(v1[:10].mean()))


def fig_cohesive_sketch() -> None:
    """Didactic TikZ sketch of the three steps of the cell-preserving co-ordering."""
    labels = ["a1", "a2", "a3", "b1", "b2", "c1", "c2", "d1", "d2", "d3"]
    mod = {"a": [0, 1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8, 9]}
    n = len(labels)
    w = np.zeros((n, n), int)
    for mem in mod.values():
        for i in mem:
            for j in mem:
                w[i, j] = 1
    for i, j in ((2, 3), (6, 7)):  # a3-b1 and c2-d1 link neighbouring modules
        w[i, j] = w[j, i] = 1
    ix = {lab: k for k, lab in enumerate(labels)}
    panels = [
        (["a1", "a2", "b1", "a3", "b2", "c1", "d1", "c2", "d2", "d3"], [0, 4, 5, 8, 10],
         r"1. cut into cells;\\b1 and d1 move"),
        (["c2", "c1", "a3", "a1", "a2", "b2", "b1", "d2", "d1", "d3"], [0, 2, 5, 7, 10],
         r"2. order the cells\\as units"),
        (["a1", "a2", "a3", "b1", "b2", "c1", "c2", "d1", "d2", "d3"], [0, 3, 5, 7, 10],
         r"3. order the members\\inside every cell"),
    ]
    c = 0.27
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    for p, (o, bounds, title) in enumerate(panels):
        x0 = p * 4.15
        for a, la in enumerate(o):
            for b, lb in enumerate(o):
                sty = "cell1" if w[ix[la], ix[lb]] else "cell0"
                out.append(rf"\node[{sty}, minimum size=2.6mm] at ({x0 + b * c:.3f},{-a * c:.3f}) {{}};")
            out.append(rf"\node[matlbl, anchor=east] at ({x0 - c / 2 - 0.02:.3f},{-a * c:.3f}) {{{la}}};")
            out.append(rf"\node[matlbl, anchor=south, rotate=90, anchor=west] at ({x0 + a * c:.3f},{c / 2 + 0.03:.3f}) {{{la}}};")
        for s0, s1 in zip(bounds[:-1], bounds[1:]):
            out.append(rf"\draw[cellframe] ({x0 + (s0 - 0.5) * c:.3f},{-(s0 - 0.5) * c:.3f}) rectangle "
                       rf"({x0 + (s1 - 0.5) * c:.3f},{-(s1 - 0.5) * c:.3f});")
        out.append(rf"\node[font=\scriptsize\sffamily, align=center, anchor=north] at ({x0 + 4.5 * c:.3f},{-n * c:.3f}) {{{title}}};")
        if p < 2:
            out.append(rf"\draw[arrow] ({x0 + n * c + 0.1:.3f},{-4.5 * c:.3f}) -- ({x0 + 4.15 - 0.55:.3f},{-4.5 * c:.3f});")
    out.append(r"\end{tikzpicture}")
    save_table("ch06_cohesive_sketch", "\n".join(out) + "\n")


def num_minmax_dsm() -> None:
    """Min-max refinement from the CoCross orders on DSMs without buses (three seeds)."""
    for seed in range(3):
        s, _ = datasets.make_dsm(random_state=seed, buses=0)
        m = CoCross(random_state=0).fit(s)
        o2 = refine.refine_orders(s, m.orders_, objective="max")
        e1 = refine.element_crossings(s, m.orders_, normalized=True)["component"].max()
        e2 = refine.element_crossings(s, o2, normalized=True)["component"].max()
        num(f"ch06_mmdsm_s{seed}_pct", round(100 * (e2 / e1 - 1), 1))
        num(f"ch06_mmdsm_s{seed}_obj_pct",
            round(100 * (metrics.total_objective(s, o2) / metrics.total_objective(s, m.orders_) - 1), 1))


def num_atkins_start() -> None:
    """Atkins' seriation as a start for CoCross on the machine-part table."""
    from cocross import seriate

    s = rx.schema(element_weights=False)
    at = seriate.seriate(s.relations[0].matrix.toarray(), method="spectral")
    start = {"machines": at.row_order, "parts": at.col_order}
    m_j = CoCross(init="spectral", n_init=1).fit(s)
    m_a = CoCross(init=start, n_init=1).fit(s)
    num("ch06_atk_joint_start", m_j.history_[0])
    num("ch06_atk_start", m_a.history_[0])
    num("ch06_atk_cross", m_a.crossings_["uses"])
    num("ch06_atk_joint_cross", m_j.crossings_["uses"])
    num("ch06_atk_same", bool(np.array_equal(m_a.orders_["machines"], m_j.orders_["machines"])
                              or np.array_equal(m_a.orders_["machines"], m_j.orders_["machines"][::-1])))
    num("ch06_atk_planted", metrics.relation_crossings(s.relations[0], dict(zip(("machines", "parts"),
                                                                                 rx.planted_orders()))))


def fig_star_layers() -> None:
    """The tiny star as a layered drawing (parts, machines, tools): recorded and co-ordered."""
    s = _star()
    m = CoCross(random_state=0).fit(s)
    rec = {k: np.arange(v.n) for k, v in s.sets.items()}
    for tag, obj in (("recorded", (s, rec)), ("coordered", m)):
        fig = viz.multipartite(obj, layers=["parts", "machines", "tools"], title="", show_crossings=True,
                               figsize=(2.45, 2.55))
        texts = list(fig.texts) + [tx for ax in fig.axes for tx in ax.texts]
        for txt in texts:
            if "crossings" in txt.get_text():
                txt.set_visible(False)
        save(fig, f"ch06_layers_{tag}")
