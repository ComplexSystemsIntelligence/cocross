"""
Anomalies and tests: which links do not fit, is there structure at all
======================================================================

After ordering, most links sit inside blocks; the few that cross many others
are the exceptions: an exceptional part in cell formation, a mislabelled
record, an element that belongs nowhere. The crossing contribution of a link
is how much the crossings would drop without it, compared with its
expectation under random orders. The example scores the links of a cell
formation instance with planted exceptional entries, the elements of a table
with planted rogue rows, and finally asks whether an ordered picture shows
more structure than ordered noise would.

Run:  python examples/11_anomalies.py [--plot]

.. admonition:: In the book

   `Chapter 13 of the book <../book/13-anomalies-and-statistical-tests.html>`__, *Anomalies and statistical tests*, explains the method. Its worked example, :ref:`sphx_glr_auto_examples_book_ch13a_anomalies.py`, goes through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross, Schema
from cocross.anomaly import element_scores, link_scores, structure_test
from cocross.datasets import make_cell_formation, make_star

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# Exceptional links
# -----------------
# Twenty machines and forty parts in four cells; a part visits a machine of
# another cell with probability 0.04. After the fit every link gets a
# crossing ratio; the planted exceptional links should be at the top. The
# first five links are all planted ones and eight of the fifteen are found
# early. The others cross few links, typically because they join cells
# that are neighbours in the order, and look like ordinary links: crossing
# scores find the far-reaching exceptions, not every one.
schema, truth = make_cell_formation(20, 40, 4, voids=0.15, exceptional=0.04, random_state=0)
model = CoCross(random_state=0).fit(schema)
scores = link_scores(schema, model)
planted = set(truth["exceptional"])
hit = np.array([(r.source, r.target) in planted for r in scores.itertuples()])
print(f"{len(planted)} exceptional links among {len(scores)}")
print("top k  planted among the top k  precision")
for k in (5, 10, len(planted), 30):
    print(f"{k:5d}  {hit[:k].sum():23d}  {hit[:k].mean():9.2f}")
print("\nthe five most crossing links:")
print(
    scores.head(5)[["source_label", "target_label", "crossings", "expected", "ratio"]]
    .round(2)
    .to_string(index=False)
)

# %%
# Rogue elements
# --------------
# Five objects of a star get random links that ignore the blocks. Their
# crossing load (the sum over their links, against its expectation) puts
# four of them at the top of the element ranking; the fifth stays among the
# ordinary elements.
star, st = make_star(60, (30, 25), n_blocks=4, random_state=1)
rng = np.random.default_rng(1)
rogue = rng.choice(60, size=5, replace=False)
noisy = Schema()
for name, es in star.sets.items():
    noisy.add_set(name, es.labels)
for r in star.relations:
    m = r.matrix.toarray()
    m[rogue] = (rng.random((5, m.shape[1])) < 0.25).astype(float)
    noisy.add_relation(r.source, r.target, m, name=r.name)
fit = CoCross(random_state=0).fit(noisy)
el = element_scores(noisy, fit, "object")
top = el.head(8)
print("\nelement     ratio  rogue")
for row in top.itertuples():
    print(f"{row.label:10s}  {row.ratio:5.2f}  {'yes' if row.element in rogue else ''}")

# %%
# Is there structure at all?
# --------------------------
# An optimised order always looks better than a random one, even on noise.
# The permutation test shuffles the entries of every row, orders the shuffled
# matrix the same way and compares its crossing ratio with the observed one.
# The table runs the test on tables with less and less structure; the last
# one has none. With 39 shuffles the smallest possible p-value is 0.025,
# reached by the clear blocks. The weaker structures are not told apart
# from noise: an effect near 1 means that ordering noise gives a picture
# just as tidy.
print("\ndensity in / out  observed ratio  null mean  effect  p-value")
for p_in, p_out in ((0.6, 0.05), (0.3, 0.1), (0.2, 0.15), (0.15, 0.15)):
    s, _ = make_star(40, (30,), n_blocks=3, density=p_in, noise=p_out, random_state=2)
    test = structure_test(s.relations[0], n_perm=39, random_state=0)
    print(
        f"{p_in:7.2f} / {p_out:4.2f}  {test.statistic:14.3f}  {test.null.mean():9.3f}  {test.effect:6.2f}  {test.p_value:7.3f}"
    )

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.mosaic(model, title="cell formation with exceptional links").savefig(OUT / "11_cells.png", dpi=150)
    viz.mosaic(fit, title="star with five rogue objects").savefig(OUT / "11_rogue.png", dpi=150)
    print("\nSaved 11_cells.png and 11_rogue.png")
