"""Counting crossings and checking the heuristics
================================================

This example walks through the measures of `Chapter 4 of the book <../../book/04-crossings-and-barycentric-coordinates.html>`__ on one small count
table and on many random ones. It counts crossings in several orders,
splits them over the elements, compares the four pair rules, builds the
crossing matrix of one layer and solves its linear ordering problem
exactly, measures how far the barycentre and median rules stay from the
optimum as the tables get denser, and checks the closed-form expectation
of the crossings against random orders.

.. admonition:: In the book

   This page is a worked example of `Chapter 4 of the book <../../book/04-crossings-and-barycentric-coordinates.html>`__, *Crossings and barycentric coordinates*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/04-crossings-and-barycentric-coordinates.html#worked-ch04a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch04b_beyond.py`. Every function used below links to its page in the API reference.
"""

# %%
# The table
# ---------
# The table is the running example of the book: six machines, seven
# parts, and how often each machine works on each part, in the order in
# which the data were recorded. A zero means no link.

import numpy as np
import pandas as pd

from cocross import exact, metrics, seriate

W = np.array(
    [
        [4, 0, 0, 0, 0, 4, 0],
        [0, 5, 0, 4, 0, 0, 2],
        [5, 0, 2, 0, 0, 3, 0],
        [0, 2, 0, 0, 4, 1, 3],
        [0, 0, 5, 0, 0, 2, 0],
        [0, 5, 0, 3, 2, 0, 4],
    ],
    dtype=float,
)
machines = [f"M{k}" for k in range(1, 7)]
parts = [f"P{k}" for k in range(1, 8)]
B = (W > 0).astype(float)
print(pd.DataFrame(W.astype(int), index=machines, columns=parts))

# %%
# Counting in three orders
# ------------------------
# The recorded order, the planted order in which the two groups face
# each other, and the proved optimum of the binary table found by
# ``seriate.seriate(..., "exact")``. The brute-force count over all
# pairs of links confirms the fast count.

rows_pl = np.array([1, 5, 3, 2, 0, 4])
cols_pl = np.array([3, 1, 6, 4, 0, 5, 2])
best = seriate.seriate(B, "exact")
orders = {
    "recorded": (np.arange(6), np.arange(7)),
    "planted": (rows_pl, cols_pl),
    "optimal": (best.row_order, best.col_order),
}
for name, (ro, co) in orders.items():
    fast = metrics.crossings(B, ro, co)
    slow = metrics.crossings_bruteforce(B, ro, co)
    print(f"{name:9s} {fast:4.0f} {slow:4.0f}")
print("proved optimal:", best.info["optimal"])

# %%
# Crossings per element
# ---------------------
# Every crossing is charged to both of its rows and both of its
# columns, so the machine counts of every order add up to twice the
# crossing number, and so do the part counts.
# The elements with the largest counts are the ones whose links run
# across the drawing.

table = {}
for name, (ro, co) in orders.items():
    r, c = metrics.per_element_crossings(B, ro, co)
    table[name] = list(r) + list(c)
pe = pd.DataFrame(table, index=machines + parts).astype(int)
print(pe.T)

# %%
# Pair rules
# ----------
# With link values a crossing can cost the product, the minimum or the
# maximum of the two values, or one. The raw counts are on different
# scales; the ratio to the expectation under random orders is
# comparable across rules.

ro, co = orders["optimal"]
rows = []
for rule in metrics.PAIR_RULES:
    rec = metrics.crossings(W, pair=rule)
    opt = metrics.crossings(W, ro, co, pair=rule)
    exp = metrics.expected_crossings(W, pair=rule)
    rows.append([rule, rec, opt, exp, opt / exp])
cols = ["rule", "recorded", "optimal", "expected", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(3).to_string(index=False))

# %%
# The crossing matrix of the machines
# -----------------------------------
# With the parts fixed in their optimal order, entry ``C[a, b]`` is the
# cost of placing machine ``a`` before machine ``b``. The crossing
# number of a machine order is the sum of the entries above the
# diagonal after reordering, and the smaller entry of every pair gives
# a lower bound.

C = exact.crossing_matrix(W, co)
np.fill_diagonal(C, 0)
print(pd.DataFrame(C.astype(int), index=machines, columns=machines))
order, cost = exact.one_sided_exact(W, co)
bound = sum(
    min(C[a, b], C[b, a]) for a in range(6) for b in range(a + 1, 6)
)
print("optimal machine order:", [machines[i] for i in order])
print("cost", cost, "lower bound", bound)

# %%
# Barycentre and median against the optimum
# -----------------------------------------
# A parameter study: random tables of eight free rows and twelve fixed
# columns, with link density from sparse to dense. For each table the
# exact one-sided optimum is compared with the orders of the barycentre
# and the median rules: the share of tables on which a rule is optimal
# and its mean excess over the optimum.

rng = np.random.default_rng(0)


def excess(table, method):
    """Excess (per cent) of a rule over the one-sided optimum."""
    fixed = np.arange(table.shape[1])
    _, opt = exact.one_sided_exact(table, fixed)
    o = seriate.one_sided(table, fixed, method)
    return (
        100 * (metrics.crossings(table, o, fixed) - opt) / max(opt, 1)
    )


study = []
for density in (0.15, 0.25, 0.35, 0.5):
    tables = [
        (rng.random((8, 12)) < density).astype(float) for _ in range(60)
    ]
    row = {"density": density}
    for meth, short in (("barycenter", "bary"), ("median", "median")):
        ex = np.array([excess(t, meth) for t in tables])
        row[f"{short} opt %"] = 100 * np.mean(ex == 0)
        row[f"{short} excess %"] = ex.mean()
    study.append(row)
study = pd.DataFrame(study)
print(
    study.round(1)
    .assign(density=study["density"])
    .to_string(index=False)
)

# %%
# Reading the study
# -----------------
# The barycentre rule is optimal on more than half of the tables at
# every density and stays within two per cent of the optimum on
# average. The median rule is optimal far less often and several per
# cent behind: it looks only at the middle neighbour, and in small
# tables many rows share the same median. Both excesses shrink as the
# tables get denser, because every order then has many unavoidable
# crossings. This is why the package sweeps with barycentres and
# repairs the rest by local search (`Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__).
#
# Mean excess of the barycentre and median orders over the exact
# one-sided optimum on random tables of eight free rows and twelve fixed
# columns, against the density of the links.

import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(4.6, 2.6))
ax.plot(
    study["density"], study["bary excess %"], "o-", label="barycentre"
)
ax.plot(
    study["density"], study["median excess %"], "s--", label="median"
)
ax.set_xlabel("link density")
ax.set_ylabel("mean excess over optimum (%)")
ax.legend(frameon=False)
fig.tight_layout()

# %%
# Checking the expectation
# ------------------------
# Under independent random orders of both layers two disjoint links
# cross with probability one half. The mean over random order pairs
# should match the closed form for every pair rule.

n_samples = 4000
check = []
for rule in metrics.PAIR_RULES:
    vals = [
        metrics.crossings(
            W, rng.permutation(6), rng.permutation(7), pair=rule
        )
        for _ in range(n_samples)
    ]
    exp = metrics.expected_crossings(W, pair=rule)
    check.append(
        [rule, exp, np.mean(vals), 100 * abs(np.mean(vals) - exp) / exp]
    )
cols = ["rule", "closed form", "simulated", "difference %"]
print(pd.DataFrame(check, columns=cols).round(2).to_string(index=False))

# %%
# What to do next
# ---------------
# The optimal orders have crossing ratios far below one under every
# pair rule, so the table has strong structure. The next steps are to
# order larger tables with the methods of `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__, to co-order the
# machine-part table with its operators and tools (`Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__), and to cut
# the orders into cells (`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__).
