"""Figures, tables and numbers of chapter 2 (linked tables, labelled graphs and schemas)."""

from __future__ import annotations

import numpy as np

import running_example as rx
from _common import (BLUE, BRAND, GRAY, GREEN, INK, ORANGE, PALETTE, latex_table, num,
                     plt, save, save_table, width)
from cocross import CoCross, Schema, datasets, io, viz
from cocross.datasets import block_contiguity
from cocross.metrics import crossings

# the 19-triple example of section 2.4 (also printed in the text)
SMALL_TTL = """@prefix ex: <http://example.org/shop#> .
ex:CityBike  a ex:Product ; ex:annualVolume 12000 ;
             ex:hasComponent ex:Frame, ex:Brake .
ex:CargoBike a ex:Product ; ex:annualVolume 2500 ;
             ex:hasComponent ex:Frame, ex:Motor .
ex:Scooter   a ex:Product ; ex:annualVolume 15000 ;
             ex:hasComponent ex:Motor .
ex:Frame a ex:Component ; ex:suppliedBy ex:AlpineFrames .
ex:Brake a ex:Component ; ex:suppliedBy ex:AlpineFrames .
ex:Motor a ex:Component ; ex:suppliedBy ex:VoltDrive .
ex:AlpineFrames a ex:Supplier .
ex:VoltDrive    a ex:Supplier .
"""


def _untitle(fig, legend=True):
    """Drop the titles that the package views write into the figure (captions are LaTeX's).

    ``legend=False`` also removes a role legend that says only "core"."""
    for ax in fig.axes:
        for loc in ("left", "center", "right"):
            ax.set_title("", loc=loc)
        if not legend and ax.get_legend() is not None:
            ax.get_legend().remove()
    if fig._suptitle is not None:
        fig._suptitle.set_text("")
    return fig

def _kg_model():
    s = datasets.product_knowledge_graph()
    return s, CoCross(random_state=0).fit(s)


# ------------------------------------------------------------------ section 2.1/2.2 numbers
def num_running():
    w, _, _ = rx.table()
    num("ch02_rx_links", int(w.sum()))
    num("ch02_rx_cells", w.size)
    num("ch02_rx_density", w.sum() / w.size, 2)
    s = rx.star_schema()
    num("ch02_star_sets", len(s.sets))
    num("ch02_star_relations", len(s.relations))
    num("ch02_star_elements", sum(v.n for v in s.sets.values()))
    num("ch02_star_links", int(sum((np.asarray(r.matrix.todense() if hasattr(r.matrix, "todense") else r.matrix) != 0)
                                    .sum() for r in s.relations)))


def fig_star_schema():
    """F2.5: schema graph of the running star schema (machines at the centre)."""
    fig = _untitle(viz.schema_graph(rx.star_schema(), figsize=(3.7, 2.9)), legend=False)
    save(fig, "ch02_star_schema")


# ------------------------------------------------------------------ section 2.3 typed graph
def fig_typed_graph():
    """F2.7: Schema.to_multipartite of the chain schema, drawn by networkx in layers."""
    import networkx as nx

    s = rx.chain_schema()
    g = s.to_multipartite()
    num("ch02_typed_nodes", g.number_of_nodes())
    num("ch02_typed_edges", g.number_of_edges())
    order = ["operators", "machines", "parts", "materials"]
    for n, d in g.nodes(data=True):
        d["layer"] = order.index(d["set"])
    pos = nx.multipartite_layout(g, subset_key="layer", align="vertical", scale=1.0)
    # put the elements of every layer in label order from the top
    for st in order:
        nodes = [n for n, d in g.nodes(data=True) if d["set"] == st]
        nodes.sort(key=lambda n: g.nodes[n]["index"])
        ys = np.linspace(1, -1, len(nodes)) * (0.35 + 0.65 * len(nodes) / 7)
        for n, y in zip(nodes, ys):
            pos[n] = np.array([order.index(st) * 1.0, y])
    colours = {"uses": BLUE, "runs": GREEN, "madeof": ORANGE}
    shapes = {"operators": "D", "machines": "o", "parts": "s", "materials": "h"}
    fig, ax = plt.subplots(figsize=width(0.92, 0.5))
    for rel, col in colours.items():
        edges = [(u, v) for u, v, d in g.edges(data=True) if d["relation"] == rel]
        nx.draw_networkx_edges(g, pos, edgelist=edges, edge_color=col, width=1.1, ax=ax, alpha=0.9)
    for st in order:
        nodes = [n for n, d in g.nodes(data=True) if d["set"] == st]
        nx.draw_networkx_nodes(g, pos, nodelist=nodes, node_shape=shapes[st], node_color=INK,
                               node_size=260 if st != "materials" else 330, ax=ax, edgecolors="white")
    for n, d in g.nodes(data=True):
        x, y = pos[n]
        lab = d["label"]
        if d["set"] == "materials":
            ax.text(x + 0.16, y, lab, ha="left", va="center", fontsize=7, color=INK)
        else:
            ax.text(x, y, lab, ha="center", va="center", fontsize=6, color="white", fontweight="bold")
    for i, st in enumerate(order):
        ax.text(i, 1.22, st, ha="center", va="bottom", fontsize=8, fontweight="bold", color=BRAND)
    for rel, x in (("runs", 0.5), ("uses", 1.5), ("madeof", 2.5)):
        ax.text(x, -1.22, f"relation '{rel}'", ha="center", va="top", fontsize=7, color=colours[rel])
    ax.set_xlim(-0.3, 3.6)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")
    save(fig, "ch02_typed_graph")


# ------------------------------------------------------------------ section 2.4 RDF
def num_small_rdf():
    tr, pre = io.read_turtle(SMALL_TTL)
    num("ch02_small_triples", len(tr))
    num("ch02_small_type_triples", sum(t[1] == "rdf:type" for t in tr))
    num("ch02_small_literal_triples", sum(t[2].startswith('"') for t in tr))
    num("ch02_small_link_triples", sum(t[1] != "rdf:type" and not t[2].startswith('"') for t in tr))
    s = io.from_triples(tr, literal_weights=["ex:annualVolume"])
    num("ch02_small_sets", len(s.sets))
    num("ch02_small_relations", len(s.relations))
    num("ch02_small_kind", s.kind())
    back = io.to_triples(s)
    num("ch02_small_back_triples", len(back))


def num_kg():
    tr = datasets.product_knowledge_graph(as_triples=True)
    triples = tr[0] if isinstance(tr, tuple) else tr
    num("ch02_kg_triples", len(triples))
    s, m = _kg_model()
    num("ch02_kg_sets", len(s.sets))
    num("ch02_kg_relations", len(s.relations))
    num("ch02_kg_elements", sum(v.n for v in s.sets.values()))
    num("ch02_kg_kind", s.kind())
    for name, st in s.sets.items():
        num(f"ch02_kg_n_{name.lower()}", st.n)
    links = 0
    for r in s.relations:
        a = r.matrix.toarray() if hasattr(r.matrix, "toarray") else np.asarray(r.matrix)
        links += int((a != 0).sum())
        num(f"ch02_kg_links_{r.name.lower()}", int((a != 0).sum()))
    num("ch02_kg_links", links)
    # crossings in file order and after co-ordering
    rec = {k: np.arange(v.n) for k, v in s.sets.items()}
    tot_rec = sum(crossings(r.matrix, rec[r.source], rec[r.target]) for r in s.relations if not r.one_mode)
    tot_fit = sum(crossings(r.matrix, m.orders_[r.source], m.orders_[r.target])
                  for r in s.relations if not r.one_mode)
    num("ch02_kg_cross_file", tot_rec)
    num("ch02_kg_cross_fit", tot_fit)
    num("ch02_kg_cross_has_file", crossings(s.relations[0].matrix, rec["Product"], rec["Component"]))
    num("ch02_kg_cross_has_fit", m.crossings_["hasComponent"])
    num("ch02_kg_ratio_has_fit", m.crossing_ratios_["hasComponent"], 2)
    num("ch02_kg_cross_supplied_fit", m.crossings_["suppliedBy"])
    fam = s.meta["families"]
    for name in ("Product", "Component", "Supplier"):
        lab = fam[name]
        num(f"ch02_kg_contig_{name.lower()}", block_contiguity(m.orders_[name], lab), 2)
    num("ch02_kg_shared_components", int((fam["Component"] < 0).sum()))


def _alphabetical(s):
    return {k: np.array(sorted(range(v.n), key=lambda i: str(v.labels[i]).lower())) for k, v in s.sets.items()}


def fig_kg_heatmaps():
    """F2.11: hasComponent in alphabetical order (as an RDF store returns it) and co-ordered."""
    s, m = _kg_model()
    fam = s.meta["families"]
    alpha = _alphabetical(s)
    num("ch02_kg_cross_has_alpha", crossings(s.relation("hasComponent").matrix, alpha["Product"],
                                              alpha["Component"]))
    fig, axes = plt.subplots(2, 1, figsize=(4.4, 6.4), layout="constrained")
    viz.heatmap((s, alpha), relation="hasComponent", ax=axes[0], colorbar=False, highlight_exceptions=False)
    viz.heatmap(m, relation="hasComponent", ax=axes[1], colorbar=False, highlight_exceptions=False)
    for ax, ords, lab in zip(axes, [alpha, m.orders_], ["alphabetical order", "co-ordered"]):
        for loc in ("left", "center", "right"):
            ax.set_title("", loc=loc)
        ax.set_title(lab, fontsize=8.5, loc="left", pad=4)
        rl = ax.get_yticklabels()
        for tl, e in zip(rl, ords["Product"]):
            f = fam["Product"][e]
            tl.set_color(PALETTE[f] if f >= 0 else GRAY)
            tl.set_fontsize(6.5)
        for tl, e in zip(ax.get_xticklabels(), ords["Component"]):
            f = fam["Component"][e]
            tl.set_color(PALETTE[f] if f >= 0 else GRAY)
            tl.set_fontsize(6.5)
        ax.set_ylabel("")
        ax.set_xlabel("")
    names = s.meta["family_names"]
    handles = [plt.Rectangle((0, 0), 1, 1, color=PALETTE[i]) for i in range(len(names))]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=GRAY))
    fig.legend(handles, [*names, "shared"], loc="outside lower center", ncol=5, frameon=False, fontsize=7)
    save(fig, "ch02_kg_heatmaps")


def fig_kg_multipartite():
    """F2.12: the co-ordered knowledge graph as a multipartite drawing."""
    _, m = _kg_model()
    fig = _untitle(viz.multipartite(m, layers=["Product", "Component", "Supplier"],
                                    figsize=(4.98, 5.4)))
    save(fig, "ch02_kg_multipartite")


def fig_kg_block():
    """F2.13: the co-ordered knowledge graph as a block matrix."""
    _, m = _kg_model()
    fig = _untitle(viz.block_matrix(m, figsize=(4.6, 4.5)))
    save(fig, "ch02_kg_block")


# ------------------------------------------------------------------ section 2.5 shapes
def _shape_schemas():
    rng = np.random.default_rng(0)

    def m(a, b):
        return (rng.random((a, b)) < 0.4).astype(float)

    out = {}
    s = Schema(); s.add_relation("A", "B", m(5, 4)); out["pair"] = s
    s = Schema(); [s.add_relation("A", x, m(5, 4)) for x in "BCD"]; out["star"] = s
    s = Schema(); s.add_relation("A", "B", m(5, 4)); s.add_relation("B", "C", m(4, 3)); s.add_relation("C", "D", m(3, 4))
    out["chain"] = s
    s = Schema(); s.add_relation("A", "B", m(5, 4)); s.add_relation("B", "C", m(4, 3)); s.add_relation("B", "D", m(4, 3))
    s.add_relation("A", "E", m(5, 3)); out["tree"] = s
    s = Schema(); s.add_relation("A", "B", m(5, 4)); s.add_relation("B", "C", m(4, 3)); s.add_relation("C", "A", m(3, 5))
    out["cycle"] = s
    s = Schema(); d = m(5, 5); d = np.maximum(d, d.T); np.fill_diagonal(d, 0)
    s.add_relation("A", "B", m(5, 4)); s.add_relation("A", "A", d); out["self-loop"] = s
    s = Schema(); s.add_relation("A", "B", m(5, 4), name="count"); s.add_relation("A", "B", m(5, 4), name="cost")
    out["parallel"] = s
    s = Schema(); s.add_relation("A", "B", m(5, 4)); s.add_relation("B", "C", m(4, 3)); s.add_relation("C", "A", m(3, 5))
    s.add_relation("C", "D", m(3, 4)); s.add_relation("D", "A", m(4, 5)); out["general"] = s
    return out


def table_kinds():
    rows = []
    for name, s in _shape_schemas().items():
        n_one = sum(r.one_mode for r in s.relations)
        rows.append([name, len(s.sets), len(s.relations), n_one, rf"\code{{{s.kind()}}}"])
    tex = latex_table(rows, ["drawn shape", "sets", "relations", "one-mode", r"\code{kind()}"], align="lrrrl")
    save_table("ch02_kinds", tex)


# ------------------------------------------------------------------ section 2.7 OCEL
def fig_ocel_schema():
    """F2.17: schema graph of a generated object-centric event log."""
    log, _ = datasets.make_ocel_log()
    s = io.from_ocel(log)
    num("ch02_ocel_events", len(log["events"]))
    num("ch02_ocel_objects", len(log["objects"]))
    num("ch02_ocel_sets", len(s.sets))
    num("ch02_ocel_relations", len(s.relations))
    num("ch02_ocel_kind", s.kind())
    fig = _untitle(viz.schema_graph(s, figsize=(4.6, 4.0)), legend=False)
    save(fig, "ch02_ocel_schema")
