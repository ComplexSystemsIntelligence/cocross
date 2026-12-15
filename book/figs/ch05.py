"""Chapter 5 -- Ordering a single table: figures, generated TikZ pictures, tables, numbers.

Every order is computed with ``cocross.seriate`` (and the crossing matrices with
``cocross.exact``); the arithmetic written on the didactic TikZ pictures (slot costs, binary
words, bond gains) is recomputed here only to be printed, and every result it leads to is checked
against the package.
"""

from __future__ import annotations

import pathlib
import time

import numpy as np

import _common as C
from _common import num, save, save_table
import running_example as rx

from cocross import datasets, exact, metrics, order, refine, seriate, viz
from cocross.schema import Schema

plt = C.plt
CACHE = pathlib.Path(__file__).resolve().parent / "cache"
CACHE.mkdir(exist_ok=True)
BENCH = C.ROOT / "benchmarks" / "results"

CLASSICAL = ["roc", "bea", "spectral", "ra", "olo", "anneal"]
CROSSING_METHODS = ["barycenter", "median", "greedy_insertion", "adjacent", "sifting", "anneal"]
NICE = {"identity": "identity", "random": "random", "degree": "degree",
        "barycenter": "barycentre", "median": "median", "greedy_insertion": "greedy insertion",
        "adjacent": "adjacent exchange", "sifting": "sifting", "exact": "exact",
        "spectral": "spectral", "ra": "reciprocal averaging", "roc": "rank order clustering",
        "bea": "bond energy", "olo": "optimal leaf ordering", "anneal": "annealing"}
SHORT = {"identity": "identity", "random": "random", "degree": "degree",
         "barycenter": "barycentre", "median": "median", "greedy_insertion": "greedy ins.",
         "adjacent": "adjacent", "sifting": "sifting", "exact": "exact", "spectral": "spectral",
         "ra": "RA", "roc": "ROC", "bea": "BEA", "olo": "OLO", "anneal": "annealing"}


def _fmt(v: float) -> str:
    return f"{v:.0f}" if abs(v - round(v)) < 1e-9 else f"{v:.1f}"


# ----------------------------------------------------------------------------------------
# 5.1  the one-sided problem: crossing matrix, greedy insertion, adjacent exchange, sifting
# ----------------------------------------------------------------------------------------
def _hand() -> tuple[np.ndarray, list[str], list[str], np.ndarray, np.ndarray]:
    w, m, p = rx.table()
    fixed = np.arange(7)
    c = exact.crossing_matrix(w, fixed, side="row")
    return w, m, p, fixed, c


def table_fixed_tikz() -> None:
    """Two-layer drawing with fixed parts and free machines, and the crossing matrix c_uv."""
    w, m, p, fixed, c = _hand()
    n_r, n_c = w.shape
    dx_r, dx_c, y_r = 1.0, 0.86, 2.3
    off_r = (dx_c * (n_c - 1) - dx_r * (n_r - 1)) / 2
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    out.append(rf"\node[layerlbl, anchor=east] at ({off_r - 0.5:.2f},{y_r}) {{free}};")
    out.append(r"\node[layerlbl, anchor=east] at (-0.5,0) {fixed};")
    for j in range(n_c):
        out.append(rf"\node[coln] (c{j}) at ({j * dx_c:.2f},0) {{{p[j]}}};")
        out.append(rf"\node[posl] at ({j * dx_c:.2f},-0.45) {{{j + 1}}};")
    for i in range(n_r):
        out.append(rf"\node[rown] (r{i}) at ({off_r + i * dx_r:.2f},{y_r}) {{{m[i]}}};")
    for i in range(n_r):
        for j in range(n_c):
            if w[i, j]:
                out.append(rf"\draw[lnk] (r{i}) -- (c{j});")
    # crossing matrix to the right
    x0, cw, ch = 6.75, 0.52, 0.42
    out.append(rf"\node[font=\scriptsize\sffamily, anchor=south] at ({x0 + cw * 3.5:.2f},{y_r + 0.45:.2f}) "
               r"{$c_{uv}$: $u$ (row) placed before $v$ (column)};")
    for k in range(n_r):
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily\bfseries] at ({x0 + (k + 1) * cw:.2f},{y_r:.2f}) {{{m[k]}}};")
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily\bfseries] at ({x0:.2f},{y_r - (k + 1) * ch:.2f}) {{{m[k]}}};")
    for u in range(n_r):
        for v in range(n_r):
            x, y = x0 + (v + 1) * cw, y_r - (u + 1) * ch
            if u == v:
                out.append(rf"\node[font=\scriptsize\sffamily, text=fcgray] at ({x:.2f},{y:.2f}) {{--}};")
                continue
            small = c[u, v] < c[v, u]
            fill = r"fill=fcgreen!18, " if small else ""
            out.append(rf"\node[{fill}minimum width={cw - 0.04:.2f}cm, minimum height={ch - 0.04:.2f}cm, "
                       rf"inner sep=0pt, font=\scriptsize\sffamily] at ({x:.2f},{y:.2f}) {{{_fmt(c[u, v])}}};")
    out.append(r"\end{tikzpicture}")
    save_table("ch05_fixed_tikz", "\n".join(out) + "\n")
    lb = sum(min(c[u, v], c[v, u]) for u in range(n_r) for v in range(u + 1, n_r))
    num("ch05_hand_recorded", metrics.crossings(w, np.arange(n_r), fixed))
    num("ch05_hand_c12", c[0, 1])
    num("ch05_hand_c21", c[1, 0])
    num("ch05_hand_c46", c[3, 5])
    num("ch05_hand_c64", c[5, 3])
    num("ch05_hand_lower", lb)
    ex = seriate.one_sided(w, fixed, "exact")
    num("ch05_hand_opt", metrics.crossings(w, ex, fixed))
    num("ch05_hand_opt_order", ", ".join(m[i] for i in ex))
    bar = seriate.one_sided(w, fixed, "barycenter")
    num("ch05_hand_bary", metrics.crossings(w, bar, fixed))
    num("ch05_hand_bary_order", ", ".join(m[i] for i in bar))
    med = seriate.one_sided(w, fixed, "median")
    num("ch05_hand_median", metrics.crossings(w, med, fixed))


def _steps_tikz(steps: list[dict], labels: list[str], what: str, best: str) -> str:
    """Insertion steps: element to insert, current order, a cost (or gain) in every gap."""
    dx, dy = 1.05, 0.78
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    for k, st in enumerate(steps):
        y = -k * dy
        out.append(rf"\node[font=\scriptsize\sffamily, anchor=east] at (-0.15,{y:.2f}) {{step {k + 1}}};")
        out.append(rf"\node[rown, movedn] at (0.45,{y:.2f}) {{{labels[st['new']]}}};")
        out.append(rf"\draw[arrow] (0.8,{y:.2f}) -- (1.25,{y:.2f});")
        placed = st["placed"]
        vals = st["values"]
        x = 1.55
        for s in range(len(placed) + 1):
            v = vals[s] if vals is not None else None
            if v is not None:
                chosen = s == st["slot"]
                style = r"draw=fcverm, thick, " if chosen else ""
                out.append(rf"\node[{style}font=\scriptsize\sffamily, text={'fcverm' if chosen else 'fcgray'}, "
                           rf"inner sep=1.2pt, rounded corners=1pt] at ({x:.2f},{y:.2f}) {{{_fmt(v)}}};")
            x += dx / 2
            if s < len(placed):
                out.append(rf"\node[rown] at ({x:.2f},{y:.2f}) {{{labels[placed[s]]}}};")
                x += dx / 2
        if st.get("note"):
            out.append(rf"\node[font=\scriptsize\sffamily, anchor=west, text=fcink] at ({x + 0.1:.2f},{y:.2f}) {{{st['note']}}};")
    k = len(steps)
    y = -k * dy
    final = steps[-1]["result"]
    out.append(rf"\node[font=\scriptsize\sffamily, anchor=east] at (-0.15,{y:.2f}) {{result}};")
    x = 1.55 + dx / 2
    for u in final:
        out.append(rf"\node[rown] at ({x:.2f},{y:.2f}) {{{labels[u]}}};")
        x += dx
    out.append(rf"\node[font=\scriptsize\sffamily, anchor=west, text=fcink] at ({x - dx / 2 + 0.1:.2f},{y:.2f}) {{{best}}};")
    out.append(r"\end{tikzpicture}")
    return "\n".join(out) + "\n"


def _slot_costs(placed: list[int], u: int, c: np.ndarray) -> np.ndarray:
    """Pairs of u with the placed elements, for every slot (printed on the figure)."""
    return np.array([sum(c[a, u] for a in placed[:s]) + sum(c[u, b] for b in placed[s:])
                     for s in range(len(placed) + 1)], dtype=float)


def table_greedy_tikz() -> None:
    w, m, p, fixed, c = _hand()
    seq = list(np.argsort(-w.sum(axis=1), kind="stable"))
    placed: list[int] = []
    steps = []
    for u in seq:
        vals = _slot_costs(placed, int(u), c) if placed else None
        slot = int(np.argmin(vals)) if placed else 0
        steps.append({"new": int(u), "placed": list(placed), "values": vals, "slot": slot})
        placed.insert(slot, int(u))
    steps[-1]["result"] = placed
    pkg = seriate.one_sided(w, fixed, "greedy_insertion")
    assert list(pkg) == placed, (pkg, placed)
    cost = metrics.crossings(w, np.array(placed), fixed)
    save_table("ch05_greedy_tikz", _steps_tikz(steps, m, "cost", f"{_fmt(cost)} crossings"))
    num("ch05_greedy_cost", cost)
    num("ch05_greedy_seq", ", ".join(m[i] for i in seq))
    num("ch05_greedy_order", ", ".join(m[i] for i in placed))
    num("ch05_greedy_step2", ", ".join(_fmt(v) for v in steps[1]["values"]))


def table_local_tikz() -> None:
    """Adjacent exchange passes and the sifting cost profile of one element, from the recorded order."""
    w, m, p, fixed, c = _hand()
    n = len(m)
    cur = list(range(n))
    cost = float(metrics.crossings(w, np.array(cur), fixed))
    rows = [(list(cur), None, cost)]
    changed = True
    while changed:
        changed = False
        for k in range(n - 1):
            a, b = cur[k], cur[k + 1]
            if c[b, a] < c[a, b]:
                cur[k], cur[k + 1] = b, a
                cost += c[b, a] - c[a, b]
                rows.append((list(cur), k, cost))
                changed = True
    pkg, gain = refine.adjacent_exchange(np.arange(n), c)
    assert abs(metrics.crossings(w, pkg, fixed) - cost) < 1e-9
    dx, dy = 0.95, 0.72
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    out.append(r"\node[layerlbl, anchor=west] at (-0.3,0.65) {adjacent exchange};")
    for t, (o, k, cc) in enumerate(rows):
        y = -t * dy
        for s, u in enumerate(o):
            style = "rown, movedn" if k is not None and s in (k, k + 1) else "rown"
            out.append(rf"\node[{style}] at ({s * dx:.2f},{y:.2f}) {{{m[u]}}};")
        if k is not None:
            a, b = o[k + 1], o[k]
            note = rf"swap: ${_fmt(c[b, a])} - {_fmt(c[a, b])}$ \quad {_fmt(cc)} crossings"
        else:
            note = rf"start (recorded order) \quad {_fmt(cc)} crossings"
        out.append(rf"\node[font=\scriptsize\sffamily, anchor=west] at ({n * dx - 0.35:.2f},{y:.2f}) {{{note}}};")
    # sifting profile of the element with the worst position in the recorded order
    gains = []
    for u in range(n):
        rest = [v for v in range(n) if v != u]
        prof = _slot_costs(rest, u, c)
        gains.append(prof[u] - prof.min())
    u = int(np.argmax(gains))
    rest = [v for v in range(n) if v != u]
    prof = _slot_costs(rest, u, c)
    y0 = -(len(rows) + 0.9) * dy
    out.append(rf"\node[layerlbl, anchor=west] at (-0.3,{y0 + 0.6:.2f}) {{sifting {m[u]}}};")
    x = 0.0
    ds = 1.3
    for s in range(n):
        chosen = s == int(np.argmin(prof))
        here = s == u
        style = "draw=fcverm, thick, " if chosen else ("draw=fcgray, dashed, " if here else "")
        col = "fcverm" if chosen else "fcink"
        out.append(rf"\node[{style}font=\scriptsize\sffamily, text={col}, inner sep=1.2pt, rounded corners=1pt] "
                   rf"at ({x:.2f},{y0:.2f}) {{{_fmt(prof[s])}}};")
        h = 0.6 * prof[s] / prof.max()
        base = y0 - 1.05
        out.append(rf"\fill[{'fcverm!70' if chosen else 'fcbrand!45'}] ({x - 0.13:.2f},{base:.2f}) rectangle "
                   rf"({x + 0.13:.2f},{base + h:.2f});")
        x += ds / 2
        if s < n - 1:
            out.append(rf"\node[rown] at ({x:.2f},{y0:.2f}) {{{m[rest[s]]}}};")
            x += ds / 2
    out.append(rf"\draw[fcgray] (-0.3,{y0 - 1.05:.2f}) -- ({x - ds / 2 + 0.3:.2f},{y0 - 1.05:.2f});")
    out.append(rf"\node[font=\scriptsize\sffamily, anchor=west] at ({x - ds / 2 + 0.35:.2f},{y0:.2f}) "
               rf"{{crossings of {m[u]} in each slot}};")
    out.append(r"\end{tikzpicture}")
    save_table("ch05_local_tikz", "\n".join(out) + "\n")
    num("ch05_adj_swaps", len(rows) - 1)
    num("ch05_adj_final", cost)
    num("ch05_sift_elem", m[u])
    num("ch05_sift_here", prof[u])
    num("ch05_sift_best", prof.min())
    num("ch05_sift_profile", ", ".join(_fmt(v) for v in prof))
    so, _ = refine.sift_order(np.arange(n), c)
    num("ch05_sift_final", metrics.crossings(w, so, fixed))


def num_onesided_code() -> None:
    """The listing of section 5.1: every one-sided method on the running example."""
    w, m, p, fixed, c = _hand()
    for meth in ["identity", "degree", "barycenter", "median", "greedy_insertion", "adjacent",
                 "sifting", "anneal", "exact"]:
        o = seriate.one_sided(w, fixed, meth, random_state=0)
        num(f"ch05_os_{meth}", metrics.crossings(w, o, fixed))


def _onesided_instances(n: int = 200, seed: int = 5):
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        n_free = int(rng.integers(6, 13))
        n_fix = int(rng.integers(8, 16))
        dens = float(rng.uniform(0.2, 0.45))
        w = (rng.random((n_free, n_fix)) < dens).astype(float)
        if len(out) % 2:
            w *= rng.integers(1, 6, size=w.shape)
        if (w.sum(1) == 0).any():
            continue
        out.append(w)
    return out


ONESIDED = ["degree", "barycenter", "median", "greedy_insertion", "adjacent", "sifting", "anneal"]


def fig_onesided_box() -> None:
    path = CACHE / "ch05_onesided.npz"
    if path.exists():
        z = np.load(path)
        gaps, times, opt_t, rnd = z["gaps"], z["times"], z["opt_t"], z["rnd"]
    else:
        inst = _onesided_instances()
        gaps = np.zeros((len(inst), len(ONESIDED)))
        times = np.zeros_like(gaps)
        opt_t = np.zeros(len(inst))
        rnd = np.zeros(len(inst))
        for k, w in enumerate(inst):
            fixed = np.arange(w.shape[1])
            t0 = time.perf_counter()
            ex = seriate.one_sided(w, fixed, "exact")
            opt_t[k] = time.perf_counter() - t0
            best = metrics.crossings(w, ex, fixed)
            rnd[k] = metrics.crossings(w, seriate.one_sided(w, fixed, "random", random_state=k), fixed) / best - 1
            for j, meth in enumerate(ONESIDED):
                t0 = time.perf_counter()
                o = seriate.one_sided(w, fixed, meth, random_state=k, n_steps=4000)
                times[k, j] = time.perf_counter() - t0
                gaps[k, j] = metrics.crossings(w, o, fixed) / best - 1
        np.savez(path, gaps=gaps, times=times, opt_t=opt_t, rnd=rnd)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.6), width_ratios=[2.1, 1])
    labels = [SHORT[mm] for mm in ONESIDED]
    data = [100 * gaps[:, j] for j in range(len(ONESIDED))]
    bp = a1.boxplot(data, vert=False, widths=0.6, patch_artist=True, showfliers=True,
                    flierprops=dict(marker="o", ms=2.2, mfc=C.GRAY, mec="none", alpha=0.6),
                    medianprops=dict(color=C.VERM, lw=1.4))
    for b in bp["boxes"]:
        b.set(facecolor="#DCE8F3", edgecolor=C.BRAND, lw=0.8)
    a1.set_yticks(range(1, len(ONESIDED) + 1), labels)
    a1.invert_yaxis()
    a1.set_xscale("symlog", linthresh=1)
    a1.set_xlim(-0.2, max(300, float(np.max(data)) * 1.3))
    a1.set_xlabel("crossings above the optimum (%)")
    a1.axvline(0, color=C.GRAY, lw=0.6, ls=":")
    for j in range(len(ONESIDED)):
        share = np.mean(gaps[:, j] < 1e-9)
        lab = f"{100 * share:.0f}%" if abs(100 * share - round(100 * share)) < 1e-9 else f"{100 * share:.1f}%"
        a1.text(1.01, j + 1, lab, transform=a1.get_yaxis_transform(), va="center",
                fontsize=6.5, color=C.GREEN)
    a1.text(1.01, 0.25, "optimal", transform=a1.get_yaxis_transform(), va="center", fontsize=6.5,
            color=C.GREEN)
    mt = 1000 * times.mean(axis=0)
    a2.barh(range(len(ONESIDED)), mt, color=C.BRAND, height=0.6)
    a2.axvline(1000 * opt_t.mean(), color=C.VERM, lw=1, ls="--")
    a2.text(1000 * opt_t.mean() * 0.9, -0.75, "exact", color=C.VERM, fontsize=6.5, ha="right", va="bottom")
    a2.set_yticks(range(len(ONESIDED)), [])
    a2.invert_yaxis()
    a2.set_xscale("log")
    a2.set_xlabel("mean time (ms)")
    fig.tight_layout()
    save(fig, "ch05_onesided_box")
    num("ch05_os_n", gaps.shape[0])
    for j, meth in enumerate(ONESIDED):
        num(f"ch05_os_share_{meth}", 100 * np.mean(gaps[:, j] < 1e-9), 1)
        num(f"ch05_os_gapmed_{meth}", 100 * np.median(gaps[:, j]), 1)
        num(f"ch05_os_gapmax_{meth}", 100 * np.max(gaps[:, j]), 1)
        num(f"ch05_os_ms_{meth}", 1000 * times[:, j].mean(), 2)
    num("ch05_os_ms_exact", 1000 * opt_t.mean(), 1)
    num("ch05_os_gapmed_random", 100 * np.median(rnd), 0)


# ----------------------------------------------------------------------------------------
# 5.2  alternation, multi-start, local optima
# ----------------------------------------------------------------------------------------
def _blocks(seed: int = 0, kind: str = "blocks", n_r: int = 30, n_c: int = 40, noise: float = 0.05):
    return datasets.bipartite_pattern(kind, n_r, n_c, k=4, noise=noise, random_state=seed)


def fig_alternation() -> None:
    w, truth = _blocks(3)
    e = metrics.expected_crossings(w)
    fig, axes = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.5), sharey=True)
    finals = {}
    for ax, meth in zip(axes, ["barycenter", "median"]):
        fin = []
        for s in range(20):
            r = seriate.seriate(w, meth, n_init=1, init="random", random_state=100 + s, patience=50,
                                max_iter=40)
            h = np.array(r.history) / e
            ax.plot(range(len(h)), h, color=C.GRAY, lw=0.7, alpha=0.7)
            fin.append(h.min())
        r = seriate.seriate(w, meth, n_init=1, init="spectral", random_state=0, patience=50, max_iter=40)
        h = np.array(r.history) / e
        ax.plot(range(len(h)), h, color=C.VERM, lw=1.6, marker="o", ms=2.5, label="spectral start")
        ax.plot([], [], color=C.GRAY, lw=0.7, label="20 random starts")
        pr = metrics.crossing_ratio(w, truth["row_order"], truth["col_order"])
        ax.axhline(pr, color=C.GREEN, lw=0.9, ls="--")
        ax.text(0.98, pr + 0.02, "planted order", color=C.GREEN, fontsize=6.5, ha="right",
                transform=ax.get_yaxis_transform())
        ax.set_xlabel("sweep (rows, then columns)")
        ax.set_title(NICE[meth], loc="left")
        ax.set_xlim(-0.3, 12)
        finals[meth] = (np.array(fin), h.min())
    axes[0].set_ylabel("crossing ratio")
    axes[0].legend(frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.85))
    fig.tight_layout()
    save(fig, "ch05_alternation")
    fb, sb = finals["barycenter"]
    num("ch05_alt_rand_best", fb.min())
    num("ch05_alt_rand_worst", fb.max())
    num("ch05_alt_spec", sb)
    num("ch05_alt_planted", metrics.crossing_ratio(w, truth["row_order"], truth["col_order"]))
    fm, sm = finals["median"]
    num("ch05_alt_med_rand_best", fm.min())
    num("ch05_alt_med_rand_worst", fm.max())
    num("ch05_alt_med_spec", sm)


def fig_multistart() -> None:
    path = CACHE / "ch05_multistart.npz"
    kinds = ["blocks", "banded", "nested", "powerlaw"]
    n_runs = 48
    if path.exists():
        z = np.load(path)
        finals, spec = z["finals"], z["spec"]
    else:
        finals = np.zeros((len(kinds), n_runs))
        spec = np.zeros(len(kinds))
        for a, kind in enumerate(kinds):
            w, _ = _blocks(11, kind)
            for s in range(n_runs):
                finals[a, s] = seriate.seriate(w, "barycenter", n_init=1, init="random",
                                               random_state=s).crossing_ratio
            spec[a] = seriate.seriate(w, "barycenter", n_init=1, init="spectral", random_state=0).crossing_ratio
        np.savez(path, finals=finals, spec=spec)
    rng = np.random.default_rng(0)
    ks = np.array([1, 2, 4, 8, 16, 32])
    fig, ax = plt.subplots(figsize=(C.TEXTWIDTH_IN * 0.8, 2.5))
    for a, kind in enumerate(kinds):
        best = finals[a].min()
        curve = []
        for k in ks:
            draws = rng.choice(finals[a], size=(2000, k), replace=True).min(axis=1)
            curve.append(np.mean(draws / best - 1))
        ax.plot(ks, 100 * np.array(curve), marker="o", ms=3, color=C.PALETTE[a], label=kind)
        ax.plot([0.75], [100 * (spec[a] / best - 1)], marker="*", ms=7, color=C.PALETTE[a], clip_on=False)
        num(f"ch05_ms_{kind}_k1", 100 * curve[0], 1)
        num(f"ch05_ms_{kind}_k8", 100 * curve[3], 1)
        num(f"ch05_ms_{kind}_spec", 100 * (spec[a] / best - 1), 1)
    ax.set_xscale("log", base=2)
    ax.set_xticks(ks, [str(k) for k in ks])
    ax.set_xlim(0.65, 40)
    ax.set_xlabel("number of random starts (best kept)")
    ax.set_ylabel("crossings above the best run (%)")
    ax.legend(frameon=False, ncol=2)
    ax.text(0.97, 0.62, "stars at the left: one run\nfrom the spectral start", fontsize=6.5, va="top", ha="right",
            color=C.INK, transform=ax.transAxes)
    fig.tight_layout()
    save(fig, "ch05_multistart")
    num("ch05_ms_runs", n_runs)


def fig_localopt() -> None:
    w, m, p = rx.table("counts")
    rb = seriate.seriate(w, "sifting", random_state=0)
    re_ = seriate.seriate(w, "exact")
    fig, axes = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.9))
    for ax, (name, r) in zip(axes, [("barycentre + sifting", rb), ("exact optimum", re_)]):
        unit = metrics.crossings(w, r.row_order, r.col_order, weighted=False)
        viz.bipartite(w, r.row_order, r.col_order, ax=ax, row_labels=m, col_labels=p,
                      title=f"{name}\nweighted {r.crossings:.0f}, unit {unit:.0f}")
    fig.tight_layout(w_pad=2.0)
    save(fig, "ch05_localopt")
    num("ch05_lo_heur", rb.crossings)
    num("ch05_lo_opt", re_.crossings)
    num("ch05_lo_heur_rows", ", ".join(m[i] for i in rb.row_order))
    num("ch05_lo_opt_rows", ", ".join(m[i] for i in re_.row_order))
    num("ch05_lo_heur_cols", ", ".join(p[j] for j in rb.col_order))
    num("ch05_lo_opt_cols", ", ".join(p[j] for j in re_.col_order))
    for meth in ["barycenter", "median", "adjacent", "anneal", "greedy_insertion", "ra", "spectral", "olo"]:
        num(f"ch05_lo_{meth}", seriate.seriate(w, meth, random_state=0).crossings)
    num("ch05_lo_lops", re_.info.get("lops_solved", 0))
    num("ch05_lo_expected", metrics.expected_crossings(w))


# ----------------------------------------------------------------------------------------
# 5.3  what to count
# ----------------------------------------------------------------------------------------
def table_pairs() -> None:
    w, m, p = rx.table("counts")
    specs = {"barycentre, counts": dict(method="barycenter"),
             "barycentre, binary": dict(method="barycenter", weighting="binary"),
             "exact, counts": dict(method="exact"),
             "exact, binary": dict(method="exact", weighting="binary"),
             "bond energy": dict(method="bea")}
    rows = []
    for lab, kw in specs.items():
        r = seriate.seriate(w, random_state=0, **kw)
        vals = [metrics.crossings(w, r.row_order, r.col_order, pair=pr) for pr in ("product", "min", "max", "unit")]
        rows.append([lab, *[_fmt(v) for v in vals], _fmt(metrics.bond_energy(w, r.row_order, r.col_order))])
        key = lab.replace(", ", "_").replace(" ", "_")
        for pr, v in zip(("product", "min", "max", "unit"), vals):
            num(f"ch05_pair_{key}_{pr}", v)
    rows.append(["expected (random orders)",
                 *[_fmt(metrics.expected_crossings(w, pair=pr)) for pr in ("product", "min", "max")],
                 _fmt(metrics.expected_crossings(w, weighted=False)), ""])
    tex = C.latex_table(rows, ["order found by", "product", "min", "max", "unit", "bond energy"],
                        align="lrrrrr")
    save_table("ch05_pairs", tex)


PAIR_TABLE = np.array([[9, 1, 9, 1, 0], [2, 1, 0, 0, 0], [0, 1, 0, 0, 1], [0, 2, 0, 0, 0], [0, 0, 1, 0, 1]],
                      dtype=float)


def fig_pairs() -> None:
    """Optimal orders of a small table under the four pair rules, by exhaustive search with metrics.crossings."""
    import itertools

    w = PAIR_TABLE
    rules = ("product", "min", "max", "unit")
    path = CACHE / "ch05_pairs.npz"
    if path.exists():
        z = np.load(path)
        best_r, best_c = z["rows"], z["cols"]
    else:
        n_r, n_c = w.shape
        best = {r: (np.inf, None, None) for r in rules}
        for pr in itertools.permutations(range(n_r)):
            for pc in itertools.permutations(range(n_c)):
                if pc[0] > pc[-1]:
                    continue  # an order and its reverse have the same crossings
                for r in rules:
                    v = metrics.crossings(w, np.array(pr), np.array(pc), pair=r)
                    if v < best[r][0] - 1e-9:
                        best[r] = (v, pr, pc)
        best_r = np.array([best[r][1] for r in rules])
        best_c = np.array([best[r][2] for r in rules])
        np.savez(path, rows=best_r, cols=best_c)
    rl = [f"R{i + 1}" for i in range(w.shape[0])]
    cl = [f"C{j + 1}" for j in range(w.shape[1])]
    shown = [0, 2, 3]  # the min optimum equals the unit optimum on this table
    fig, axes = plt.subplots(1, 3, figsize=(C.TEXTWIDTH_IN, 2.55))
    for ax, k in zip(axes, shown):
        vals = [metrics.crossings(w, best_r[k], best_c[k], pair=r) for r in rules]
        name = {0: "best for product", 2: "best for max", 3: "best for min and unit"}[k]
        viz.bipartite(w, best_r[k], best_c[k], ax=ax, row_labels=rl, col_labels=cl,
                      title=f"{name}\nproduct {vals[0]:.0f}, max {vals[2]:.0f}\nmin {vals[1]:.0f}, unit {vals[3]:.0f}")
        for r, v in zip(rules, vals):
            num(f"ch05_pr_{rules[k]}_{r}", v)
    fig.tight_layout(w_pad=1.5)
    save(fig, "ch05_pairs_fig")
    same = np.array_equal(best_r[1], best_r[3]) and np.array_equal(best_c[1], best_c[3])
    num("ch05_pr_min_is_unit", bool(same))
    num("ch05_pr_heavy", w.max())


def fig_criteria() -> None:
    w0, truth = datasets.bipartite_pattern("biclique", 12, 16, k=3, noise=0.04, random_state=4)
    ro = np.asarray(truth["row_order"])
    co = np.asarray(truth["col_order"])
    lab = np.asarray(truth["labels"]["col"])
    blocks = [co[lab[co] == g] for g in range(3)]
    co_mis = np.concatenate([blocks[0], blocks[2], blocks[1]])
    co_rev = np.concatenate([blocks[0], blocks[1][::-1], blocks[2]])
    panels = {"aligned blocks": (ro, co), "column blocks 1, 3, 2": (ro, co_mis)}
    fig, axes = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.3))
    vals = {}
    for ax, (name, (r, c)) in zip(axes, panels.items()):
        cr = metrics.crossings(w0, r, c)
        be = metrics.bond_energy(w0, r, c)
        mi = metrics.morans_i(w0, r, c)
        vals[name] = (cr, be, mi)
        viz.heatmap(w0, r, c, ax=ax, colorbar=False, labels=False, highlight_exceptions=False,
                    title=f"{name}\n{cr:.0f} crossings, bond energy {be:.0f}")
    fig.tight_layout()
    save(fig, "ch05_criteria")
    (c1, b1, m1), (c2, b2, m2) = vals.values()
    num("ch05_crit_cross_al", c1)
    num("ch05_crit_cross_mis", c2)
    num("ch05_crit_bond_al", b1)
    num("ch05_crit_bond_mis", b2)
    num("ch05_crit_moran_al", m1)
    num("ch05_crit_moran_mis", m2)
    num("ch05_crit_cross_rev", metrics.crossings(w0, ro, co_rev))
    num("ch05_crit_bond_rev", metrics.bond_energy(w0, ro, co_rev))


# ----------------------------------------------------------------------------------------
# 5.4  classical methods
# ----------------------------------------------------------------------------------------
def _matrix_tikz(out: list[str], b: np.ndarray, rows: list[str], cols: list[str], x0: float, y0: float,
                 top: list[str] | None = None, right: list[str] | None = None,
                 left: list[str] | None = None, bottom: list[str] | None = None, title: str = "") -> None:
    s = 0.40
    n_r, n_c = b.shape
    if title:
        out.append(rf"\node[font=\scriptsize\sffamily\bfseries, anchor=south] at ({x0 + s * (n_c - 1) / 2:.2f},"
                   rf"{y0 + 0.95:.2f}) {{{title}}};")
    for j in range(n_c):
        out.append(rf"\node[matlbl] at ({x0 + j * s:.2f},{y0 + 0.36:.2f}) {{{cols[j]}}};")
        if top:
            out.append(rf"\node[matlbl, text=fcbrand] at ({x0 + j * s:.2f},{y0 + 0.66:.2f}) {{{top[j]}}};")
        if bottom:
            out.append(rf"\node[matlbl, text=fcverm] at ({x0 + j * s:.2f},{y0 - n_r * s - 0.05:.2f}) {{{bottom[j]}}};")
    for i in range(n_r):
        y = y0 - i * s
        out.append(rf"\node[matlbl, anchor=east] at ({x0 - 0.22:.2f},{y:.2f}) {{{rows[i]}}};")
        if left:
            out.append(rf"\node[matlbl, anchor=east, text=fcbrand] at ({x0 - 0.62:.2f},{y:.2f}) {{{left[i]}}};")
        if right:
            out.append(rf"\node[matlbl, anchor=west, text=fcverm] at ({x0 + n_c * s - 0.2:.2f},{y:.2f}) {{{right[i]}}};")
        for j in range(n_c):
            out.append(rf"\node[{'cell1' if b[i, j] else 'cell0'}, minimum size={s - 0.02:.2f}cm] "
                       rf"at ({x0 + j * s:.2f},{y:.2f}) {{}};")


def table_roc_tikz() -> None:
    w, m, p = rx.table()
    b = (w > 0).astype(int)
    n_r, n_c = b.shape
    # step 1: rows by binary words over the columns in the current (recorded) order
    cw = [2 ** (n_c - 1 - j) for j in range(n_c)]
    rv = b @ np.array(cw)
    r1 = seriate.seriate(w, "roc", max_iter=1)
    ro1 = np.asarray(r1.row_order)
    co1 = np.asarray(r1.col_order)
    assert list(ro1) == list(np.lexsort((np.arange(n_r), -rv))), (ro1, rv)
    rw = [2 ** (n_r - 1 - i) for i in range(n_r)]
    cv = np.array(rw) @ b[ro1]
    rfin = seriate.seriate(w, "roc")
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    _matrix_tikz(out, b, m, p, 0.0, 0.0, top=[str(v) for v in cw], right=[str(v) for v in rv],
                 title="(a) rows: binary words")
    _matrix_tikz(out, b[ro1], [m[i] for i in ro1], p, 4.6, 0.0, left=[str(v) for v in rw],
                 bottom=[str(v) for v in cv], title="(b) rows sorted; columns: words")
    _matrix_tikz(out, b[np.ix_(rfin.row_order, rfin.col_order)], [m[i] for i in rfin.row_order],
                 [p[j] for j in rfin.col_order], 9.0, 0.0, title="(c) fixed point")
    out.append(r"\end{tikzpicture}")
    save_table("ch05_roc_tikz", "\n".join(out) + "\n")
    num("ch05_roc_iters", len(rfin.history))
    num("ch05_roc_cross", rfin.crossings)
    num("ch05_roc_m1", int(rv[0]))
    num("ch05_roc_rows1", ", ".join(m[i] for i in ro1))
    num("ch05_roc_cols1", ", ".join(p[j] for j in co1))
    num("ch05_roc_rows", ", ".join(m[i] for i in rfin.row_order))
    num("ch05_roc_cols", ", ".join(p[j] for j in rfin.col_order))
    num("ch05_roc_bond", metrics.bond_energy(w, rfin.row_order, rfin.col_order))


def table_bea_tikz() -> None:
    """McCormick's placement of the parts of the running example, with the bond gain of every slot."""
    w, m, p = rx.table()
    bond = w.T @ w
    n = len(p)
    placed = [0]
    steps = []
    remaining = list(range(1, n))
    while remaining:
        best = None
        for u in remaining:
            for s in range(len(placed) + 1):
                left = bond[placed[s - 1], u] if s > 0 else 0.0
                right = bond[u, placed[s]] if s < len(placed) else 0.0
                old = bond[placed[s - 1], placed[s]] if 0 < s < len(placed) else 0.0
                g = left + right - old
                if best is None or g > best[0] + 1e-12:
                    best = (g, u, s)
        g, u, s = best
        vals = []
        for t in range(len(placed) + 1):
            left = bond[placed[t - 1], u] if t > 0 else 0.0
            right = bond[u, placed[t]] if t < len(placed) else 0.0
            old = bond[placed[t - 1], placed[t]] if 0 < t < len(placed) else 0.0
            vals.append(left + right - old)
        steps.append({"new": u, "placed": list(placed), "values": np.array(vals), "slot": s})
        placed.insert(s, u)
        remaining.remove(u)
    steps[-1]["result"] = placed
    chain = sum(bond[placed[k], placed[k + 1]] for k in range(n - 1))
    # matrix of bonds
    out = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    cw, ch = 0.42, 0.36
    out.append(r"\node[font=\scriptsize\sffamily, anchor=south] at (1.68,0.42) {bond of two parts: shared machines};")
    for k in range(n):
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily\bfseries] at ({(k + 1) * cw:.2f},0.05) {{{p[k]}}};")
        out.append(rf"\node[matlbl, font=\scriptsize\sffamily\bfseries] at (0,{-(k + 1) * ch + 0.05:.2f}) {{{p[k]}}};")
        for v in range(n):
            txt = "--" if k == v else _fmt(bond[k, v])
            col = "fcgray" if k == v or bond[k, v] == 0 else "fcink"
            out.append(rf"\node[font=\scriptsize\sffamily, text={col}] at ({(v + 1) * cw:.2f},{-(k + 1) * ch + 0.05:.2f}) {{{txt}}};")
    out.append(r"\end{tikzpicture}")
    save_table("ch05_bondmat_tikz", "\n".join(out) + "\n")
    save_table("ch05_bea_tikz", _steps_tikz(steps, p, "gain", f"bond energy {_fmt(chain)}"))
    num("ch05_bea_chain", chain)
    num("ch05_bea_order", ", ".join(p[j] for j in placed))
    num("ch05_bea_b27", bond[1, 6])


def fig_spectral() -> None:
    fig, axs = plt.subplots(2, 2, figsize=(C.TEXTWIDTH_IN, 4.3))
    axes = [axs[0, 0], axs[0, 1], axs[1, 1], axs[1, 0]]
    w0, t0 = datasets.bipartite_pattern("staircase", 24, 30, k=4, noise=0.0, random_state=2)
    wn, tn = datasets.bipartite_pattern("staircase", 24, 30, k=4, noise=0.05, random_state=2)
    r0 = seriate.seriate(w0, "spectral")
    rn = seriate.seriate(wn, "spectral")
    rb = seriate.seriate(wn, "barycenter", random_state=0)
    viz.heatmap(w0, ax=axes[0], colorbar=False, labels=False, highlight_exceptions=False,
                title=f"shuffled\n{metrics.crossings(w0):.0f} crossings")
    viz.heatmap(w0, r0.row_order, r0.col_order, ax=axes[1], colorbar=False, labels=False,
                highlight_exceptions=False, title=f"spectral, no noise\n{r0.crossings:.0f} crossings")
    # Fiedler vectors of the row similarity graphs (drawn only; the orders come from seriate)
    for wm, rr, col, lab in [(w0, r0, C.BRAND, "no noise"), (wn, rn, C.VERM, "5% noise")]:
        s = wm @ wm.T
        lap = np.diag(s.sum(1)) - s
        vals, vecs = np.linalg.eigh(lap)
        f = vecs[:, 1]
        fo = f[rr.row_order]
        if fo[0] > fo[-1]:
            fo = -fo
        axes[2].plot(range(1, len(fo) + 1), fo, marker="o", ms=2.4, lw=0.9, color=col, label=lab)
    axes[2].set_xlabel("row position in the spectral order")
    axes[2].set_ylabel("Fiedler vector entry")
    axes[2].legend(frameon=False, fontsize=6.5)
    axes[2].spines["left"].set_visible(True)
    viz.heatmap(wn, rn.row_order, rn.col_order, ax=axes[3], colorbar=False, labels=False,
                highlight_exceptions=False, title=f"spectral, 5% noise\n{rn.crossings:.0f} crossings")
    fig.tight_layout(h_pad=1.2, w_pad=1.5)
    save(fig, "ch05_spectral")
    num("ch05_spec_shuf", metrics.crossings(w0))
    num("ch05_spec_clean", r0.crossings)
    num("ch05_spec_planted", metrics.crossings(w0, t0["row_order"], t0["col_order"]))
    num("ch05_spec_noisy", rn.crossings)
    num("ch05_spec_noisy_ratio", rn.crossing_ratio)
    num("ch05_spec_noisy_bary", rb.crossings)
    num("ch05_spec_noisy_bary_ratio", rb.crossing_ratio)
    num("ch05_spec_noisy_planted", metrics.crossings(wn, tn["row_order"], tn["col_order"]))
    num("ch05_spec_c1p_rows", datasets.order_agreement(r0.row_order, np.asarray(t0["row_order"])))
    num("ch05_spec_running", seriate.seriate(rx.table()[0], "spectral").crossings)
    num("ch05_bin_opt", seriate.seriate(rx.table()[0], "exact").crossings)


def fig_ra() -> None:
    """Reciprocal averaging as repeated barycentres without ranks (order.set_pull), rescaled to [0, 1]."""
    w, truth = datasets.bipartite_pattern("banded", 9, 12, k=3, weights="counts", noise=0.0, random_state=3)
    sites = [f"S{i + 1}" for i in range(w.shape[0])]
    species = [chr(ord("A") + j) for j in range(w.shape[1])]
    s = Schema()
    s.add_set("sites", labels=sites)
    s.add_set("species", labels=species)
    s.add_relation("sites", "species", w, name="holds")
    y = np.arange(w.shape[1]) / (w.shape[1] - 1)
    xs, ys = [], []
    for _ in range(30):
        num_, den = order.set_pull(s, "sites", {"species": y, "sites": np.zeros(w.shape[0])},
                                   relation_weighting="none")
        x = num_ / den
        x = (x - x.min()) / (x.max() - x.min())
        num_, den = order.set_pull(s, "species", {"sites": x, "species": y}, relation_weighting="none")
        y = num_ / den
        y = (y - y.min()) / (y.max() - y.min())
        xs.append(x)
        ys.append(y)
    xs = np.array(xs)
    ys = np.array(ys)
    r = seriate.seriate(w, "ra")
    found = np.argsort(xs[-1], kind="stable")
    agree = np.array_equal(found, r.row_order) or np.array_equal(found[::-1], r.row_order)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.7), width_ratios=[1, 1.2])
    for i in range(w.shape[0]):
        a1.plot(range(1, len(xs) + 1), xs[:, i], color=C.BRAND, lw=0.9)
    last = xs[-1]
    order_ = np.argsort(last)
    ypos = list(last[order_])
    for k in range(1, len(ypos)):
        ypos[k] = max(ypos[k], ypos[k - 1] + 0.055)
    for k, i in enumerate(order_):
        a1.text(len(xs) + 0.6, ypos[k], sites[i], fontsize=6.3, va="center", color=C.INK)
    a1.set_xlabel("iteration")
    a1.set_ylabel("site score (rescaled)")
    a1.set_xlim(0.5, len(xs) + 3)
    x, yv = xs[-1], ys[-1]
    for i in range(w.shape[0]):
        for j in range(w.shape[1]):
            if w[i, j]:
                a2.plot([x[i], yv[j]], [1, 0], color=C.BRAND, lw=0.3 + 0.3 * w[i, j], alpha=0.7)
    a2.scatter(x, np.ones(len(x)), s=46, color=C.INK, zorder=3)
    a2.scatter(yv, np.zeros(len(yv)), s=40, marker="s", color=C.INK, zorder=3)

    def labels_(vals, names, y, va):
        o = np.argsort(vals)
        pos = list(vals[o])
        for k in range(1, len(pos)):
            pos[k] = max(pos[k], pos[k - 1] + 0.045)
        shift = max(0.0, pos[-1] - 1.02)
        for k, i in enumerate(o):
            a2.text(pos[k] - shift * (k / max(len(o) - 1, 1)), y, names[i], ha="center", va=va, fontsize=6.3,
                    rotation=90)

    labels_(x, sites, 1.08, "bottom")
    labels_(yv, species, -0.08, "top")
    a2.set_ylim(-0.32, 1.32)
    a2.set_yticks([0, 1], ["species", "sites"])
    a2.set_xlabel("score after the last iteration")
    a2.spines["left"].set_visible(False)
    fig.tight_layout()
    save(fig, "ch05_ra")
    num("ch05_ra_agree", bool(agree))
    num("ch05_ra_cross", r.crossings)
    num("ch05_ra_ratio", r.crossing_ratio)
    num("ch05_ra_planted", metrics.crossings(w, truth["row_order"], truth["col_order"]))
    num("ch05_ra_nsites", w.shape[0])
    num("ch05_ra_nspecies", w.shape[1])
    ords = [tuple(np.argsort(v, kind="stable")) for v in xs]
    it = next(k for k in range(len(ords)) if all(o == ords[-1] for o in ords[k:])) + 1
    num("ch05_ra_iters", it)
    num("ch05_ra_opt", seriate.seriate(w, "exact").crossings)
    # the running example: the first axis separates the two groups
    wr, m, p = rx.table("counts")
    rr = seriate.seriate(wr, "ra")
    num("ch05_ra_running", rr.crossings)
    num("ch05_ra_running_rows", ", ".join(m[i] for i in rr.row_order))


def fig_olo() -> None:
    from scipy.cluster.hierarchy import dendrogram, leaves_list, linkage, optimal_leaf_ordering
    from scipy.spatial.distance import pdist

    s = datasets.davis_southern_women()
    w = s.relations[0].matrix.toarray()
    women = [n.split()[0] for n in s.sets["woman"].labels]
    events = list(s.sets["event"].labels)
    r = seriate.seriate(w, "olo")
    d = pdist(w, metric="cosine")
    z = linkage(d, method="average")
    plain = leaves_list(z)
    zo = optimal_leaf_ordering(z, d)
    lo = leaves_list(zo)
    assert np.array_equal(lo, r.row_order)
    from scipy.spatial.distance import squareform
    dm = squareform(d)
    path_plain = sum(dm[plain[k], plain[k + 1]] for k in range(len(plain) - 1))
    path_olo = sum(dm[lo[k], lo[k + 1]] for k in range(len(lo) - 1))
    fig, (a0, a1, a2) = plt.subplots(1, 3, figsize=(C.TEXTWIDTH_IN, 3.1), width_ratios=[1, 1, 1.15])
    for ax, zz, ttl in [(a0, z, "leaf order of the\nclustering"), (a1, zo, "optimal leaf order")]:
        dendrogram(zz, orientation="left", ax=ax, labels=women, color_threshold=0,
                   above_threshold_color=C.BRAND, leaf_font_size=6.5)
        ax.invert_yaxis()
        ax.set_title(ttl, loc="left")
        ax.spines[["left", "top", "right"]].set_visible(False)
        ax.set_xticks([])
    viz.heatmap(w, r.row_order, r.col_order, ax=a2, colorbar=False, row_labels=[""] * len(women),
                col_labels=events, highlight_exceptions=False, title=f"ordered by OLO\n{r.crossings:.0f} crossings")
    fig.tight_layout(w_pad=0.6)
    save(fig, "ch05_olo")
    num("ch05_olo_path_plain", path_plain)
    num("ch05_olo_path_olo", path_olo)
    num("ch05_olo_cross", r.crossings)
    num("ch05_olo_cols", ", ".join(events[j] for j in r.col_order))
    num("ch05_olo_ratio", r.crossing_ratio)
    rb = seriate.seriate(w, "barycenter", random_state=0)
    num("ch05_olo_bary_cross", rb.crossings)
    num("ch05_olo_bond", metrics.bond_energy(w, r.row_order, r.col_order))
    num("ch05_olo_bary_bond", metrics.bond_energy(w, rb.row_order, rb.col_order))


def fig_anneal() -> None:
    w, _ = _blocks(7)
    e = metrics.expected_crossings(w)
    fig, ax = plt.subplots(figsize=(C.TEXTWIDTH_IN * 0.88, 2.5))
    res = {}
    for init, col, lab in [("random", C.VERM, "from a random order"), ("barycenter", C.BRAND, "from the barycentre order")]:
        r = seriate.seriate(w, "anneal", init=init, phases=100, n_steps=40000, random_state=1, n_init=1)
        h = np.array(r.history) / e
        steps = np.linspace(0, 40000, len(h))
        ax.plot(steps, h, color=col, lw=1.1, label=lab)
        ax.axhline(r.crossing_ratio, color=col, lw=0.6, ls=":")
        res[init] = (h[0], r.crossing_ratio, r.info["t_start"])
    ax.set_xlabel("moves tried")
    ax.set_ylabel("crossing ratio of the current orders")
    ax.legend(frameon=False, loc="upper right")
    ax2 = ax.twinx()
    t = res["random"][2] * 1e-3 ** (np.linspace(0, 1, 200))
    ax2.plot(np.linspace(0, 40000, 200), t, color=C.GRAY, lw=0.8, ls="--")
    ax2.set_yscale("log")
    ax2.set_ylabel("temperature (dashed)", color=C.GRAY)
    ax2.spines["right"].set_visible(True)
    ax2.tick_params(axis="y", colors=C.GRAY)
    fig.tight_layout()
    save(fig, "ch05_anneal")
    num("ch05_an_rand_start", res["random"][0])
    num("ch05_an_rand_end", res["random"][1])
    num("ch05_an_bary_start", res["barycenter"][0])
    num("ch05_an_bary_end", res["barycenter"][1])
    num("ch05_an_tstart", res["random"][2], 1)
    rb = seriate.seriate(w, "barycenter", random_state=1)
    num("ch05_an_bary8", rb.crossing_ratio)


def fig_gallery() -> None:
    w, m, p = rx.table("counts")
    fig, axes = plt.subplots(3, 2, figsize=(C.TEXTWIDTH_IN, 5.6))
    for ax, meth in zip(axes.flat, CLASSICAL):
        r = seriate.seriate(w, meth, random_state=0)
        be = metrics.bond_energy(w, r.row_order, r.col_order)
        viz.heatmap(w, r.row_order, r.col_order, ax=ax, row_labels=m, col_labels=p, colorbar=False,
                    highlight_exceptions=False,
                    title=f"{NICE[meth]}\n{r.crossings:.0f} crossings, bond {be:.0f}")
        num(f"ch05_gal_{meth}_cross", r.crossings)
        num(f"ch05_gal_{meth}_bond", be)
    fig.tight_layout(h_pad=1.2)
    save(fig, "ch05_gallery")
    re_ = seriate.seriate(w, "exact")
    num("ch05_gal_exact_cross", re_.crossings)
    num("ch05_gal_exact_bond", metrics.bond_energy(w, re_.row_order, re_.col_order))
    num("ch05_gal_identity_cross", metrics.crossings(w))
    num("ch05_gal_identity_bond", metrics.bond_energy(w))


# ----------------------------------------------------------------------------------------
# 5.5  weighting
# ----------------------------------------------------------------------------------------
WEIGHTINGS = ["none", "binary", "log1p", "sqrt", "rank", "chi2", "row", "col"]


def _skewed():
    w, t = datasets.bipartite_pattern("blocks", 24, 32, k=4, weights="lognormal", noise=0.08, random_state=1)
    return w ** 3, t


def fig_weighting() -> None:
    w, t = _skewed()
    wb = (w > 0).astype(float)
    fig, axes = plt.subplots(2, 4, figsize=(C.TEXTWIDTH_IN, 3.1))
    rows = []
    for ax, wt in zip(axes.flat, WEIGHTINGS):
        r = seriate.seriate(w, "barycenter", weighting=wt, random_state=0)
        ur = metrics.crossing_ratio(wb, r.row_order, r.col_order)
        cont = 0.5 * (datasets.block_contiguity(r.row_order, np.asarray(t["labels"]["row"]))
                      + datasets.block_contiguity(r.col_order, np.asarray(t["labels"]["col"])))
        rows.append((wt, r.crossing_ratio, ur, cont, metrics.bond_energy(w, r.row_order, r.col_order)))
        viz.heatmap(np.log1p(w), r.row_order, r.col_order, ax=ax, colorbar=False, labels=False,
                    highlight_exceptions=False, title=f"{wt}\n{r.crossing_ratio:.2f} | {ur:.2f}")
    fig.tight_layout(h_pad=1.0)
    save(fig, "ch05_weighting")
    for wt, a, b, cont, be in rows:
        num(f"ch05_wt_{wt}_w", a)
        num(f"ch05_wt_{wt}_u", b)
        num(f"ch05_wt_{wt}_cont", cont)
    vals = w[w > 0]
    num("ch05_wt_max", vals.max(), 0)
    num("ch05_wt_median", np.median(vals), 2)
    num("ch05_wt_top_share", 100 * np.sort(vals)[::-1][: int(0.05 * len(vals))].sum() / vals.sum(), 0)
    num("ch05_wt_links", len(vals))
    # trade-off figure
    fig, ax = plt.subplots(figsize=(C.TEXTWIDTH_IN * 0.72, 2.5))
    offs = {"log1p": (5, -7), "sqrt": (-4, 5), "rank": (5, -3)}
    for k, (wt, a, b, cont, be) in enumerate(rows):
        ax.scatter(a, b, s=28, color=C.PALETTE[k % len(C.PALETTE)], zorder=3)
        dx, dy = offs.get(wt, (4, 3))
        ax.annotate(wt, (a, b), xytext=(dx, dy), textcoords="offset points", fontsize=7,
                    ha="right" if dx < 0 else "left")
    ax.set_xlabel("crossing ratio, weighted (product)")
    ax.set_ylabel("crossing ratio, unit (binary)")
    fig.tight_layout()
    save(fig, "ch05_weighting_tradeoff")


# ----------------------------------------------------------------------------------------
# 5.6  which method when
# ----------------------------------------------------------------------------------------
def _bench():
    import pandas as pd

    return pd.read_csv(BENCH / "seriation_patterns.csv"), pd.read_csv(BENCH / "seriation_real.csv")


ORDER = ["identity", "random", "degree", "barycenter", "median", "greedy_insertion", "adjacent", "sifting",
         "exact", "anneal", "spectral", "ra", "roc", "bea", "olo"]
KINDS = ["blocks", "biclique", "checkerboard", "nested", "banded", "staircase", "powerlaw", "random"]


def fig_bench() -> None:
    pat, _ = _bench()
    d = pat[pat["size"] == "30x40"]
    tab = d.groupby(["method", "kind"])["ratio"].mean().unstack()
    meths = [mm for mm in ORDER if mm in tab.index]
    vals = tab.loc[meths, KINDS].to_numpy()
    plan = d.groupby("kind")["planted_ratio"].mean()[KINDS].to_numpy()
    vals = np.vstack([vals, plan])
    names = [SHORT[mm] for mm in meths] + ["planted order"]
    fig, ax = plt.subplots(figsize=(C.TEXTWIDTH_IN, 3.7))
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("q", ["#1F6F50", "#7FC8A9", "#FFFFFF", "#F2B38A", C.VERM])
    im = ax.imshow(vals, cmap=cmap, vmin=0.25, vmax=1.05, aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            ax.text(j, i, f"{vals[i, j]:.2f}", ha="center", va="center", fontsize=6.3,
                    color="white" if vals[i, j] < 0.36 or vals[i, j] > 0.98 else C.INK)
    ax.set_xticks(range(len(KINDS)), KINDS, rotation=35, ha="left", rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(names)), names)
    ax.axhline(len(meths) - 0.5, color=C.INK, lw=0.8)
    for y in (2.5, 9.5):
        ax.axhline(y, color="white", lw=2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("crossing ratio (lower is better)")
    fig.tight_layout()
    save(fig, "ch05_bench")
    struct = [k for k in KINDS if k not in ("random", "powerlaw")]
    means = d[d["kind"].isin(struct)].groupby("method")["ratio"].mean()
    for mm in meths:
        num(f"ch05_b30_{mm}", means[mm])
    d2 = pat[pat["size"] == "200x300"]
    means2 = d2[d2["kind"].isin(struct)].groupby("method")["ratio"].mean()
    for mm in meths:
        if mm in means2 and np.isfinite(means2[mm]):
            num(f"ch05_b200_{mm}", means2[mm])
    num("ch05_b30_planted", d[d["kind"].isin(struct)].groupby("seed")["planted_ratio"].mean().mean())
    num("ch05_b30_random_best", d[d["kind"] == "random"].groupby("method")["ratio"].mean().min())
    num("ch05_b200_random_best", d2[d2["kind"] == "random"].groupby("method")["ratio"].mean().min())
    num("ch05_b_seeds", d["seed"].nunique())
    sd = d[d["kind"].isin(struct)]
    beaten, total = 0, 0
    for _, g in sd.groupby(["kind", "seed"]):
        ex = g.loc[g["method"] == "exact", "crossings"]
        if ex.empty or not np.isfinite(ex.iloc[0]):
            continue
        total += 1
        others = g.loc[(g["method"] != "exact"), "crossings"].min()
        beaten += int(others < ex.iloc[0] - 1e-9)
    num("ch05_b30_exact_beaten", beaten)
    num("ch05_b30_exact_tables", total)
    t30 = d.groupby("method")["time_s"].mean()
    t200 = d2.groupby("method")["time_s"].mean()
    for mm in ["barycenter", "sifting", "anneal", "greedy_insertion", "spectral", "ra", "bea", "olo", "exact"]:
        num(f"ch05_t30_{mm}", 1000 * t30[mm], 1)
        if mm in t200 and np.isfinite(t200[mm]):
            num(f"ch05_t200_{mm}", t200[mm], 2)


def fig_tradeoff() -> None:
    pat, real = _bench()
    struct = [k for k in KINDS if k not in ("random", "powerlaw")]
    fig, axes = plt.subplots(1, 2, figsize=(C.TEXTWIDTH_IN, 2.9), sharey=False)
    for ax, size in zip(axes, ["30x40", "200x300"]):
        d = pat[(pat["size"] == size) & pat["kind"].isin(struct)].copy()
        best = d.groupby(["kind", "seed"])["bond"].transform("max")
        d["rel_bond"] = d["bond"] / best
        g = d.groupby("method")[["ratio", "rel_bond"]].mean().dropna()
        for mm, row in g.iterrows():
            if mm in ("identity", "random"):
                continue
            grp = 0 if mm in CROSSING_METHODS + ["exact"] else (1 if mm in ("spectral", "ra") else 2)
            col = [C.BRAND, C.GREEN, C.VERM][grp] if mm != "degree" else C.GRAY
            ax.scatter(row["ratio"], row["rel_bond"], s=24, color=col, zorder=3)
            dx, dy = 5, 0
            if mm in ("median", "greedy_insertion", "adjacent", "sifting", "exact", "anneal"):
                continue
            ax.annotate(SHORT[mm], (row["ratio"], row["rel_bond"]), xytext=(dx, dy), textcoords="offset points",
                        fontsize=6.5, va="center")
        ax.set_title(size.replace("x", r" $\times$ "), loc="left")
        ax.set_xlabel("mean crossing ratio (lower is better)")
        ax.set_ylabel("mean bond energy / best")
        num(f"ch05_trade_{size.replace('x', '_')}_bea_bond", g.loc["bea", "rel_bond"])
        num(f"ch05_trade_{size.replace('x', '_')}_anneal_bond", g.loc["anneal", "rel_bond"])
        num(f"ch05_trade_{size.replace('x', '_')}_olo_bond", g.loc["olo", "rel_bond"])
    fig.tight_layout()
    save(fig, "ch05_tradeoff")


def table_real() -> None:
    _, real = _bench()
    rows = []
    best = real.groupby(["table", "seed"])["bond"].transform("max")
    real = real.assign(rel_bond=real["bond"] / best)
    g = real.groupby(["table", "method"])[["ratio", "rel_bond", "time_s"]].mean()
    tables = list(dict.fromkeys(real["table"]))
    for mm in ORDER:
        row = [NICE[mm]]
        for tb in tables:
            if (tb, mm) in g.index and np.isfinite(g.loc[(tb, mm), "ratio"]):
                row += [f"{g.loc[(tb, mm), 'ratio']:.3f}", f"{g.loc[(tb, mm), 'rel_bond']:.2f}"]
            else:
                row += ["n/a", "n/a"]
        rows.append(row)
    head = ["method", "ratio", "bond", "ratio", "bond"]
    tex = C.latex_table(rows, head, align="lrrrr")
    tex = tex.replace(r"\toprule", r"\toprule & \multicolumn{2}{c}{Davis (18 $\times$ 14)} & "
                      r"\multicolumn{2}{c}{Les Mis\'erables (77)} \\ \cmidrule(lr){2-3}\cmidrule(lr){4-5}", 1)
    save_table("ch05_real", tex)
    for tb, key in zip(tables, ["davis", "lesmis"]):
        sub = g.loc[tb]
        ok = sub["ratio"].dropna()
        num(f"ch05_real_{key}_best", ok.min())
        num(f"ch05_real_{key}_best_m", NICE[ok.idxmin()])
        num(f"ch05_real_{key}_bary", sub.loc["barycenter", "ratio"])
        num(f"ch05_real_{key}_ra", sub.loc["ra", "ratio"])
        num(f"ch05_real_{key}_bea", sub.loc["bea", "ratio"])
        num(f"ch05_real_{key}_olo", sub.loc["olo", "ratio"])
        num(f"ch05_real_{key}_roc", sub.loc["roc", "ratio"])
        num(f"ch05_real_{key}_spectral", sub.loc["spectral", "ratio"])


def fig_lesmis() -> None:
    s = datasets.les_miserables(shuffle=True, random_state=0)
    w = s.relations[0].matrix
    fig, axes = plt.subplots(2, 2, figsize=(C.TEXTWIDTH_IN, 5.1))
    for ax, meth in zip(axes.flat, ["barycenter", "spectral", "bea", "olo"]):
        r = seriate.seriate(w, meth, random_state=0)
        be = metrics.bond_energy(w, r.row_order, r.col_order)
        viz.heatmap(w, r.row_order, r.col_order, ax=ax, colorbar=False, labels=False, one_mode=True,
                    highlight_exceptions=False,
                    title=f"{NICE[meth]}\nratio {r.crossing_ratio:.2f}, bond energy {be:.0f}")
        num(f"ch05_lm_{meth}_ratio", r.crossing_ratio)
        num(f"ch05_lm_{meth}_bond", be)
    fig.tight_layout(h_pad=1.2)
    save(fig, "ch05_lesmis")


def fig_runtime() -> None:
    path = CACHE / "ch05_runtime.npz"
    meths = ["barycenter", "median", "greedy_insertion", "sifting", "anneal", "exact", "spectral", "ra",
             "roc", "bea", "olo"]
    sizes = np.array([24, 48, 96, 192])
    if path.exists():
        tm = np.load(path)["tm"]
    else:
        tm = np.full((len(meths), len(sizes)), np.nan)
        for b, n in enumerate(sizes):
            w, _ = datasets.bipartite_pattern("blocks", int(n), int(n * 4 // 3), k=4, noise=0.05, random_state=0)
            for a, mm in enumerate(meths):
                if mm == "exact" and n * 4 // 3 > 60:
                    continue
                tm[a, b] = seriate.seriate(w, mm, random_state=0).time
        np.savez(path, tm=tm)
    fig, ax = plt.subplots(figsize=(C.TEXTWIDTH_IN * 0.85, 2.7))
    styles = {"barycenter": (C.BRAND, "-"), "median": (C.SKY, "-"), "greedy_insertion": (C.PURPLE, "-"),
              "sifting": (C.ORANGE, "-"), "anneal": (C.VERM, "-"), "exact": (C.INK, "-"),
              "spectral": (C.GREEN, "--"), "ra": (C.GREEN, ":"), "roc": (C.GRAY, "--"),
              "bea": (C.YELLOW, "--"), "olo": (C.GRAY, ":")}
    ends = []
    for a, mm in enumerate(meths):
        col, ls = styles[mm]
        ok = np.isfinite(tm[a])
        ax.plot(sizes[ok], tm[a, ok], color=col, ls=ls, marker="o", ms=2.6, lw=1)
        if mm != "exact":
            ends.append((np.log10(tm[a, ok][-1]), SHORT[mm], mm))
        else:
            ax.text(sizes[ok][-1] * 1.12, tm[a, ok][-1], SHORT[mm], fontsize=6.3, va="center", color=C.INK)
    ends.sort()
    ys = [e[0] for e in ends]
    for k in range(1, len(ys)):
        ys[k] = max(ys[k], ys[k - 1] + 0.17)
    for (y0, lab, mm), y in zip(ends, ys):
        ax.text(sizes[-1] * 1.1, 10 ** y, lab, fontsize=6.3, va="center", color=C.INK)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks(sizes, [f"{n}x{n * 4 // 3}" for n in sizes])
    ax.set_xlim(20, 330)
    ax.set_xlabel("table size (rows x columns)")
    ax.set_ylabel("time (s)")
    fig.tight_layout()
    save(fig, "ch05_runtime")
    for a, mm in enumerate(meths):
        if np.isfinite(tm[a, -1]):
            num(f"ch05_rt_{mm}", tm[a, -1], 3)
    num("ch05_rt_exact24", tm[meths.index("exact"), 0], 2)
