"""
Roles, a supplementary test and a goal in a product knowledge graph
===================================================================

The product knowledge graph of `Chapter 2 of the book <../../book/02-linked-tables-labelled-graphs-and.html>`__ links fourteen products of four
families to their components, standards and markets, and the components
to materials, suppliers and substitutes. This example gives the tables
the roles of `Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__: the bill of materials is core, the standards are
context, the markets are only shown. It tests whether the markets agree
with the order, anchors the products to their annual volume and reads
which products resist the goal.

.. admonition:: In the book

   This page is a worked example of `Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__, *Context, anchors and time*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/08-context-anchors-and-time.html#worked-ch08a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch08b_time.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# Six sets and six relations, read from the Turtle file that ships with
# the package. The families of the products and components are stored in
# the schema metadata; annual volumes are element weights of the products.
import textwrap

import numpy as np
from scipy.stats import kendalltau

from cocross import CoCross, context, datasets, metrics, seriate

kg = datasets.product_knowledge_graph()
for r in kg.relations:
    print(
        f"{r.name:13s} {r.source:>9s} - {r.target:<9s} links {r.matrix.nnz}"
    )
family = np.asarray(kg.meta["families"]["Product"])
names = kg.meta["family_names"]
products = kg.sets["Product"].labels
volume = np.asarray(kg.sets["Product"].weights)

# %%
# Giving the tables their roles
# -----------------------------
# The question is about the bill of materials (products, components and
# what the components are made of and supplied by). Standards are
# background and become context; markets are only drawn. The function
# ``roles`` returns a copy of the graph with the standards at a given
# coupling.


def roles(kappa):
    s = kg.copy()
    s.relation("soldIn").role = "supplementary"
    std = s.relation("compliesWith")
    if kappa == 0:
        std.role = "supplementary"
    elif kappa < 1:
        std.role, std.coupling = "context", kappa
    return s


def family_runs(order):
    return datasets.block_contiguity(order, family)


print("kappa  hasComponent  compliesWith  soldIn  product families")
for kappa in (0.0, 0.25, 0.5, 1.0):
    m = CoCross(random_state=0).fit(roles(kappa))
    r = m.crossing_ratios_
    print(
        f"{kappa:5.2f}  {r['hasComponent']:12.3f}  {r['compliesWith']:12.3f}"
        f"  {r['soldIn']:6.3f}  {family_runs(m.orders_['Product']):.2f}"
    )

# %%
# Reading the coupling study
# --------------------------
# The standards are an ally of the bill of materials: as soon as they
# pull, even weakly, the component table becomes cleaner and the four
# product families come out whole. Beyond a coupling of 0.25 nothing
# changes, so the choice is easy; 0.5 is kept. The markets, never
# fitted, are nevertheless almost free of crossings in the finished
# order, and the products run family by family.
model = CoCross(random_state=0).fit(roles(0.5))
print(
    textwrap.fill(
        ", ".join(products[i] for i in model.orders_["Product"]),
        width=70,
    )
)

# %%
# Testing the supplementary market table
# --------------------------------------
# Does the order explain the markets? The crossing ratio of the market
# table in the fitted product order is compared with 500 random product
# orders, each with the markets placed by one barycentre step.
M = kg.relation("soldIn").matrix.toarray()
observed = metrics.crossing_ratio(
    M, model.orders_["Product"], model.orders_["Market"]
)
rng = np.random.default_rng(0)
rand = []
for _ in range(500):
    p = rng.permutation(len(products))
    rand.append(
        metrics.crossing_ratio(
            M, p, seriate.one_sided(M, p, side="col")
        )
    )
rand = np.asarray(rand)
print(
    f"observed {observed:.3f}  random mean {rand.mean():.3f}"
    f"  share of random orders as good: {np.mean(rand <= observed):.3f}"
)

# %%
# A goal: high volume first
# -------------------------
# The product manager wants the products ordered by annual volume, the
# biggest first, but not at any price. The anchor strength is swept; the
# table gives the agreement with the volume order, whether the families
# stay whole, the ratio of the component table and the anchor cost. Up
# to strength 0.5 the families move as blocks, so the agreement depends
# on which block comes first and need not grow; from strength 1 on the
# families break up and the component table pays.
print("strength  tau  families  hasComponent  anchor cost")
for mu in (0.0, 0.25, 0.5, 1.0, 2.0, "fixed"):
    s = roles(0.5)
    if mu == "fixed":
        s.anchor("Product", target=-volume, fixed=True)
    elif mu > 0:
        s.anchor("Product", target=-volume, strength=mu)
    m = CoCross(random_state=0).fit(s)
    tau = kendalltau(m.positions_["Product"], -volume).statistic
    cost = metrics.anchor_cost(s, m.orders_)
    print(
        f"{mu!s:>8}  {tau:4.2f}  {family_runs(m.orders_['Product']):8.2f}"
        f"  {m.crossing_ratios_['hasComponent']:12.3f}  {cost:11.3f}"
    )

# %%
# Which products resist the goal?
# -------------------------------
# At strength 1 the products are listed with their volume rank and their
# position. A product far from its volume rank is held back by its
# components: it shares them with products of quite different volume.
s1 = roles(0.5)
s1.anchor("Product", target=-volume, strength=1.0)
m1 = CoCross(random_state=0).fit(s1)
vrank = np.argsort(np.argsort(-volume))
for pos, i in enumerate(m1.orders_["Product"]):
    print(
        f"{pos:2d}  {products[i]:16s} {names[family[i]]:10s}"
        f" volume rank {vrank[i]:2d}"
    )

# %%
# One order for all tables?
# -------------------------
# Contextual orders let every table keep its own product order, tied to
# a consensus. The bending of the product order shows which table would
# like a different picture; the tension tells the same in crossings.
# Even when every table is ordered on its own (coupling 0) the component
# and standard tables give exactly the consensus order of the products:
# one order for all tables loses nothing here. The tension is highest for
# the substitutes, a sparse one-mode table that links components across
# families, and for the component table, which carries most links.
co = context.contextual_orders(roles(0.5), coupling=0.0, random_state=0)
for rel, bend in co.bending.items():
    if "Product" in bend:
        print(
            f"{rel:13s} bending of the product order {bend['Product']:.3f}"
        )
t = context.tension(model.schema_, model.orders_)
print(
    "tension:",
    textwrap.fill(
        ", ".join(f"{k} {v:.2f}" for k, v in t.items()),
        width=60,
        subsequent_indent="  ",
    ),
)

# %%
# The picture
# -----------
# The products anchored to their volume (strength 1) are drawn with
# their components and their markets. The component table shows where
# the families were broken up to follow the goal; the market table, still
# supplementary, shows that markets follow the families, not the volume.
#
# Products anchored to their annual volume (strength 1), with
# their components (left) and their markets (right) in the fitted orders.
import matplotlib.pyplot as plt

from cocross import viz

fig, axs = plt.subplots(
    1, 2, figsize=(4.98, 3.2), gridspec_kw={"width_ratios": [20, 6]}
)
viz.heatmap(
    m1, relation="hasComponent", ax=axs[0], colorbar=False, title=""
)
viz.heatmap(m1, relation="soldIn", ax=axs[1], colorbar=False, title="")
axs[1].set_yticklabels([])
fig.tight_layout()

# %%
# What to do next
# ---------------
# The anchored view answers the product manager's question and shows the
# exceptions in one picture. To follow the products over several years,
# fit one graph per year with ``dynamic.fit_sequence`` (`Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__); to
# decide which components to standardise, cut the component order into
# cells (`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__).
