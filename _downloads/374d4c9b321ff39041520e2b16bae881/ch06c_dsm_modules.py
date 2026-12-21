"""
Keeping the modules of a DSM whole
=======================================================

A design structure matrix (DSM) records which components of a product
interact. Engineers look for modules, dense groups of components, and for
buses, components linked to almost every module. Crossing minimisation
alone tends to interleave the modules. This example measures the breakup,
repairs it with ``cells.cohesive_order``, studies its cell objective and
tolerance over several DSMs, applies it to a star, and finishes with the
min-max refinement.

.. admonition:: In the book

   This page is a worked example of `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__, *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/06-co-ordering-many-tables.html#worked-ch06c>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch06a_star.py`, :ref:`sphx_glr_auto_examples_book_ch06b_chain_cycle.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# ``make_dsm`` plants four modules among forty components, two buses and
# three per cent noise, and shuffles the components. The truth gives the
# planted module of every component (the buses get a label of their own).
import numpy as np

from cocross import CoCross, cells, datasets, metrics, refine, viz

s, truth = datasets.make_dsm(random_state=0)
lab = truth["labels"]["component"]
rel = s.relations[0]
print(s, "links:", rel.matrix.nnz // 2, "buses:", truth["buses"])
planted = {"component": truth["orders"]["component"]}
print("planted ratio:", round(metrics.total_objective(s, planted), 3))

# %%
# The breakup
# -----------
# CoCross finds far fewer crossings than the planted order, but only part
# of every module stays one run. ``cells.segment`` cuts the order into
# cells and ``cells.cell_metrics`` measures them.
m = CoCross(random_state=0).fit(s)
o = m.orders_["component"]
print("CoCross ratio:", round(m.objective_, 3))
print("contiguity:", round(datasets.block_contiguity(o, lab), 2))
seg = cells.segment(m, objective="modularity")
cm = cells.cell_metrics(m, seg)
print(
    "cells:",
    cm["n_cells"],
    " modularity:",
    round(cm["modularity"], 3),
    " efficacy:",
    round(cm["grouping_efficacy"], 3),
)

# %%
# Cell-preserving co-ordering
# ---------------------------
# ``cohesive_order`` starts from the fitted model and alternates the
# segmentation, the ordering of whole cells and the ordering inside the
# cells. Its history has one row per round; round 0 is the start, and a
# round is accepted only if its crossing objective stays within
# ``tolerance`` (5 per cent by default) of the start.
for objective in ("efficacy", "modularity"):
    res = cells.cohesive_order(m, objective=objective)
    oc = res.orders_["component"]
    print(
        f"{objective:10s} ratio {res.objective_:.3f}"
        f"  contiguity {datasets.block_contiguity(oc, lab):.2f}"
        f"  cells {res.cells_['component'].n_cells}"
        f"  buses {sorted(res.buses_['component'].tolist())}"
    )
print(res.history_.round(3).to_string())

# %%
# Five DSMs
# ---------
# One DSM can be lucky. Over five seeds, with and without buses, the
# mean contiguity of CoCross and of the two cell objectives, and the mean
# crossing ratio.
print("buses  order        ratio  contiguity")
for buses in (2, 0):
    acc = {"CoCross": [], "efficacy": [], "modularity": []}
    for seed in range(5):
        sd, td = datasets.make_dsm(random_state=seed, buses=buses)
        ld = td["labels"]["component"]
        md = CoCross(random_state=0).fit(sd)
        acc["CoCross"].append(
            (
                md.objective_,
                datasets.block_contiguity(md.orders_["component"], ld),
            )
        )
        for objective in ("efficacy", "modularity"):
            r = cells.cohesive_order(md, objective=objective)
            acc[objective].append(
                (
                    r.objective_,
                    datasets.block_contiguity(
                        r.orders_["component"], ld
                    ),
                )
            )
    for k, v in acc.items():
        v = np.array(v)
        print(
            f"{buses:5d}  {k:11s}  {v[:, 0].mean():.3f}"
            f"  {v[:, 1].mean():10.2f}"
        )

# %%
# The same steps on a star
# ------------------------
# ``cohesive_order`` accepts any fitted model. On a noisy star the planted
# blocks of every set become runs more often, at a tiny cost in crossings.
st, tst = datasets.make_star(
    60, (30, 20, 25), noise=0.1, random_state=0
)
ms = CoCross(random_state=0).fit(st)
rs = cells.cohesive_order(ms, objective="modularity", n_cells=4)


def star_contig(orders):
    return np.mean(
        [
            datasets.block_contiguity(orders[k], tst["labels"][k])
            for k in st.sets
        ]
    )


print(
    "CoCross  ratio",
    round(ms.objective_, 3),
    " contiguity",
    round(star_contig(ms.orders_), 2),
)
print(
    "cohesive ratio",
    round(rs.objective_, 3),
    " contiguity",
    round(star_contig(rs.orders_), 2),
)

# %%
# Min-max refinement
# ------------------
# On a DSM without buses the most entangled component can often be
# relieved. ``refine_orders(objective="max")`` lowers the largest
# per-element count while the total stays within two per cent; with buses
# nothing changes, because a bus is linked to every module.
for buses in (0, 2):
    sd, _ = datasets.make_dsm(random_state=1, buses=buses)
    md = CoCross(refine="sifting", random_state=0).fit(sd)
    o2 = refine.refine_orders(sd, md.orders_, objective="max")
    e1 = refine.element_crossings(sd, md.orders_, normalized=True)
    e2 = refine.element_crossings(sd, o2, normalized=True)
    print(
        f"buses {buses}: worst {e1['component'].max():.4f}"
        f" -> {e2['component'].max():.4f},  total"
        f" {metrics.total_objective(sd, md.orders_):.3f}"
        f" -> {metrics.total_objective(sd, o2):.3f}"
    )

# %%
# The repaired DSM
# ----------------
# The design structure matrix after the cell-preserving
# co-ordering with modularity, with the cells framed.
res = cells.cohesive_order(m, objective="modularity")
fig = viz.heatmap(
    res,
    cells=res.cells_["component"],
    labels=False,
    title="",
    figsize=(3.4, 3.4),
)

# %%
# What to do next
# ---------------
# The cells of the result are a ``Cells`` object (`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__): its table
# lists the members, the exceptional links and the voids of every module.
# For a product with several domains (components, functions, teams), put
# the DSM into a schema with the other tables and segment all sets at once
# with ``cohesive_order(on=[...])``.
