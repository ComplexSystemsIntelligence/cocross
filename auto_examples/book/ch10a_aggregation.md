> Chapter 10 of the book aggregates the rankings of several judges into one. This example plants a true ranking, lets noisy judges rank the items, and compares the six rules of rank.aggregate as the noise grows.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html

# Aggregating rankings: six rules compared

[Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html) aggregates the rankings of several judges into one. This example plants a true ranking, lets noisy judges rank the items, and compares the six rules of `rank.aggregate` as the noise grows. It then builds the classical Condorcet profile where Borda disagrees with the pairwise rules, studies the effect of judge weights, and checks the co-ordering consensus against the exact Kemeny ranking.

In the book

This page is a worked example of [Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), *Orders as rankings*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#worked-ch10a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). Every function used below links to its page in the API reference.

## Noisy judges

Twelve items with true scores 11, 10, …, 0 and nine judges who see the scores plus Gaussian noise. `compare_aggregations` runs every rule and reports its Kemeny cost (disagreements with the judges), the mean and largest Kendall distance to a judge and the distance to the Kemeny ranking.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.rank import (
    [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple),
    [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate),
    [compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html#cocross.rank.compare_aggregations),
    [kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance),
    [kemeny_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html#cocross.rank.kemeny_exact),
    [kemeny_refine](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html#cocross.rank.kemeny_refine),
    [linear_ordering_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html#cocross.rank.linear_ordering_cost),
)

[n](https://docs.python.org/3/builtins/functions.html#int), [judges](https://docs.python.org/3/builtins/functions.html#int) = 12, 9
[truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([n](https://docs.python.org/3/builtins/functions.html#int))

def profile([noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int)):
    rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)([seed](https://docs.python.org/3/builtins/functions.html#int))
    return [
        [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-(-[truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + [noise](https://docs.python.org/3/builtins/functions.html#float) * rng.standard_normal([n](https://docs.python.org/3/builtins/functions.html#int))))
        for _ in range([judges](https://docs.python.org/3/builtins/functions.html#int))
    ]

[prof](https://docs.python.org/3/builtins/stdtypes.html#list) = profile(2.0, 0)
[df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html#cocross.rank.compare_aggregations)([prof](https://docs.python.org/3/builtins/stdtypes.html#list))
print(
    [df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[
        [
            "kemeny_cost",
            "kendall_mean",
            "kendall_max",
            "top",
            "to_kemeny",
        ]
    ]
    .round(2)
    .to_string()
)

```

```
            kemeny_cost  kendall_mean  kendall_max  top  to_kemeny
method
borda              72.0          8.00         12.0    0        1.0
copeland           71.0          7.89         11.0    0        0.0
median             71.0          7.89         11.0    0        0.0
mc4                71.0          7.89         11.0    0        0.0
kemeny             71.0          7.89         11.0    0        0.0
serialrank         72.0          8.00         12.0    0        1.0

```

## Disagreement of every judge with the consensus

The Kendall distance of a judge to the Kemeny ranking counts the pairs the judge orders the other way, the crossings of the judge’s links in the co-ordering view. Their sum is the Kemeny cost of the consensus.

```Python
[kem](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([prof](https://docs.python.org/3/builtins/stdtypes.html#list), "kemeny").order
[d](https://docs.python.org/3/builtins/stdtypes.html#list) = [int([kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kem](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))) for [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [prof](https://docs.python.org/3/builtins/stdtypes.html#list)]
print("distance of each judge:", [d](https://docs.python.org/3/builtins/stdtypes.html#list), " sum:", sum([d](https://docs.python.org/3/builtins/stdtypes.html#list)))

```

```
distance of each judge: [4, 11, 6, 11, 6, 10, 9, 6, 8]  sum: 71

```

## Distance to the truth as the noise grows

Mean normalised Kendall distance to the true ranking over ten profiles per noise level. Every rule is much closer to the truth than a single judge; with score noise the positional rules (Borda, median) are as good as the pairwise ones.

```Python
print(
    "noise  judge  "
    + "  ".join(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):>10s}" for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple))
)
for [noise](https://docs.python.org/3/builtins/functions.html#float) in (1.0, 2.0, 4.0):
    [dist](https://docs.python.org/3/builtins/stdtypes.html#dict) = {[m](https://docs.python.org/3/builtins/stdtypes.html#str):  for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple)}
    [single](https://docs.python.org/3/builtins/stdtypes.html#list) = 
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(10):
        [p](https://docs.python.org/3/builtins/stdtypes.html#list) = profile([noise](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int))
        [single](https://docs.python.org/3/builtins/stdtypes.html#list).append(
            [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), True) for [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [p](https://docs.python.org/3/builtins/stdtypes.html#list)])
        )
        for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple):
            [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([p](https://docs.python.org/3/builtins/stdtypes.html#list), [m](https://docs.python.org/3/builtins/stdtypes.html#str)).order
            [dist](https://docs.python.org/3/builtins/stdtypes.html#dict)[[m](https://docs.python.org/3/builtins/stdtypes.html#str)].append([kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), True))
    print(
        f"{[noise](https://docs.python.org/3/builtins/functions.html#float):5.1f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([single](https://docs.python.org/3/builtins/stdtypes.html#list)):5.3f}  "
        + "  ".join(
            f"{[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([dist](https://docs.python.org/3/builtins/stdtypes.html#dict)[[m](https://docs.python.org/3/builtins/stdtypes.html#str)]):10.3f}" for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple)
        )
    )

```

```
noise  judge       borda    copeland      median         mc4      kemeny  serialrank
  1.0  0.053       0.005       0.005       0.002       0.005       0.005       0.005
  2.0  0.137       0.041       0.042       0.038       0.042       0.045       0.042
  4.0  0.259       0.100       0.111       0.115       0.109       0.124       0.105

```

## A Condorcet profile

Three judges rank A > B > C and two judges B > C > A. A beats B and C in pairwise majorities, so A is the Condorcet winner; Borda prefers B, whose places are never bad. Every pairwise rule puts A first.

```Python
[cond](https://docs.python.org/3/builtins/stdtypes.html#list) = [[0, 1, 2]] * 3 + [[1, 2, 0]] * 2
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in [AGGREGATION_METHODS](https://docs.python.org/3/builtins/stdtypes.html#tuple):
    [a](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html#cocross.rank.Aggregation) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([cond](https://docs.python.org/3/builtins/stdtypes.html#list), [m](https://docs.python.org/3/builtins/stdtypes.html#str))
    print(
        f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):10s} order {''.join('ABC'[i] for i in [a.order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))}"
        f"  scores {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([a.scores](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 3)}"
    )

```

```
borda      order BAC  scores [1.2 1.4 0.4]
copeland   order ABC  scores [ 2.  0. -2.]
median     order ABC  scores [2. 1. 0.]
mc4        order ABC  scores [0.909 0.067 0.024]
kemeny     order ABC  scores [2. 1. 0.]
serialrank order ABC  scores [ 0.61   0.166 -0.775]

```

## Judge weights

A weight of two counts a judge twice. Giving the two B > C > A judges weight two each turns the majority between A and B, and every rule now puts B first.

```Python
[w](https://docs.python.org/3/builtins/stdtypes.html#list) = [1, 1, 1, 2, 2]
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in ("borda", "copeland", "kemeny"):
    [a](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html#cocross.rank.Aggregation) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([cond](https://docs.python.org/3/builtins/stdtypes.html#list), [m](https://docs.python.org/3/builtins/stdtypes.html#str), weights=[w](https://docs.python.org/3/builtins/stdtypes.html#list))
    print(
        f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):10s} weighted order {''.join('ABC'[i] for i in [a.order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))}"
    )

```

```
borda      weighted order BAC
copeland   weighted order BCA
kemeny     weighted order BCA

```

## Scores instead of orders

The judges may give scores instead of orders: a judges x items matrix, higher is better, ties allowed. A tie never counts as a preference.

```Python
[scores](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[3, 2, 1, 1], [3, 3, 2, 1], [1, 3, 2, 0]])
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in ("borda", "median", "kemeny"):
    [a](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html#cocross.rank.Aggregation) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([scores](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [m](https://docs.python.org/3/builtins/stdtypes.html#str))
    print(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):8s} {[a.order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).tolist()}  {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([a.scores](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 2)}")

```

```
borda    [1, 0, 2, 3]  [2.17 2.5  1.17 0.17]
median   [1, 0, 2, 3]  [2.5 2.5 1.  0. ]
kemeny   [0, 1, 2, 3]  [3. 2. 1. 0.]

```

## The co-ordering consensus

Items and places are two sets, every judge a relation from the items to the places, and the places are fixed by an anchor. The crossings of the judge relations are the Kemeny disagreements. Plain barycentre sweeps give Borda-level orders; sifting refinement reaches the Kemeny ranking or comes close.

```Python
[pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) for [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [prof](https://docs.python.org/3/builtins/stdtypes.html#list)])
[cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, :, None] > [pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None, :]).sum(0).astype(float)
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
[s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("item", labels=[f"i{k}" for k in range([n](https://docs.python.org/3/builtins/functions.html#int))])
[s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("place", labels=[str(k + 1) for k in range([n](https://docs.python.org/3/builtins/functions.html#int))])
for [j](https://docs.python.org/3/builtins/functions.html#int), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in enumerate([prof](https://docs.python.org/3/builtins/stdtypes.html#list)):
    [m](https://docs.python.org/3/builtins/stdtypes.html#str) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(([n](https://docs.python.org/3/builtins/functions.html#int), [n](https://docs.python.org/3/builtins/functions.html#int)))
    [m](https://docs.python.org/3/builtins/stdtypes.html#str)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([n](https://docs.python.org/3/builtins/functions.html#int))] = 1
    [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("item", "place", [m](https://docs.python.org/3/builtins/stdtypes.html#str), [name](https://docs.python.org/3/builtins/stdtypes.html#str)=f"judge{[j](https://docs.python.org/3/builtins/functions.html#int)}")
[s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("place", order=[np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([n](https://docs.python.org/3/builtins/functions.html#int)), fixed=True)
print("method             Kemeny cost")
for [refine](https://docs.python.org/3/builtins/stdtypes.html#str) in (None, "adjacent", "sifting"):
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, [refine](https://docs.python.org/3/builtins/stdtypes.html#str)=[refine](https://docs.python.org/3/builtins/stdtypes.html#str)).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_["item"]
    print(
        f"co-ordering {str([refine](https://docs.python.org/3/builtins/stdtypes.html#str)):8s} {[linear_ordering_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html#cocross.rank.linear_ordering_cost)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):5.0f}"
    )
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in ("borda", "kemeny"):
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([prof](https://docs.python.org/3/builtins/stdtypes.html#list), [m](https://docs.python.org/3/builtins/stdtypes.html#str)).order
    print(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):18s} {[linear_ordering_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html#cocross.rank.linear_ordering_cost)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):5.0f}")

```

```
method             Kemeny cost
co-ordering None        72
co-ordering adjacent    71
co-ordering sifting     71
borda                 72
kemeny                71

```

## Exact Kemeny and local search

The Kemeny rule is a linear ordering problem on the cost matrix of the profile. `kemeny_exact` solves it by dynamic programming over subsets; `kemeny_refine` improves a given order by adjacent swaps and insertions, the method used above twelve items. Started from the Borda order it reaches the exact optimum here.

```Python
[borda](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([prof](https://docs.python.org/3/builtins/stdtypes.html#list), "borda").order
[ref](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [kemeny_refine](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html#cocross.rank.kemeny_refine)([borda](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[exact](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [kemeny_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html#cocross.rank.kemeny_exact)([cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in (("Borda", [borda](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), ("refined", [ref](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), ("exact", [exact](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))):
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):8s} cost {[linear_ordering_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html#cocross.rank.linear_ordering_cost)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):5.0f}")

```

```
Borda    cost    72
refined  cost    71
exact    cost    71

```

## What next

Choose the rule by the question: Borda when the judges are noisy measurements of one truth, Kemeny (or Copeland, MC4) when the consensus must respect pairwise majorities. Then ask how certain the places are, which the second worked example does with rank intervals.

**Total running time of the script:** (0 minutes 1.742 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
