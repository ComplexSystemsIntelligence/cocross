"""
Cells under a capacity limit: assigning tools to machines
=========================================================

A flexible manufacturing system makes sixty products with 120 cutting tools
on six machines, each with a tool magazine of 40 pockets. Products that run
on the same machine must find all their tools in its magazine, so the
question is how to group the products into cells whose tool needs fit the
magazine while few tools have to be duplicated. Ordering the product x tool
table brings the product families together; cutting the order into cells by
dynamic programming then respects the capacity exactly. The data follow the
tool assignment setting of Daranyi et al. (2023).

Run:  python examples/07_cells_and_capacity.py [--plot]

.. admonition:: In the book

   `Chapter 9 of the book <../book/09-from-orders-to-cells.html>`__, *From orders to cells*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch09a_metrics.py`, :ref:`sphx_glr_auto_examples_book_ch09b_capacity.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross
from cocross.anomaly import element_scores
from cocross.cells import pareto_front, segment
from cocross.datasets import block_contiguity, tool_assignment
from cocross.metrics import crossing_ratio

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data
# --------
# Products come in families that share a tool kit; ten common tools are used
# by many products and some special tools by one or two. The tool x machine
# table says which tools fit which spindle; it is a context relation.
schema, truth = tool_assignment(random_state=0)
uses = schema.relation("uses").matrix.toarray()
kind = truth["tool_kind"]
print(schema)
print(
    f"tools: {(kind == 'kit').sum()} kit, {(kind == 'special').sum()} special, {(kind == 'common').sum()} common"
)
print(f"product families: {truth['n_blocks']}, distinct tools per family: {truth['family_tools']}")
print(
    f"magazine: {truth['magazine']} pockets; all products together need {int((uses.sum(axis=0) > 0).sum())} tools"
)

# %%
# Ordering
# --------
# The table compares the update rules with and without the machine table.
# The family contiguity measures how well the families were recovered (1
# when every family is one run of products). The median rule comes much
# closer to the families than the barycentre rule, which is pulled off by
# the common tools: they sit near the middle of every product's
# barycentre.
print("\nmethod      machine table   family contiguity  uses ratio")
models = {}
for method in ("barycenter", "median"):
    for role in ("context", "supplementary"):
        schema.relation("fits").role = role
        m = CoCross(method=method, random_state=0).fit(schema)
        models[method, role] = m
        print(
            f"{method:10s}  {role:13s}  {block_contiguity(m.orders_['product'], truth['labels']['product']):18.2f}"
            f"  {m.crossing_ratios_['uses']:10.3f}"
        )
schema.relation("fits").role = "context"
model = models["median", "context"]
volumes = schema.sets["product"].weights

# %%
# Product volumes
# ---------------
# The annual volumes are element weights of the products. By default
# (``element_weights=True``) a link to a heavy product pulls its tool
# harder, so the order serves the high-volume products first. The table
# fits with and without the volumes and reports the plain crossing ratio
# of the usage table, its ratio with every link weighted by the volume of
# its product, the ratio of the ten largest products and of the others,
# and the family contiguity. With the volumes the ten largest products get
# a cleaner neighbourhood and the volume-weighted ratio falls; the plain
# ratio of the table, the ratio of the other products and the family
# contiguity get worse. Weighting by volume is a business choice that
# favours the products that matter most, not a free improvement.
top = np.zeros(60, bool)
top[np.argsort(-volumes)[:10]] = True
print("\nvolumes  plain ratio  volume-weighted  ten largest  others  family contiguity")
for ew in (False, True):
    m = CoCross(method="median", element_weights=ew, random_state=0).fit(schema)
    po, to = m.orders_["product"], m.orders_["tool"]
    es = element_scores(schema, m, "product", relation="uses").set_index("element")
    big = es.loc[np.flatnonzero(top)]
    rest = es.loc[np.flatnonzero(~top)]
    print(
        f"{'used' if ew else 'ignored':7s}  {m.crossing_ratios_['uses']:11.3f}"
        f"  {crossing_ratio(schema.relation('uses').matrix, po, to, row_weights=volumes):15.3f}"
        f"  {big['crossings'].sum() / big['expected'].sum():11.3f}"
        f"  {rest['crossings'].sum() / rest['expected'].sum():6.3f}"
        f"  {block_contiguity(po, truth['labels']['product']):17.2f}"
    )

# %%
# Cells without and with the magazine limit
# -----------------------------------------
# ``segment`` cuts the product order into contiguous cells. Without a limit
# the grouping efficacy picks the number of cells; with ``capacity=40`` every
# cell may need at most 40 distinct tools, and the dynamic programme returns
# the best cells that obey the limit. Here the efficacy already prefers
# cells of about one family each, which fit the magazine, so the limit does
# not bind; two small products get a cell of their own.
free = segment(model, on="product", relation="uses")
capped = segment(model, on="product", relation="uses", capacity=truth["magazine"])
print(f"\nno limit: {free.n_cells} cells, efficacy {free.efficacy:.3f}")
print(f"limit 40: {capped.n_cells} cells, efficacy {capped.efficacy:.3f}")
print("\ncell  products  tools  annual volume")
for k in range(capped.n_cells):
    members = capped.members(k)
    print(
        f"{k:4d}  {len(members):8d}  {int((uses[members].sum(axis=0) > 0).sum()):5d}  {volumes[members].sum():13.0f}"
    )

# %%
# How many cells?
# ---------------
# More cells need smaller magazines but load more duplicate tools. The
# Pareto front lists, for every number of cells, the smallest magazine that
# works and the extra load (duplicates) under the limit of 40. Six cells
# are the fewest that fit 40 pockets; every further cell saves magazine
# space and costs six to ten more duplicated tools.
front = pareto_front(model, on="product", capacity_relation="uses", capacity=truth["magazine"], max_cells=12)
print("\ncells  smallest magazine  extra load  Pareto")
for _, row in front.iterrows():
    extra = "-" if np.isnan(row["extra_load"]) else f"{row['extra_load']:.0f}"
    print(
        f"{row['n_cells']:5.0f}  {row['min_capacity']:17.0f}  {extra:>10s}  {'yes' if row['pareto'] else ''}"
    )


# %%
# Tool switches
# -------------
# If the product order is also the production sequence, a tool is loaded once
# for every run of consecutive products that need it. Ordering the table
# makes the columns closer to consecutive ones, which is what minimises the
# tool switches of a single machine (Tang and Denardo, 1988). The found order
# needs about as few loadings as the planted family order and little more
# than half as many as the input order.
def loads(order: np.ndarray) -> int:
    col = uses[order] > 0
    starts = col[0].astype(int) + (col[1:] & ~col[:-1]).sum(axis=0)
    return int(starts.sum())


print("\nproduct sequence   tool loadings")
print(f"input order        {loads(np.arange(60)):13d}")
print(f"planted families   {loads(truth['orders']['product']):13d}")
print(f"found order        {loads(model.orders_['product']):13d}")
print(f"lower bound        {int((uses.sum(axis=0) > 0).sum()):13d}  (every tool loaded once)")

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.mosaic(model, cells=capped).savefig(OUT / "07_cells.png", dpi=150)
    viz.chain(model, path=["product", "tool", "machine"]).savefig(OUT / "07_chain.png", dpi=150)
    print("\nSaved 07_cells.png and 07_chain.png")
