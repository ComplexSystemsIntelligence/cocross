"""
Relation weights in a star with a dominant table
================================================

Thirty machines share three tables: a large, dense machine-part table of
operation counts and two small binary tables, machine-operator and
machine-tool. The large table groups the machines one way, the two small
tables another way. This example asks which table should decide the
machine order, compares the four relation weightings of `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__, studies
the parameters of the tension balancing and ends with a recommendation.

.. admonition:: In the book

   This page is a worked example of `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__, *Weights, signs and uncertainty in multipartite networks*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/07-weights-signs-and-uncertainty-in.html#worked-ch07a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch07b_signed_uncertain.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# The three tables are generated with a fixed seed. The part table holds
# counts from 1 to 29 with a density of 0.75 inside its three machine
# blocks and 0.2 outside; the two small tables are binary with a clear
# block structure of their own: every third machine together.
import numpy as np

from cocross import CoCross, Schema, context, metrics

rng = np.random.default_rng(3)
g_a = np.repeat(np.arange(3), 10)
g_b = np.tile(np.arange(3), 10)


def table(groups, ncol, dens_in, dens_out, counts):
    colg = np.repeat(np.arange(3), int(np.ceil(ncol / 3)))[:ncol]
    p = np.where(groups[:, None] == colg[None, :], dens_in, dens_out)
    m = (rng.random((len(groups), ncol)) < p).astype(float)
    if counts:
        m *= rng.integers(1, 30, size=m.shape)
    return m


w_parts = table(g_a, 90, 0.75, 0.2, True)
w_ops = table(g_b, 9, 0.9, 0.05, False)
w_tools = table(g_b, 12, 0.8, 0.05, False)
perm = rng.permutation(30)
s = Schema()
s.add_set("machine", labels=[f"M{i + 1}" for i in range(30)])
s.add_relation("machine", "part", w_parts[perm], name="uses")
s.add_relation("machine", "operator", w_ops[perm], name="runs")
s.add_relation("machine", "tool", w_tools[perm], name="needs")
for r in s.relations:
    print(
        f"{r.name:6s} {r.matrix.shape}  links {r.matrix.nnz:5d}"
        f"  total weight {r.matrix.sum():8.0f}"
    )

# %%
# Each table alone
# ----------------
# The reference for every comparison is the order each table gives when
# it is ordered alone. Its crossing ratio is the best the table can hope
# for in the star, and its machine order is what it would like the shared
# order to be.
alone = {}
for r in s.relations:
    s1 = Schema()
    s1.add_set("machine", labels=s.sets["machine"].labels)
    s1.add_relation(
        "machine", r.target, r.matrix.toarray(), name=r.name
    )
    alone[r.name] = CoCross(random_state=0).fit(s1)
    print(
        f"{r.name:6s} alone: ratio "
        f"{alone[r.name].crossing_ratios_[r.name]:.3f}"
    )

# %%
# Four relation weightings
# ------------------------
# No scaling and the inverse size are paired with the raw weighted
# objective, equal mass and balanced tension with the default objective
# (the sum of crossing ratios). The table gives the ratio of every table
# and the agreement of the machine order with the order each table gives
# alone (one minus the undirected Kendall distance).
schemes = {
    "none": dict(relation_weighting="none", objective="weighted"),
    "inverse size": dict(
        relation_weighting="inverse_size", objective="weighted"
    ),
    "equal mass": dict(),
}
models = {
    k: CoCross(random_state=0, **kw).fit(s) for k, kw in schemes.items()
}
balanced = context.balance_weights(s, n_iter=3, random_state=0)
models["balanced"] = CoCross(random_state=0).fit(balanced)


def agree(a, b):
    return 1 - metrics.kendall_distance(a, b, undirected=True)


print("scheme         uses  runs needs | agreement uses runs needs")
for k, m in models.items():
    r = m.crossing_ratios_
    ag = [
        agree(m.orders_["machine"], alone[n].orders_["machine"])
        for n in ("uses", "runs", "needs")
    ]
    print(
        f"{k:13s} {r['uses']:.2f}  {r['runs']:.2f}  {r['needs']:.2f}"
        f" |           {ag[0]:.2f} {ag[1]:.2f}  {ag[2]:.2f}"
    )

# %%
# Reading the comparison
# ----------------------
# Without scaling, and with the inverse size, the part table decides: its
# ratio equals its ratio alone and the machine order agrees with its own
# order, while the small tables are close to random. Equal mass hands the
# order to the two small tables, which agree with each other. Balanced
# tension ends in between. The tension (``context.tension``) shows the
# same in one number per table: above one the table suffers from the
# compromise.
for k in ("none", "equal mass"):
    t = context.tension(s, models[k].orders_)
    print(k, {n: round(v, 2) for n, v in t.items()})
t = context.tension(balanced, models["balanced"].orders_)
print("balanced", {n: round(v, 2) for n, v in t.items()})

# %%
# Parameter study: the balancing exponent
# ---------------------------------------
# ``balance_weights`` multiplies every weight by the tension to the power
# ``eta`` and rescales. The table gives the final weights, the spread of
# the tensions (largest minus smallest) and the sum of the ratios after
# three steps. A larger exponent equalises the tensions further, but the
# sum of the ratios grows: fairness between the tables has a price in
# total clutter, and the default exponent of one is a middle way.
print("eta   w_uses w_runs w_needs  spread  sum of ratios")
for eta in (0.5, 1.0, 2.0):
    b = context.balance_weights(s, n_iter=3, eta=eta, random_state=0)
    mb = CoCross(random_state=0).fit(b)
    tb = context.tension(b, mb.orders_)
    w = {r.name: r.weight for r in b.relations}
    print(
        f"{eta:3.1f}   {w['uses']:6.2f} {w['runs']:6.2f} {w['needs']:7.2f}"
        f"  {max(tb.values()) - min(tb.values()):6.2f}"
        f"  {sum(mb.crossing_ratios_.values()):13.3f}"
    )

# %%
# Parameter study: a relation weight by hand
# ------------------------------------------
# Instead of balancing, a modeller can set the weight of the part table
# directly. The sweep shows the trade-off curve between the part table
# and the small tables under equal mass; every weight is a point on it.
print("weight  uses  runs  needs")
for wt in (0.5, 1.0, 2.0, 4.0, 8.0):
    sw = s.copy()
    sw.relation("uses").weight = wt
    m = CoCross(random_state=0).fit(sw)
    r = m.crossing_ratios_
    print(
        f"{wt:6.1f}  {r['uses']:.2f}  {r['runs']:.2f}  {r['needs']:.2f}"
    )

# %%
# The picture
# -----------
# The mosaic of the balanced fit shows the three tables in one row of
# blocks that share the machine order. The part table keeps a visible
# diagonal and the small tables keep most of their staircases.
#
# The dominant-table star after balancing the relation weights:
# the machine-part, machine-operator and machine-tool tables share the
# machine order (rows).
from cocross import viz

fig = viz.mosaic(
    models["balanced"], labels=False, figsize=(4.98, 2.6), title=""
)

# %%
# What to do next
# ---------------
# The choice is a modelling decision, not a tuning problem. If every
# table is one piece of evidence, keep the default equal mass. If the part
# table is the subject and the others are background, give the small
# tables the role of context (`Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__) instead of changing the scaling.
# Report the tensions in either case: they show which table would have
# liked a different picture.
