"""
One model, every family of view
===============================

`Chapter 12 of the book <../../book/12-a-catalogue-of-views.html>`__ is a catalogue of views. This example draws one co-ordered
model, a cell-formation star of machines, parts and operators, in a view
of every family: a two-layer drawing, a heat map with cells, the compact
and the full mosaic, a multipartite drawing and a schema graph. It then
measures how far each view scales, by counting the labels a heat map can
still print as the table grows, and ends with the aggregated view and
the interactive page for a table too large for any static view.

.. admonition:: In the book

   This page is a worked example of `Chapter 12 of the book <../../book/12-a-catalogue-of-views.html>`__, *A catalogue of views*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/12-a-catalogue-of-views.html#worked-ch12a>`__ and in the `PDF <../../cocross-book.pdf>`__. Every function used below links to its page in the API reference.
"""

# %%
# The model
# ---------
# The generator plants four cells of machines and parts, adds voids and
# exceptional parts, and links every machine to the operators qualified
# for it. Co-ordering gives one order per set; the cells are cut on the
# machines, jointly for both relations of the machines.
import tempfile
import time
from pathlib import Path

import matplotlib.pyplot as plt

from cocross import CoCross, cells, datasets, viz

s, truth = datasets.make_cell_formation(
    n_machines=16, n_parts=30, n_cells=4, n_operators=8, random_state=3
)
model = CoCross(random_state=0).fit(s)
c = cells.joint_segment(model, on="machine")
for name, ratio in model.crossing_ratios_.items():
    print(f"{name:14s} crossing ratio {ratio:.3f}")
print(f"{c.n_cells} machine cells")

# %%
# Two layers of nodes
# -------------------
# The qualification table is small enough for the two-layer drawing.
# Every crossing gets a dot, and ``annotate="crossings"`` writes the
# crossings of each element; their sum is four times the total.
#
# The qualification table (machines by operators) as two
# layers of nodes in the co-ordered orders, with the crossings of each
# element.
fig = viz.bipartite(
    model,
    relation="qualification",
    annotate="crossings",
    figsize=(4.9, 3.6),
)
print(viz.caption(fig))

# %%
# One relation as a matrix
# ------------------------
# The routing table is drawn as a heat map with the machine cells. The
# cell metrics of `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ say how good the cells are; the view says
# where the exceptional links and the voids are.
#
# The routing table co-ordered, with the machine cells,
# exceptional links (outlined) and voids (circles).
fig = viz.heatmap(
    model,
    relation="routing",
    cells=c,
    highlight_exceptions="all",
    figsize=(4.9, 3.0),
)
m = cells.cell_metrics(model, c, relation="routing")
for key in ("exceptional", "voids", "grouping_efficacy", "modularity"):
    print(f"{key:18s} {m[key]:.3f}")

# %%
# Many relations: compact against full mosaic
# -------------------------------------------
# The compact mosaic draws only the blocks that hold a relation; the full
# layout puts every set on both axes in a single matrix. Counting the
# matrix axes of the two figures shows the difference.
#
# The compact mosaic of the star: routing and qualification in
# one machine order, cells framed in both blocks.
fig = viz.mosaic(model, cells=c, figsize=(4.9, 2.9))
full = viz.mosaic(model, cells=c, layout="full", figsize=(4.9, 4.9))
n_compact = len([a for a in fig.axes if a.images])
n_full = len([a for a in full.axes if a.images])
print(f"compact: {n_compact} block axes, full: {n_full} matrix")
plt.close(full)

# %%
# Many layers of nodes
# --------------------
# The multipartite drawing puts the machines in the middle, the parts on
# one side and the operators on the other, and counts the crossings of
# every relation above its gap. ``cells`` colours the machines by cell.
#
# The star as a three-layer drawing, machines coloured by cell.
fig = viz.multipartite(
    model, cells={"machine": c.labels["machine"]}, figsize=(4.9, 3.6)
)
print(viz.caption(fig))

# %%
# Diagnosis
# ---------
# The schema graph colours every relation by its crossing ratio. With
# ``metric="tension"`` it shows the share of the objective carried by a
# relation over its share of the weight, so values above one mark the
# relation that the shared orders serve worse than average.
#
# The schema graph of the model, relations coloured by their
# crossing ratio.
fig = viz.schema_graph(model, title="", figsize=(4.9, 2.8))
from cocross.context import tension

for name, value in tension(s, model.orders_).items():
    print(f"{name:14s} tension {value:.2f}")

# %%
# How far a heat map scales
# -------------------------
# Labels are printed only when they fit at five points or more, and
# above ``max_elements`` rows and columns are binned. Drawing the routing
# table of growing instances at a fixed size shows where labels stop and
# where binning starts.
rows = []
for n in (10, 20, 40, 80, 160, 320):
    big, _ = datasets.make_cell_formation(
        n_machines=n, n_parts=2 * n, n_cells=4, random_state=0
    )
    mdl = CoCross(n_init=2, random_state=0).fit(big)
    t0 = time.perf_counter()
    f = viz.heatmap(mdl, figsize=(4.9, 3.0), max_elements=400)
    dt = time.perf_counter() - t0
    ax = f.axes[0]
    shown = sum(1 for t in ax.get_yticklabels() if t.get_text())
    shown += sum(1 for t in ax.get_xticklabels() if t.get_text())
    binned = ax.images[0].get_array().shape[:2] != (n, 2 * n)
    rows.append((n, 2 * n, shown, binned, dt))
    plt.close(f)
print(" rows  cols  labels  binned  seconds")
for n, k, shown, binned, dt in rows:
    print(f"{n:5d} {k:5d} {shown:7d}  {str(binned):6s} {dt:7.2f}")

# %%
# Up to a few dozen elements per set every label is printed; beyond
# that the view hides them rather than overlapping them, and above
# ``max_elements`` it bins the table. Labels hidden for lack of space are
# not lost: the interactive page shows them in its tooltips.

# %%
# The aggregated view
# -------------------
# For the largest instance the aggregated view sums the table over 20
# equal bins of each order. The diagonal blocks survive because the
# orders put similar machines and parts together.
#
# The aggregated view of the routing table of 320 machines and
# 640 parts in 20 bins per set.
fig = viz.aggregated(mdl, n_bins=20)
fig.set_size_inches(4.9, 2.6)
print(f"{mdl.schema_.relations[0].matrix.nnz} links in the large table")

# %%
# The interactive page
# --------------------
# ``to_html`` writes one self-contained file: the mosaic and the layered
# drawing with linked highlighting, tooltips and click-to-pin
# re-ordering. Re-ordering in the browser is offered for unbinned
# schemas of at most 2000 elements, so the small model can be pinned and
# the large one only explored.
out = Path(tempfile.mkdtemp())
for label, mdl_, cc in (("small", model, c), ("large", mdl, None)):
    path = viz.to_html(mdl_, out / f"{label}.html", cells=cc)
    text = Path(path).read_text(encoding="utf-8")
    pin = '"canPin": true' in text or '"canPin":true' in text
    size = len(text.encode()) / 1024
    print(f"{label:6s} {size:8.0f} kB  re-ordering offered: {pin}")

# %%
# What next
# ---------
# The views that a report needs follow from the questions: the heat map
# with cells for the analyst, the multipartite drawing to follow an
# operator through machines and parts, the schema graph to explain why
# the qualification table looks cleaner than the routing table. For the
# readers of the report the captions come from ``viz.caption``, and the
# interactive page goes with it as an attachment.
