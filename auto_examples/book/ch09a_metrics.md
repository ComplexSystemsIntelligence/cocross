> Chapter 9 of the book defines the cell measures and cuts orders into cells. This example takes a cell formation instance with known cells, scores the planted cells with every measure, gives the links values and compares the…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html

# Cell measures and objectives, weighted and binarised

[Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) defines the cell measures and cuts orders into cells. This example takes a cell formation instance with known cells, scores the planted cells with every measure, gives the links values and compares the weighted and the binarised measures, studies how the measures react to voids and exceptional elements, and finally cuts the co-ordered table with the four objectives of the segmentation.

In the book

This page is a worked example of [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), *From orders to cells*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#worked-ch09a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py). Every function used below links to its page in the API reference.

## The data

Twenty machines and forty parts in four planted cells, with a fifth of the cell entries emptied (voids) and a few entries outside the cells (exceptional elements). The generator returns the planted cell label of every machine and part, so the measures can be computed for the true cells before any ordering.

```Python
import numpy as np
from sklearn.metrics import [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), viz
from cocross.cells import [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics), [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(
    20, 40, 4, voids=0.2, exceptional=0.04, random_state=1
)
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray()
[rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["machine"], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["part"]
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print(
    f"links {int([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum())}, planted efficacy "
    f"{[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['grouping_efficacy']:.3f}"
)

```

```
Schema(sets=[machine(20), part(40)], relations=[routing[core]], kind='pair')
links 170, planted efficacy 0.652

```

## Every measure for the planted cells

`cell_metrics` takes the matrix and the cell label of every row and column. On a binary table the weighted and the unweighted versions agree; the grouping efficiency is much higher than the efficacy, because most entries outside the cells are zeros.

```Python
[m](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
for [key](https://docs.python.org/3/builtins/stdtypes.html#str) in (
    "exceptional",
    "voids",
    "density",
    "grouping_efficiency",
    "grouping_efficacy",
    "modularity",
    "msr",
    "bond_energy",
):
    print(f"{[key](https://docs.python.org/3/builtins/stdtypes.html#str):20s} {[m](https://docs.python.org/3/builtins/stdtypes.html#dict)[[key](https://docs.python.org/3/builtins/stdtypes.html#str)]:8.3f}")
print(
    [m](https://docs.python.org/3/builtins/stdtypes.html#dict)["cells"][
        ["cell", "n_rows", "n_cols", "links", "voids", "density"]
    ]
)

```

```
exceptional            24.000
voids                  54.000
density                 0.730
grouping_efficiency     0.845
grouping_efficacy       0.652
modularity              0.608
msr                     0.152
bond_energy           187.000
   cell  n_rows  n_cols  links  voids  density
0     0       5      10     38     12     0.76
1     1       5      10     35     15     0.70
2     2       5      10     37     13     0.74
3     3       5      10     36     14     0.72

```

## Giving the links values

A weighted version of the same table: links inside the cells get values from three to six (routine use), links outside get one (occasional use). The pattern is the same, so the counts of exceptional elements and voids do not change, but the weighted efficacy rises, because the exceptional links are light. Making the exceptional links heavy instead lowers it below the binary value.

```Python
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
[inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None] == [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[None, :]
[Wv](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rng.integers](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html#numpy.random.Generator.integers)(3, 7, [W.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)), 1) * [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[heavy](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [Wv](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 6 * [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("table        GE     wGE    Q      wQ")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in (
    ("binary", [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    ("light exc.", [Wv](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    ("heavy exc.", [heavy](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
):
    [u](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), weighted=False)
    [w](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), weighted=True)
    print(
        f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):11s} {[u](https://docs.python.org/3/builtins/stdtypes.html#dict)['grouping_efficacy']:.3f}  "
        f"{[w](https://docs.python.org/3/builtins/stdtypes.html#dict)['weighted_grouping_efficacy']:.3f}  "
        f"{[u](https://docs.python.org/3/builtins/stdtypes.html#dict)['modularity']:.3f}  {[w](https://docs.python.org/3/builtins/stdtypes.html#dict)['modularity']:.3f}"
    )

```

```
table        GE     wGE    Q      wQ
binary      0.652  0.652  0.608  0.608
light exc.  0.652  0.733  0.608  0.714
heavy exc.  0.652  0.625  0.608  0.571

```

## How the measures react to voids

The same generator with a growing share of voids and the planted cells kept. Efficacy falls fastest, efficiency slowly; modularity falls least, because voids also lower the margins.

```Python
print("voids  efficiency  efficacy  modularity")
for [v](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
    [sv](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [tv](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(
        20, 40, 4, voids=[v](https://docs.python.org/3/builtins/functions.html#float), exceptional=0.04, random_state=1
    )
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)(
        [sv.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray(),
        [tv](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["machine"],
        [tv](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["part"],
    )
    print(
        f"{[v](https://docs.python.org/3/builtins/functions.html#float):5.1f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['grouping_efficiency']:10.3f}"
        f"  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['grouping_efficacy']:8.3f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['modularity']:10.3f}"
    )

```

```
voids  efficiency  efficacy  modularity
  0.0       0.980     0.893       0.643
  0.1       0.920     0.786       0.629
  0.2       0.845     0.652       0.608
  0.3       0.797     0.567       0.591
  0.4       0.755     0.491       0.571
  0.5       0.720     0.429       0.550

```

## How the measures react to exceptional elements

Now the voids are fixed and the exceptional share grows. Density does not see exceptional elements at all; efficacy and modularity do.

```Python
print("exceptional  density  efficacy  modularity")
for [e](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.03, 0.06, 0.09, 0.12):
    [se](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [te](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(
        20, 40, 4, voids=0.2, exceptional=[e](https://docs.python.org/3/builtins/functions.html#float), random_state=1
    )
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)(
        [se.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray(),
        [te](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["machine"],
        [te](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["part"],
    )
    print(
        f"{[e](https://docs.python.org/3/builtins/functions.html#float):11.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['density']:7.3f}  "
        f"{[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['grouping_efficacy']:8.3f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['modularity']:10.3f}"
    )

```

```
exceptional  density  efficacy  modularity
       0.00    0.730     0.730       0.750
       0.03    0.730     0.673       0.646
       0.06    0.730     0.632       0.574
       0.09    0.730     0.573       0.476
       0.12    0.730     0.537       0.420

```

## Co-ordering and cutting with four objectives

The table is co-ordered and the machine order is cut with every objective. The adjusted Rand index compares the machine cells with the planted ones. On this clean instance all four objectives recover the four planted cells exactly; the chapter shows a noisier instance where they disagree about the number of cells.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("objective   cells  efficacy  exc  voids  ARI")
for [obj](https://docs.python.org/3/builtins/stdtypes.html#str) in ("efficacy", "density", "modularity", "msr"):
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine", objective=[obj](https://docs.python.org/3/builtins/stdtypes.html#str))
    [ari](https://docs.python.org/3/builtins/functions.html#float) = [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)([rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"])
    print(
        f"{[obj](https://docs.python.org/3/builtins/stdtypes.html#str):10s}  {[c.n_cells](https://docs.python.org/3/builtins/functions.html#int):5d}  {[c.efficacy](https://docs.python.org/3/builtins/functions.html#float):8.3f}"
        f"  {len([c.exceptional](https://docs.python.org/3/builtins/stdtypes.html#dict)['routing']):3d}"
        f"  {[c.voids](https://docs.python.org/3/builtins/stdtypes.html#dict)['routing']:5d}  {[ari](https://docs.python.org/3/builtins/functions.html#float):4.2f}"
    )

```

```
objective   cells  efficacy  exc  voids  ARI
efficacy        4     0.652   24     54  1.00
density         4     0.652   24     54  1.00
modularity      4     0.652   24     54  1.00
msr             4     0.652   24     54  1.00

```

## The weighted table cut by the binarised and the weighted score

On the weighted table the efficacy objective uses binarised links and the density objective the values. The binarised score keeps the four planted cells; the weighted score cuts one more, because the random values make part of one cell lighter than the rest, and a light part of a cell is cheap to cut off when links are measured by weight.

```Python
[sw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
[sw.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("machine", labels=[s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"].labels)
[sw.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("part", labels=[s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"].labels)
[sw.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "part", [Wv](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [name](https://docs.python.org/3/builtins/stdtypes.html#str)="routing")
[mw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([sw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [obj](https://docs.python.org/3/builtins/stdtypes.html#str) in ("efficacy", "density"):
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([mw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine", objective=[obj](https://docs.python.org/3/builtins/stdtypes.html#str))
    [ari](https://docs.python.org/3/builtins/functions.html#float) = [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)([rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"])
    print(f"{[obj](https://docs.python.org/3/builtins/stdtypes.html#str):8s} cells {[c.n_cells](https://docs.python.org/3/builtins/functions.html#int)}, ARI {[ari](https://docs.python.org/3/builtins/functions.html#float):.2f}")

```

```
efficacy cells 4, ARI 1.00
density  cells 5, ARI 0.93

```

## Fixing the number of cells

The curve of the best score for every number of cells shows a clear maximum at four cells. Fixing `n_cells` gives the best cut for any other number; the Rand index shows what a wrong choice costs.

```Python
[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine", objective="efficacy", max_cells=8)
print([c.curve.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(3).to_string(index=False))
print("cells  efficacy  ARI")
for [k](https://docs.python.org/3/builtins/functions.html#int) in (2, 3, 4, 5, 6):
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine", n_cells=[k](https://docs.python.org/3/builtins/functions.html#int))
    [ari](https://docs.python.org/3/builtins/functions.html#float) = [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)([rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"])
    print(f"{[k](https://docs.python.org/3/builtins/functions.html#int):5d}  {[c.efficacy](https://docs.python.org/3/builtins/functions.html#float):8.3f}  {[ari](https://docs.python.org/3/builtins/functions.html#float):4.2f}")

```

```
 n_cells  score
       1  0.212
       2  0.377
       3  0.478
       4  0.652
       5  0.648
       6  0.636
       7  0.619
       8  0.602
cells  efficacy  ARI
    2     0.377  0.46
    3     0.478  0.68
    4     0.652  1.00
    5     0.648  0.93
    6     0.636  0.86

```

## The cells drawn

The cell formation instance in its co-ordered orders, cut by the efficacy objective. Frames are cells, outlined entries exceptional links, empty places inside the frames voids. The columns are drawn grouped by cell, so that every cell reads as one block.

```Python
[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine", objective="efficacy")
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells=[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), labels=False, colorbar=False, group_cells=True
)

```

![routing: 1,675 crossings, ratio 0.25](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch09a_metrics_001.png)

## What next

Before cutting, decide what the link values mean: if any use forces a machine and a part into the same cell, cut by the binarised efficacy; if light links may cross cells, cut by the weighted density. Then read the curve over the number of cells and fix `n_cells` or `min_size` when its top is flat.

**Total running time of the script:** (0 minutes 0.467 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
