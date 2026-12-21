"""
Quickstart: one order per set, blocks in every table
====================================================

Objects described by three attribute tables form a star schema. CoCross
orders the objects and the elements of every attribute set at once, so that
the three tables show their blocks side by side. The example compares the
crossings before and after, the two update rules and the effect of the
starting orders.

Run:  python examples/01_quickstart.py [--plot]

.. admonition:: In the book

   `Chapter 6 of the book <../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch06a_star.py`, :ref:`sphx_glr_auto_examples_book_ch06b_chain_cycle.py`, :ref:`sphx_glr_auto_examples_book_ch06c_dsm_modules.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross
from cocross.datasets import block_contiguity, make_star
from cocross.metrics import relation_crossings, total_objective

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data
# --------
# Sixty objects and three attribute sets of 30, 20 and 25 elements. Every set
# is cut into four hidden blocks; inside a block a link appears with
# probability 0.6, outside with probability 0.05. The elements are presented
# in a random order, which is what the method has to undo.
schema, truth = make_star(60, (30, 20, 25), n_blocks=4, random_state=0)
print(schema)
identity = {name: np.arange(es.n) for name, es in schema.sets.items()}

# %%
# Fit
# ---
# One call orders all four sets. The crossing ratio of a relation is its
# number of crossings over the number expected under random orders: 1 means
# no structure was found, values near 0 mean clean blocks.
model = CoCross(random_state=0).fit(schema)
print("\nrelation        crossings before  after    ratio before  after")
for r in schema.relations:
    print(
        f"{r.name:14s}  {relation_crossings(r, identity):16.0f}  {model.crossings_[r.name]:6.0f}"
        f"    {relation_crossings(r, identity, normalized=True):12.3f}  {model.crossing_ratios_[r.name]:.3f}"
    )
print(
    f"objective: {total_objective(schema, identity):.3f} at the input orders, {model.objective_:.3f} fitted"
)

# %%
# Did it find the planted blocks?
# -------------------------------
# The block contiguity is (k - 1) divided by the number of label changes
# along the order: 1 when every hidden block is one run of the order.
print("\nset      contiguity  first ten elements of the order")
for name in schema.sets:
    first = ", ".join(model.labels(name)[:10])
    print(f"{name:7s}  {block_contiguity(model.orders_[name], truth['labels'][name]):10.2f}  {first}")

# %%
# Update rule and starting orders
# -------------------------------
# The barycentre rule moves every element to the mean position of its
# neighbours, the median rule to their median. Spectral starts begin from the
# leading singular vectors. On this clean star every setting ends within a few
# per cent of the best objective; several restarts are cheap insurance on
# harder data.
print("\nmethod       init      n_init  objective  sweeps")
for method in ("barycenter", "median"):
    for init, n_init in (("spectral", 1), ("random", 1), ("random", 8)):
        m = CoCross(method=method, init=init, n_init=n_init, random_state=0).fit(schema)
        print(f"{method:11s}  {init:8s}  {n_init:6d}  {m.objective_:9.3f}  {m.n_iter_:6d}")

print("\n" + model.summary())

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.before_after(schema, model).savefig(OUT / "01_before_after.png", dpi=150)
    viz.mosaic(model).savefig(OUT / "01_mosaic.png", dpi=150)
    print("\nSaved 01_before_after.png and 01_mosaic.png")
