"""
Tool magazines: groups, Pareto front and switches
=================================================

The first case of `Chapter 14 of the book <../../book/14-case-studies.html>`__ assigns 60 products to the tool magazines of
a flexible manufacturing cell. This example repeats the analysis step by
step: it co-orders the product--tool and tool--machine tables, cuts the
products into groups that fit a magazine, lists the Pareto front of
groups against magazine size, and studies how the number of groups and
the tool switches of the co-ordered production sequence change with the
magazine.

.. admonition:: In the book

   This page is a worked example of `Chapter 14 of the book <../../book/14-case-studies.html>`__, *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/14-case-studies.html#worked-ch14a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch14b_traceability.py`, :ref:`sphx_glr_auto_examples_book_ch14c_ranking.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# ``tool_assignment`` plants product families with their own tool kits,
# a few common tools, special tools and borrowed tools. The tool--machine
# table is a context relation with a weak coupling, so the products
# decide the order of the tools.
import matplotlib.pyplot as plt
import numpy as np

from cocross import CoCross, cells, datasets, viz

s, truth = datasets.tool_assignment(random_state=0)
for r in s.relations:
    print(
        f"{r.name:5s} {r.source:8s} x {r.target:8s} role {r.role:8s}"
        f" coupling {r.coupling}"
    )
U = s.relations[0].matrix.toarray()
print(f"{int(U.sum())} links, magazine {truth['magazine']} tools")

# %%
# Co-ordering and the capacity cut
# --------------------------------
# The default estimator orders all three sets. The segmentation of
# `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ then cuts the product order into groups whose distinct tools
# fit the magazine (``capacity`` counts distinct linked tools of the
# ``capacity_relation``).
model = CoCross(random_state=0).fit(s)
print({k: round(v, 3) for k, v in model.crossing_ratios_.items()})
groups = cells.segment(
    model, on="product", capacity=40, capacity_relation="uses"
)
loads = [
    int((U[groups.members(k)].sum(0) > 0).sum())
    for k in range(groups.n_cells)
]
print(f"{groups.n_cells} groups, loads {loads}")

# %%
# The groups on the usage table: the common tools are exceptional links
# of almost every group, which is why they must be loaded into every
# magazine.
#
# The usage table co-ordered, with the capacity groups of the
# products and their exceptional links.
fig = viz.heatmap(
    model, relation="uses", cells=groups, figsize=(4.9, 2.9)
)

# %%
# The Pareto front
# ----------------
# The efficacy-optimal cut uses more groups than needed. The Pareto
# front lists, for every number of groups, the smallest magazine that a
# contiguous cut of the product order needs and the tools loaded more
# than once.
pf = cells.pareto_front(
    model, on="product", capacity_relation="uses", max_cells=12
)
print(
    pf[["n_cells", "min_capacity", "extra_load", "pareto"]].to_string(
        index=False
    )
)

# %%
# Parameter study: the magazine size
# ----------------------------------
# For magazines of 30 to 70 tools the table gives the number of groups
# of the capacity cut, the smallest feasible number of groups from the
# Pareto front, and the tool switches (Keep Tool Needed Soonest) of the
# recorded and the co-ordered product sequence. The lower bound of the
# switches is the number of tools minus the magazine.
coh = cells.cohesive_order(model, on="product", random_state=0)
seqs = {
    "recorded": np.arange(U.shape[0]),
    "co-ordered": model.orders_["product"],
    "cell-preserving": coh.orders_["product"],
}
print("magazine groups min-groups bound recorded co-ord cell-pres")
rows = []
for cap in (30, 40, 50, 60, 70):
    g = cells.segment(
        model, on="product", capacity=cap, capacity_relation="uses"
    ).n_cells
    kmin = int(pf.loc[pf["min_capacity"] <= cap, "n_cells"].min())
    sw = [
        cells.tool_switches(U[o], capacity=cap)["switches"]
        for o in seqs.values()
    ]
    rows.append((cap, sw))
    print(
        f"{cap:8d} {g:6d} {kmin:10d} {U.shape[1] - cap:5d}"
        f" {sw[0]:8d} {sw[1]:6d} {sw[2]:9d}"
    )

# %%
# Reading the study: the capacity cut always uses more groups than the
# minimum, because it maximises grouping efficacy, which prefers groups
# that follow the families. Both co-ordered sequences stay at or near the
# lower bound for every magazine, while the recorded sequence needs two
# to four times as many switches.
#
# Tool switches of three product sequences against the magazine
# size; the dashed line is the lower bound.
fig, ax = plt.subplots(figsize=(4.4, 2.6))
caps = [c for c, _ in rows]
for k, name in enumerate(seqs):
    ax.plot(caps, [sw[k] for _, sw in rows], "o-", ms=3, label=name)
ax.plot(
    caps,
    [U.shape[1] - c for c in caps],
    "k--",
    lw=0.8,
    label="lower bound",
)
ax.set_xlabel("magazine (tools)")
ax.set_ylabel("tool switches")
ax.legend(frameon=False, fontsize=7)
fig.tight_layout()

# %%
# Families kept whole
# -------------------
# The switches cannot tell whether a family is split in two. The
# contiguity of the planted families along the product order can, and
# the cell-preserving order of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ keeps them whole at the same
# crossing ratio.
lab = np.asarray(truth["labels"]["product"])
for name, o in seqs.items():
    cont = datasets.block_contiguity(np.asarray(o), lab)
    print(f"{name:16s} family contiguity {cont:.2f}")
print(
    f"ratio co-ordered {model.crossing_ratios_['uses']:.3f}, "
    f"cell-preserving {coh.crossing_ratios_['uses']:.3f}"
)

# %%
# What next
# ---------
# A planner chooses a point of the Pareto front by the price of a larger
# magazine against the price of duplicated tools, runs the products in
# the cell-preserving order, and loads the tools of each group. The same
# analysis applies to any jobs-by-resources table with a resource limit:
# dies in presses, reagents in analysers, software licences in teams.
