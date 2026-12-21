> The benchmark reports of the package answer general questions on generated data. Before trusting co-ordering on a new kind of data it is worth running a small benchmark that looks like that data: the same schema shape, similar…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html

# A benchmark of your own

The benchmark reports of the package answer general questions on generated data. Before trusting co-ordering on a new kind of data it is worth running a small benchmark that looks like that data: the same schema shape, similar sizes and a plausible amount of noise. This example builds such a benchmark for chains of four sets, applies the three yardsticks of the chapter (chance, the planted truth and the blocks), compares four settings of the estimator, repairs the blocks with the cell-preserving order, studies the number of restarts, and ends with the settings to use.

In the book

This page is a worked example of [Chapter 15 of the book](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html), *Evaluation, limits and software design*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#worked-ch15a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). Every function used below links to its page in the API reference.

## Instances that look like the data

Suppose the real data are a chain of four sets with a few dozen elements each and an unknown, moderate amount of noise. `datasets.make_chain` plants four aligned blocks in such a chain; three noise levels and three seeds give nine instances, each with its planted orders and block labels.

```Python
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), anomaly, cells, datasets, metrics, seriate

[instances](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [noise](https://docs.python.org/3/builtins/functions.html#float) in (0.02, 0.05, 0.10):
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(3):
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html#cocross.datasets.make_chain)(
            (40, 50, 30, 40), [noise](https://docs.python.org/3/builtins/functions.html#float)=[noise](https://docs.python.org/3/builtins/functions.html#float), random_state=[seed](https://docs.python.org/3/builtins/functions.html#int)
        )
        [instances](https://docs.python.org/3/builtins/stdtypes.html#list).append(([noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)))
[s0](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [instances](https://docs.python.org/3/builtins/stdtypes.html#list)[0][2]
print([s0](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print(
    "links per instance:",
    [
        sum(r.matrix.nnz for r in inst[2].relations)
        for inst in [instances](https://docs.python.org/3/builtins/stdtypes.html#list)
    ],
)

```

```
Schema(sets=[A(40), B(50), C(30), D(40)], relations=[A-B[core], B-C[core], C-D[core]], kind='chain')
links per instance: [794, 778, 756, 894, 898, 836, 1076, 1070, 1013]

```

## The first yardstick: chance

A crossing ratio means something only against random tables of the same size and density. `anomaly.structure_test` shuffles the entries of every row and refits; `seriate.seriate` on a random table of the same density gives a second reference. Both are computed for the first relation of the noisiest instance.

```Python
[noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [instances](https://docs.python.org/3/builtins/stdtypes.html#list)[-1]
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
[test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest) = [anomaly.structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test)([rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), n_perm=19, random_state=0)
print([test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest))
[a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
[rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)([a.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)) < ([a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) != 0).mean()).astype(float)
[ref](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", random_state=0)
print(
    "random table of the same density: ratio",
    round([ref.crossing_ratio](https://docs.python.org/3/builtins/functions.html#float), 3),
)

```

```
StructureTest(statistic=0.4928, p_value=0.0500, z=12.50, effect=0.787, n_perm=19)
random table of the same density: ratio 0.639

```

## Four settings of the estimator

The settings differ in the update rule, the number of starts and the local search after the sweeps. Every fit is scored by its objective relative to the planted orders (below 1 means fewer crossings than the truth), by the mean block contiguity over the four sets and by its time.

```Python
[settings](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "default": {},
    "median": {"method": "median"},
    "one random start": {"init": "random", "n_init": 1},
    "sifting": {"refine": "sifting"},
}

def contiguity(orders, [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)):
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        [
            [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(orders[k], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][k])
            for k in orders
        ]
    )

[rows](https://docs.python.org/3/builtins/stdtypes.html#list), [models](https://docs.python.org/3/builtins/stdtypes.html#dict) = , {}
for [noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) in [instances](https://docs.python.org/3/builtins/stdtypes.html#list):
    [planted](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"])
    for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [kw](https://docs.python.org/3/builtins/stdtypes.html#dict) in [settings](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
        [t0](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)()
        [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=[seed](https://docs.python.org/3/builtins/functions.html#int), **[kw](https://docs.python.org/3/builtins/stdtypes.html#dict)).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [dt](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)() - [t0](https://docs.python.org/3/builtins/functions.html#float)
        [obj](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
        [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append(
            dict(
                [noise](https://docs.python.org/3/builtins/functions.html#float)=[noise](https://docs.python.org/3/builtins/functions.html#float),
                [seed](https://docs.python.org/3/builtins/functions.html#int)=[seed](https://docs.python.org/3/builtins/functions.html#int),
                setting=[name](https://docs.python.org/3/builtins/stdtypes.html#str),
                [rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation)=[obj](https://docs.python.org/3/builtins/functions.html#float) / [planted](https://docs.python.org/3/builtins/functions.html#float),
                contiguity=contiguity([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)),
                seconds=[dt](https://docs.python.org/3/builtins/functions.html#float),
            )
        )
        [models](https://docs.python.org/3/builtins/stdtypes.html#dict)[([noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [name](https://docs.python.org/3/builtins/stdtypes.html#str))] = [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
[res](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list))
[table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [res.pivot_table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.pivot_table.html#pandas.DataFrame.pivot_table)(
    index="setting", columns="noise", values=["rel", "contiguity"]
).round(3)
print([table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
print([res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("setting").seconds.mean().round(3))

```

```
                 contiguity                  rel
noise                  0.02   0.05   0.10   0.02   0.05   0.10
setting
default               0.919  0.670  0.383  0.769  0.828  0.847
median                1.000  0.924  0.749  0.772  0.829  0.844
one random start      0.892  0.616  0.295  0.795  0.853  0.880
sifting               1.000  0.856  0.666  0.749  0.809  0.833
setting
default             0.317
median              0.277
one random start    0.041
sifting             0.372
Name: seconds, dtype: float64

```

## Reading the table

Every setting reaches fewer crossings than the planted orders, and sifting reaches the fewest at every noise level. The contiguity columns tell the other half of the story: with the default barycentre the blocks stay one run only at low noise and break up as the noise grows. The median update, whose positions a stray link moves less, keeps the blocks best at almost the same objective, and sifting also helps. The single random start is the cheapest and the worst on both counts.

```Python
[best](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)(["noise", "setting"]).rel.mean().unstack()
print("lowest objective per noise:", [best.idxmin](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.idxmin.html#pandas.DataFrame.idxmin)(axis=1).to_dict())
[cont](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)(["noise", "setting"]).contiguity.mean().unstack()
print("best contiguity per noise:", [cont.idxmax](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.idxmax.html#pandas.DataFrame.idxmax)(axis=1).to_dict())

```

```
lowest objective per noise: {0.02: 'sifting', 0.05: 'sifting', 0.1: 'sifting'}
best contiguity per noise: {0.02: 'median', 0.05: 'median', 0.1: 'median'}

```

## The third yardstick: the blocks

`cells.cohesive_order` makes the blocks part of the search: it cuts every set into cells, orders the cells as units and the members within them, and keeps a round only if the crossings stay within five per cent of the start. It is applied to the default fit of every instance.

```Python
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) in [instances](https://docs.python.org/3/builtins/stdtypes.html#list):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [models](https://docs.python.org/3/builtins/stdtypes.html#dict)[([noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), "default")]
    [planted](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"])
    [coh](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), random_state=0)
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append(
        dict(
            [noise](https://docs.python.org/3/builtins/functions.html#float)=[noise](https://docs.python.org/3/builtins/functions.html#float),
            [seed](https://docs.python.org/3/builtins/functions.html#int)=[seed](https://docs.python.org/3/builtins/functions.html#int),
            rel_before=[m.objective_](https://docs.python.org/3/builtins/functions.html#float) / [planted](https://docs.python.org/3/builtins/functions.html#float),
            rel_after=[coh.objective_](https://docs.python.org/3/builtins/functions.html#float) / [planted](https://docs.python.org/3/builtins/functions.html#float),
            contiguity_before=contiguity([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)),
            contiguity_after=contiguity([coh.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)),
        )
    )
[coh_res](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list))
print([coh_res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("noise").mean().drop(columns="seed").round(3))

```

```
       rel_before  rel_after  contiguity_before  contiguity_after
noise
0.02        0.769      0.749              0.919             1.000
0.05        0.828      0.811              0.670             0.967
0.10        0.847      0.838              0.383             0.944

```

## How many restarts

The default of eight starts is a compromise. On the noisiest instance the objective and the time are recorded for one to sixteen starts. The first start is the spectral one, and on this instance it is already as good as the best of many: the time grows with the starts and the objective hardly moves. The restarts are insurance against the rare instance on which the spectral start is poor.

```Python
[noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [instances](https://docs.python.org/3/builtins/stdtypes.html#list)[-1]
[planted](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"])
for [n_init](https://docs.python.org/3/builtins/functions.html#int) in (1, 2, 4, 8, 16):
    [t0](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)()
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([n_init](https://docs.python.org/3/builtins/functions.html#int)=[n_init](https://docs.python.org/3/builtins/functions.html#int), random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [dt](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)() - [t0](https://docs.python.org/3/builtins/functions.html#float)
    print(
        f"n_init={[n_init](https://docs.python.org/3/builtins/functions.html#int):2d}  rel={[m.objective_](https://docs.python.org/3/builtins/functions.html#float) / [planted](https://docs.python.org/3/builtins/functions.html#float):.4f}"
        f"  seconds={[dt](https://docs.python.org/3/builtins/functions.html#float):.2f}"
    )

```

```
n_init= 1  rel=0.8397  seconds=0.04
n_init= 2  rel=0.8397  seconds=0.08
n_init= 4  rel=0.8397  seconds=0.16
n_init= 8  rel=0.8397  seconds=0.30
n_init=16  rel=0.8396  seconds=0.61

```

## The trade-off in one picture

Each point is one setting at one noise level: its objective relative to the truth against its block contiguity. The cohesive order is added as a fifth setting; it moves up, towards whole blocks, and slightly to the left, towards fewer crossings, at every noise level.

Objective relative to the planted orders against block contiguity for four settings of the estimator and the cohesive order, at noise 0.02 (circles), 0.05 (squares) and 0.10 (triangles).

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(7.2, 4.2))
[colours](https://docs.python.org/3/builtins/stdtypes.html#dict) = dict(
    zip(
        list([settings](https://docs.python.org/3/builtins/stdtypes.html#dict)) + ["cohesive order"],
        ["#0072B2", "#E69F00", "#6B7785", "#009E73", "#D55E00"],
    )
)
[marks](https://docs.python.org/3/builtins/stdtypes.html#dict) = {0.02: "o", 0.05: "s", 0.10: "^"}
[g](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)(["setting", "noise"])[["rel", "contiguity"]].mean()
for ([name](https://docs.python.org/3/builtins/stdtypes.html#str), [noise](https://docs.python.org/3/builtins/functions.html#float)), [row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) in [g.iterrows](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iterrows.html#pandas.DataFrame.iterrows)():
    [ax.scatter](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.scatter.html#matplotlib.axes.Axes.scatter)(
        [row.rel](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series),
        [row.contiguity](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series),
        color=[colours](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)],
        marker=[marks](https://docs.python.org/3/builtins/stdtypes.html#dict)[[noise](https://docs.python.org/3/builtins/functions.html#float)],
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)=60,
    )
[c](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [coh_res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("noise")[["rel_after", "contiguity_after"]].mean()
for [noise](https://docs.python.org/3/builtins/functions.html#float), [row](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) in [c.iterrows](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iterrows.html#pandas.DataFrame.iterrows)():
    [ax.scatter](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.scatter.html#matplotlib.axes.Axes.scatter)(
        [row.rel_after](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64),
        [row.contiguity_after](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64),
        color=[colours](https://docs.python.org/3/builtins/stdtypes.html#dict)["cohesive order"],
        marker=[marks](https://docs.python.org/3/builtins/stdtypes.html#dict)[[noise](https://docs.python.org/3/builtins/functions.html#float)],
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)=60,
    )
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [col](https://docs.python.org/3/builtins/stdtypes.html#str) in [colours](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [ax.scatter](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.scatter.html#matplotlib.axes.Axes.scatter)(, , color=[col](https://docs.python.org/3/builtins/stdtypes.html#str), label=[name](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)=50)
[ax.set_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html#matplotlib.axes.Axes.set_xlabel)("objective / planted objective", fontsize=11)
[ax.set_ylabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_ylabel.html#matplotlib.axes.Axes.set_ylabel)("mean block contiguity", fontsize=11)
[ax.tick_params](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.tick_params.html#matplotlib.axes.Axes.tick_params)(labelsize=10)
[ax.legend](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.legend.html#matplotlib.axes.Axes.legend)(frameon=False, fontsize=10, loc="lower left", ncol=2)
[fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![ch15a benchmark](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch15a_benchmark_001.png)

## What to do next

For data like these the default fit followed by the cohesive order is the setting to use: its crossings are close to those of sifting and its blocks are nearly whole at every noise level. Where the cohesive order is too slow, the median update is the next best choice. The structure test says that the structure is real, so the cells may be read. On the real data the same script is run with the generator replaced by the data and the planted orders dropped; the chance yardstick and the cohesive order still apply.

```Python
[summary](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {
        "default": [cont](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["default"],
        "cohesive": [coh_res.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("noise").contiguity_after.mean(),
    }
).round(3)
print([summary](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))

```

```
       default  cohesive
noise
0.02     0.919     1.000
0.05     0.670     0.967
0.10     0.383     0.944

```

**Total running time of the script:** (0 minutes 17.571 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
