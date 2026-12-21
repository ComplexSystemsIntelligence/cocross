> Number of element pairs that two orders put in opposite sequence. It equals the number of crossings when the two orders are drawn as two layers and every element is joined to itself.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html

# cocross.rank.kendall_tau_distance

cocross.rank.kendall_tau_distance(*order_a*, *order_b*, *normalized=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#kendall_tau_distance)

Number of element pairs that two orders put in opposite sequence.

It equals the number of crossings when the two orders are drawn as two layers and every element is joined to itself.

Parameters:

**order_a, order_b**sequence of int

Two orders of the same elements (element indices, first to last).

**normalized**bool, default False

Divide by the number of pairs, `n(n-1)/2`.

Returns:

float

The Kendall tau distance (0 for equal orders).

Examples

```
>>> kendall_tau_distance([0, 1, 2], [2, 1, 0])
3.0

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use kendall_tau_distance

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
