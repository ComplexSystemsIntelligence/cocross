"""
Orders over time: stable pictures of drifting blocks
====================================================

When the same tables are observed period after period, each period can be
ordered on its own, but then the pictures jump: an order and its reversal are
equally good, and small changes in the data reshuffle whole blocks. Tying
every period to the previous one with a *temporal coupling* keeps the orders
stable and lets the real changes show. The example plants blocks whose
members drift between periods and compares independent fits with coupled
ones; it ends by inserting new elements into a fitted order.

Run:  python examples/12_temporal_orders.py [--plot]

.. admonition:: In the book

   `Chapter 8 of the book <../book/08-context-anchors-and-time.html>`__, *Context, anchors and time*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch08a_context_anchor.py`, :ref:`sphx_glr_auto_examples_book_ch08b_time.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import order_to_pos
from cocross.datasets import block_contiguity, make_temporal
from cocross.dynamic import fit_sequence, insert_elements, temporal_drift

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data
# --------
# Six periods of a 50 x 30 table with four blocks. Between two periods ten
# per cent of the rows move to a neighbouring block.
schemas, truth = make_temporal(6, 50, 30, n_blocks=4, drift=0.1, random_state=0)
print(f"{len(schemas)} periods, rows that moved: {[len(m) for m in truth['moved']]}")

# %%
# Coupling strength
# -----------------
# The drift is the normalised Kendall distance between the unit orders of
# consecutive periods, ignoring a reversal; the contiguity measures the
# blocks of each period. Without coupling the orders change far more than
# the data do: almost half of the pairs swap, although only five rows moved.
# A small coupling (0.1-0.2) more than halves the drift and even improves
# the blocks, because every period starts from a good picture. From 0.5 on
# the orders freeze, the crossings rise, and the picture stops following the
# data.
print("\ncoupling  mean drift  max drift  mean contiguity  mean crossing ratio")
runs = {}
for mu in (0.0, 0.05, 0.1, 0.2, 0.5, 1.0):
    models = fit_sequence(schemas, temporal_coupling=mu, random_state=0)
    runs[mu] = models
    drift = temporal_drift(models, "unit", undirected=True)
    cont = np.mean(
        [block_contiguity(m.orders_["unit"], lab["unit"]) for m, lab in zip(models, truth["labels"])]
    )
    ratio = np.mean([m.crossing_ratios_["unit-feature"] for m in models])
    print(f"{mu:8.2f}  {drift.mean():10.3f}  {drift.max():9.3f}  {cont:15.2f}  {ratio:19.3f}")

# %%
# Who moves?
# ----------
# With coupling 0.2 the rows that changed block between two periods should
# move further along the order than the rows that stayed. The table gives
# the mean shift of the two groups at every step, in positions. The moved
# rows travel four to six times as far as the others: the coupling damps the
# noise, not the change.
models = runs[0.2]
print("\nstep  shift of moved rows  shift of the others")
for t in range(1, len(models)):
    shift = np.abs(models[t].positions_["unit"] - models[t - 1].positions_["unit"])
    moved = np.zeros(50, bool)
    moved[truth["moved"][t - 1]] = True
    print(f"{t - 1}->{t}  {shift[moved].mean():19.1f}  {shift[~moved].mean():19.1f}")

# %%
# New elements
# ------------
# ``insert_elements`` places new rows into a fitted order by their links,
# without refitting: the cheap way to keep a picture up to date. Copies of
# existing rows land close to their originals, a few places off because a
# single barycentre step does not see the order of the neighbours inside a
# block.
last = models[-1]
new_rows = schemas[-1].relation("unit-feature").matrix[:3].toarray()
extended = insert_elements(last, "unit", {"unit-feature": new_rows}, labels=["new_a", "new_b", "new_c"])
where = order_to_pos(np.asarray(extended))
print("\nthree new rows, copies of the first three rows of the last period")
for i in range(3):
    print(
        f"  copy of {schemas[-1].sets['unit'].labels[i]}: position {where[50 + i]:2d}, original at {where[i]:2d}"
    )

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.small_multiples(runs[0.0]).savefig(OUT / "12_independent.png", dpi=150)
    viz.small_multiples(runs[0.5]).savefig(OUT / "12_coupled.png", dpi=150)
    viz.rank_bump([m.orders_["unit"] for m in runs[0.5]]).savefig(OUT / "12_bump.png", dpi=150)
    print("\nSaved 12_independent.png, 12_coupled.png and 12_bump.png")
