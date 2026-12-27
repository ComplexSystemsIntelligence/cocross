"""
Co-ordering chains and cycles
=============================================================

A chain passes the structure of one end to the other through the sets in
between, and a cycle can send a change around and back to where it
started. This example co-orders a chain of four sets and a consistent and
a twisted cycle, prints their sweep schedules, compares a random with the
spectral start, studies the damping on twisted cycles, measures the local
refinements, and runs one multilevel step by hand.

.. admonition:: In the book

   This page is a worked example of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/06-co-ordering-many-tables.html#worked-ch06b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch06a_star.py`, :ref:`sphx_glr_auto_examples_book_ch06c_dsm_modules.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# Three generated schemas with four planted blocks: a chain A-B-C-D, a
# cycle A-B-C-D-A whose relations agree, and a twisted cycle whose closing
# relation links the first block of D to the second block of A. The kind
# of a schema decides the default damping.
import time

import numpy as np

from cocross import CoCross, datasets, order, refine, viz

chain, ct = datasets.make_chain(
    (40, 50, 30, 40), noise=0.08, random_state=1
)
cyc, yt = datasets.make_cycle(
    (30, 40, 30, 40), noise=0.05, random_state=3
)
twist, tt = datasets.make_cycle(
    (30, 40, 30, 40), twist=True, noise=0.05, random_state=3
)
for name, s in (("chain", chain), ("cycle", cyc), ("twist", twist)):
    print(f"{name:6s} {s.kind():6s}", order.sweep_schedule(s))

# %%
# Random and spectral starts on the chain
# ---------------------------------------
# ``order.random_orders`` and ``order.spectral_orders`` produce the two
# starts. The table gives the objective of the start itself and after the
# sweeps of one run, and the mean contiguity of the planted blocks.


def contig(model_orders, truth):
    return np.mean(
        [
            datasets.block_contiguity(
                model_orders[k], truth["labels"][k]
            )
            for k in model_orders
        ]
    )


starts = {
    "random": order.random_orders(chain, np.random.default_rng(0)),
    "spectral": order.spectral_orders(chain),
}
for name, o in starts.items():
    m = CoCross(init=o, n_init=1).fit(chain)
    print(
        f"{name:8s} start {m.history_[0]:.3f}  end {m.objective_:.3f}"
        f"  contiguity {contig(m.orders_, ct):.2f}"
    )

# %%
# Which relation carries the twist
# --------------------------------
# In the consistent cycle every relation can show its blocks. In the
# twisted cycle no orders avoid the crossings between blocks in every
# relation. The per-relation ratios show that the fit does not leave the
# twist to one relation: it spreads the extra crossings over all four,
# and every ratio is a few hundredths higher than in the consistent
# cycle.
for name, s in (("cycle", cyc), ("twist", twist)):
    m = CoCross(random_state=0).fit(s)
    ratios = {k: round(v, 2) for k, v in m.crossing_ratios_.items()}
    print(f"{name:6s} objective {m.objective_:.3f}", ratios)

# %%
# A damping study
# ---------------
# Damping mixes the current position into every barycentre. On ten
# twisted cycles, single runs from random starts with four damping values:
# the mean best objective, the mean number of sweeps that still changed
# the objective, and the runs still moving in their last five sweeps. On
# these cycles a mild damping changes little, and a strong one ends
# worse, because every update moves too little to leave the
# neighbourhood of the start.
print("damping  best   changes  still moving")
for d in (0.0, 0.15, 0.3, 0.5):
    best, changes, moving = [], [], 0
    for seed in range(10):
        s, _ = datasets.make_cycle(
            (30, 40, 30, 40), twist=True, noise=0.05, random_state=seed
        )
        m = CoCross(
            init="random",
            n_init=1,
            damping=d,
            max_iter=25,
            patience=25,
            random_state=seed,
        ).fit(s)
        h = np.array(m.history_)
        best.append(h.min())
        changes.append(int(np.sum(np.abs(np.diff(h)) > 1e-9)))
        moving += int(np.any(np.abs(np.diff(h[-6:])) > 1e-9))
    print(
        f"{d:7.2f}  {np.mean(best):.3f}  {np.mean(changes):7.1f}"
        f"  {moving:12d}"
    )

# %%
# Local refinement
# ----------------
# The refinements run after the sweeps of every fit. The objective never
# rises with adjacent exchange or sifting; the min-max refinement lowers
# the largest per-element count (``refine.element_crossings``) and may
# raise the total a little.
print("refine     objective  worst element  time")
for ref in (None, "adjacent", "sifting", "max"):
    t0 = time.perf_counter()
    m = CoCross(refine=ref, random_state=0).fit(twist)
    dt = time.perf_counter() - t0
    ec = refine.element_crossings(twist, m.orders_, normalized=True)
    worst = max(float(v.max()) for v in ec.values())
    print(f"{ref!s:9s}  {m.objective_:9.3f}  {worst:13.4f}  {dt:4.2f}")

# %%
# One multilevel step by hand
# ---------------------------
# ``order.coarsen`` merges runs of consecutive elements of the spectral
# order into groups and sums the tables over the groups; the coarse schema
# is co-ordered, and ``order.expand_orders`` lists the groups in their
# coarse order with the members in their fine order. A few sweeps on the
# full schema would finish the job, as ``CoCross(multilevel=...)`` does.
start = order.spectral_orders(chain)
coarse, groups = order.coarsen(chain, start, max_size=10)
print(coarse)
cm = CoCross(random_state=0).fit(coarse)
fine = order.expand_orders(cm.orders_, groups, start)
print("contiguity after expanding:", round(contig(fine, ct), 2))
ml = CoCross(multilevel=10, n_init=1, random_state=0).fit(chain)
print("multilevel fit:", round(ml.objective_, 3))

# %%
# The co-ordered chain
# --------------------
# With 160 elements and several thousand links a layered drawing is a
# tangle, so the chain view lays the three tables out as a staircase of
# heat maps: each set keeps one order, and the planted blocks run down
# the diagonal of every table.
# The chain of four sets co-ordered with the default settings,
# drawn as a staircase of its three tables.
m = CoCross(random_state=0).fit(chain)
fig = viz.chain(m, list(chain.sets), title="", figsize=(5.0, 3.6))

# %%
# Convergence with and without damping
# ------------------------------------
# Objective after every sweep on the twisted cycle without damping
# and with damping 0.3 and 0.6, from the same random start.
runs = [
    CoCross(
        init="random",
        n_init=1,
        damping=d,
        max_iter=25,
        patience=25,
        random_state=3,
    ).fit(twist)
    for d in (0.0, 0.3, 0.6)
]
fig = viz.convergence(
    runs, names=["damping 0", "damping 0.3", "damping 0.6"], title=""
)
fig.set_size_inches(5.0, 2.4)

# %%
# What to do next
# ---------------
# On a twisted cycle a better optimiser cannot remove the conflict, only
# move it. Deciding which relation may carry the crossings is a targeted
# choice: give that relation the context role or a smaller weight
# (`Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__), and the fit puts the crossings there.
