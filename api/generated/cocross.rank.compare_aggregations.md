> Compare rank aggregation methods on the same judges. For every method the aggregated order is compared with every judge by the Kendall distance: the number of item pairs that the aggregate puts in one sequence while the judge…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html

# cocross.rank.compare_aggregations

cocross.rank.compare_aggregations(*rankings*, *methods=None*, *weights=None*, ***, *from_orders=None*, *damping=0.05*, *exact_max_n=12*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#compare_aggregations)

Compare rank aggregation methods on the same judges.

For every method the aggregated order is compared with every judge by the Kendall distance: the number of item pairs that the aggregate puts in one sequence while the judge strictly prefers the other (ties of the judge never count). The Kemeny cost is the weighted sum of these distances (weights scaled to sum to the number of judges, so equal weights give the plain sum); the Kemeny order has the smallest one.

Parameters:

**rankings**list of orders, array-like or DataFrame of shape (n_judges, n_items)

As in [`aggregate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate).

**methods**sequence of str, optional

Methods to compare; all of `AGGREGATION_METHODS` by default.

**weights**array-like of shape (n_judges,), optional

**from_orders**bool, optional

**damping**float, default 0.05

**exact_max_n**int, default 12

As in [`aggregate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate).

Returns:

pandas.DataFrame

One row per method: `kemeny_cost`, `kendall_mean` (weighted mean distance to the judges), `kendall_max` (the worst judge), `top` (the first item), `to_kemeny` (distance to the Kemeny order, when it is among the methods) and one column per judge. `attrs["orders"]` and `attrs["scores"]` hold the orders and scores per method.

Examples

```
>>> judges = [[0, 1, 2, 3], [0, 2, 1, 3], [1, 0, 3, 2]]
>>> tab = compare_aggregations(judges, ["borda", "kemeny"])
>>> tab.loc["kemeny", ["judge_0", "judge_1", "judge_2", "kemeny_cost"]].tolist()
[0.0, 1.0, 2.0, 3.0]

```

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use compare_aggregations

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
