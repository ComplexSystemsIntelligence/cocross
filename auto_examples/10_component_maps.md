> A component map draws every variable as its own panel along one common order of the objects, so variables that move together look alike.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html

# Goal-oriented component maps

A component map draws every variable as its own panel along one common order of the objects, so variables that move together look alike. Two orders decide what the reader sees: the order of the objects (rows) and the order of the panels. cocross gives the object order; the panels are placed around a goal variable by the angle-based method of Ipkovich, Heberger and Abonyi (2021): the nearer a variable’s ranking is to the goal’s, the closer its panel sits to the centre. The example builds the map of the synthetic university ranking with the top-10 per cent share as the goal.

Run: python examples/10_component_maps.py [–plot]

In the book

[Chapter 12 of the book](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), *A catalogue of views*, explains the method. Its worked example, [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py), goes through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
from cocross.[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) import [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)
from cocross.metrics import [crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)
from cocross.viz import [component_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html#cocross.viz.component_order), [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.srd.html#cocross.viz.srd)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data and the goal

Sixty universities and nine indicators of the last period; the goal is `PP_top10`, the share of publications among the ten per cent most cited.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)(random_state=0)
[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["performance"][[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["periods"][-1]]
[goal](https://docs.python.org/3/builtins/stdtypes.html#str) = "PP_top10"

```

## The panel order

Without a goal the panels are seriated so that neighbours rank the objects alike. With the goal in the centre, every other panel sits left or right of it, nearer when its SRD to the goal is smaller. The other impact share lands next to the goal, the counts of top papers and the open access share on one side, the collaboration shares and the plain size on the other. The goal costs some smoothness: neighbouring panels disagree a little more than in the free seriation.

```Python
[free](https://docs.python.org/3/builtins/stdtypes.html#dict) = [component_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html#cocross.viz.component_order)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
[aimed](https://docs.python.org/3/builtins/stdtypes.html#dict) = [component_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html#cocross.viz.component_order)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [goal](https://docs.python.org/3/builtins/stdtypes.html#str)=[goal](https://docs.python.org/3/builtins/stdtypes.html#str))
print("no goal :", " | ".join([free](https://docs.python.org/3/builtins/stdtypes.html#dict)["names"][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [free](https://docs.python.org/3/builtins/stdtypes.html#dict)["order"]))
print("goal    :", " | ".join([aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)["names"][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)["order"]))
print(
    f"mean discordance of neighbouring panels: {[free](https://docs.python.org/3/builtins/stdtypes.html#dict)['neighbour_discordance']:.3f} without, "
    f"{[aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)['neighbour_discordance']:.3f} with the goal"
)
print("\nSRD to the goal (0 = same ranking, 1 = reversed):")
for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)["order"]:
    print(f"  {[aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)['names'][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:14s} {[aimed](https://docs.python.org/3/builtins/stdtypes.html#dict)['srd'][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:.2f}")

```

```
no goal : PP_OA | PP_industry | PP_collab | PP_int_collab | P | P_top10 | P_top1 | PP_top1 | PP_top10
goal    : PP_OA | P_top10 | P_top1 | PP_top1 | PP_top10 | PP_int_collab | PP_collab | PP_industry | P
mean discordance of neighbouring panels: 0.282 without, 0.331 with the goal

SRD to the goal (0 = same ranking, 1 = reversed):
  PP_OA          0.62
  P_top10        0.53
  P_top1         0.48
  PP_top1        0.11
  PP_top10       0.00
  PP_int_collab  0.64
  PP_collab      0.65
  PP_industry    0.67
  P              0.69

```

## The object order

Three candidate row orders: sorting by the goal, the plain crossing order, and the crossing order anchored to the goal. The crossing ratio of the performance table says how blocky the panels look; the SRD of the row order to the goal says how well the map still reads top-down as the goal. The table of ranks is dense and has little block structure, so the three orders are almost equally cluttered; the anchored order reads nearly like the goal and keeps the profile blocks of the crossing order.

```Python
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance")
[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[goal](https://docs.python.org/3/builtins/stdtypes.html#str)].to_numpy()
[anchored](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [schema.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
[anchored.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("university", target=-[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), strength=1.0)
[orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "sorted by goal": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), kind="stable"),
    "crossing order": [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_["university"],
    "anchored": [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([anchored](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_["university"],
}
[ind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_["indicator"]
print("\nrow order        crossing ratio  SRD of the rows to the goal")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [orders](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.empty](https://numpy.org/doc/stable/reference/generated/numpy.empty.html#numpy.empty)(len([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
    [pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)] = -[np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
    [d](https://docs.python.org/3/builtins/functions.html#float) = float(min([srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.srd.html#cocross.viz.srd)([pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))[0], [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.srd.html#cocross.viz.srd)(-[pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))[0]))
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):15s}  {[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([rel.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):14.3f}  {[d](https://docs.python.org/3/builtins/functions.html#float):27.2f}")

```

```
row order        crossing ratio  SRD of the rows to the goal
sorted by goal            0.856                         0.00
crossing order            0.848                         0.38
anchored                  0.847                         0.09

```

## Cells on every panel

Cutting the anchored order into four cells and drawing the same cell boundaries on every panel shows the profile of each group of universities across all indicators at once: a high-impact group, a large all-round group, a collaboration-oriented group and a low-impact group.

```Python
[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    {"university": [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["anchored"], "indicator": [ind](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)},
    [schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    on="university",
    relation="performance",
    objective="msr",
    n_cells=4,
)
print("\ncell  size  " + "  ".join(f"{c[:9]:>9s}" for c in [perf.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)))
for [k](https://docs.python.org/3/builtins/functions.html#int) in range([cells.n_cells](https://docs.python.org/3/builtins/functions.html#int)):
    [idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [cells.members](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.members)([k](https://docs.python.org/3/builtins/functions.html#int))
    [vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()[[idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].mean(axis=0)
    print(f"{[k](https://docs.python.org/3/builtins/functions.html#int):4d}  {len([idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):4d}  " + "  ".join(f"{v:9.2f}" for v in [vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.component_maps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html#cocross.viz.component_maps)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [goal](https://docs.python.org/3/builtins/stdtypes.html#str)=[goal](https://docs.python.org/3/builtins/stdtypes.html#str), row_order=[orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["anchored"], [cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)=[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells))
    [fig.savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html#matplotlib.figure.Figure.savefig)([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "10_component_maps.png", dpi=150)
    print("\nSaved 10_component_maps.png")

```

![Component maps around the goal PP_top10, PP_OA, P_top10, P_top1, PP_top1, PP_top10, PP_int_collab, PP_collab, PP_industry, P](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_10_component_maps_001.png)

```
cell  size          P    P_top10     P_top1   PP_top10    PP_top1  PP_collab  PP_int_co  PP_indust      PP_OA
   0    14       0.44       0.58       0.62       0.89       0.88       0.48       0.44       0.41       0.59
   1    18       0.60       0.63       0.64       0.62       0.61       0.53       0.59       0.57       0.42
   2    12       0.36       0.36       0.34       0.39       0.39       0.52       0.57       0.60       0.57
   3    16       0.58       0.43       0.38       0.14       0.16       0.51       0.43       0.45       0.49

Saved 10_component_maps.png

```

**Total running time of the script:** (0 minutes 3.146 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
