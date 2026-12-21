"""
Co-ordering a star, from the 2016 rule to the defaults
=======================================================

A star schema has one central set linked to several attribute sets, the
shape for which the co-ordering algorithm of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ was first written.
This example builds a noisy star of eighty objects and three attribute
sets, computes one centre update by hand with the building blocks of
``cocross.order``, compares the 2016 settings with the defaults of
``CoCross``, studies the relation weighting, the start and the number of
runs in one table, and reads the fitted model.

.. admonition:: In the book

   This page is a worked example of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/06-co-ordering-many-tables.html#worked-ch06a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch06b_chain_cycle.py`, :ref:`sphx_glr_auto_examples_book_ch06c_dsm_modules.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# ``make_star`` plants four blocks that run through the centre and every
# attribute set and adds twelve per cent noise. The truth holds the planted
# block of every element, which lets us measure how well an order keeps
# the blocks together with ``block_contiguity`` (1 means every block is
# one unbroken run).
import time

import numpy as np

from cocross import CoCross, datasets, metrics, order, viz

s, truth = datasets.make_star(
    80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0
)
print(s)
for r in s.relations:
    print(f"{r.name:13s} {r.matrix.shape}  links {r.matrix.nnz}")


def contiguity(orders):
    """Mean block contiguity over all sets."""
    return np.mean(
        [
            datasets.block_contiguity(orders[nm], truth["labels"][nm])
            for nm in s.sets
        ]
    )


# %%
# One centre update by hand
# -------------------------
# ``order.set_pull`` returns the numerator and the denominator of the
# pooled barycentre of every element of a set from the scaled positions of
# all other sets. Dividing and sorting is the centre update of the star
# algorithm; ``order.barycenter_update`` does both in one call. The
# relation scales of the three weightings show how the package balances
# tables of different size.
o = {nm: np.arange(st.n) for nm, st in s.sets.items()}
x = {nm: v / (len(v) - 1) for nm, v in o.items()}
num, den = order.set_pull(s, "object", x)
b = num / den
print("first five barycentres:", np.round(b[:5], 3))
new = order.barycenter_update(s, "object", o)
print("same as sorting them:", np.array_equal(new, np.argsort(b)))
for how in ("equal_mass", "inverse_size", "none"):
    sc = [order.relation_scale(r, s, how) for r in s.relations]
    print(f"{how:13s}", np.round(sc, 4))

# %%
# The 2016 settings and the defaults
# ----------------------------------
# The 2016 algorithm starts from the given orders, weights the attribute
# tables by one over their size and runs once. The defaults start from the
# joint spectral order, balance the tables by equal mass and keep the best
# of eight runs. The summary gives the objective (the sum of the crossing
# ratios) and one line per relation. Both end below the planted orders:
# with this much noise the planted orders are not the orders with the
# fewest crossings.
m2016 = CoCross(
    init="identity", n_init=1, relation_weighting="inverse_size"
).fit(s)
mdef = CoCross(random_state=0).fit(s)
print(m2016.summary())
print(mdef.summary())
planted = metrics.total_objective(s, truth["orders"])
print("planted orders: objective", round(planted, 3))
print(
    "contiguity:",
    round(contiguity(m2016.orders_), 2),
    round(contiguity(mdef.orders_), 2),
)

# %%
# A parameter study
# -----------------
# Twelve settings: three relation weightings, two starts and one or eight
# runs. The table gives the objective, the number of sweeps of the best
# run, the time and the mean contiguity of the planted blocks. On the
# objective the start and the restarts matter more than the weighting,
# because the attribute tables have similar sizes and densities: one
# spectral start beats eight random ones. The contiguity column tells a
# different story. With twelve per cent noise the orders with the fewest
# crossings are not the planted ones, and fewer crossings do not always
# mean more contiguous blocks; when whole blocks are the purpose, the
# cell-preserving co-ordering of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ is the tool.
print("weighting     init      runs  objective  sweeps  time  contig")
for how in ("equal_mass", "inverse_size", "none"):
    for init in ("random", "spectral"):
        for n_init in (1, 8):
            t0 = time.perf_counter()
            m = CoCross(
                init=init,
                n_init=n_init,
                relation_weighting=how,
                random_state=0,
            ).fit(s)
            dt = time.perf_counter() - t0
            print(
                f"{how:13s} {init:8s}  {n_init:4d}  {m.objective_:9.3f}"
                f"  {m.n_iter_:6d}  {dt:4.2f}  "
                f"{contiguity(m.orders_):6.2f}"
            )

# %%
# Barycentre or median
# --------------------
# The weighted median of the neighbour positions is less sensitive to a
# few stray links than the mean. ``order.median_update`` is the update of
# one set; ``CoCross(method="median")`` uses it in every sweep. A single
# update from the recorded orders differs in most slots, because many
# elements have barycentres close to each other, yet the complete fits of
# the two rules end at the same objective on this star.
med = order.median_update(s, "object", o)
print(
    "median and mean agree on", int(np.sum(med == new)), "of 80 slots"
)
for method in ("barycenter", "median"):
    m = CoCross(method=method, random_state=0).fit(s)
    print(f"{method:10s} objective {m.objective_:.3f}")

# %%
# The history of the runs
# -----------------------
# ``history_`` holds the objective after every sweep of the best run. The
# convergence view draws several models together: the spectral start
# begins where random starts end.
# Objective after every sweep for the 2016 settings and for runs
# from a random and from the spectral start on the noisy star.
runs = [
    m2016,
    CoCross(init="random", n_init=1, random_state=1).fit(s),
    CoCross(init="spectral", n_init=1, random_state=0).fit(s),
]
fig = viz.convergence(
    runs,
    names=["2016 settings", "random start", "spectral start"],
    title="",
)
fig.set_size_inches(5.0, 2.4)

# %%
# The co-ordered star
# -------------------
# The mosaic view draws the three tables with the shared object order on
# the rows. The four planted blocks appear along a staircase in every
# table; the noise is scattered around them.
# The noisy star co-ordered with the default settings.
fig = viz.mosaic(mdef, title="", figsize=(5.0, 3.2))

# %%
# What to do next
# ---------------
# The groups can be cut from the orders with ``cells.segment`` (`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__);
# a table that should only follow the others can be made a context or
# supplementary table (`Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__); and the relation weighting is discussed
# in `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__. For a star whose blocks must stay whole, follow the fit
# with ``cells.cohesive_order``, as the third example of this chapter does
# for a design structure matrix.
