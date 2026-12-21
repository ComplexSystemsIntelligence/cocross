> A star schema has one central set linked to several attribute sets, the shape for which the co-ordering algorithm of Chapter 6 of the book was first written.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html

# Co-ordering a star, from the 2016 rule to the defaults

A star schema has one central set linked to several attribute sets, the shape for which the co-ordering algorithm of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) was first written. This example builds a noisy star of eighty objects and three attribute sets, computes one centre update by hand with the building blocks of `cocross.order`, compares the 2016 settings with the defaults of `CoCross`, studies the relation weighting, the start and the number of runs in one table, and reads the fitted model.

In the book

This page is a worked example of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#worked-ch06a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). Every function used below links to its page in the API reference.

## The data

`make_star` plants four blocks that run through the centre and every attribute set and adds twelve per cent noise. The truth holds the planted block of every element, which lets us measure how well an order keeps the blocks together with `block_contiguity` (1 means every block is one unbroken run).

```Python
import time

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), datasets, metrics, order, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(
    80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0
)
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[r.matrix.shape](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.shape.html#scipy.sparse.csr_matrix.shape)}  links {[r.matrix.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz)}")

def contiguity(orders):
    """Mean block contiguity over all sets."""
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        [
            [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(orders[nm], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][nm])
            for nm in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)
        ]
    )

```

```
Schema(sets=[object(80), attr1(40), attr2(30), attr3(30)], relations=[object-attr1[core], object-attr2[core], object-attr3[core]], kind='star')
object-attr1  (80, 40)  links 782
object-attr2  (80, 30)  links 583
object-attr3  (80, 30)  links 587

```

## One centre update by hand

`order.set_pull` returns the numerator and the denominator of the pooled barycentre of every element of a set from the scaled positions of all other sets. Dividing and sorting is the centre update of the star algorithm; `order.barycenter_update` does both in one call. The relation scales of the three weightings show how the package balances tables of different size.

```Python
[o](https://docs.python.org/3/builtins/stdtypes.html#dict) = {nm: [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(st.n) for nm, st in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()}
[x](https://docs.python.org/3/builtins/stdtypes.html#dict) = {nm: v / (len(v) - 1) for nm, v in [o](https://docs.python.org/3/builtins/stdtypes.html#dict).items()}
[num](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [den](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [order.set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html#cocross.order.set_pull)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "object", [x](https://docs.python.org/3/builtins/stdtypes.html#dict))
[b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [num](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) / [den](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
print("first five barycentres:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:5], 3))
[new](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [order.barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html#cocross.order.barycenter_update)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "object", [o](https://docs.python.org/3/builtins/stdtypes.html#dict))
print("same as sorting them:", [np.array_equal](https://numpy.org/doc/stable/reference/generated/numpy.array_equal.html#numpy.array_equal)([new](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))))
for [how](https://docs.python.org/3/builtins/stdtypes.html#str) in ("equal_mass", "inverse_size", "none"):
    [sc](https://docs.python.org/3/builtins/stdtypes.html#list) = [[order.relation_scale](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [how](https://docs.python.org/3/builtins/stdtypes.html#str)) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)]
    print(f"{[how](https://docs.python.org/3/builtins/stdtypes.html#str):13s}", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([sc](https://docs.python.org/3/builtins/stdtypes.html#list), 4))

```

```
first five barycentres: [0.58  0.466 0.42  0.477 0.518]
same as sorting them: True
equal_mass    [0.1535 0.1887 0.1874]
inverse_size  [0.025  0.0333 0.0333]
none          [1. 1. 1.]

```

## The 2016 settings and the defaults

The 2016 algorithm starts from the given orders, weights the attribute tables by one over their size and runs once. The defaults start from the joint spectral order, balance the tables by equal mass and keep the best of eight runs. The summary gives the objective (the sum of the crossing ratios) and one line per relation. Both end below the planted orders: with this much noise the planted orders are not the orders with the fewest crossings.

```Python
[m2016](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(
    [init](https://docs.python.org/3/builtins/stdtypes.html#str)="identity", [n_init](https://docs.python.org/3/builtins/functions.html#int)=1, relation_weighting="inverse_size"
).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[mdef](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print([m2016.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())
print([mdef.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())
[planted](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"])
print("planted orders: objective", round([planted](https://docs.python.org/3/builtins/functions.html#float), 3))
print(
    "contiguity:",
    round(contiguity([m2016.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)), 2),
    round(contiguity([mdef.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)), 2),
)

```

```
CoCross: schema star, objective 1.8280, sweeps 7
  object-attr1                 core          crossings      85686.0  ratio 0.583
  object-attr2                 core          crossings      51446.0  ratio 0.635
  object-attr3                 core          crossings      50201.0  ratio 0.611
CoCross: schema star, objective 1.7530, sweeps 12
  object-attr1                 core          crossings      88593.0  ratio 0.602
  object-attr2                 core          crossings      48602.0  ratio 0.600
  object-attr3                 core          crossings      45292.0  ratio 0.551
planted orders: objective 1.915
contiguity: 0.49 0.37

```

## A parameter study

Twelve settings: three relation weightings, two starts and one or eight runs. The table gives the objective, the number of sweeps of the best run, the time and the mean contiguity of the planted blocks. On the objective the start and the restarts matter more than the weighting, because the attribute tables have similar sizes and densities: one spectral start beats eight random ones. The contiguity column tells a different story. With twelve per cent noise the orders with the fewest crossings are not the planted ones, and fewer crossings do not always mean more contiguous blocks; when whole blocks are the purpose, the cell-preserving co-ordering of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) is the tool.

```Python
print("weighting     init      runs  objective  sweeps  time  contig")
for [how](https://docs.python.org/3/builtins/stdtypes.html#str) in ("equal_mass", "inverse_size", "none"):
    for [init](https://docs.python.org/3/builtins/stdtypes.html#str) in ("random", "spectral"):
        for [n_init](https://docs.python.org/3/builtins/functions.html#int) in (1, 8):
            [t0](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)()
            [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(
                [init](https://docs.python.org/3/builtins/stdtypes.html#str)=[init](https://docs.python.org/3/builtins/stdtypes.html#str),
                [n_init](https://docs.python.org/3/builtins/functions.html#int)=[n_init](https://docs.python.org/3/builtins/functions.html#int),
                relation_weighting=[how](https://docs.python.org/3/builtins/stdtypes.html#str),
                random_state=0,
            ).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
            [dt](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)() - [t0](https://docs.python.org/3/builtins/functions.html#float)
            print(
                f"{[how](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[init](https://docs.python.org/3/builtins/stdtypes.html#str):8s}  {[n_init](https://docs.python.org/3/builtins/functions.html#int):4d}  {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):9.3f}"
                f"  {[m.n_iter_](https://docs.python.org/3/builtins/functions.html#int):6d}  {[dt](https://docs.python.org/3/builtins/functions.html#float):4.2f}  "
                f"{contiguity([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)):6.2f}"
            )

```

```
weighting     init      runs  objective  sweeps  time  contig
equal_mass    random       1      1.813      14  0.07    0.29
equal_mass    random       8      1.775       8  0.40    0.48
equal_mass    spectral     1      1.753      12  0.09    0.37
equal_mass    spectral     8      1.753      12  0.45    0.37
inverse_size  random       1      1.814      11  0.06    0.29
inverse_size  random       8      1.776       9  0.38    0.48
inverse_size  spectral     1      1.752       6  0.05    0.39
inverse_size  spectral     8      1.752       6  0.40    0.39
none          random       1      1.813      12  0.06    0.31
none          random       8      1.774       7  0.37    0.48
none          spectral     1      1.764      10  0.08    0.51
none          spectral     8      1.764      10  0.41    0.51

```

## Barycentre or median

The weighted median of the neighbour positions is less sensitive to a few stray links than the mean. `order.median_update` is the update of one set; `CoCross(method="median")` uses it in every sweep. A single update from the recorded orders differs in most slots, because many elements have barycentres close to each other, yet the complete fits of the two rules end at the same objective on this star.

```Python
[med](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [order.median_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html#cocross.order.median_update)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "object", [o](https://docs.python.org/3/builtins/stdtypes.html#dict))
print(
    "median and mean agree on", int([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)([med](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == [new](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))), "of 80 slots"
)
for [method](https://docs.python.org/3/builtins/stdtypes.html#str) in ("barycenter", "median"):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)=[method](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    print(f"{[method](https://docs.python.org/3/builtins/stdtypes.html#str):10s} objective {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):.3f}")

```

```
median and mean agree on 4 of 80 slots
barycenter objective 1.753
median     objective 1.753

```

## The history of the runs

`history_` holds the objective after every sweep of the best run. The convergence view draws several models together: the spectral start begins where random starts end. Objective after every sweep for the 2016 settings and for runs from a random and from the spectral start on the noisy star.

```Python
[runs](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    [m2016](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([init](https://docs.python.org/3/builtins/stdtypes.html#str)="random", [n_init](https://docs.python.org/3/builtins/functions.html#int)=1, random_state=1).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)),
    [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([init](https://docs.python.org/3/builtins/stdtypes.html#str)="spectral", [n_init](https://docs.python.org/3/builtins/functions.html#int)=1, random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)),
]
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html#cocross.viz.convergence)(
    [runs](https://docs.python.org/3/builtins/stdtypes.html#list),
    names=["2016 settings", "random start", "spectral start"],
    title="",
)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(5.0, 2.4)

```

![ch06a star](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch06a_star_001.png)

## The co-ordered star

The mosaic view draws the three tables with the shared object order on the rows. The four planted blocks appear along a staircase in every table; the noise is scattered around them. The noisy star co-ordered with the default settings.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([mdef](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="", figsize=(5.0, 3.2))

```

![ch06a star](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch06a_star_002.png)

## What to do next

The groups can be cut from the orders with `cells.segment` ([Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html)); a table that should only follow the others can be made a context or supplementary table ([Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html)); and the relation weighting is discussed in [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). For a star whose blocks must stay whole, follow the fit with `cells.cohesive_order`, as the third example of this chapter does for a design structure matrix.

**Total running time of the script:** (0 minutes 4.452 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
