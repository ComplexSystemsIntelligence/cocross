"""Crossings of chains, records and uncertain links
=================================================

This example counts the kinds of crossings of `Chapter 4 of the book <../../book/04-crossings-and-barycentric-coordinates.html>`__ that go beyond
one table: the crossings of every relation of a chain and their
weighted sum, the crossings of the paths that run through the chain,
the crossings of records drawn as polylines across parallel axes, and
the expected crossings of links that exist only with a probability.
Each part ends with a small parameter study.

.. admonition:: In the book

   This page is a worked example of `Chapter 4 of the book <../../book/04-crossings-and-barycentric-coordinates.html>`__, *Crossings and barycentric coordinates*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/04-crossings-and-barycentric-coordinates.html#worked-ch04b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch04a_counting.py`. Every function used below links to its page in the API reference.
"""

# %%
# A chain of three sets
# ---------------------
# A generated chain supplier - part - product with three aligned blocks,
# as in a small bill of materials. The rows of every table are shuffled,
# so the identity orders carry no information.

import numpy as np
import pandas as pd

from cocross import CoCross, context, datasets, metrics, seriate

names = ["supplier", "part", "product"]
s, truth = datasets.make_chain(
    (12, 15, 10), n_blocks=3, random_state=1, names=names
)
for r in s.relations:
    print(r.name, r.matrix.shape, r.matrix.nnz, "links")

# %%
# Relation crossings and the objective
# ------------------------------------
# ``relation_crossings`` counts one relation under a dict of orders,
# with ``normalized=True`` its crossing ratio; ``total_objective`` adds
# the ratios (or, with ``normalized=False``, the raw counts).

identity = {n: np.arange(s.sets[n].n) for n in names}
fitted = CoCross(random_state=0).fit(s).orders_
rows = []
for label, orders in (("identity", identity), ("co-ordered", fitted)):
    for r in s.relations:
        c = metrics.relation_crossings(r, orders)
        q = metrics.relation_crossings(r, orders, normalized=True)
        rows.append([label, r.name, c, q])
    total = metrics.total_objective(s, orders)
    raw = metrics.total_objective(s, orders, normalized=False)
    rows.append([label, "objective", raw, total])
cols = ["orders", "relation", "crossings", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(3).to_string(index=False))

# %%
# Paths through the chain
# -----------------------
# Every supplier reaches products through parts. A path crossing counts
# a pair of supplier-part-product walks whose polylines cross; a link
# that carries many walks counts once per walk. The table compares the
# path crossings with the plain sum of the relation crossings for the
# identity orders, for random orders and for the co-ordered ones.

rng = np.random.default_rng(0)
random_orders = {n: rng.permutation(s.sets[n].n) for n in names}
rows = []
for label, orders in (
    ("identity", identity),
    ("random", random_orders),
    ("co-ordered", fitted),
):
    rel = sum(
        metrics.relation_crossings(r, orders) for r in s.relations
    )
    path = metrics.path_crossings(s, orders, names)
    rows.append([label, rel, path, path / rel])
cols = ["orders", "relation crossings", "path crossings", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(2).to_string(index=False))

# %%
# Reading the chain
# -----------------
# Co-ordering removes most crossings of both relations and most of the
# path crossings too, but the last column grows: the crossings that
# remain lie on links inside the blocks, which carry many walks, so
# each of them costs more path crossings than an average crossing of a
# random order. When a chain is shown as a storyline or a Sankey
# diagram, the path crossings are what the reader sees, while the
# algorithm optimises the relation crossings; the ratio says how far
# the two views differ.

# %%
# Records on parallel axes
# ------------------------
# Two hundred synthetic orders of a shop, each with a customer segment,
# a product category and a carrier. Most records follow the pattern
# segment -> two categories -> one carrier; a share of them is random.
# ``context.records_schema`` turns the records into a chain of
# contingency tables between neighbouring axes and returns the records
# as element codes.

segments = np.array(["office", "workshop", "garden"])
categories = np.array(
    ["paper", "toner", "drill", "saw", "seed", "hose"]
)
carriers = np.array(["post", "courier", "freight"])


def make_records(noise, n=200, seed=0):
    """Records that follow the pattern except for a share ``noise``."""
    g = np.random.default_rng(seed)
    seg = g.integers(0, 3, n)
    cat = np.where(
        g.random(n) < noise,
        g.integers(0, 6, n),
        2 * seg + g.integers(0, 2, n),
    )
    car = np.where(g.random(n) < noise, g.integers(0, 3, n), cat // 2)
    return pd.DataFrame(
        {
            "segment": segments[seg],
            "category": categories[cat],
            "carrier": carriers[car],
        }
    )


axes = ["segment", "category", "carrier"]
rec = make_records(0.15)
schema, codes = context.records_schema(rec, axes)
print(rec.head(4).to_string(index=False))
for a in axes:
    print(a, schema.sets[a].labels)

# %%
# Hyperedge crossings
# -------------------
# In the alphabetical orders of the values the polylines cross many
# times on both gaps; fitting the chain of contingency tables orders the
# values of every axis so that the polylines run in bundles.

sorted_orders = {a: np.arange(schema.sets[a].n) for a in axes}
model = CoCross(random_state=0).fit(schema)
for label, orders in (
    ("alphabetical", sorted_orders),
    ("fitted", model.orders_),
):
    gaps = metrics.hyperedge_crossings(codes, orders, per_gap=True)
    print(f"{label:12s}", {f"{a}-{b}": v for (a, b), v in gaps.items()})
for a in axes:
    print(a, [schema.sets[a].labels[i] for i in model.orders_[a]])

# %%
# How much noise the order tolerates
# ----------------------------------
# A parameter study over the share of random records. For every noise
# level the records are fitted, and the hyperedge crossings of each gap
# are divided by the expected crossings of its contingency table under
# random orders, so that the levels compare. Without noise the
# polylines can be drawn without a single crossing; the ratios grow
# with the share of random records and approach those of random orders
# only when most records are random.

study = []
for noise in (0.0, 0.15, 0.3, 0.5, 0.8):
    sch, cod = context.records_schema(make_records(noise), axes)
    orders = CoCross(random_state=0).fit(sch).orders_
    gaps = metrics.hyperedge_crossings(cod, orders, per_gap=True)
    expected = [
        metrics.expected_crossings(r.matrix) for r in sch.relations
    ]
    ratios = [v / e for v, e in zip(gaps.values(), expected)]
    study.append([noise, *np.round(ratios, 3)])
cols = ["noise", "ratio segment-category", "ratio category-carrier"]
print(pd.DataFrame(study, columns=cols).to_string(index=False))

# %%
# Uncertain links
# ---------------
# A noisy block table whose links are certain, plus forty candidate
# links suggested by a model between the blocks. If every candidate
# exists with probability ``p``, the expected crossings of given orders
# are the crossings of the table of probabilities. Ordering the certain
# links alone ignores the candidates; ordering the probability table
# minimises the expectation itself.

W, _ = datasets.bipartite_pattern(
    "blocks", 20, 24, k=3, noise=0.0, random_state=4
)
cand = (rng.random(W.shape) < 0.1) & (W == 0)
order_certain = seriate.seriate(W, "barycenter", random_state=0)
rows = []
for p in (0.1, 0.3, 0.5, 0.7, 0.9):
    P = np.where(W > 0, 1.0, 0.0) + p * cand
    order_p = seriate.seriate(P, "barycenter", random_state=0)
    e_certain = metrics.probabilistic_crossings(
        P, order_certain.row_order, order_certain.col_order
    )
    e_p = metrics.probabilistic_crossings(
        P, order_p.row_order, order_p.col_order
    )
    moved = metrics.kendall_distance(
        order_certain.row_order, order_p.row_order, undirected=True
    )
    rows.append([p, e_certain, e_p, moved])
cols = [
    "p",
    "E[C] certain order",
    "E[C] expected order",
    "row distance",
]
study_p = pd.DataFrame(rows, columns=cols)
print(study_p.round(3).to_string(index=False))

# %%
# A Monte Carlo check
# -------------------
# Sampling tables from the probabilities and counting their crossings
# confirms the closed form for one probability level.

P = np.where(W > 0, 1.0, 0.0) + 0.5 * cand
ro, co = order_certain.row_order, order_certain.col_order
samples = [
    metrics.crossings((rng.random(P.shape) < P).astype(float), ro, co)
    for _ in range(3000)
]
print(
    "closed form", round(metrics.probabilistic_crossings(P, ro, co), 1)
)
print("simulated  ", round(float(np.mean(samples)), 1))

# %%
# Reading the uncertain links
# ---------------------------
# For a low probability the order of the probability table brings
# nothing, and the heuristic may even find a slightly worse order. As
# the candidates become likely, that order moves away from the order of
# the certain links (the Kendall distance in the last column) and saves
# a growing share of the expected crossings. When some links are
# uncertain, it pays to order the table of probabilities rather than
# the certain part alone.
#
# Expected crossings of a block table with forty uncertain
# candidate links against their probability, for the order fitted to
# the certain links and for the order fitted to the probability table.

import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(4.6, 2.6))
ax.plot(
    study_p["p"],
    study_p["E[C] certain order"],
    "o-",
    label="order of the certain links",
)
ax.plot(
    study_p["p"],
    study_p["E[C] expected order"],
    "s--",
    label="order of the probability table",
)
ax.set_xlabel("probability of the candidate links")
ax.set_ylabel("expected crossings")
ax.legend(frameon=False)
fig.tight_layout()

# %%
# What to do next
# ---------------
# Chains are co-ordered in `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__, records and time series of tables
# in `Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__, and signed and uncertain weights are treated in `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__.
