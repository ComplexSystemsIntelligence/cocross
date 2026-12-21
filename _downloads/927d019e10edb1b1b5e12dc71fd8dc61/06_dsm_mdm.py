"""
Design structure matrices and multi-domain matrices
===================================================

A design structure matrix (DSM) is a one-mode relation: the components of a
product on both axes, an entry for every interface. Ordering it reveals the
modules as blocks on the diagonal and the *buses* (a wiring harness, a frame)
as rows and columns linked to everything. A multi-domain matrix (MDM) puts
several DSMs and the two-mode tables between them into one picture. The
example orders a planted DSM, then the MDM of an electric bicycle drive
(requirements, characteristics, functions, components and tests), and writes
it to an Excel workbook, the format engineers exchange.

Run:  python examples/06_dsm_mdm.py [--plot]

.. admonition:: In the book

   `Chapter 6 of the book <../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch06a_star.py`, :ref:`sphx_glr_auto_examples_book_ch06b_chain_cycle.py`, :ref:`sphx_glr_auto_examples_book_ch06c_dsm_modules.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

from sklearn.metrics import adjusted_rand_score

from cocross import CoCross
from cocross.cells import segment
from cocross.datasets import block_contiguity, make_dsm, traceability_qfd
from cocross.io import from_excel_mdm, to_excel_mdm, to_graphml
from cocross.metrics import crossings

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# A design structure matrix
# -------------------------
# Forty components in four modules plus two buses. The modules have dense
# internal interfaces; the buses are linked to most components.
dsm, truth = make_dsm(40, n_blocks=4, buses=2, random_state=0)
m = CoCross(random_state=0).fit(dsm)
z = truth["labels"]["component"][m.orders_["component"]]
modules = np.where(truth["labels"]["component"] == 4, -1, truth["labels"]["component"])
print("modules along the order (4 = bus):", "".join(str(v) for v in z))
print(f"positions of the buses: {sorted(m.positions_['component'][truth['buses']].tolist())} of 0-39")

# %%
# Crossings and modules
# ---------------------
# A bus is linked to every module, so its barycentre lies in the middle of
# the order. The modules come out as runs, but not perfectly: the found order
# has far fewer crossings than the planted one, because crossing
# minimisation also sorts the components *inside* the modules into a band,
# and an element with noise interfaces to a neighbouring module may sit
# between the two. The planted order is a block order, not a crossing
# optimum, and no cheap extra term in the objective restores the modules
# without giving up crossings.
M = dsm.relations[0].matrix
planted = truth["orders"]["component"]
print("\norder    crossings  module contiguity")
for label, o in (("planted", planted), ("found", m.orders_["component"])):
    print(f"{label:7s}  {crossings(M, o, o):9.0f}  {block_contiguity(o, modules):17.2f}")

# %%
# Cutting the modules
# -------------------
# The modules are better read from cells than from runs. ``segment`` cuts
# the component order into contiguous cells by dynamic programming; the
# number of cells is chosen by the grouping efficacy. The adjusted Rand
# index compares the cells with the planted modules (buses left out): the
# cells find the modules well although the runs were broken, and a few
# stray elements and the buses join the cell they sit in.
cells = segment(m, on="component", relation="component-component")
inside = truth["labels"]["component"] < 4
ari = adjusted_rand_score(truth["labels"]["component"][inside], cells.labels["component"][inside])
print(f"\n{cells.n_cells} cells, adjusted Rand index with the modules {ari:.2f}")
for k in range(cells.n_cells):
    z = truth["labels"]["component"][cells.members(k)]
    print(f"  cell {k}: modules {''.join(str(v) for v in z)}")

# %%
# A multi-domain matrix
# ---------------------
# The bicycle drive has five sets and six relations: the QFD house of quality
# (requirement x characteristic) and its signed roof, the allocation of
# requirements to functions, the realisation of functions by components, the
# component interfaces and the verification of components by tests. The four
# subsystems (energy, drive, control and display, structure and safety) come
# out as a few runs in every set; the tables are small and the subsystems
# share elements, so the runs are not perfect. The requirements carry their
# customer importance as element weights, so important requirements pull
# their characteristics and functions harder; the summary reports the plain
# crossing ratios, not the importance-weighted objective that was
# minimised.
mdm, t = traceability_qfd(random_state=0)
fit = CoCross(random_state=0, n_init=8).fit(mdm)
print("\n" + fit.summary())
print("\nset             subsystem contiguity")
for name in mdm.sets:
    print(f"{name:14s}  {block_contiguity(fit.orders_[name], t['labels'][name]):20.2f}")

# %%
# Exchange formats
# ----------------
# ``to_excel_mdm`` writes one sheet per relation in the found orders plus
# index sheets; ``from_excel_mdm`` reads it back; ``to_graphml`` writes the
# typed graph for Gephi, yEd or Cytoscape.
with tempfile.TemporaryDirectory() as tmp:
    xlsx = to_excel_mdm(fit, Path(tmp) / "bicycle_mdm.xlsx")
    back = from_excel_mdm(xlsx)
    same = all(
        np.allclose(back.relation(r.name).matrix.toarray(), fit.reordered(r.name)) for r in mdm.relations
    )
    print(f"\nExcel round trip: {len(back.relations)} sheets, matrices identical in the found order: {same}")
    gml = to_graphml(fit, Path(tmp) / "bicycle.graphml")
    print(f"GraphML written: {Path(gml).stat().st_size > 0}")

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.mosaic(m, title="design structure matrix").savefig(OUT / "06_dsm.png", dpi=150)
    viz.mosaic(fit, title="multi-domain matrix").savefig(OUT / "06_mdm.png", dpi=150)
    print("\nSaved 06_dsm.png and 06_mdm.png")
