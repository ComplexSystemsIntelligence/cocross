"""
Comparing ordering methods on the Southern Women
=================================================

Davis' Southern Women table records which of eighteen women attended which
of fourteen social events. This example orders it with all fifteen methods
of ``cocross.seriate``, reads the comparison table, looks at three orders
side by side, studies two parameters (the number of restarts of the
barycentre and the length of an annealing run) and checks how well each
method recovers the two circles of women that the original study found.

.. admonition:: In the book

   This page is a worked example of `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__, *Ordering a single table*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/05-ordering-a-single-table.html#worked-ch05a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch05b_weighting.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# The table is loaded shuffled, so that no method profits from the order
# of the original publication. A DataFrame keeps the names of the women and
# the events, and every result of ``seriate`` then carries labels.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import datasets, metrics, seriate, viz

s = datasets.davis_southern_women(shuffle=True, random_state=1)
rel = s.relations[0]
women = [n.split()[0] for n in s.sets["woman"].labels]
events = list(s.sets["event"].labels)
W = pd.DataFrame(rel.matrix.toarray(), index=women, columns=events)
print(W.shape, "links:", int(W.to_numpy().sum()))
print("crossings as loaded:", metrics.crossings(W.to_numpy()))
print(
    "expected for random orders:",
    metrics.expected_crossings(W.to_numpy()),
)

# %%
# All methods at once
# -------------------
# ``seriate.compare`` runs every method (three seeds for the randomised
# ones) and tabulates the crossings and crossing ratio of the found order,
# its bond energy, Moran's I and the time. Sorting by the ratio shows the
# three groups of `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__: the crossing minimisers at the top, reciprocal
# averaging and spectral seriation next, then the bond energy algorithm,
# rank order clustering and optimal leaf ordering, and the baselines last.
tab = seriate.compare(W.to_numpy(), n_repeats=3, random_state=0)
cols = ["crossings", "ratio", "bond_energy", "morans_i", "time_s"]
print(tab[cols].sort_values("ratio").round(3).to_string())

# %%
# The bond energy column ranks the methods almost in reverse: the bond
# energy algorithm has the highest value and some of the most crossings.
# The two criteria answer different questions (`Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__).
best_be = tab["bond_energy"].idxmax()
best_cr = tab["ratio"].idxmin()
print(
    "highest bond energy:",
    best_be,
    "with ratio",
    round(tab.loc[best_be, "ratio"], 3),
)
print(
    "lowest ratio:",
    best_cr,
    "with bond energy",
    round(tab.loc[best_cr, "bond_energy"], 1),
)

# %%
# The default order with labels
# -----------------------------
# The default method, barycentre sweeps with eight starts, returns the
# orders as indices and, for a DataFrame, as labels. ``apply`` reorders
# the table.
r = seriate.seriate(W, random_state=0)
print(r)
print("women: ", ", ".join(r.row_labels))
print("events:", ", ".join(r.col_labels))
print(r.apply(W).iloc[:5, :8].astype(int).to_string())

# %%
# Three orders side by side
# -------------------------
# The barycentre order, the bond energy order and the optimal leaf order
# drawn as heat maps. All three show two circles of women; only the first
# puts the events of each circle under its women in the same direction.
#
# The Southern Women table ordered by the barycentre, the bond
# energy algorithm and optimal leaf ordering, with the crossings of each
# order.
big = {"font.size": 11, "axes.titlesize": 11}
with plt.rc_context(big):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.2))
    for ax, m in zip(axes, ["barycenter", "bea", "olo"]):
        res = seriate.seriate(W.to_numpy(), m, random_state=0)
        viz.heatmap(
            W.to_numpy(),
            res.row_order,
            res.col_order,
            ax=ax,
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{m}: {res.crossings:.0f} crossings",
        )
    fig.tight_layout()

# %%
# How many restarts
# -----------------
# The barycentre is run from random starts only, with one to sixteen
# starts and ten seeds each. The table gives the mean and the worst ratio
# over the seeds. On this small table even a single random start ends
# within a few per cent of the best ratio, and the spread over the seeds
# shrinks steadily with more starts.
print("n_init  mean ratio  worst ratio")
for k in [1, 2, 4, 8, 16]:
    vals = [
        seriate.seriate(
            W.to_numpy(),
            "barycenter",
            init="random",
            n_init=k,
            random_state=sd,
        ).crossing_ratio
        for sd in range(10)
    ]
    print(f"{k:6d}  {np.mean(vals):10.3f}  {np.max(vals):11.3f}")

# %%
# How long to anneal
# ------------------
# Simulated annealing from a random order, with runs of growing length.
# A run of 500 moves ends worse than the barycentre; from 2000 moves on,
# annealing reaches the best ratio found by any method, and longer runs
# only cost time.
print("n_steps  ratio   time, s")
for n in [500, 2000, 8000, 32000]:
    a = seriate.seriate(
        W.to_numpy(),
        "anneal",
        init="random",
        n_init=1,
        n_steps=n,
        random_state=0,
    )
    print(f"{n:7d}  {a.crossing_ratio:.3f}  {a.time:7.3f}")

# %%
# Is the best order optimal?
# --------------------------
# Both sides have more than eight elements, so ``exact`` cannot prove the
# global optimum here; it alternates exact one-sided steps and reports the
# mode it used. Its fixed point, with optimal steps on both sides, is
# still not the best order: greedy insertion and annealing found fewer
# crossings in the comparison table above.
e = seriate.seriate(W.to_numpy(), "exact", random_state=0)
print(e.crossings, e.info)

# %%
# The one-sided building blocks
# -----------------------------
# With the events fixed in the order found above, the crossing matrix of
# the women is all that the local searches of `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__ need.
# ``refine.pairwise_cost`` builds it, ``refine.adjacent_exchange`` and
# ``refine.sift_order`` improve an order on it, and ``exact.order_cost``
# evaluates any order. Here both searches reach the exact one-sided
# optimum from a random order: with the events in a good order, the
# crossing matrix of the women has few traps. For a handful of rows,
# ``exact.one_sided_bruteforce`` tries every order.
from cocross import exact, refine

ev = r.col_order
cost = refine.pairwise_cost(W.to_numpy(), ev)
start = np.random.default_rng(0).permutation(len(women))
adj, _ = refine.adjacent_exchange(start, cost)
sif, _ = refine.sift_order(start, cost)
opt = seriate.one_sided(W.to_numpy(), ev, "exact")
for name, o in [
    ("random", start),
    ("adjacent", adj),
    ("sifting", sif),
    ("exact", opt),
]:
    print(f"{name:9s} {exact.order_cost(o, cost):5.0f} crossings")
o8, c8 = exact.one_sided_bruteforce(W.to_numpy()[:7], ev)
print("first seven women, all orders tried:", c8)

# %%
# Do the methods agree?
# ---------------------
# ``datasets.order_agreement`` is the absolute Kendall correlation of two
# orders (1 when they are equal or reversed). Agreement with the sifting
# order is high but not complete, because women inside a circle can often
# change places at little cost. Reciprocal averaging is the closest; the
# bond energy algorithm and rank order clustering differ most.
ref = seriate.seriate(W.to_numpy(), "sifting", random_state=0).row_order
for m in ["median", "anneal", "ra", "spectral", "bea", "olo", "roc"]:
    o = seriate.seriate(W.to_numpy(), m, random_state=0).row_order
    print(f"{m:9s} {datasets.order_agreement(o, ref):.3f}")

# %%
# The two circles
# ---------------
# The data set carries the two circles of the original study as planted
# groups (shared events have the label -1 and are skipped). Block
# contiguity is 1 when every circle is one run along the order. The
# crossing minimisers, reciprocal averaging, spectral seriation and rank
# order clustering keep both circles of women whole. The bond energy
# algorithm and optimal leaf ordering split them, because they place a
# bridging woman next to her most similar neighbour, whichever circle
# that is. The events, without the shared ones, stay contiguous for all.
g = s.meta["groups"]
print("method      women  events")
for m in [
    "barycenter",
    "sifting",
    "ra",
    "spectral",
    "bea",
    "olo",
    "roc",
]:
    o = seriate.seriate(W.to_numpy(), m, random_state=0)
    cw = datasets.block_contiguity(o.row_order, g["woman"])
    ce = datasets.block_contiguity(o.col_order, g["event"])
    print(f"{m:10s}  {cw:5.2f}  {ce:6.2f}")

# %%
# What next
# ---------
# The ordered table is the input of the cell analysis of `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__, which
# cuts the two circles and their events into cells and names the women who
# bridge them. If a second table about the same women were available, for
# instance their neighbourhoods, the orders would be found jointly with the
# co-ordering of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ instead of table by table.
