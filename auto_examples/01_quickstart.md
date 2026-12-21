> Objects described by three attribute tables form a star schema. CoCross orders the objects and the elements of every attribute set at once, so that the three tables show their blocks side by side.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html

# Quickstart: one order per set, blocks in every table

Objects described by three attribute tables form a star schema. CoCross orders the objects and the elements of every attribute set at once, so that the three tables show their blocks side by side. The example compares the crossings before and after, the two update rules and the effect of the starting orders.

Run: python examples/01_quickstart.py [–plot]

In the book

[Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, explains the method. Its worked examples, [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)
from cocross.metrics import [relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings), [total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data

Sixty objects and three attribute sets of 30, 20 and 25 elements. Every set is cut into four hidden blocks; inside a block a link appears with probability 0.6, outside with probability 0.05. The elements are presented in a random order, which is what the method has to undo.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(60, (30, 20, 25), n_blocks=4, random_state=0)
print([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[identity](https://docs.python.org/3/builtins/stdtypes.html#dict) = {[name](https://docs.python.org/3/builtins/stdtypes.html#str): [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(es.n) for [name](https://docs.python.org/3/builtins/stdtypes.html#str), es in [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()}

```

```
Schema(sets=[object(60), attr1(30), attr2(20), attr3(25)], relations=[object-attr1[core], object-attr2[core], object-attr3[core]], kind='star')

```

## Fit

One call orders all four sets. The crossing ratio of a relation is its number of crossings over the number expected under random orders: 1 means no structure was found, values near 0 mean clean blocks.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("\nrelation        crossings before  after    ratio before  after")
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [schema.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):14s}  {[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [identity](https://docs.python.org/3/builtins/stdtypes.html#dict)):16.0f}  {[model.crossings_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)]:6.0f}"
        f"    {[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [identity](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=True):12.3f}  {[model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)]:.3f}"
    )
print(
    f"objective: {[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [identity](https://docs.python.org/3/builtins/stdtypes.html#dict)):.3f} at the input orders, {[model.objective_](https://docs.python.org/3/builtins/functions.html#float):.3f} fitted"
)

```

```
relation        crossings before  after    ratio before  after
object-attr1               31942   11939           1.015  0.379
object-attr2               12855    4641           0.955  0.345
object-attr3               18178    6994           0.997  0.384
objective: 2.968 at the input orders, 1.108 fitted

```

## Did it find the planted blocks?

The block contiguity is (k - 1) divided by the number of label changes along the order: 1 when every hidden block is one run of the order.

```Python
print("\nset      contiguity  first ten elements of the order")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str) in [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict):
    [first](https://docs.python.org/3/builtins/stdtypes.html#str) = ", ".join([model.labels](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.labels)([name](https://docs.python.org/3/builtins/stdtypes.html#str))[:10])
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):7s}  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels'][[name](https://docs.python.org/3/builtins/stdtypes.html#str)]):10.2f}  {[first](https://docs.python.org/3/builtins/stdtypes.html#str)}")

```

```
set      contiguity  first ten elements of the order
object         1.00  object_51, object_53, object_40, object_11, object_45, object_7, object_3, object_16, object_22, object_46
attr1          1.00  attr1_23, attr1_7, attr1_1, attr1_0, attr1_28, attr1_10, attr1_3, attr1_27, attr1_12, attr1_29
attr2          1.00  attr2_15, attr2_4, attr2_8, attr2_13, attr2_10, attr2_1, attr2_11, attr2_5, attr2_14, attr2_17
attr3          0.60  attr3_9, attr3_12, attr3_10, attr3_11, attr3_24, attr3_4, attr3_19, attr3_6, attr3_14, attr3_1

```

## Update rule and starting orders

The barycentre rule moves every element to the mean position of its neighbours, the median rule to their median. Spectral starts begin from the leading singular vectors. On this clean star every setting ends within a few per cent of the best objective; several restarts are cheap insurance on harder data.

```Python
print("\nmethod       init      n_init  objective  sweeps")
for [method](https://docs.python.org/3/builtins/stdtypes.html#str) in ("barycenter", "median"):
    for [init](https://docs.python.org/3/builtins/stdtypes.html#str), [n_init](https://docs.python.org/3/builtins/functions.html#int) in (("spectral", 1), ("random", 1), ("random", 8)):
        [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)=[method](https://docs.python.org/3/builtins/stdtypes.html#str), [init](https://docs.python.org/3/builtins/stdtypes.html#str)=[init](https://docs.python.org/3/builtins/stdtypes.html#str), [n_init](https://docs.python.org/3/builtins/functions.html#int)=[n_init](https://docs.python.org/3/builtins/functions.html#int), random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        print(f"{[method](https://docs.python.org/3/builtins/stdtypes.html#str):11s}  {[init](https://docs.python.org/3/builtins/stdtypes.html#str):8s}  {[n_init](https://docs.python.org/3/builtins/functions.html#int):6d}  {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):9.3f}  {[m.n_iter_](https://docs.python.org/3/builtins/functions.html#int):6d}")

print("\n" + [model.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html#cocross.viz.before_after)([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "01_before_after.png", dpi=150)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "01_mosaic.png", dpi=150)
    print("\nSaved 01_before_after.png and 01_mosaic.png")

```

- ![Relation object-attr1: before and after co-ordering, Input order: 31,942 crossings, ratio 1.02, Co-ordered: 11,939 crossings, ratio 0.38](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_01_quickstart_001.png)- ![3 relations among 4 sets in their co-ordered orders](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_01_quickstart_002.png)```
method       init      n_init  objective  sweeps
barycenter   spectral       1      1.126       5
barycenter   random         1      1.122       8
barycenter   random         8      1.108       6
median       spectral       1      1.129       5
median       random         1      1.114       7
median       random         8      1.114       7

CoCross: schema star, objective 1.1080, sweeps 7
  object-attr1                 core          crossings      11939.0  ratio 0.379
  object-attr2                 core          crossings       4641.0  ratio 0.345
  object-attr3                 core          crossings       6994.0  ratio 0.384

Saved 01_before_after.png and 01_mosaic.png

```**Total running time of the script:** (0 minutes 1.949 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
