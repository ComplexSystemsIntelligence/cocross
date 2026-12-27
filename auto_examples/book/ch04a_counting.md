> This example walks through the measures of Chapter 4 of the book on one small count table and on many random ones.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html

# Counting crossings and checking the heuristics

This example walks through the measures of [Chapter 4 of the book](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html) on one small count table and on many random ones. It counts crossings in several orders, splits them over the elements, compares the four pair rules, builds the crossing matrix of one layer and solves its linear ordering problem exactly, measures how far the barycentre and median rules stay from the optimum as the tables get denser, and checks the closed-form expectation of the crossings against random orders.

In the book

This page is a worked example of [Chapter 4 of the book](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), *Crossings and barycentric coordinates*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#worked-ch04a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). Every function used below links to its page in the API reference.

## The table

The table is the running example of the book: six machines, seven parts, and how often each machine works on each part, in the order in which the data were recorded. A zero means no link.

```Python
import numpy as np
import pandas as pd

from cocross import exact, metrics, seriate

[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        [4, 0, 0, 0, 0, 4, 0],
        [0, 5, 0, 4, 0, 0, 2],
        [5, 0, 2, 0, 0, 3, 0],
        [0, 2, 0, 0, 4, 1, 3],
        [0, 0, 5, 0, 0, 2, 0],
        [0, 5, 0, 3, 2, 0, 4],
    ],
    dtype=float,
)
[machines](https://docs.python.org/3/builtins/stdtypes.html#list) = [f"M{k}" for k in range(1, 7)]
[parts](https://docs.python.org/3/builtins/stdtypes.html#list) = [f"P{k}" for k in range(1, 8)]
[B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0).astype(float)
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).astype(int), index=[machines](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[parts](https://docs.python.org/3/builtins/stdtypes.html#list)))

```

```
    P1  P2  P3  P4  P5  P6  P7
M1   4   0   0   0   0   4   0
M2   0   5   0   4   0   0   2
M3   5   0   2   0   0   3   0
M4   0   2   0   0   4   1   3
M5   0   0   5   0   0   2   0
M6   0   5   0   3   2   0   4

```

## Counting in three orders

The recorded order, the planted order in which the two groups face each other, and the proved optimum of the binary table found by `seriate.seriate(...,"exact")`. The brute-force count over all pairs of links confirms the fast count.

```Python
[rows_pl](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1, 5, 3, 2, 0, 4])
[cols_pl](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([3, 1, 6, 4, 0, 5, 2])
[best](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "exact")
[orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "recorded": ([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(6), [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(7)),
    "planted": ([rows_pl](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols_pl](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
    "optimal": ([best.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [best.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
}
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), ([ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) in [orders](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [fast](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [slow](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossings_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings_bruteforce.html#cocross.metrics.crossings_bruteforce)([B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):9s} {[fast](https://docs.python.org/3/builtins/functions.html#float):4.0f} {[slow](https://docs.python.org/3/builtins/functions.html#float):4.0f}")
print("proved optimal:", [best.info](https://docs.python.org/3/builtins/stdtypes.html#dict)["optimal"])

```

```
recorded    51   51
planted     13   13
optimal     11   11
proved optimal: True

```

## Crossings per element

Every crossing is charged to both of its rows and both of its columns, so the machine counts of every order add up to twice the crossing number, and so do the part counts. The elements with the largest counts are the ones whose links run across the drawing.

```Python
[table](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), ([ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) in [orders](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [metrics.per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html#cocross.metrics.per_element_crossings)([B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [table](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)] = list([r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) + list([c](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[pe](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([table](https://docs.python.org/3/builtins/stdtypes.html#dict), index=[machines](https://docs.python.org/3/builtins/stdtypes.html#list) + [parts](https://docs.python.org/3/builtins/stdtypes.html#list)).astype(int)
print([pe.T](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.T.html#pandas.DataFrame.T))

```

```
          M1  M2  M3  M4  M5  M6  P1  P2  P3  P4  P5  P6  P7
recorded  10  19  16  21  13  23   4  17  13  13  12  27  16
planted    4   4   5   6   1   6   4   5   3   2   2   5   5
optimal    3   4   3   4   2   6   2   5   3   2   2   3   5

```

## Pair rules

With link values a crossing can cost the product, the minimum or the maximum of the two values, or one. The raw counts are on different scales; the ratio to the expectation under random orders is comparable across rules.

```Python
[ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["optimal"]
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [rule](https://docs.python.org/3/builtins/stdtypes.html#str) in [metrics.PAIR_RULES](https://docs.python.org/3/builtins/stdtypes.html#tuple):
    [rec](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), pair=[rule](https://docs.python.org/3/builtins/stdtypes.html#str))
    [opt](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), pair=[rule](https://docs.python.org/3/builtins/stdtypes.html#str))
    [exp](https://docs.python.org/3/builtins/functions.html#float) = [metrics.expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html#cocross.metrics.expected_crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), pair=[rule](https://docs.python.org/3/builtins/stdtypes.html#str))
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append([[rule](https://docs.python.org/3/builtins/stdtypes.html#str), [rec](https://docs.python.org/3/builtins/functions.html#float), [opt](https://docs.python.org/3/builtins/functions.html#float), [exp](https://docs.python.org/3/builtins/functions.html#float), [opt](https://docs.python.org/3/builtins/functions.html#float) / [exp](https://docs.python.org/3/builtins/functions.html#float)])
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["rule", "recorded", "optimal", "expected", "ratio"]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list)).round(3).to_string(index=False))

```

```
   rule  recorded  optimal  expected  ratio
product     557.0    108.0     664.5  0.163
    min     134.0     27.0     156.5  0.173
    max     200.0     42.0     238.5  0.176
   unit      51.0     11.0      58.5  0.188

```

## The crossing matrix of the machines

With the parts fixed in their optimal order, entry `C[a,b]` is the cost of placing machine `a` before machine `b`. The crossing number of a machine order is the sum of the entries above the diagonal after reordering, and the smaller entry of every pair gives a lower bound.

```Python
[C](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [exact.crossing_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html#cocross.exact.crossing_matrix)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[np.fill_diagonal](https://numpy.org/doc/stable/reference/generated/numpy.fill_diagonal.html#numpy.fill_diagonal)([C](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 0)
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([C](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).astype(int), index=[machines](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[machines](https://docs.python.org/3/builtins/stdtypes.html#list)))
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://docs.python.org/3/builtins/functions.html#float) = [exact.one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html#cocross.exact.one_sided_exact)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[bound](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = sum(
    min([C](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[a, b], [C](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[b, a]) for a in range(6) for b in range(a + 1, 6)
)
print("optimal machine order:", [[machines](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)])
print("cost", [cost](https://docs.python.org/3/builtins/functions.html#float), "lower bound", [bound](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64))

```

```
    M1   M2  M3  M4  M5   M6
M1   0   88  20  76  28  112
M2   0    0   0   4   0   31
M3  28  110   0  97  39  140
M4   0   90   0   0   0   92
M5  20   77  15  68   0   98
M6   0   78   0  18   0    0
optimal machine order: ['M2', 'M6', 'M4', 'M5', 'M1', 'M3']
cost 108.0 lower bound 108.0

```

## Barycentre and median against the optimum

A parameter study: random tables of eight free rows and twelve fixed columns, with link density from sparse to dense. For each table the exact one-sided optimum is compared with the orders of the barycentre and the median rules: the share of tables on which a rule is optimal and its mean excess over the optimum.

```Python
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)

def excess([table](https://docs.python.org/3/builtins/stdtypes.html#dict), method):
    """Excess (per cent) of a rule over the one-sided optimum."""
    fixed = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([table.shape](https://docs.python.org/3/builtins/stdtypes.html#dict)[1])
    _, [opt](https://docs.python.org/3/builtins/functions.html#float) = [exact.one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html#cocross.exact.one_sided_exact)([table](https://docs.python.org/3/builtins/stdtypes.html#dict), fixed)
    o = [seriate.one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided)([table](https://docs.python.org/3/builtins/stdtypes.html#dict), fixed, method)
    return (
        100 * ([metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([table](https://docs.python.org/3/builtins/stdtypes.html#dict), o, fixed) - [opt](https://docs.python.org/3/builtins/functions.html#float)) / max([opt](https://docs.python.org/3/builtins/functions.html#float), 1)
    )

[study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = 
for [density](https://docs.python.org/3/builtins/functions.html#float) in (0.15, 0.25, 0.35, 0.5):
    [tables](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        ([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)((8, 12)) < [density](https://docs.python.org/3/builtins/functions.html#float)).astype(float) for _ in range(60)
    ]
    [row](https://docs.python.org/3/builtins/stdtypes.html#dict) = {"density": [density](https://docs.python.org/3/builtins/functions.html#float)}
    for [meth](https://docs.python.org/3/builtins/stdtypes.html#str), [short](https://docs.python.org/3/builtins/stdtypes.html#str) in (("barycenter", "bary"), ("median", "median")):
        [ex](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([excess(t, [meth](https://docs.python.org/3/builtins/stdtypes.html#str)) for t in [tables](https://docs.python.org/3/builtins/stdtypes.html#list)])
        [row](https://docs.python.org/3/builtins/stdtypes.html#dict)[f"{[short](https://docs.python.org/3/builtins/stdtypes.html#str)} opt %"] = 100 * [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([ex](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == 0)
        [row](https://docs.python.org/3/builtins/stdtypes.html#dict)[f"{[short](https://docs.python.org/3/builtins/stdtypes.html#str)} excess %"] = [ex](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean()
    [study.append](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([row](https://docs.python.org/3/builtins/stdtypes.html#dict))
[study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
print(
    [study.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(1)
    .assign([density](https://docs.python.org/3/builtins/functions.html#float)=[study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["density"])
    .to_string(index=False)
)

```

```
density  bary opt %  bary excess %  median opt %  median excess %
   0.15        73.3            1.6          35.0              9.5
   0.25        51.7            1.3          10.0              8.8
   0.35        56.7            0.6           1.7              5.8
   0.50        55.0            0.3           1.7              4.6

```

## Reading the study

The barycentre rule is optimal on more than half of the tables at every density and stays within two per cent of the optimum on average. The median rule is optimal far less often and several per cent behind: it looks only at the middle neighbour, and in small tables many rows share the same median. Both excesses shrink as the tables get denser, because every order then has many unavoidable crossings. This is why the package sweeps with barycentres and repairs the rest by local search ([Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html)).

Mean excess of the barycentre and median orders over the exact one-sided optimum on random tables of eight free rows and twelve fixed columns, against the density of the links.

```Python
import matplotlib.pyplot as plt

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.6, 2.6))
[ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)(
    [study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["density"], [study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["bary excess %"], "o-", label="barycentre"
)
[ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)(
    [study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["density"], [study](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["median excess %"], "s--", label="median"
)
[ax.set_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html#matplotlib.axes.Axes.set_xlabel)("link density")
[ax.set_ylabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_ylabel.html#matplotlib.axes.Axes.set_ylabel)("mean excess over optimum (%)")
[ax.legend](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.legend.html#matplotlib.axes.Axes.legend)(frameon=False)
[fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![ch04a counting](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch04a_counting_001.png)

## Checking the expectation

Under independent random orders of both layers two disjoint links cross with probability one half. The mean over random order pairs should match the closed form for every pair rule.

```Python
[n_samples](https://docs.python.org/3/builtins/functions.html#int) = 4000
[check](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [rule](https://docs.python.org/3/builtins/stdtypes.html#str) in [metrics.PAIR_RULES](https://docs.python.org/3/builtins/stdtypes.html#tuple):
    [vals](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)(
            [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)(6), [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)(7), pair=[rule](https://docs.python.org/3/builtins/stdtypes.html#str)
        )
        for _ in range([n_samples](https://docs.python.org/3/builtins/functions.html#int))
    ]
    [exp](https://docs.python.org/3/builtins/functions.html#float) = [metrics.expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html#cocross.metrics.expected_crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), pair=[rule](https://docs.python.org/3/builtins/stdtypes.html#str))
    [check](https://docs.python.org/3/builtins/stdtypes.html#list).append(
        [[rule](https://docs.python.org/3/builtins/stdtypes.html#str), [exp](https://docs.python.org/3/builtins/functions.html#float), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([vals](https://docs.python.org/3/builtins/stdtypes.html#list)), 100 * abs([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([vals](https://docs.python.org/3/builtins/stdtypes.html#list)) - [exp](https://docs.python.org/3/builtins/functions.html#float)) / [exp](https://docs.python.org/3/builtins/functions.html#float)]
    )
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["rule", "closed form", "simulated", "difference %"]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([check](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list)).round(2).to_string(index=False))

```

```
   rule  closed form  simulated  difference %
product        664.5     668.99          0.68
    min        156.5     157.43          0.60
    max        238.5     237.19          0.55
   unit         58.5      58.17          0.56

```

## What to do next

The optimal orders have crossing ratios far below one under every pair rule, so the table has strong structure. The next steps are to order larger tables with the methods of [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), to co-order the machine-part table with its operators and tools ([Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html)), and to cut the orders into cells ([Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html)).

**Total running time of the script:** (0 minutes 6.725 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
