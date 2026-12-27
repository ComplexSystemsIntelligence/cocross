"""
A first look at the Southern Women
==================================

Davis, Gardner and Gardner recorded in the 1930s which of eighteen women
of a Southern town attended which of fourteen social events. This
example takes the table from the shipped data, measures how readable it
is in two given orders, co-orders it, compares the co-ordered result
with other ways of ordering one table, cuts it into cells and reads the
groups and the women who bridge them. It repeats in code the analysis
of the last section of `Chapter 1 of the book <../../book/01-seeing-structure-by-ordering.html>`__.

.. admonition:: In the book

   This page is a worked example of `Chapter 1 of the book <../../book/01-seeing-structure-by-ordering.html>`__, *Seeing structure by ordering*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/01-seeing-structure-by-ordering.html#worked-ch01a>`__ and in the `PDF <../../cocross-book.pdf>`__. Every function used below links to its page in the API reference.
"""

# %%
# Loading the table
# -----------------
# The data set is a schema with two entity sets, ``woman`` and
# ``event``, and one relation, ``attends``. The women are listed in the
# order in which Davis and his co-authors printed them, the events by
# date.
import numpy as np
import pandas as pd

from cocross import CoCross, cells, datasets, metrics, seriate

s = datasets.davis_southern_women()
rel = s.relations[0]
W = rel.matrix.toarray()
women = [w.split()[0] for w in s.sets["woman"].labels]
events = list(s.sets["event"].labels)
print(s)
print("attendances:", int(W.sum()), " density:", round(W.mean(), 3))

# %%
# A first inspection
# ------------------
# Before ordering anything it helps to know how busy each element is.
# The number of events of a woman and the number of guests of an event
# are the degrees of the two sets; a few very busy elements would
# dominate any picture, and elements without links could not be placed.
deg_w = pd.Series(W.sum(1), index=women).sort_values(ascending=False)
deg_e = pd.Series(W.sum(0), index=events).sort_values(ascending=False)
print("events per woman:", deg_w.head(4).to_dict(), "...")
print("guests per event:", deg_e.head(4).to_dict(), "...")
print("smallest degrees:", int(deg_w.min()), int(deg_e.min()))

# %%
# How readable are the given orders?
# ----------------------------------
# The crossings of the two-layer drawing measure how far an order is
# from showing the structure, and the crossing ratio divides them by
# their expectation under random orders. The published order is
# compared with an alphabetical order of the women by surname.
names = list(s.sets["woman"].labels)
alpha = np.array(sorted(range(18), key=lambda i: names[i].split()[1]))
cols = np.arange(W.shape[1])
print("expected crossings:", metrics.expected_crossings(W))
for label, rows in [
    ("published", np.arange(18)),
    ("alphabetical", alpha),
]:
    c = metrics.crossings(W, rows, cols)
    r = metrics.crossing_ratio(W, rows, cols)
    print(f"{label:>12}: {c:5.0f} crossings, ratio {r:.2f}")

# %%
# Co-ordering the table
# ---------------------
# The estimator orders both sets. With one relation it alternates
# barycentre sorts of the two sets from several starts and keeps the
# best result. The orders are returned as indices in ``orders_`` and as
# labels by ``labels``.
import textwrap

model = CoCross(random_state=0).fit(s)
ro, co = model.orders_["woman"], model.orders_["event"]
print("crossings:", model.crossings_["attends"])
print("ratio:", round(metrics.crossing_ratio(W, ro, co), 3))
print(textwrap.fill("women: " + " ".join(women[i] for i in ro), 70))
print("events:", " ".join(events[j] for j in co))

# %%
# Other ways to order one table
# -----------------------------
# ``seriate.compare`` runs several single-table methods on the same
# table and reports the crossings and ratio of each, the bond energy
# (the sum of products of neighbouring entries, which the bond energy
# algorithm maximises) and the time. The crossing minimisers find the
# fewest crossings; the classical methods optimise other criteria, and
# `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__ explains each of them.
methods = ["identity", "random", "degree", "barycenter"]
methods += ["spectral", "ra", "bea", "olo"]
table = seriate.compare(W, methods, random_state=0)
print(table[["crossings", "ratio", "bond_energy"]].round(2))

# %%
# Does the result depend on the start?
# ------------------------------------
# The barycentre heuristic can end in different local optima from
# different starting orders. Running the estimator with one start and
# with eight starts for five seeds shows how stable the result is. A
# single start is the spectral order, whatever the seed, and stops a
# few crossings above the best result; eight starts reach the same
# order for every seed.
study = {}
for n_init in (1, 8):
    fits = [CoCross(n_init=n_init, random_state=k) for k in range(5)]
    study[n_init] = [f.fit(s).crossings_["attends"] for f in fits]
seeds = [f"seed {k}" for k in range(5)]
print(pd.DataFrame(study, index=seeds).T.rename_axis("n_init"))

# %%
# Cutting the orders into cells
# -----------------------------
# A segmentation cuts both orders at the same places, so that every
# cell is a run of women with a run of events. Trying two to four cells
# shows the trade-off: more cells are tighter, with fewer empty squares
# inside them (voids), but cut off more attendances (exceptional
# elements). The grouping efficacy weighs both and rises slightly with
# three or four cells; the two-cell cut is the one that matches the two
# circles of the fieldwork, and the rest of the example uses it.
rows = {}
for k in (2, 3, 4):
    c = cells.segment(model, n_cells=k)
    rows[k] = {
        "sizes": c.sizes,
        "efficacy": round(c.efficacy, 3),
        "exceptional": len(c.exceptional["attends"]),
        "voids": c.voids["attends"],
    }
print(pd.DataFrame(rows).T.rename_axis("cells"))

# %%
# Reading the two circles
# -----------------------
# With two cells the women split into the two social circles. The data
# set keeps the groups that Davis and his co-authors described from
# their fieldwork in ``meta``, so the cut can be checked against them.
c2 = cells.segment(model, n_cells=2)
lab_w, lab_e = c2.labels["woman"], c2.labels["event"]
for k in range(2):
    who = " ".join(women[i] for i in ro if lab_w[i] == k)
    what = " ".join(events[j] for j in co if lab_e[j] == k)
    print(textwrap.fill(f"circle {k + 1}: {who}", 70))
    print("  events:", what)
truth = s.meta["groups"]["woman"]
print("same split as Davis:", len(set(zip(truth, lab_w))) == 2)

# %%
# Where do the crossings sit?
# ---------------------------
# Every crossing involves two links, and each link has a woman at one
# end and an event at the other. Counting, for every element, the
# crossings in which its links take part shows where the remaining
# crossings sit. Among the events, the shared events in the middle of
# the order carry the most, also per attendance: the circles meet
# there. Among the women the counts follow the number of events, so
# the busiest women carry the most.
pw, pe = metrics.per_element_crossings(W, ro, co)
ev = pd.DataFrame(
    {"crossings": pe, "per_link": pe / W.sum(0)}, index=events
)
print(ev.sort_values("per_link", ascending=False).head(5).round(1))
wo = pd.Series(pw, index=women).sort_values(ascending=False)
print(wo.head(4).astype(int).to_dict())

# %%
# The co-ordered table with its cells
# -----------------------------------
# The heat map draws the table in the co-ordered orders with the two
# cells framed and the attendances outside the cells outlined. A data
# frame with the first names as row labels keeps the labels short.
#
# The Southern Women co-ordered and cut into two cells. The
# attendances outside the cells are outlined; most of them fall on the
# events in the middle, which both circles attend.
from cocross import viz

frame = pd.DataFrame(
    W,
    index=pd.Index(women, name="woman"),
    columns=pd.Index(events, name="event"),
)
size = (4.9, 4.6)
fig = viz.heatmap(frame, ro, co, cells=c2, title="", figsize=size)

# %%
# What to do next
# ---------------
# The same steps work for any table of two sets: load it as a schema
# (`Chapter 2 of the book <../../book/02-linked-tables-labelled-graphs-and.html>`__), co-order it, compare the order with a few alternatives,
# cut it into cells and read the groups, the exceptions and the bridges.
# `Chapter 4 of the book <../../book/04-crossings-and-barycentric-coordinates.html>`__ explains what the crossings and the ratio measure,
# `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ how the cells are chosen, and `Chapter 14 of the book <../../book/14-case-studies.html>`__ returns to the
# Southern Women as a full case study.
