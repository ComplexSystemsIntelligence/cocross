> After ordering, most links sit inside blocks; the few that cross many others are the exceptions: an exceptional part in cell formation, a mislabelled record, an element that belongs nowhere.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html

# Anomalies and tests: which links do not fit, is there structure at all

After ordering, most links sit inside blocks; the few that cross many others are the exceptions: an exceptional part in cell formation, a mislabelled record, an element that belongs nowhere. The crossing contribution of a link is how much the crossings would drop without it, compared with its expectation under random orders. The example scores the links of a cell formation instance with planted exceptional entries, the elements of a table with planted rogue rows, and finally asks whether an ordered picture shows more structure than ordered noise would.

Run: python examples/11_anomalies.py [–plot]

In the book

[Chapter 13 of the book](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), *Anomalies and statistical tests*, explains the method. Its worked example, [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py), goes through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.anomaly import [element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores), [link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores), [structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test)
from cocross.datasets import [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation), [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## Exceptional links

Twenty machines and forty parts in four cells; a part visits a machine of another cell with probability 0.04. After the fit every link gets a crossing ratio; the planted exceptional links should be at the top. The first five links are all planted ones and eight of the fifteen are found early. The others cross few links, typically because they join cells that are neighbours in the order, and look like ordinary links: crossing scores find the far-reaching exceptions, not every one.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(20, 40, 4, voids=0.15, exceptional=0.04, random_state=0)
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[scores](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores)([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
[planted](https://docs.python.org/3/builtins/stdtypes.html#set) = set([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["exceptional"])
[hit](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([([r.source](https://docs.python.org/3/builtins/stdtypes.html#str), [r.target](https://docs.python.org/3/builtins/stdtypes.html#str)) in [planted](https://docs.python.org/3/builtins/stdtypes.html#set) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [scores.itertuples](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.itertuples.html#pandas.DataFrame.itertuples)()])
print(f"{len([planted](https://docs.python.org/3/builtins/stdtypes.html#set))} exceptional links among {len([scores](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))}")
print("top k  planted among the top k  precision")
for [k](https://docs.python.org/3/builtins/functions.html#int) in (5, 10, len([planted](https://docs.python.org/3/builtins/stdtypes.html#set)), 30):
    print(f"{[k](https://docs.python.org/3/builtins/functions.html#int):5d}  {[hit](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:[k](https://docs.python.org/3/builtins/functions.html#int)].sum():23d}  {[hit](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:[k](https://docs.python.org/3/builtins/functions.html#int)].mean():9.2f}")
print("\nthe five most crossing links:")
print(
    [scores.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(5)[["source_label", "target_label", "crossings", "expected", "ratio"]]
    .round(2)
    .to_string(index=False)
)

```

```
15 exceptional links among 192
top k  planted among the top k  precision
    5                        5       1.00
   10                        8       0.80
   15                        8       0.53
   30                        8       0.27

the five most crossing links:
source_label target_label  crossings  expected  ratio
          M8           P9       96.0      88.0   1.09
         M18          P13       58.0      87.5   0.66
          M8           P2       54.0      88.0   0.61
          M4          P25       54.0      89.5   0.60
         M16          P24       49.0      89.0   0.55

```

## Rogue elements

Five objects of a star get random links that ignore the blocks. Their crossing load (the sum over their links, against its expectation) puts four of them at the top of the element ranking; the fifth stays among the ordinary elements.

```Python
[star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [st](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(60, (30, 25), n_blocks=4, random_state=1)
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1)
[rogue](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.choice](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.choice.html#numpy.random.Generator.choice)(60, size=5, replace=False)
[noisy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [es](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html#cocross.schema.EntitySet) in [star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema).sets.items():
    [noisy.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)([name](https://docs.python.org/3/builtins/stdtypes.html#str), [es.labels](https://docs.python.org/3/builtins/stdtypes.html#list))
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [star.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    [m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [r.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()
    [m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[rogue](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)] = ([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)((5, [m.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1])) < 0.25).astype(float)
    [noisy.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)([r.source](https://docs.python.org/3/builtins/stdtypes.html#str), [r.target](https://docs.python.org/3/builtins/stdtypes.html#str), [m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [name](https://docs.python.org/3/builtins/stdtypes.html#str)=[r.name](https://docs.python.org/3/builtins/stdtypes.html#str))
[fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([noisy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[el](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores)([noisy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "object")
[top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [el.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(8)
print("\nelement     ratio  rogue")
for row in [top.itertuples](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.itertuples.html#pandas.DataFrame.itertuples)():
    print(f"{[row.label](https://docs.python.org/3/builtins/stdtypes.html#str):10s}  {[row.ratio](https://docs.python.org/3/builtins/functions.html#float):5.2f}  {'yes' if [row.element](https://docs.python.org/3/builtins/functions.html#int) in [rogue](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) else ''}")

```

```
element     ratio  rogue
object_43    0.59  yes
object_2     0.59  yes
object_56    0.59  yes
object_29    0.55  yes
object_46    0.54
object_38    0.51
object_15    0.49
object_58    0.49

```

## Is there structure at all?

An optimised order always looks better than a random one, even on noise. The permutation test shuffles the entries of every row, orders the shuffled matrix the same way and compares its crossing ratio with the observed one. The table runs the test on tables with less and less structure; the last one has none. With 39 shuffles the smallest possible p-value is 0.025, reached by the clear blocks. The weaker structures are not told apart from noise: an effect near 1 means that ordering noise gives a picture just as tidy.

```Python
print("\ndensity in / out  observed ratio  null mean  effect  p-value")
for [p_in](https://docs.python.org/3/builtins/functions.html#float), [p_out](https://docs.python.org/3/builtins/functions.html#float) in ((0.6, 0.05), (0.3, 0.1), (0.2, 0.15), (0.15, 0.15)):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(40, (30,), n_blocks=3, density=[p_in](https://docs.python.org/3/builtins/functions.html#float), noise=[p_out](https://docs.python.org/3/builtins/functions.html#float), random_state=2)
    [test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest) = [structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test)([s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0], n_perm=39, random_state=0)
    print(
        f"{[p_in](https://docs.python.org/3/builtins/functions.html#float):7.2f} / {[p_out](https://docs.python.org/3/builtins/functions.html#float):4.2f}  {[test.statistic](https://docs.python.org/3/builtins/functions.html#float):14.3f}  {[test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest).null.mean():9.3f}  {[test.effect](https://docs.python.org/3/builtins/functions.html#float):6.2f}  {[test.p_value](https://docs.python.org/3/builtins/functions.html#float):7.3f}"
    )

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="cell formation with exceptional links").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "11_cells.png", dpi=150)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="star with five rogue objects").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "11_rogue.png", dpi=150)
    print("\nSaved 11_cells.png and 11_rogue.png")

```

- ![cell formation with exceptional links](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_11_anomalies_001.png)- ![star with five rogue objects](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_11_anomalies_002.png)```
density in / out  observed ratio  null mean  effect  p-value
   0.60 / 0.05           0.327      0.583    0.56    0.025
   0.30 / 0.10           0.452      0.474    0.95    0.175
   0.20 / 0.15           0.510      0.486    1.05    0.925
   0.15 / 0.15           0.444      0.446    1.00    0.475

Saved 11_cells.png and 11_rogue.png

```**Total running time of the script:** (0 minutes 8.397 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
