> A flexible manufacturing system makes sixty products with 120 cutting tools on six machines, each with a tool magazine of 40 pockets.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html

# Cells under a capacity limit: assigning tools to machines

A flexible manufacturing system makes sixty products with 120 cutting tools on six machines, each with a tool magazine of 40 pockets. Products that run on the same machine must find all their tools in its magazine, so the question is how to group the products into cells whose tool needs fit the magazine while few tools have to be duplicated. Ordering the product x tool table brings the product families together; cutting the order into cells by dynamic programming then respects the capacity exactly. The data follow the tool assignment setting of Daranyi et al. (2023).

Run: python examples/07_cells_and_capacity.py [–plot]

In the book

[Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), *From orders to cells*, explains the method. Its worked examples, [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
from cocross.anomaly import [element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores)
from cocross.cells import [pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front), [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)
from cocross.metrics import [crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data

Products come in families that share a tool kit; ten common tools are used by many products and some special tools by one or two. The tool x machine table says which tools fit which spindle; it is a context relation.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)(random_state=0)
[uses](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("uses").matrix.toarray()
[kind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["tool_kind"]
print([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print(
    f"tools: {([kind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == 'kit').sum()} kit, {([kind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == 'special').sum()} special, {([kind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == 'common').sum()} common"
)
print(f"product families: {[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['n_blocks']}, distinct tools per family: {[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['family_tools']}")
print(
    f"magazine: {[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['magazine']} pockets; all products together need {int(([uses](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(axis=0) > 0).sum())} tools"
)

```

```
Schema(sets=[product(60), tool(120), machine(6)], relations=[uses[core], fits[context]], kind='star')
tools: 96 kit, 14 special, 10 common
product families: 8, distinct tools per family: [22, 27, 27, 27, 25, 29, 27, 25]
magazine: 40 pockets; all products together need 120 tools

```

## Ordering

The table compares the update rules with and without the machine table. The family contiguity measures how well the families were recovered (1 when every family is one run of products). The median rule comes much closer to the families than the barycentre rule, which is pulled off by the common tools: they sit near the middle of every product’s barycentre.

```Python
print("\nmethod      machine table   family contiguity  uses ratio")
[models](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [method](https://docs.python.org/3/builtins/stdtypes.html#str) in ("barycenter", "median"):
    for [role](https://docs.python.org/3/builtins/stdtypes.html#str) in ("context", "supplementary"):
        [schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("fits").role = [role](https://docs.python.org/3/builtins/stdtypes.html#str)
        [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)=[method](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [models](https://docs.python.org/3/builtins/stdtypes.html#dict)[[method](https://docs.python.org/3/builtins/stdtypes.html#str), [role](https://docs.python.org/3/builtins/stdtypes.html#str)] = [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
        print(
            f"{[method](https://docs.python.org/3/builtins/stdtypes.html#str):10s}  {[role](https://docs.python.org/3/builtins/stdtypes.html#str):13s}  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['product'], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['product']):18.2f}"
            f"  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:10.3f}"
        )
[schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("fits").role = "context"
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [models](https://docs.python.org/3/builtins/stdtypes.html#dict)["median", "context"]
[volumes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"].weights

```

```
method      machine table   family contiguity  uses ratio
barycenter  context                      0.44       0.350
barycenter  supplementary                0.50       0.349
median      context                      0.70       0.350
median      supplementary                0.78       0.346

```

## Product volumes

The annual volumes are element weights of the products. By default (`element_weights=True`) a link to a heavy product pulls its tool harder, so the order serves the high-volume products first. The table fits with and without the volumes and reports the plain crossing ratio of the usage table, its ratio with every link weighted by the volume of its product, the ratio of the ten largest products and of the others, and the family contiguity. With the volumes the ten largest products get a cleaner neighbourhood and the volume-weighted ratio falls; the plain ratio of the table, the ratio of the other products and the family contiguity get worse. Weighting by volume is a business choice that favours the products that matter most, not a free improvement.

```Python
[top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(60, bool)
[top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[volumes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))[:10]] = True
print("\nvolumes  plain ratio  volume-weighted  ten largest  others  family contiguity")
for [ew](https://docs.python.org/3/builtins/functions.html#bool) in (False, True):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)="median", element_weights=[ew](https://docs.python.org/3/builtins/functions.html#bool), random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [po](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [to](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"], [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["tool"]
    [es](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores)([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "product", relation="uses").set_index("element")
    [big](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [es.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)([top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))]
    [rest](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [es.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(~[top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))]
    print(
        f"{'used' if [ew](https://docs.python.org/3/builtins/functions.html#bool) else 'ignored':7s}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:11.3f}"
        f"  {[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)('uses').matrix, [po](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [to](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), row_weights=[volumes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):15.3f}"
        f"  {[big](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['crossings'].sum() / [big](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['expected'].sum():11.3f}"
        f"  {[rest](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['crossings'].sum() / [rest](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['expected'].sum():6.3f}"
        f"  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([po](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['product']):17.2f}"
    )

```

```
volumes  plain ratio  volume-weighted  ten largest  others  family contiguity
ignored        0.328            0.347        0.349   0.325               0.78
used           0.350            0.335        0.339   0.352               0.70

```

## Cells without and with the magazine limit

`segment` cuts the product order into contiguous cells. Without a limit the grouping efficacy picks the number of cells; with `capacity=40` every cell may need at most 40 distinct tools, and the dynamic programme returns the best cells that obey the limit. Here the efficacy already prefers cells of about one family each, which fit the magazine, so the limit does not bind; two small products get a cell of their own.

```Python
[free](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses")
[capped](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses", capacity=[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["magazine"])
print(f"\nno limit: {[free.n_cells](https://docs.python.org/3/builtins/functions.html#int)} cells, efficacy {[free.efficacy](https://docs.python.org/3/builtins/functions.html#float):.3f}")
print(f"limit 40: {[capped.n_cells](https://docs.python.org/3/builtins/functions.html#int)} cells, efficacy {[capped.efficacy](https://docs.python.org/3/builtins/functions.html#float):.3f}")
print("\ncell  products  tools  annual volume")
for [k](https://docs.python.org/3/builtins/functions.html#int) in range([capped.n_cells](https://docs.python.org/3/builtins/functions.html#int)):
    [members](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [capped.members](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.members)([k](https://docs.python.org/3/builtins/functions.html#int))
    print(
        f"{[k](https://docs.python.org/3/builtins/functions.html#int):4d}  {len([members](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):8d}  {int(([uses](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[members](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].sum(axis=0) > 0).sum()):5d}  {[volumes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[members](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].sum():13.0f}"
    )

```

```
no limit: 9 cells, efficacy 0.492
limit 40: 9 cells, efficacy 0.492

cell  products  tools  annual volume
   0         8     27          10780
   1         7     27           9940
   2         7     25           9090
   3         9     31          19830
   4         8     22          19010
   5         2     24            780
   6         6     26           5540
   7         7     29          14170
   8         6     23          11110

```

## How many cells?

More cells need smaller magazines but load more duplicate tools. The Pareto front lists, for every number of cells, the smallest magazine that works and the extra load (duplicates) under the limit of 40. Six cells are the fewest that fit 40 pockets; every further cell saves magazine space and costs six to ten more duplicated tools.

```Python
[front](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", capacity_relation="uses", capacity=[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["magazine"], max_cells=12)
print("\ncells  smallest magazine  extra load  Pareto")
for [_](https://docs.python.org/3/builtins/functions.html#int), [row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) in [front.iterrows](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iterrows.html#pandas.DataFrame.iterrows)():
    [extra](https://docs.python.org/3/builtins/stdtypes.html#str) = "-" if [np.isnan](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)["extra_load"]) else f"{[row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)['extra_load']:.0f}"
    print(
        f"{[row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)['n_cells']:5.0f}  {[row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)['min_capacity']:17.0f}  {[extra](https://docs.python.org/3/builtins/stdtypes.html#str):>10s}  {'yes' if [row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)['pareto'] else ''}"
    )

```

```
cells  smallest magazine  extra load  Pareto
    1                120           -
    2                 69           -
    3                 55           -
    4                 49           -
    5                 42           -
    6                 40          74  yes
    7                 38          80  yes
    8                 35          90  yes
    9                 29          97  yes
   10                 27         107  yes
   11                 27         117
   12                 26         127  yes

```

## Tool switches

If the product order is also the production sequence, a tool is loaded once for every run of consecutive products that need it. Ordering the table makes the columns closer to consecutive ones, which is what minimises the tool switches of a single machine (Tang and Denardo, 1988). The found order needs about as few loadings as the planted family order and little more than half as many as the input order.

```Python
def loads(order: [np.ndarray](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) -> int:
    col = [uses](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[order] > 0
    starts = col[0].astype(int) + (col[1:] & ~col[:-1]).sum(axis=0)
    return int(starts.sum())

print("\nproduct sequence   tool loadings")
print(f"input order        {loads([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(60)):13d}")
print(f"planted families   {loads([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['orders']['product']):13d}")
print(f"found order        {loads([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['product']):13d}")
print(f"lower bound        {int(([uses](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(axis=0) > 0).sum()):13d}  (every tool loaded once)")

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells=[capped](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "07_cells.png", dpi=150)
    [viz.chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html#cocross.viz.chain)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), path=["product", "tool", "machine"]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "07_chain.png", dpi=150)
    print("\nSaved 07_cells.png and 07_chain.png")

```

- ![2 relations among 3 sets in their co-ordered orders](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_07_cells_and_capacity_001.png)- ![Staircase along product → tool → machine, uses   ratio 0.35, fits   ratio 0.82](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_07_cells_and_capacity_002.png)```
product sequence   tool loadings
input order                  673
planted families             378
found order                  385
lower bound                  120  (every tool loaded once)

Saved 07_cells.png and 07_chain.png

```**Total running time of the script:** (0 minutes 1.737 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
