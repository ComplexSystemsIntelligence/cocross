"""
Signed relations: attraction, repulsion and the mirror rule
===========================================================

A negative link says "keep these apart": a conflict between two engineering
characteristics in a QFD roof, a trade-off between two goals, a drug that
counteracts a symptom. Averaging the positions of negative neighbours makes
no sense, so cocross pulls an element towards the *mirrored* position of a
negatively linked partner. The example plants attraction inside blocks and
repulsion between opposite blocks, and compares three ways to treat the
signs.

Run:  python examples/03_signed_relations.py [--plot]

.. admonition:: In the book

   `Chapter 7 of the book <../book/07-weights-signs-and-uncertainty-in.html>`__, *Weights, signs and uncertainty in multipartite networks*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch07a_relation_weights.py`, :ref:`sphx_glr_auto_examples_book_ch07b_signed_uncertain.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross, Schema
from cocross.datasets import block_contiguity, make_signed
from cocross.metrics import crossings
from cocross.weights import negative_share, split_signed

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# A signed two-mode relation
# --------------------------
# Forty rows, thirty columns and three blocks. Row block b is linked
# positively to column block b and negatively to the opposite block 2 - b.
schema, truth = make_signed(40, 30, n_blocks=3, random_state=0)
rel = schema.relations[0]
print(schema)
print(f"negative share of the links: {negative_share(rel.matrix):.2f}")


def recovery(model: CoCross, names=("row", "col")) -> float:
    return float(np.mean([block_contiguity(model.orders_[k], truth["labels"][k]) for k in names]))


# %%
# Three ways to treat the signs
# -----------------------------
# ``signed``: the mirror rule. ``absolute``: the signs are dropped, so a
# conflict counts as attraction. ``positive only``: the negative links are
# deleted. The last columns follow the rows of the first block: where their
# positive and their negative partners sit, on a 0-1 scale. Dropping the
# signs mixes the blocks. Deleting the negative links finds the blocks, but
# the conflicting partners end up in the middle. The mirror rule sends them
# to the far end and has by far the fewest signed crossings, at the price of
# a few elements placed between blocks.
pos, neg = split_signed(rel.matrix)
variants = {
    "signed": schema,
    "absolute": Schema.from_matrices({("row", "col"): abs(rel.matrix)}),
    "positive only": Schema.from_matrices({("row", "col"): pos}),
}
print("\ntreatment      recovery  signed crossings  first row block -> position of its partners")
for name, s in variants.items():
    s.sets["row"].labels = schema.sets["row"].labels
    s.sets["col"].labels = schema.sets["col"].labels
    m = CoCross(random_state=0).fit(s)
    c = crossings(rel.matrix, m.orders_["row"], m.orders_["col"], signed=True)
    cpos = m.positions_["col"] / (len(m.orders_["col"]) - 1)
    rows0 = truth["labels"]["row"] == truth["labels"]["row"][m.orders_["row"][0]]
    plus = rel.matrix.toarray()[rows0] > 0
    minus = rel.matrix.toarray()[rows0] < 0
    print(
        f"{name:13s}  {recovery(m):8.2f}  {c:16.0f}  "
        f"positive partners at {np.mean(cpos[np.nonzero(plus)[1]]):.2f}, "
        f"negative at {np.mean(cpos[np.nonzero(minus)[1]]) if minus.any() else float('nan'):.2f}"
    )

# %%
# A signed one-mode relation
# --------------------------
# The roof of a QFD house or the interaction matrix of goals is one-mode: the
# same set on both axes, one order for rows and columns. Synergies gather in
# blocks; conflicts push blocks 0 and 2 to opposite ends, with the neutral
# block 1 between them.
roof, rtruth = make_signed(24, n_blocks=3, one_mode=True, density=0.6, random_state=1, names=("goal",))
m = CoCross(random_state=0).fit(roof)
z = rtruth["labels"]["goal"][m.orders_["goal"]]
print("\ngoal blocks along the order:", "".join(str(v) for v in z))
print(
    f"contiguity {block_contiguity(m.orders_['goal'], rtruth['labels']['goal']):.2f}, ratio {m.crossing_ratios_['goal-goal']:.3f}"
)

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.mosaic(CoCross(random_state=0).fit(schema), title="signed relation").savefig(
        OUT / "03_signed.png", dpi=150
    )
    viz.mosaic(m, title="signed one-mode relation").savefig(OUT / "03_roof.png", dpi=150)
    print("\nSaved 03_signed.png and 03_roof.png")
