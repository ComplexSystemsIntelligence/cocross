"""
Traceability with a house of quality
====================================

The second case of `Chapter 14 of the book <../../book/14-case-studies.html>`__ follows the requirements of an electric
bicycle drive through functions and components to tests, with a house of
quality and its signed roof on the customer side. This example fits the
model, reads the crossing ratios, cuts the components into cells, finds
the planted defects, propagates the customer importance through the
house of quality, and studies how the coupling of the roof and the sweep
method change the result.

.. admonition:: In the book

   This page is a worked example of `Chapter 14 of the book <../../book/14-case-studies.html>`__, *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/14-case-studies.html#worked-ch14b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch14a_tools.py`, :ref:`sphx_glr_auto_examples_book_ch14c_ranking.py`. Every function used below links to its page in the API reference.
"""

# %%
# The model
# ---------
# Five sets and six relations: the chain requirement - function -
# component - test, the house of quality (requirements by
# characteristics), the signed roof (a context relation) and the
# interface matrix of the components.
import numpy as np

from cocross import CoCross, Schema, cells, datasets, mcdm, viz

full, truth = datasets.traceability_qfd(random_state=0)
s = Schema()
for name, es in full.sets.items():
    s.add_set(
        name,
        labels=[x.split()[0] for x in es.labels],
        weights=es.weights,
    )
for r in full.relations:
    s.add_relation(
        r.source,
        r.target,
        r.matrix,
        name=r.name,
        role=r.role,
        coupling=r.coupling,
        signed=r.signed,
    )
for r in s.relations:
    print(f"{r.name:12s} {r.source:14s} x {r.target:14s} {r.role}")

# %%
# Co-ordering
# -----------
# Weighted median sweeps are less sensitive than barycentres to the few
# long links of a sparse chain. The ratios separate the relations that
# follow the subsystems from those that cut across them.
model = CoCross(method="median", random_state=0).fit(s)
for name, ratio in model.crossing_ratios_.items():
    print(f"{name:12s} {ratio:.3f}")

# %%
# Cells along the chain
# ---------------------
# One segmentation of the components over all their relations gives
# cells that hold in the realisation, the interfaces and the
# verification at once.
comp = cells.joint_segment(model, on="component", n_cells=4)
names = s.sets["component"].labels
order = model.orders_["component"]
lab = np.asarray(comp.labels["component"])
for k in range(comp.n_cells):
    print(k, [names[i] for i in order if lab[i] == k])

# %%
# The staircase of the chain shows the cells framed in both blocks of
# the components.
#
# The traceability chain as a staircase: allocation,
# realisation and verification, component cells framed.
fig = viz.chain(
    model,
    path=["requirement", "function", "component", "test"],
    cells=comp,
    title="",
)
fig.set_size_inches(4.9, 4.8)

# %%
# Defects
# -------
# A requirement is tested when some path requirement - function -
# component - test exists, which the product of the three tables says.
# A test that reaches no component verifies nothing.
mat = {r.name: r.matrix.toarray() for r in s.relations}
reach = mat["allocation"] @ mat["realisation"] @ mat["verification"]
req = s.sets["requirement"].labels
tests = s.sets["test"].labels
print("untested:", [req[i] for i in np.flatnonzero(reach.sum(1) == 0)])
print(
    "verify nothing:",
    [tests[j] for j in np.flatnonzero(mat["verification"].sum(0) == 0)],
)
print("planted:", truth["untested_requirements"], truth["orphan_tests"])

# %%
# The house of quality
# --------------------
# The customer importance of the requirements (element weights)
# propagated through the house gives the technical importance of the
# characteristics.
imp = np.asarray(s.sets["requirement"].weights, float)
tech = mcdm.qfd_propagate(imp, [mat["qfd"]])[-1]
char = s.sets["characteristic"].labels
for i in model.orders_["characteristic"]:
    print(f"{char[i]} {tech[i] / tech.max():.2f}")

# %%
# Parameter study: roof coupling and sweep method
# -----------------------------------------------
# The roof is a context relation: its coupling decides how much the
# synergies and conflicts of the characteristics may pull their order
# away from the house of quality. The table gives the ratios of the
# house and the roof, and the Kendall distance of the characteristic
# order to the order without roof, for both sweep methods.
from cocross.rank import kendall_tau_distance

base = None
print("method      coupling   qfd   roof  distance")
for method in ("median", "barycenter"):
    for coupling in (0.0, 0.25, 0.5, 1.0):
        s2 = s.copy()
        roof = next(r for r in s2.relations if r.name == "roof")
        roof.coupling = coupling
        m2 = CoCross(method=method, random_state=0).fit(s2)
        o = m2.orders_["characteristic"]
        if base is None:
            base = o
        d = kendall_tau_distance(base, o, normalized=True)
        d = min(d, 1 - d)
        rat = m2.crossing_ratios_
        print(
            f"{method:10s} {coupling:8.2f} {rat['qfd']:6.3f}"
            f" {rat['roof']:6.3f} {d:8.2f}"
        )

# %%
# Up to a coupling of 0.5 the house of quality keeps a low ratio and
# the roof stays close to random. At full coupling the two relations
# compete for one order of the characteristics: with median sweeps the
# roof improves to about 0.36 and the house degrades to about 0.46. A
# weak coupling keeps the house in charge, which is the intended
# reading. On this small model the barycentre sweeps give lower ratios
# for both relations at every coupling, so the median sweeps of the case
# study are a choice of robustness, not of quality, and either method
# may be used.

# %%
# The interface matrix
# --------------------
# The cell-preserving order with the modularity objective shows the
# modules of the design as square blocks.
#
# The interface matrix in the cell-preserving order with its
# cells.
coh = cells.cohesive_order(
    model, on="component", objective="modularity", random_state=0
)
fig = viz.heatmap(
    coh,
    relation="interfaces",
    cells=coh.cells_["component"],
    figsize=(3.6, 3.4),
)
print(
    f"{coh.cells_['component'].n_cells} cells, ratio "
    f"{model.crossing_ratios_['interfaces']:.3f} -> "
    f"{coh.crossing_ratios_['interfaces']:.3f}"
)

# %%
# What next
# ---------
# A review takes the crossings of the allocation and the house of
# quality one by one: each is a requirement served by two subsystems,
# to be confirmed or removed. The defects go to the test plan, and the
# component cells to the discussion of module boundaries.
