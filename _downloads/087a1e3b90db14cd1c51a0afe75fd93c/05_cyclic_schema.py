"""
Cyclic schemas: when the tables close a loop
============================================

Authors write papers, papers use concepts, concepts belong to journals and
journals are where authors publish: the schema graph closes a cycle. In a
tree every relation can be made block diagonal at once; in a cycle this is
possible only when the block structures agree all the way round. The example
builds a consistent cycle and a *frustrated* one, whose closing relation
pairs every block with its opposite, and shows what the method does when no
order can satisfy every table.

Run:  python examples/05_cyclic_schema.py [--plot]

.. admonition:: In the book

   `Chapter 6 of the book <../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch06a_star.py`, :ref:`sphx_glr_auto_examples_book_ch06b_chain_cycle.py`, :ref:`sphx_glr_auto_examples_book_ch06c_dsm_modules.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross, Schema
from cocross.context import tension
from cocross.datasets import block_contiguity, make_cycle

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")
NAMES = ("author", "paper", "concept", "journal")

# %%
# A consistent and a frustrated cycle
# -----------------------------------
# Four sets, four blocks, each relation links block b to block b, except the
# closing journal-author relation of the frustrated cycle, which links block
# b to block 3 - b.
consistent, t1 = make_cycle((30, 40, 30, 20), n_blocks=4, random_state=0, names=NAMES)
frustrated, t2 = make_cycle((30, 40, 30, 20), n_blocks=4, twist=True, random_state=0, names=NAMES)
print(consistent)

# %%
# The fit and the tension
# -----------------------
# In the frustrated cycle every relation is worse off, and the tension does
# not single out the twisted journal-author relation: the frustration is
# spread round the loop.
print("\ncycle        relation         ratio  tension")
fits = {}
for label, s in (("consistent", consistent), ("frustrated", frustrated)):
    m = CoCross(random_state=0, n_init=8).fit(s)
    fits[label] = m
    ten = tension(s, m.orders_)
    for r in s.relations:
        print(f"{label:11s}  {r.name:15s}  {m.crossing_ratios_[r.name]:5.3f}  {ten[r.name]:7.2f}")

# %%
# Where the frustration goes
# --------------------------
# The list after every set is the sequence of planted blocks along its order.
# The consistent cycle puts the four blocks in the same sequence in every set
# (which sequence does not matter). With a twist no orders can make all four
# relations diagonal, and the fit finds a way out: it pairs every block with
# its mirror partner, 1 with 2 and 0 with 3. At the level of these two
# super-blocks the twisted relation is consistent too, and inside them
# several sets interleave the two partners.
for label, truth in (("consistent", t1), ("frustrated", t2)):
    m = fits[label]
    print(f"\n{label}")
    for name in NAMES:
        z = truth["labels"][name][m.orders_[name]]
        runs = [int(z[0])] + [int(v) for a, v in zip(z[:-1], z[1:]) if v != a]
        print(
            f"  {name:8s} contiguity {block_contiguity(m.orders_[name], truth['labels'][name]):.2f}  blocks {runs}"
        )

# %%
# Opening the cycle
# -----------------
# Dropping the closing relation turns the cycle into a chain, which can always
# be made consistent. Comparing the objective of the chain with that of the
# cycle (on the three shared relations) measures the price of closing the
# loop: small for the consistent cycle, large for the frustrated one.
print("\ncycle        objective on the open chain: open fit  closed fit")
for label, s in (("consistent", consistent), ("frustrated", frustrated)):
    chain = Schema()
    for r in s.relations[:-1]:
        chain.add_relation(r.source, r.target, r.matrix, name=r.name)
    mo = CoCross(random_state=0).fit(chain)
    closed = np.mean([fits[label].crossing_ratios_[r.name] for r in s.relations[:-1]])
    print(f"{label:11s}  {' ':28s}{np.mean(list(mo.crossing_ratios_.values())):8.3f}  {closed:10.3f}")

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.radial(fits["consistent"]).savefig(OUT / "05_radial_consistent.png", dpi=150)
    viz.radial(fits["frustrated"]).savefig(OUT / "05_radial_frustrated.png", dpi=150)
    print("\nSaved 05_radial_consistent.png and 05_radial_frustrated.png")
