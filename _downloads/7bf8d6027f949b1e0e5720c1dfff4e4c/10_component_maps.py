"""
Goal-oriented component maps
============================

A component map draws every variable as its own panel along one common
order of the objects, so variables that move together look alike. Two
orders decide what the reader sees: the order of the objects (rows) and
the order of the panels. cocross gives the object order; the panels are
placed around a goal variable by the angle-based method of Ipkovich,
Heberger and Abonyi (2021): the nearer a variable's ranking is to the
goal's, the closer its panel sits to the centre. The example builds the map
of the synthetic university ranking with the top-10 per cent share as the
goal.

Run:  python examples/10_component_maps.py [--plot]

.. admonition:: In the book

   `Chapter 12 of the book <../book/12-a-catalogue-of-views.html>`__, *A catalogue of views*, explains the method. Its worked example, :ref:`sphx_glr_auto_examples_book_ch12a_views.py`, goes through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cocross import CoCross
from cocross.cells import segment
from cocross.datasets import university_ranking
from cocross.metrics import crossing_ratio
from cocross.viz import component_order, srd

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data and the goal
# ---------------------
# Sixty universities and nine indicators of the last period; the goal is
# ``PP_top10``, the share of publications among the ten per cent most cited.
schema, truth = university_ranking(random_state=0)
perf = truth["performance"][truth["periods"][-1]]
goal = "PP_top10"

# %%
# The panel order
# ---------------
# Without a goal the panels are seriated so that neighbours rank the objects
# alike. With the goal in the centre, every other panel sits left or right
# of it, nearer when its SRD to the goal is smaller. The other impact share
# lands next to the goal, the counts of top papers and the open access share
# on one side, the collaboration shares and the plain size on the other. The
# goal costs some smoothness: neighbouring panels disagree a little more
# than in the free seriation.
free = component_order(perf)
aimed = component_order(perf, goal=goal)
print("no goal :", " | ".join(free["names"][i] for i in free["order"]))
print("goal    :", " | ".join(aimed["names"][i] for i in aimed["order"]))
print(
    f"mean discordance of neighbouring panels: {free['neighbour_discordance']:.3f} without, "
    f"{aimed['neighbour_discordance']:.3f} with the goal"
)
print("\nSRD to the goal (0 = same ranking, 1 = reversed):")
for i in aimed["order"]:
    print(f"  {aimed['names'][i]:14s} {aimed['srd'][i]:.2f}")

# %%
# The object order
# ----------------
# Three candidate row orders: sorting by the goal, the plain crossing order,
# and the crossing order anchored to the goal. The crossing ratio of the
# performance table says how blocky the panels look; the SRD of the row
# order to the goal says how well the map still reads top-down as the goal.
# The table of ranks is dense and has little block structure, so the three
# orders are almost equally cluttered; the anchored order reads nearly like
# the goal and keeps the profile blocks of the crossing order.
rel = schema.relation("performance")
score = perf[goal].to_numpy()
anchored = schema.copy()
anchored.anchor("university", target=-score, strength=1.0)
orders = {
    "sorted by goal": np.argsort(-score, kind="stable"),
    "crossing order": CoCross(random_state=0).fit(schema).orders_["university"],
    "anchored": CoCross(random_state=0).fit(anchored).orders_["university"],
}
ind = CoCross(random_state=0).fit(schema).orders_["indicator"]
print("\nrow order        crossing ratio  SRD of the rows to the goal")
for name, o in orders.items():
    pos = np.empty(len(o))
    pos[o] = -np.arange(len(o))
    d = float(min(srd(pos, score)[0], srd(-pos, score)[0]))
    print(f"{name:15s}  {crossing_ratio(rel.matrix, o, ind):14.3f}  {d:27.2f}")

# %%
# Cells on every panel
# --------------------
# Cutting the anchored order into four cells and drawing the same cell
# boundaries on every panel shows the profile of each group of universities
# across all indicators at once: a high-impact group, a large all-round
# group, a collaboration-oriented group and a low-impact group.
cells = segment(
    {"university": orders["anchored"], "indicator": ind},
    schema,
    on="university",
    relation="performance",
    objective="msr",
    n_cells=4,
)
print("\ncell  size  " + "  ".join(f"{c[:9]:>9s}" for c in perf.columns))
for k in range(cells.n_cells):
    idx = cells.members(k)
    vals = rel.matrix.toarray()[idx].mean(axis=0)
    print(f"{k:4d}  {len(idx):4d}  " + "  ".join(f"{v:9.2f}" for v in vals))

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    fig = viz.component_maps(perf, goal=goal, row_order=orders["anchored"], cells=cells)
    fig.savefig(OUT / "10_component_maps.png", dpi=150)
    print("\nSaved 10_component_maps.png")
