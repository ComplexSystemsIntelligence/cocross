"""
Cell measures and objectives, weighted and binarised
====================================================

`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ defines the cell measures and cuts orders into cells. This
example takes a cell formation instance with known cells, scores the
planted cells with every measure, gives the links values and compares
the weighted and the binarised measures, studies how the measures react
to voids and exceptional elements, and finally cuts the co-ordered table
with the four objectives of the segmentation.

.. admonition:: In the book

   This page is a worked example of `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__, *From orders to cells*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/09-from-orders-to-cells.html#worked-ch09a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch09b_capacity.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# Twenty machines and forty parts in four planted cells, with a fifth of
# the cell entries emptied (voids) and a few entries outside the cells
# (exceptional elements). The generator returns the planted cell label
# of every machine and part, so the measures can be computed for the
# true cells before any ordering.
import numpy as np
from sklearn.metrics import adjusted_rand_score

from cocross import CoCross, Schema, viz
from cocross.cells import cell_metrics, segment
from cocross.datasets import make_cell_formation

s, truth = make_cell_formation(
    20, 40, 4, voids=0.2, exceptional=0.04, random_state=1
)
W = s.relations[0].matrix.toarray()
rows, cols = truth["labels"]["machine"], truth["labels"]["part"]
print(s)
print(
    f"links {int(W.sum())}, planted efficacy "
    f"{truth['grouping_efficacy']:.3f}"
)

# %%
# Every measure for the planted cells
# -----------------------------------
# ``cell_metrics`` takes the matrix and the cell label of every row and
# column. On a binary table the weighted and the unweighted versions
# agree; the grouping efficiency is much higher than the efficacy,
# because most entries outside the cells are zeros.
m = cell_metrics(W, rows, cols)
for key in (
    "exceptional",
    "voids",
    "density",
    "grouping_efficiency",
    "grouping_efficacy",
    "modularity",
    "msr",
    "bond_energy",
):
    print(f"{key:20s} {m[key]:8.3f}")
print(
    m["cells"][
        ["cell", "n_rows", "n_cols", "links", "voids", "density"]
    ]
)

# %%
# Giving the links values
# -----------------------
# A weighted version of the same table: links inside the cells get
# values from three to six (routine use), links outside get one
# (occasional use). The pattern is the same, so the counts of
# exceptional elements and voids do not change, but the weighted
# efficacy rises, because the exceptional links are light. Making the
# exceptional links heavy instead lowers it below the binary value.
rng = np.random.default_rng(0)
inside = rows[:, None] == cols[None, :]
Wv = np.where(inside, rng.integers(3, 7, W.shape), 1) * W
heavy = np.where(inside, Wv, 6 * W)
print("table        GE     wGE    Q      wQ")
for name, A in (
    ("binary", W),
    ("light exc.", Wv),
    ("heavy exc.", heavy),
):
    u = cell_metrics(A, rows, cols, weighted=False)
    w = cell_metrics(A, rows, cols, weighted=True)
    print(
        f"{name:11s} {u['grouping_efficacy']:.3f}  "
        f"{w['weighted_grouping_efficacy']:.3f}  "
        f"{u['modularity']:.3f}  {w['modularity']:.3f}"
    )

# %%
# How the measures react to voids
# -------------------------------
# The same generator with a growing share of voids and the planted
# cells kept. Efficacy falls fastest, efficiency slowly; modularity
# falls least, because voids also lower the margins.
print("voids  efficiency  efficacy  modularity")
for v in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
    sv, tv = make_cell_formation(
        20, 40, 4, voids=v, exceptional=0.04, random_state=1
    )
    r = cell_metrics(
        sv.relations[0].matrix.toarray(),
        tv["labels"]["machine"],
        tv["labels"]["part"],
    )
    print(
        f"{v:5.1f}  {r['grouping_efficiency']:10.3f}"
        f"  {r['grouping_efficacy']:8.3f}  {r['modularity']:10.3f}"
    )

# %%
# How the measures react to exceptional elements
# ----------------------------------------------
# Now the voids are fixed and the exceptional share grows. Density does
# not see exceptional elements at all; efficacy and modularity do.
print("exceptional  density  efficacy  modularity")
for e in (0.0, 0.03, 0.06, 0.09, 0.12):
    se, te = make_cell_formation(
        20, 40, 4, voids=0.2, exceptional=e, random_state=1
    )
    r = cell_metrics(
        se.relations[0].matrix.toarray(),
        te["labels"]["machine"],
        te["labels"]["part"],
    )
    print(
        f"{e:11.2f}  {r['density']:7.3f}  "
        f"{r['grouping_efficacy']:8.3f}  {r['modularity']:10.3f}"
    )

# %%
# Co-ordering and cutting with four objectives
# --------------------------------------------
# The table is co-ordered and the machine order is cut with every
# objective. The adjusted Rand index compares the machine cells with the
# planted ones. On this clean instance all four objectives recover the
# four planted cells exactly; the chapter shows a noisier instance
# where they disagree about the number of cells.
model = CoCross(random_state=0).fit(s)
print("objective   cells  efficacy  exc  voids  ARI")
for obj in ("efficacy", "density", "modularity", "msr"):
    c = segment(model, on="machine", objective=obj)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(
        f"{obj:10s}  {c.n_cells:5d}  {c.efficacy:8.3f}"
        f"  {len(c.exceptional['routing']):3d}"
        f"  {c.voids['routing']:5d}  {ari:4.2f}"
    )

# %%
# The weighted table cut by the binarised and the weighted score
# --------------------------------------------------------------
# On the weighted table the efficacy objective uses binarised links and
# the density objective the values. The binarised score keeps the four
# planted cells; the weighted score cuts one more, because the random
# values make part of one cell lighter than the rest, and a light part
# of a cell is cheap to cut off when links are measured by weight.
sw = Schema()
sw.add_set("machine", labels=s.sets["machine"].labels)
sw.add_set("part", labels=s.sets["part"].labels)
sw.add_relation("machine", "part", Wv, name="routing")
mw = CoCross(random_state=0).fit(sw)
for obj in ("efficacy", "density"):
    c = segment(mw, on="machine", objective=obj)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(f"{obj:8s} cells {c.n_cells}, ARI {ari:.2f}")

# %%
# Fixing the number of cells
# --------------------------
# The curve of the best score for every number of cells shows a clear
# maximum at four cells. Fixing ``n_cells`` gives the best cut for any
# other number; the Rand index shows what a wrong choice costs.
c = segment(model, on="machine", objective="efficacy", max_cells=8)
print(c.curve.round(3).to_string(index=False))
print("cells  efficacy  ARI")
for k in (2, 3, 4, 5, 6):
    c = segment(model, on="machine", n_cells=k)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(f"{k:5d}  {c.efficacy:8.3f}  {ari:4.2f}")

# %%
# The cells drawn
# ---------------
# The cell formation instance in its co-ordered orders, cut by
# the efficacy objective. Frames are cells, outlined entries exceptional
# links, empty places inside the frames voids. The columns are drawn
# grouped by cell, so that every cell reads as one block.
c = segment(model, on="machine", objective="efficacy")
fig = viz.heatmap(
    model, cells=c, labels=False, colorbar=False, group_cells=True
)

# %%
# What next
# ---------
# Before cutting, decide what the link values mean: if any use forces a
# machine and a part into the same cell, cut by the binarised efficacy;
# if light links may cross cells, cut by the weighted density. Then read
# the curve over the number of cells and fix ``n_cells`` or
# ``min_size`` when its top is flat.
