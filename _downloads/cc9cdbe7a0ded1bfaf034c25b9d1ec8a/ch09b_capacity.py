"""
Tool magazines: capacity, Pareto front and tool switches
========================================================

`Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ adds a capacity to the segmentation and reads an order as a
production sequence. This example follows the tool assignment problem:
products need tools, every cell of products must fit a machine's tool
magazine, and the products of a cell are made one after another, so
the number of tool switches depends on their order. It co-orders the
product--tool table, cuts it with and without the magazine, computes the
Pareto front between the number of cells and the magazine, and counts
the tool switches of several sequences.

.. admonition:: In the book

   This page is a worked example of `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__, *From orders to cells*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/09-from-orders-to-cells.html#worked-ch09b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch09a_metrics.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# Sixty products, a hundred and twenty tools and six machines. Products
# come in families with their own tool kits, and some general tools are
# needed by many families. The second relation says which tool fits
# which machine; it is a context relation with a small coupling.
import numpy as np

from cocross import CoCross, viz
from cocross.cells import pareto_front, segment, tool_switches
from cocross.datasets import tool_assignment

s, truth = tool_assignment(random_state=0)
print(s)
print("magazine:", truth["magazine"], " families:", truth["n_blocks"])
model = CoCross(random_state=0).fit(s)
print(
    "crossing ratios:",
    {k: round(v, 3) for k, v in model.crossing_ratios_.items()},
)

# %%
# Cells without a limit
# ---------------------
# The co-ordered product order is cut by the efficacy objective. The
# table of the result lists every cell with its positions, size, the
# number of tools assigned to it and its voids.
free = segment(model, on="product", relation="uses")
print(free)
print(free.table.to_string(index=False))

# %%
# The load of every cell
# ----------------------
# The load is the number of distinct tools a cell needs. Passing a very
# large capacity returns the loads without changing the cut.
loads = segment(
    model,
    on="product",
    relation="uses",
    n_cells=free.n_cells,
    capacity=10**6,
).loads
print("loads:", loads.tolist(), " largest:", int(loads.max()))

# %%
# The Pareto front
# ----------------
# For every number of cells the front gives the smallest magazine that
# admits a segmentation, the total load and the extra load (tools
# loaded into more than one cell). More cells need smaller magazines
# but duplicate more tools.
front = pareto_front(
    model, on="product", capacity_relation="uses", max_cells=12
)
print(
    front[
        ["n_cells", "min_capacity", "total_load", "extra_load"]
    ].to_string(index=False)
)

# %%
# A parameter study on the magazine
# ---------------------------------
# For a range of magazines the front gives the fewest cells, and the
# dynamic programme then cuts that many cells under the limit, exactly.
# A larger magazine allows fewer, larger cells, which hold more voids,
# so the efficacy falls as the magazine grows.
print("magazine  cells  largest load  efficacy")
for cap in (30, 35, 40, 50, 70):
    k = int(front.loc[front["min_capacity"] <= cap, "n_cells"].min())
    c = segment(
        model, on="product", relation="uses", capacity=cap, n_cells=k
    )
    print(
        f"{cap:8d}  {k:5d}  {int(c.loads.max()):12d}  {c.efficacy:8.3f}"
    )

# %%
# Tool switches of the co-ordered sequence
# ----------------------------------------
# Read the product order as a production sequence. ``tool_switches``
# applies the keep-tool-needed-soonest policy, optimal for a fixed
# sequence, and also reports the breaks: runs of consecutive products
# per tool, minus one.
for cap in (30, 40, 60):
    r = tool_switches(
        model, on="product", relation="uses", capacity=cap
    )
    print(
        f"magazine {cap}: switches {r['switches']}, "
        f"breaks {r['breaks']}, initial load {r['initial']}"
    )

# %%
# Against random sequences
# ------------------------
# Random product sequences need far more switches, because their tool
# columns are broken into many runs.
rng = np.random.default_rng(0)
print("magazine  co-ordered  random (mean of 20)")
for cap in (30, 40, 60):
    cc = tool_switches(
        model, on="product", relation="uses", capacity=cap
    )["switches"]
    rand = []
    for _ in range(20):
        orders = dict(model.orders_)
        orders["product"] = rng.permutation(len(orders["product"]))
        rand.append(
            tool_switches(
                orders, s, on="product", relation="uses", capacity=cap
            )["switches"]
        )
    print(f"{cap:8d}  {cc:10d}  {np.mean(rand):19.1f}")

# %%
# The capacity-bound cells drawn
# ------------------------------
# The co-ordered product--tool table cut into the fewest cells
# that fit a magazine of thirty tools. The vertical stripes are general
# tools used by many families.
k = int(front.loc[front["min_capacity"] <= 30, "n_cells"].min())
cap = segment(
    model, on="product", relation="uses", capacity=30, n_cells=k
)
fig = viz.heatmap(
    model,
    relation="uses",
    cells=cap,
    labels=False,
    colorbar=False,
    highlight_exceptions=False,
    group_cells=True,
)

# %%
# What next
# ---------
# The front tells the planner how many machines a magazine size implies;
# the switches tell the shop floor how good the co-ordered sequence is.
# A local search on the switches themselves, started from the
# co-ordered sequence, is the natural next step, and `Chapter 14 of the book <../../book/14-case-studies.html>`__ develops
# the case with element weights (product volumes).
