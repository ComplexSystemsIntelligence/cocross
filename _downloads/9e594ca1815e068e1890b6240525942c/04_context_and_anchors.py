"""
Context tables and anchors: who shapes the order
================================================

Not every table should shape the orders equally. The question decides which
tables are *core*; background tables enter as *context* with a coupling
strength between 0 and 1; tables kept only for reading are *supplementary*
and are placed after the fit. An *anchor* pulls one set towards a target
order, which turns a neutral ordering into a goal-oriented view. The example
uses a machine x part routing table as the core, a machine x operator table
whose groups cut across the cells as context, and a machine age as the goal.

Run:  python examples/04_context_and_anchors.py [--plot]

.. admonition:: In the book

   `Chapter 8 of the book <../book/08-context-anchors-and-time.html>`__, *Context, anchors and time*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch08a_context_anchor.py`, :ref:`sphx_glr_auto_examples_book_ch08b_time.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

from cocross import CoCross, Schema
from cocross.context import contextual_orders, tension
from cocross.datasets import block_contiguity, make_cell_formation

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data
# --------
# Twenty machines in four cells, forty parts. Eight operators are qualified
# by machine *type* (turning or milling), and the two types alternate along
# the planted order, so the operator groups cut straight across the cells.
# A machine x cost type table is kept for reading only.
routing, truth = make_cell_formation(20, 40, 4, voids=0.15, exceptional=0.03, random_state=0)
rng = np.random.default_rng(0)
pos = np.empty(20, int)
pos[truth["orders"]["machine"]] = np.arange(20)
mtype = (pos % 2).astype(int)  # alternating types along the planted order
qual = np.zeros((20, 8))
for i in range(20):
    pool = np.arange(4) + 4 * mtype[i]
    qual[i, rng.choice(pool, size=3, replace=False)] = 1
cost = rng.lognormal(3, 0.4, size=(20, 3))


def build(coupling: float) -> Schema:
    s = Schema()
    s.add_relation("machine", "part", routing.relation("routing").matrix, name="routing")
    s.sets["machine"].labels = routing.sets["machine"].labels
    s.sets["part"].labels = routing.sets["part"].labels
    if coupling > 0:
        s.add_relation("machine", "operator", qual, name="qualification", role="context", coupling=coupling)
    else:
        s.add_relation("machine", "operator", qual, name="qualification", role="supplementary")
    s.add_relation("machine", "cost type", cost, name="maintenance cost", role="supplementary")
    return s


def by_type(order: np.ndarray) -> float:
    """Contiguity of the machine types along an order."""
    return block_contiguity(order, mtype)


# %%
# Coupling of the context table
# -----------------------------
# At coupling 0 the operator table is supplementary: it is drawn but does
# not move the machines. A weak coupling lowers the crossings of the
# qualification table while the cells stay whole; from about 0.6 on the
# cells start to break up, and at full coupling the two tables share the
# machine order as equals, which neither of them likes.
print("coupling  routing ratio  qualification ratio  cells contiguity  type contiguity")
for c in (0.0, 0.1, 0.3, 0.6, 1.0):
    m = CoCross(random_state=0).fit(build(c))
    o = m.orders_["machine"]
    print(
        f"{c:8.1f}  {m.crossing_ratios_['routing']:13.3f}  {m.crossing_ratios_['qualification']:19.3f}"
        f"  {block_contiguity(o, truth['labels']['machine']):16.2f}  {by_type(o):15.2f}"
    )

# %%
# Tension
# -------
# The tension of a relation is its share of the crossings relative to its
# share of the weight: above 1 it is the relation that disagrees with the
# common orders most. The routing table is relaxed, the qualification table
# is under tension, and the supplementary cost table, which has no block
# structure at all, shows the largest value.
s = build(0.3)
m = CoCross(random_state=0).fit(s)
print("\ntension at coupling 0.3:", {k: round(v, 2) for k, v in tension(s, m.orders_).items()})

# %%
# An anchor
# ---------
# The machine age is the goal: the analyst wants the oldest machines first,
# as long as the cells stay readable. A soft anchor of growing strength
# pulls the machine order towards the age order; ``fixed=True`` keeps it
# exactly and orders only the parts. The table is the trade-off curve: a
# strength of 0.5 already gives a clear age gradient for a modest loss of
# block structure, while strong anchors buy the last bit of agreement with
# much clutter.
age = rng.uniform(1, 25, size=20)
print("\nanchor strength  Kendall tau with age  routing ratio")
for strength in (0.0, 0.5, 1.0, 2.0, 5.0, "fixed"):
    s = build(0.0)
    if strength == "fixed":
        s.anchor("machine", target=-age, fixed=True)
    elif strength > 0:
        s.anchor("machine", target=-age, strength=strength)
    m = CoCross(random_state=0).fit(s)
    tau = kendalltau(m.positions_["machine"], np.argsort(np.argsort(-age))).statistic
    print(f"{str(strength):>15s}  {tau:20.2f}  {m.crossing_ratios_['routing']:13.3f}")

# %%
# Contextual orders
# -----------------
# Instead of one order per set, every relation may keep a local order tied
# to the shared one. The bending is the normalised Kendall distance of a
# local order from the consensus; the table that bends most is the one that
# would like a different picture. At coupling 0.8 both tables accept the
# consensus; at 0.2 both bend the machine order a little.
both = build(1.0)
for c in (0.2, 0.8):
    co = contextual_orders(both, coupling=c, random_state=0)
    bend = {r: round(v["machine"], 2) for r, v in co.bending.items()}
    print(f"coupling {c}: bending of the machine order {bend}")

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    m = CoCross(random_state=0).fit(build(0.3))
    viz.star(m, "machine").savefig(OUT / "04_star.png", dpi=150)
    viz.schema_graph(m).savefig(OUT / "04_schema.png", dpi=150)
    print("\nSaved 04_star.png and 04_schema.png")
