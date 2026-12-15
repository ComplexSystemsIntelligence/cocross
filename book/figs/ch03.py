"""Figures, tables and numbers of chapter 3 (bipartite and multipartite graphs)."""

from __future__ import annotations

import numpy as np

from _common import (BLUE, BRAND, GRAY, GREEN, INK, ORANGE, PALETTE, VERM, latex_table, num, plt, save,
                     save_table, width)
from cocross import CoCross, Schema, datasets, io, viz
from cocross.datasets import block_contiguity
from cocross.metrics import crossing_ratio, crossings, expected_crossings

KIND_LABEL = {"complete": "complete", "blocks": "blocks", "biclique": "bicliques", "noisy": "noisy blocks",
              "checkerboard": "checkerboard", "random": "random", "nested": "nested", "powerlaw": "power law",
              "banded": "banded", "staircase": "staircase", "robinson": "Robinson", "noisyband": "noisy band"}
GALLERY_A = ["complete", "blocks", "biclique", "noisy", "checkerboard", "random"]
GALLERY_B = ["nested", "powerlaw", "banded", "staircase", "noisyband", "robinson"]


def _untitle(fig, legend=True):
    for ax in fig.axes:
        for loc in ("left", "center", "right"):
            ax.set_title("", loc=loc)
        if not legend and ax.get_legend() is not None:
            ax.get_legend().remove()
    return fig

def _pattern(kind, n_rows=20, n_cols=24, seed=0):
    """A pattern of the gallery; 'noisy' and 'noisyband' are blocks and banded with 8 % noise."""
    if kind == "noisy":
        return datasets.bipartite_pattern("blocks", n_rows, n_cols, noise=0.08, random_state=seed)
    if kind == "noisyband":
        return datasets.bipartite_pattern("banded", n_rows, n_cols, noise=0.08, random_state=seed)
    return datasets.bipartite_pattern(kind, n_rows, n_cols, random_state=seed)


def _fit_table(w, one_mode=False, seed=0):
    """Co-order one table (a schema with one relation); returns row and column orders."""
    s = Schema()
    if one_mode:
        s.add_relation("A", "A", w)
        m = CoCross(random_state=seed).fit(s)
        return m.orders_["A"], m.orders_["A"]
    s.add_relation("rows", "cols", w)
    m = CoCross(random_state=seed).fit(s)
    return m.orders_["rows"], m.orders_["cols"]


def _panel(ax, w, ro, co, one_mode=False):
    viz.heatmap(w, ro, co, ax=ax, colorbar=False, labels=False, highlight_exceptions=False, one_mode=one_mode)
    for loc in ("left", "center", "right"):
        ax.set_title("", loc=loc)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_xticks([])
    ax.set_yticks([])


# ----------------------------------------------------------------- 3.1 prototypes drawn by hand
PROTOTYPES = {
    "complete": np.ones((6, 6)),
    "blocks": np.kron(np.eye(2), np.ones((3, 3))),
    "nested": np.array([[1 if j <= i else 0 for j in range(6)] for i in range(6)], float),
    "banded": np.array([[1 if abs(j - i) <= 1 else 0 for j in range(6)] for i in range(6)], float),
    "checkerboard": np.array([[1 if (i + j) % 2 == 0 else 0 for j in range(6)] for i in range(6)], float),
    "random": np.array([[1, 1, 0, 0, 0, 0], [1, 0, 1, 0, 0, 0], [0, 1, 0, 1, 0, 0],
                        [0, 0, 1, 1, 0, 0], [0, 0, 1, 0, 1, 1], [0, 0, 0, 1, 1, 1]], float),
}


def num_prototypes():
    """Crossings of the hand-drawn 6 x 6 prototypes in the drawn order and the proved minimum."""
    from cocross import seriate
    for name, w in PROTOTYPES.items():
        num(f"ch03_proto_{name}_drawn", crossings(w))
        res = seriate.seriate(w, method="exact", one_mode=False)
        num(f"ch03_proto_{name}_min", res.crossings)
        num(f"ch03_proto_{name}_links", int(w.sum()))
    num("ch03_proto_nested_upper", crossings(PROTOTYPES["nested"][::-1]))
    rng = np.random.default_rng(0)
    w = PROTOTYPES["random"]
    num("ch03_proto_random_shuffled", np.mean([crossings(w, rng.permutation(6), rng.permutation(6))
                                               for _ in range(2000)]), 1)
    num("ch03_proto_random_expected", expected_crossings(w), 1)



# ----------------------------------------------------------------- 3.1 kinds of bipartite graphs
_RESULTS: dict = {}


def _gallery(kinds, name):
    fig, axes = plt.subplots(3, len(kinds), figsize=width(1.0, 0.56), layout="constrained")
    for j, kind in enumerate(kinds):
        w, t = _pattern(kind)
        om = bool(t["one_mode"])
        n_r, n_c = w.shape
        rec = (np.arange(n_r), np.arange(n_c))
        pl = (np.asarray(t["row_order"]), np.asarray(t["col_order"]))
        fo = _fit_table(w, om)
        res = {}
        for i, (lab, (ro, co)) in enumerate([("shuffled", rec), ("planted", pl), ("co-ordered", fo)]):
            ax = axes[i, j]
            _panel(ax, w, ro, co, om)
            r = crossing_ratio(w, ro, co)
            res[lab] = (crossings(w, ro, co), r)
            ax.text(0.5, -0.04, f"ratio {r:.2f}", transform=ax.transAxes, ha="center", va="top", fontsize=6.5,
                    color=INK)
            if j == 0:
                ax.set_ylabel(lab, fontsize=8)
        axes[0, j].set_title(KIND_LABEL[kind], fontsize=8)
        res["expected"] = expected_crossings(w)
        res["links"] = int((w != 0).sum())
        res["shape"] = w.shape
        _RESULTS[kind] = res
    save(fig, name)


def fig_gallery_blocks():
    """F3.2: block-like kinds shuffled, in planted order and co-ordered."""
    _gallery(GALLERY_A, "ch03_gallery_blocks")


def fig_gallery_orders():
    """F3.3: order-like kinds (nested, power law, banded, staircase, noisy band, Robinson)."""
    _gallery(GALLERY_B, "ch03_gallery_orders")


def table_patterns():
    rows = []
    for kind in GALLERY_A + GALLERY_B:
        r = _RESULTS[kind]
        rows.append([KIND_LABEL[kind], f"{r['shape'][0]}x{r['shape'][1]}".replace("x", r"$\times$"), r["links"],
                     f"{r['expected']:.0f}", f"{r['planted'][0]:.0f}", f"{r['planted'][1]:.2f}",
                     f"{r['co-ordered'][0]:.0f}", f"{r['co-ordered'][1]:.2f}"])
    tex = latex_table(rows, ["kind", "size", "links", "expected", "planted", "ratio", "found", "ratio"],
                      align="lrrrrrrr")
    save_table("ch03_patterns", tex)
    for kind in GALLERY_A + GALLERY_B:
        r = _RESULTS[kind]
        num(f"ch03_pat_{kind}_ratio_found", r["co-ordered"][1], 2)
        num(f"ch03_pat_{kind}_ratio_planted", r["planted"][1], 2)
        num(f"ch03_pat_{kind}_found", r["co-ordered"][0])
        num(f"ch03_pat_{kind}_planted", r["planted"][0])
        num(f"ch03_pat_{kind}_expected", round(r["expected"]))
    num("ch03_pat_complete_cross", _RESULTS["complete"]["co-ordered"][0])


def num_complete_formula():
    """Crossings of a complete bipartite graph: every pair of rows and pair of columns cross once."""
    n_r, n_c = 20, 24
    num("ch03_complete_formula", n_r * (n_r - 1) // 2 * (n_c * (n_c - 1) // 2))


def fig_pattern_drawings():
    """F3.4: small two-layer drawings of six kinds in their co-ordered order."""
    kinds = ["blocks", "biclique", "nested", "banded", "checkerboard", "random"]
    fig, axes = plt.subplots(1, 6, figsize=width(1.0, 0.42), layout="constrained")
    for ax, kind in zip(axes, kinds):
        w, t = datasets.bipartite_pattern(kind, 7, 8, k=2, random_state=1,
                                          density=0.5 if kind == "random" else None)
        ro, co = _fit_table(w)
        viz.bipartite(w, ro, co, ax=ax, labels=False)
        c = crossings(w, ro, co)
        for loc in ("left", "center", "right"):
            ax.set_title("", loc=loc)
        for txt in list(ax.texts):
            if txt.get_text().startswith(("rows (", "columns (")):
                txt.remove()
        ax.set_title(f"{KIND_LABEL[kind]}\n{c:.0f} crossings", fontsize=7.5)
        num(f"ch03_draw_{kind}", c)
    save(fig, "ch03_pattern_drawings")


def fig_noise():
    """F3.5: crossing ratio of the planted and of the found order as noise grows."""
    kinds = ["blocks", "banded", "nested", "checkerboard"]
    noise = [0.0, 0.02, 0.05, 0.1, 0.15, 0.2]
    seeds = [0, 1, 2]
    fig, ax = plt.subplots(figsize=width(1.0, 0.42), layout="constrained")
    for kind, col in zip(kinds, [BLUE, VERM, GREEN, ORANGE]):
        found, planted = [], []
        for nz in noise:
            f, p = [], []
            for sd in seeds:
                w, t = datasets.bipartite_pattern(kind, 30, 40, noise=nz, random_state=sd)
                ro, co = _fit_table(w, seed=sd)
                f.append(crossing_ratio(w, ro, co))
                p.append(crossing_ratio(w, t["row_order"], t["col_order"]))
            found.append(np.mean(f))
            planted.append(np.mean(p))
        ax.plot(noise, found, "-o", color=col, ms=3.5, lw=1.4, label=f"{KIND_LABEL[kind]}, found")
        ax.plot(noise, planted, "--", color=col, lw=1.0, label=f"{KIND_LABEL[kind]}, planted")
        num(f"ch03_noise_{kind}_found0", found[0], 2)
        num(f"ch03_noise_{kind}_found10", found[3], 2)
        num(f"ch03_noise_{kind}_planted10", planted[3], 2)
        num(f"ch03_noise_{kind}_found20", found[-1], 2)
    ax.axhline(1.0, color=GRAY, lw=0.8, ls=":")
    ax.text(0.2, 0.97, "random order", ha="right", va="top", fontsize=7, color=GRAY)
    ax.set_xlabel("noise (share of flipped entries)")
    ax.set_ylabel("crossing ratio")
    ax.set_ylim(0, 1.05)
    ax.set_xticks(noise)
    ax.legend(fontsize=7, ncol=1, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    save(fig, "ch03_noise")


# ----------------------------------------------------------------- 3.2 one-mode tables
def fig_onemode():
    """F3.6: Robinson matrix, design structure matrix, Les Miserables: recorded vs co-ordered."""
    w_r, t_r = datasets.bipartite_pattern("robinson", 30, 30, random_state=0)
    s_d, t_d = datasets.make_dsm(n=30, n_blocks=4, random_state=0)
    w_d = s_d.relations[0].matrix
    w_d = w_d.toarray() if hasattr(w_d, "toarray") else np.asarray(w_d)
    s_l = datasets.les_miserables()
    w_l = s_l.relations[0].matrix
    w_l = w_l.toarray() if hasattr(w_l, "toarray") else np.asarray(w_l)
    fig, axes = plt.subplots(2, 3, figsize=width(1.0, 0.68), layout="constrained")
    for j, (w, lab) in enumerate([(w_r, "Robinson"), (w_d, "design structure matrix"),
                                  (w_l, "Les Misérables")]):
        n = w.shape[0]
        rec = np.arange(n)
        o, _ = _fit_table(w, one_mode=True)
        for i, order in enumerate([rec, o]):
            _panel(axes[i, j], w, order, order, True)
        axes[0, j].set_title(lab, fontsize=8)
        r0, r1 = crossing_ratio(w, rec, rec), crossing_ratio(w, o, o)
        axes[0, j].text(0.5, -0.03, f"ratio {r0:.2f}", transform=axes[0, j].transAxes, ha="center", va="top",
                        fontsize=7)
        axes[1, j].text(0.5, -0.03, f"ratio {r1:.2f}", transform=axes[1, j].transAxes, ha="center", va="top",
                        fontsize=7)
        key = ["robinson", "dsm", "lesmis"][j]
        num(f"ch03_om_{key}_rec", r0, 2)
        num(f"ch03_om_{key}_fit", r1, 2)
        num(f"ch03_om_{key}_n", n)
    axes[0, 0].set_ylabel("recorded", fontsize=8)
    axes[1, 0].set_ylabel("co-ordered", fontsize=8)
    num("ch03_om_dsm_contig", block_contiguity(_fit_table(w_d, one_mode=True)[0], t_d["labels"]
                                               [list(t_d["labels"])[0]]) if isinstance(t_d["labels"], dict)
        else block_contiguity(_fit_table(w_d, one_mode=True)[0], t_d["labels"]), 2)
    save(fig, "ch03_onemode")


# ----------------------------------------------------------------- 3.4 three ways to draw
BOM_SPEC = [("product", "assembly", "consistsOf"), ("assembly", "part", "contains"),
            ("part", "material", "madeOf"), ("part", "supplier", "boughtFrom"), ("part", "part", "interface")]
BOM_SIZES = {"product": 8, "assembly": 12, "part": 24, "material": 8, "supplier": 10}


def _bom():
    s, t = datasets.make_multipartite(BOM_SPEC, k=3, density=0.45, noise=0.02, sizes=BOM_SIZES, random_state=3)
    prefix = {"product": "Pr", "assembly": "A", "part": "Pt", "material": "M", "supplier": "S"}
    for name, st in s.sets.items():
        st.labels = [f"{prefix[name]}{i + 1}" for i in range(st.n)]
    return s, t


def fig_bom_multipartite():
    """F3.8: a generated bill-of-materials schema, co-ordered, as a multipartite drawing."""
    s, t = _bom()
    m = CoCross(random_state=0).fit(s)
    fig = _untitle(viz.multipartite(m, layers=["product", "assembly", "part", "supplier"], figsize=(4.98, 5.0)))
    save(fig, "ch03_bom_multipartite")
    num("ch03_bom_sets", len(s.sets))
    num("ch03_bom_relations", len(s.relations))
    num("ch03_bom_elements", sum(v.n for v in s.sets.values()))
    num("ch03_bom_kind", s.kind())
    for r in s.relations:
        num(f"ch03_bom_ratio_{r.name.lower()}", m.crossing_ratios_[r.name], 2)
    for name in s.sets:
        num(f"ch03_bom_contig_{name}", block_contiguity(m.orders_[name], t["labels"][name]), 2)


def fig_bom_views():
    """F3.9: the same schema as a schema graph and as a block pattern."""
    s, _ = _bom()
    fig = _untitle(viz.block_matrix(s, mode="blocks", figsize=(3.9, 3.8)))
    save(fig, "ch03_bom_blocks")


def fig_bom_block_links():
    """F3.10: the block matrix of the bill of materials, recorded and co-ordered."""
    s, t = _bom()
    m = CoCross(random_state=0).fit(s)
    fig = _untitle(viz.block_matrix(m, figsize=(4.6, 4.5)))
    save(fig, "ch03_bom_block_links")


def fig_bom_by_cluster():
    """F3.13: the supra-adjacency of the bill of materials sorted by set and sorted by planted cluster."""
    s, t = _bom()
    m = CoCross(random_state=0).fit(s)
    b, off = s.block_matrix(orders=m.orders_)
    img = (b.toarray() != 0).astype(float)
    names = list(off)
    set_of = np.concatenate([[k] * (off[n][1] - off[n][0]) for k, n in enumerate(names)])
    clus = np.concatenate([np.asarray(t["labels"][n])[m.orders_[n]] for n in names])
    by_cluster = np.lexsort((set_of, clus))
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.52), layout="constrained")
    cmap = plt.matplotlib.colors.ListedColormap(["#FFFFFF", BRAND])
    axes[0].imshow(img, cmap=cmap, interpolation="nearest")
    for n, (a, z) in off.items():
        if a > 0:
            axes[0].axhline(a - 0.5, color=GRAY, lw=0.6)
            axes[0].axvline(a - 0.5, color=GRAY, lw=0.6)
    axes[0].set_xticks([(a + z - 1) / 2 for a, z in off.values()])
    axes[0].set_xticklabels(names, rotation=90, fontsize=6.5)
    axes[0].set_yticks([(a + z - 1) / 2 for a, z in off.values()])
    axes[0].set_yticklabels(names, fontsize=6.5)
    axes[0].set_title("sorted by set (co-ordered)", fontsize=8)
    img2 = img[np.ix_(by_cluster, by_cluster)]
    cols = np.array(PALETTE)[set_of[by_cluster]]
    axes[1].imshow(img2, cmap=cmap, interpolation="nearest")
    cl_sorted = clus[by_cluster]
    for k in range(1, len(cl_sorted)):
        if cl_sorted[k] != cl_sorted[k - 1]:
            axes[1].axhline(k - 0.5, color=VERM, lw=0.8)
            axes[1].axvline(k - 0.5, color=VERM, lw=0.8)
    n = img.shape[0]
    for k in range(n):
        axes[1].add_patch(plt.Rectangle((-2.6, k - 0.5), 1.6, 1, color=cols[k], clip_on=False, lw=0))
        axes[1].add_patch(plt.Rectangle((k - 0.5, n - 0.5 + 0.6), 1, 1.6, color=cols[k], clip_on=False, lw=0))
    axes[1].set_xticks([])
    axes[1].set_yticks([])
    axes[1].set_title("sorted by planted cluster", fontsize=8)
    handles = [plt.Rectangle((0, 0), 1, 1, color=PALETTE[k]) for k in range(len(names))]
    fig.legend(handles, names, loc="outside lower center", ncol=len(names), frameon=False, fontsize=7)
    for ax in axes:
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(GRAY)
            sp.set_linewidth(0.6)
    save(fig, "ch03_bom_by_cluster")
    num("ch03_bom_n", n)
    num("ch03_bom_nnz", int(b.nnz))
    num("ch03_bom_k", int(t["n_blocks"]))


# ----------------------------------------------------------------- 3.5 structured block matrices
SHAPES = {
    "star": [("A", "B"), ("A", "C"), ("A", "D")],
    "chain": [("A", "B"), ("B", "C"), ("C", "D")],
    "tree": [("A", "B"), ("B", "C"), ("B", "D"), ("A", "E")],
    "cycle": [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
    "star + DSM": [("A", "A"), ("A", "B"), ("A", "C")],
    "parallel": [("A", "B", "count"), ("A", "B", "cost"), ("B", "C")],
}


def fig_block_shapes():
    """F3.11: sparsity pattern of the block matrix of six generated schemas, shuffled and co-ordered."""
    fig, axes = plt.subplots(2, len(SHAPES), figsize=width(1.0, 0.42), layout="constrained")
    for j, (name, spec) in enumerate(SHAPES.items()):
        s, t = datasets.make_multipartite(spec, k=3, density=0.6, noise=0.02, sizes=10, random_state=j)
        m = CoCross(random_state=0).fit(s)
        for i, orders in enumerate([None, m.orders_]):
            b, off = s.block_matrix(orders=orders)
            ax = axes[i, j]
            img = (b.toarray() != 0).astype(float)
            ax.imshow(img, cmap=plt.matplotlib.colors.ListedColormap(["#FFFFFF", BRAND]), interpolation="nearest")
            n = img.shape[0]
            for st, (a, z) in off.items():
                if a > 0:
                    ax.axhline(a - 0.5, color=GRAY, lw=0.6)
                    ax.axvline(a - 0.5, color=GRAY, lw=0.6)
            ax.set_xticks([(a + z - 1) / 2 for a, z in off.values()])
            ax.set_xticklabels(list(off), fontsize=6)
            ax.set_yticks([(a + z - 1) / 2 for a, z in off.values()])
            ax.set_yticklabels(list(off), fontsize=6)
            ax.tick_params(length=0, pad=1)
            for sp in ax.spines.values():
                sp.set_visible(True)
                sp.set_color(GRAY)
                sp.set_linewidth(0.6)
        axes[0, j].set_title(f"{name}\n({s.kind()})", fontsize=7.5)
        if j == 0:
            axes[0, j].set_ylabel("shuffled", fontsize=8)
            axes[1, j].set_ylabel("co-ordered", fontsize=8)
        num(f"ch03_shape_{name.split()[0]}_kind", s.kind())
    save(fig, "ch03_block_shapes")


def fig_mdm():
    """F3.12: a multiple-domain matrix: component DSM with functions and teams, co-ordered."""
    spec = [("component", "component", "interface"), ("component", "function", "realises"),
            ("component", "team", "designedBy"), ("function", "function", "dependsOn")]
    s, t = datasets.make_multipartite(spec, k=3, density=0.55, noise=0.03,
                                      sizes={"component": 18, "function": 12, "team": 6}, random_state=5)
    for name, st in s.sets.items():
        st.labels = [f"{name[0].upper()}{i + 1}" for i in range(st.n)]
    m = CoCross(random_state=0).fit(s)
    fig = _untitle(viz.block_matrix(m, figsize=(4.6, 4.5)))
    save(fig, "ch03_mdm")
    num("ch03_mdm_kind", s.kind())
    num("ch03_mdm_n", sum(v.n for v in s.sets.values()))
    num("ch03_mdm_contig_component", block_contiguity(m.orders_["component"], t["labels"]["component"]), 2)


def num_block_matrix_example():
    """The tiny example of the three-ways figure: shape and number of non-zeros of B."""
    s = Schema()
    s.add_relation("A", "B", np.array([[1, 1, 0], [0, 1, 1]]), name="R")
    s.add_relation("B", "C", np.array([[1, 0], [1, 1], [0, 1]]), name="S")
    b, off = s.block_matrix()
    num("ch03_tiny_n", b.shape[0])
    num("ch03_tiny_nnz", b.nnz)


# ----------------------------------------------------------------- 3.6 what they represent
def fig_ocel_block():
    """F3.14: a generated object-centric event log as a co-ordered block matrix."""
    log, _ = datasets.make_ocel_log()
    s = io.from_ocel(log)
    m = CoCross(random_state=0).fit(s)
    fig = _untitle(viz.block_matrix(m, figsize=(4.6, 4.5)))
    save(fig, "ch03_ocel_block")
    num("ch03_ocel_elements", sum(v.n for v in s.sets.values()))
    num("ch03_ocel_relations", len(s.relations))
    num("ch03_ocel_kind", s.kind())


# ----------------------------------------------------------------- 3.7 generators
def fig_generators():
    """F3.15: crossing ratio and block contiguity of the found orders as the generators add noise."""
    noise = [0.0, 0.05, 0.1, 0.15, 0.2]
    gens = {
        "star": lambda nz, sd: datasets.make_star(n_centre=40, leaf_sizes=(20, 15, 20), noise=nz, random_state=sd),
        "chain": lambda nz, sd: datasets.make_chain(sizes=(30, 35, 25, 30), noise=nz, random_state=sd),
        "cycle": lambda nz, sd: datasets.make_cycle(sizes=(25, 30, 25, 30), noise=nz, random_state=sd),
    }
    fig, axes = plt.subplots(1, 2, figsize=width(1.0, 0.36), layout="constrained")
    for (name, g), col in zip(gens.items(), [BLUE, VERM, GREEN]):
        rat_f, rat_p, con = [], [], []
        for nz in noise:
            rf, rp, cc = [], [], []
            for sd in (0, 1, 2):
                s, t = g(nz, sd)
                m = CoCross(random_state=sd).fit(s)
                tot_c = sum(m.crossings_.values())
                exp = sum(expected_crossings(r.matrix) for r in s.relations)
                pl = sum(crossings(r.matrix, t["orders"][r.source], t["orders"][r.target]) for r in s.relations)
                rf.append(tot_c / exp)
                rp.append(pl / exp)
                cc.append(np.mean([block_contiguity(m.orders_[k], t["labels"][k]) for k in s.sets]))
            rat_f.append(np.mean(rf))
            rat_p.append(np.mean(rp))
            con.append(np.mean(cc))
        axes[0].plot(noise, rat_f, "-o", color=col, ms=3.5, lw=1.4)
        axes[0].plot(noise, rat_p, "--", color=col, lw=1.0)
        axes[1].plot(noise, con, "-o", color=col, ms=3.5, lw=1.4, label=name)
        num(f"ch03_gen_{name}_contig0", con[0], 2)
        num(f"ch03_gen_{name}_contig10", con[2], 2)
        num(f"ch03_gen_{name}_ratio10", rat_f[2], 2)
        num(f"ch03_gen_{name}_planted10", rat_p[2], 2)
    for ax in axes:
        ax.set_xticks(noise)
    axes[0].set_xlabel("noise")
    axes[0].set_ylabel("crossing ratio (all relations)")
    from matplotlib.lines import Line2D
    axes[0].legend([Line2D([], [], color=INK, lw=1.4, marker="o", ms=3.5), Line2D([], [], color=INK, lw=1.0, ls="--")],
                   ["found orders", "planted orders"], fontsize=7, frameon=False, loc="lower right")
    axes[1].set_xlabel("noise")
    axes[1].set_ylabel("block contiguity (mean over sets)")
    axes[1].set_ylim(0, 1.05)
    axes[1].legend(fontsize=7, frameon=False)
    save(fig, "ch03_generators")
