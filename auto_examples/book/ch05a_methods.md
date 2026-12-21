> Davis’ Southern Women table records which of eighteen women attended which of fourteen social events.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html

# Comparing ordering methods on the Southern Women

Davis’ Southern Women table records which of eighteen women attended which of fourteen social events. This example orders it with all fifteen methods of `cocross.seriate`, reads the comparison table, looks at three orders side by side, studies two parameters (the number of restarts of the barycentre and the length of an annealing run) and checks how well each method recovers the two circles of women that the original study found.

In the book

This page is a worked example of [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), *Ordering a single table*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#worked-ch05a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py). Every function used below links to its page in the API reference.

## The data

The table is loaded shuffled, so that no method profits from the order of the original publication. A DataFrame keeps the names of the women and the events, and every result of `seriate` then carries labels.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import datasets, metrics, seriate, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [datasets.davis_southern_women](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html#cocross.datasets.davis_southern_women)(shuffle=True, random_state=1)
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
[women](https://docs.python.org/3/builtins/stdtypes.html#list) = [[n.split](https://docs.python.org/3/builtins/functions.html#int)()[0] for [n](https://docs.python.org/3/builtins/functions.html#int) in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"].labels]
[events](https://docs.python.org/3/builtins/stdtypes.html#list) = list([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["event"].labels)
[W](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)(), index=[women](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[events](https://docs.python.org/3/builtins/stdtypes.html#list))
print([W.shape](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html#pandas.DataFrame.shape), "links:", int([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)().sum()))
print("crossings as loaded:", [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)()))
print(
    "expected for random orders:",
    [metrics.expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html#cocross.metrics.expected_crossings)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)()),
)

```

```
(18, 14) links: 89
crossings as loaded: 1570.0
expected for random orders: 1690.0

```

## All methods at once

`seriate.compare` runs every method (three seeds for the randomised ones) and tabulates the crossings and crossing ratio of the found order, its bond energy, Moran’s I and the time. Sorting by the ratio shows the three groups of [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html): the crossing minimisers at the top, reciprocal averaging and spectral seriation next, then the bond energy algorithm, rank order clustering and optimal leaf ordering, and the baselines last.

```Python
[tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [seriate.compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html#cocross.seriate.compare)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), n_repeats=3, random_state=0)
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["crossings", "ratio", "bond_energy", "morans_i", "time_s"]
print([tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[cols](https://docs.python.org/3/builtins/stdtypes.html#list)].sort_values("ratio").round(3).to_string())

```

```
                  crossings  ratio  bond_energy  morans_i  time_s
method
greedy_insertion    605.000  0.358      114.000     0.493   0.088
anneal              605.000  0.358      115.000     0.502   0.222
adjacent            606.667  0.359      115.667     0.505   0.028
barycenter          606.667  0.359      115.667     0.505   0.026
exact               606.667  0.359      115.667     0.505   0.054
sifting             606.667  0.359      115.667     0.505   0.029
median              612.000  0.362      114.000     0.493   0.022
ra                  619.000  0.366      118.000     0.517   0.002
spectral            731.000  0.433      115.000     0.489   0.003
bea                 737.667  0.436      125.000     0.582   0.007
roc                 955.000  0.565      103.000     0.407   0.001
olo                1176.000  0.696      118.000     0.517   0.003
identity           1570.000  0.929       63.000     0.036   0.000
random             1614.333  0.955       74.000     0.132   0.000
degree             2046.000  1.211       88.000     0.285   0.000

```

The bond energy column ranks the methods almost in reverse: the bond energy algorithm has the highest value and some of the most crossings. The two criteria answer different questions ([Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html)).

```Python
[best_be](https://docs.python.org/3/builtins/stdtypes.html#str) = [tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["bond_energy"].idxmax()
[best_cr](https://docs.python.org/3/builtins/stdtypes.html#str) = [tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["ratio"].idxmin()
print(
    "highest bond energy:",
    [best_be](https://docs.python.org/3/builtins/stdtypes.html#str),
    "with ratio",
    round([tab.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[best_be](https://docs.python.org/3/builtins/stdtypes.html#str), "ratio"], 3),
)
print(
    "lowest ratio:",
    [best_cr](https://docs.python.org/3/builtins/stdtypes.html#str),
    "with bond energy",
    round([tab.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[best_cr](https://docs.python.org/3/builtins/stdtypes.html#str), "bond_energy"], 1),
)

```

```
highest bond energy: bea with ratio 0.436
lowest ratio: greedy_insertion with bond energy 114.0

```

## The default order with labels

The default method, barycentre sweeps with eight starts, returns the orders as indices and, for a DataFrame, as labels. `apply` reorders the table.

```Python
[r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), random_state=0)
print([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult))
print("women: ", ", ".join([r.row_labels](https://docs.python.org/3/builtins/stdtypes.html#list)))
print("events:", ", ".join([r.col_labels](https://docs.python.org/3/builtins/stdtypes.html#list)))
print([r.apply](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult.apply)([W](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)).iloc[:5, :8].astype(int).to_string())

```

```
SeriationResult(method='barycenter', shape=(18, 14), crossings=610, crossing_ratio=0.3609, time=0.0273s)
women:  Charlotte, Brenda, Evelyn, Laura, Frances, Theresa, Eleanor, Ruth, Pearl, Dorothy, Verne, Myra, Helen, Sylvia, Nora, Katherina, Olivia, Flora
events: E4, E1, E3, E2, E5, E6, E7, E8, E9, E12, E10, E13, E14, E11
           E4  E1  E3  E2  E5  E6  E7  E8
Charlotte   1   0   1   0   1   0   1   0
Brenda      1   1   1   0   1   1   1   1
Evelyn      1   1   1   1   1   1   0   1
Laura       0   1   1   1   1   1   1   1
Frances     0   0   1   0   1   1   0   1

```

## Three orders side by side

The barycentre order, the bond energy order and the optimal leaf order drawn as heat maps. All three show two circles of women; only the first puts the events of each circle under its women in the same direction.

The Southern Women table ordered by the barycentre, the bond energy algorithm and optimal leaf ordering, with the crossings of each order.

```Python
[big](https://docs.python.org/3/builtins/stdtypes.html#dict) = {"font.size": 11, "axes.titlesize": 11}
with [plt.rc_context](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.rc_context.html#matplotlib.pyplot.rc_context)([big](https://docs.python.org/3/builtins/stdtypes.html#dict)):
    [fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [axes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(7.2, 3.2))
    for [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes), [m](https://docs.python.org/3/builtins/stdtypes.html#str) in zip([axes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), ["barycenter", "bea", "olo"]):
        [res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), [m](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0)
        [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
            [W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(),
            [res.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
            [res.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
            [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes)=[ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes),
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str)}: {[res.crossings](https://docs.python.org/3/builtins/functions.html#float):.0f} crossings",
        )
    [fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![barycenter: 610 crossings, bea: 734 crossings, olo: 1176 crossings](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch05a_methods_001.png)

## How many restarts

The barycentre is run from random starts only, with one to sixteen starts and ten seeds each. The table gives the mean and the worst ratio over the seeds. On this small table even a single random start ends within a few per cent of the best ratio, and the spread over the seeds shrinks steadily with more starts.

```Python
print("n_init  mean ratio  worst ratio")
for [k](https://docs.python.org/3/builtins/functions.html#int) in [1, 2, 4, 8, 16]:
    [vals](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)(
            [W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(),
            "barycenter",
            init="random",
            n_init=[k](https://docs.python.org/3/builtins/functions.html#int),
            random_state=sd,
        ).crossing_ratio
        for sd in range(10)
    ]
    print(f"{[k](https://docs.python.org/3/builtins/functions.html#int):6d}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([vals](https://docs.python.org/3/builtins/stdtypes.html#list)):10.3f}  {[np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)([vals](https://docs.python.org/3/builtins/stdtypes.html#list)):11.3f}")

```

```
n_init  mean ratio  worst ratio
     1       0.363        0.367
     2       0.362        0.366
     4       0.360        0.366
     8       0.359        0.361
    16       0.358        0.358

```

## How long to anneal

Simulated annealing from a random order, with runs of growing length. A run of 500 moves ends worse than the barycentre; from 2000 moves on, annealing reaches the best ratio found by any method, and longer runs only cost time.

```Python
print("n_steps  ratio   time, s")
for [n](https://docs.python.org/3/builtins/functions.html#int) in [500, 2000, 8000, 32000]:
    [a](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)(
        [W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(),
        "anneal",
        init="random",
        n_init=1,
        n_steps=[n](https://docs.python.org/3/builtins/functions.html#int),
        random_state=0,
    )
    print(f"{[n](https://docs.python.org/3/builtins/functions.html#int):7d}  {[a.crossing_ratio](https://docs.python.org/3/builtins/functions.html#float):.3f}  {[a.time](https://docs.python.org/3/builtins/functions.html#float):7.3f}")

```

```
n_steps  ratio   time, s
    500  0.367    0.017
   2000  0.358    0.030
   8000  0.358    0.086
  32000  0.358    0.309

```

## Is the best order optimal?

Both sides have more than eight elements, so `exact` cannot prove the global optimum here; it alternates exact one-sided steps and reports the mode it used. Its fixed point, with optimal steps on both sides, is still not the best order: greedy insertion and annealing found fewer crossings in the comparison table above.

```Python
[e](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), "exact", random_state=0)
print([e.crossings](https://docs.python.org/3/builtins/functions.html#float), [e.info](https://docs.python.org/3/builtins/stdtypes.html#dict))

```

```
610.0 {'optimal': False, 'mode': 'alternating', 'one_sided_optimal': True}

```

## The one-sided building blocks

With the events fixed in the order found above, the crossing matrix of the women is all that the local searches of [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html) need. `refine.pairwise_cost` builds it, `refine.adjacent_exchange` and `refine.sift_order` improve an order on it, and `exact.order_cost` evaluates any order. Here both searches reach the exact one-sided optimum from a random order: with the events in a good order, the crossing matrix of the women has few traps. For a handful of rows, `exact.one_sided_bruteforce` tries every order.

```Python
from cocross import exact, refine

[ev](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [r.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [refine.pairwise_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html#cocross.refine.pairwise_cost)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), [ev](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[start](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0).permutation(len([women](https://docs.python.org/3/builtins/stdtypes.html#list)))
[adj](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [_](https://docs.python.org/3/builtins/functions.html#float) = [refine.adjacent_exchange](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html#cocross.refine.adjacent_exchange)([start](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[sif](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [_](https://docs.python.org/3/builtins/functions.html#float) = [refine.sift_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html#cocross.refine.sift_order)([start](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[opt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [seriate.one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), [ev](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "exact")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) in [
    ("random", [start](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    ("adjacent", [adj](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    ("sifting", [sif](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    ("exact", [opt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
]:
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):9s} {[exact.order_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html#cocross.exact.order_cost)([o](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):5.0f} crossings")
[o8](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c8](https://docs.python.org/3/builtins/functions.html#float) = [exact.one_sided_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html#cocross.exact.one_sided_bruteforce)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)()[:7], [ev](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("first seven women, all orders tried:", [c8](https://docs.python.org/3/builtins/functions.html#float))

```

```
random     2104 crossings
adjacent    610 crossings
sifting     610 crossings
exact       610 crossings
first seven women, all orders tried: 55.0

```

## Do the methods agree?

`datasets.order_agreement` is the absolute Kendall correlation of two orders (1 when they are equal or reversed). Agreement with the sifting order is high but not complete, because women inside a circle can often change places at little cost. Reciprocal averaging is the closest; the bond energy algorithm and rank order clustering differ most.

```Python
[ref](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), "sifting", random_state=0).row_order
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in ["median", "anneal", "ra", "spectral", "bea", "olo", "roc"]:
    [o](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), [m](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).row_order
    print(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):9s} {[datasets.order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html#cocross.datasets.order_agreement)([o](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult), [ref](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):.3f}")

```

```
median    0.869
anneal    0.817
ra        0.961
spectral  0.791
bea       0.739
olo       0.791
roc       0.765

```

## The two circles

The data set carries the two circles of the original study as planted groups (shared events have the label -1 and are skipped). Block contiguity is 1 when every circle is one run along the order. The crossing minimisers, reciprocal averaging, spectral seriation and rank order clustering keep both circles of women whole. The bond energy algorithm and optimal leaf ordering split them, because they place a bridging woman next to her most similar neighbour, whichever circle that is. The events, without the shared ones, stay contiguous for all.

```Python
[g](https://docs.python.org/3/builtins/stdtypes.html#dict) = [s.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["groups"]
print("method      women  events")
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [
    "barycenter",
    "sifting",
    "ra",
    "spectral",
    "bea",
    "olo",
    "roc",
]:
    [o](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)(), [m](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0)
    [cw](https://docs.python.org/3/builtins/functions.html#float) = [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [g](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"])
    [ce](https://docs.python.org/3/builtins/functions.html#float) = [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [g](https://docs.python.org/3/builtins/stdtypes.html#dict)["event"])
    print(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):10s}  {[cw](https://docs.python.org/3/builtins/functions.html#float):5.2f}  {[ce](https://docs.python.org/3/builtins/functions.html#float):6.2f}")

```

```
method      women  events
barycenter   1.00    1.00
sifting      1.00    1.00
ra           1.00    1.00
spectral     1.00    1.00
bea          0.33    1.00
olo          0.33    1.00
roc          1.00    1.00

```

## What next

The ordered table is the input of the cell analysis of [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), which cuts the two circles and their events into cells and names the women who bridge them. If a second table about the same women were available, for instance their neighbourhoods, the orders would be found jointly with the co-ordering of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) instead of table by table.

**Total running time of the script:** (0 minutes 3.899 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
