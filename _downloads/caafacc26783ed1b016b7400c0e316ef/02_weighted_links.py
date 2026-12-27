"""
Weighted links: transforms, heavy tails and relation weights
============================================================

Real links carry weights: quantities in a bill of materials, flows, counts of
co-occurrence. The barycentre of a weighted link pulls in proportion to its
weight, so a handful of very heavy links can drag an order away from the
blocks. The example plants blocks with log-normal weights, adds a few extreme
links, and compares the weight transforms of :mod:`cocross.weights`. It then
shows how the relation weighting decides how much a small table counts next
to a large one.

Run:  python examples/02_weighted_links.py [--plot]

.. admonition:: In the book

   `Chapter 7 of the book <../book/07-weights-signs-and-uncertainty-in.html>`__, *Weights, signs and uncertainty in multipartite networks*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch07a_relation_weights.py`, :ref:`sphx_glr_auto_examples_book_ch07b_signed_uncertain.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross, Schema
from cocross.datasets import block_contiguity, make_star
from cocross.weights import apply_transform

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# Heavy-tailed weights
# --------------------
# Forty objects, two attribute sets, four blocks and log-normal weights. Ten
# noise links outside the blocks get a weight 50 times the median: think of
# a few bulk orders in a sales table.
schema, truth = make_star(40, (30, 24), n_blocks=4, weights="lognormal", noise=0.08, random_state=1)
rng = np.random.default_rng(1)
heavy = Schema()
for name, es in schema.sets.items():
    heavy.add_set(name, es.labels)
for r in schema.relations:
    m = r.matrix.toarray()
    za, zb = truth["labels"][r.source], truth["labels"][r.target]
    outside = np.argwhere((m > 0) & (za[:, None] != zb[None, :]))
    pick = outside[rng.choice(len(outside), size=5, replace=False)]
    m[pick[:, 0], pick[:, 1]] = 50 * np.median(m[m > 0])
    heavy.add_relation(r.source, r.target, m, name=r.name)


def recovery(model: CoCross) -> float:
    """Mean block contiguity over the sets."""
    return float(np.mean([block_contiguity(model.orders_[k], truth["labels"][k]) for k in truth["labels"]]))


# %%
# Which transform?
# ----------------
# Every transform is applied to all relations before the fit; the recovery is
# measured against the planted blocks. Without the extreme links every
# weighted variant finds the blocks; ``binary`` does not, because it throws
# away the information that links inside the blocks are heavier than the
# noise. With the extreme links the raw weights fail; ``rank`` and ``log1p``
# tame them best, ``chi2`` (division by the row and column totals, as in
# correspondence analysis) helps only in part.
print("transform  recovery  recovery with heavy links")
for how in ("none", "log1p", "sqrt", "rank", "binary", "chi2"):
    clean = CoCross(random_state=0).fit(apply_transform(schema, how))
    dirty = CoCross(random_state=0).fit(apply_transform(heavy, how))
    print(f"{how:9s}  {recovery(clean):8.2f}  {recovery(dirty):25.2f}")

# %%
# Relation weighting
# ------------------
# A star of one large table (200 attribute elements, dense) and one small
# table (12 elements) whose two blocks disagree with the four blocks of the
# large one, so the object order has to choose. With
# ``relation_weighting="none"`` and with ``"equal_mass"`` (every table the
# same total pull) the large table wins; ``"inverse_size"`` divides the pull
# by the number of attribute elements, as Pigler et al. (2016) did, and hands
# the object order to the small table.
big, tb = make_star(40, (200,), n_blocks=4, density=0.5, random_state=2, names=("object", "word"))
small, ts = make_star(40, (12,), n_blocks=2, density=0.7, random_state=3, names=("object", "tag"))
mixed = Schema()
mixed.add_set("object", big.sets["object"].labels)
mixed.add_relation("object", "word", big.relations[0].matrix, name="object-word")
mixed.add_relation("object", "tag", small.relations[0].matrix, name="object-tag")
print("\nweighting      object blocks of words  object blocks of tags  ratio words  ratio tags")
for weighting in ("none", "equal_mass", "inverse_size"):
    m = CoCross(relation_weighting=weighting, random_state=0).fit(mixed)
    print(
        f"{weighting:13s}  {block_contiguity(m.orders_['object'], tb['labels']['object']):22.2f}"
        f"  {block_contiguity(m.orders_['object'], ts['labels']['object']):21.2f}"
        f"  {m.crossing_ratios_['object-word']:11.3f}  {m.crossing_ratios_['object-tag']:10.3f}"
    )

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    m_none = CoCross(random_state=0).fit(heavy)
    m_log = CoCross(random_state=0).fit(apply_transform(heavy, "log1p"))
    viz.mosaic(m_none, title="raw weights").savefig(OUT / "02_raw.png", dpi=150)
    viz.mosaic(m_log, title="log1p weights").savefig(OUT / "02_log1p.png", dpi=150)
    print("\nSaved 02_raw.png and 02_log1p.png")
