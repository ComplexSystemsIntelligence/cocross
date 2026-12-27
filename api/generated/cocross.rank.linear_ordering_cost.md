> Sum of cost[i, j] over the pairs with i before j. Explained in Chapter 11, Crossings as conflicts in decisions; also used in Chapter 10. Worked examples with parameter studies: Aggregating rankings: six rules compared.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html

# cocross.rank.linear_ordering_cost

cocross.rank.linear_ordering_cost(*order*, *cost*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#linear_ordering_cost)

Sum of `cost[i,j]` over the pairs with `i` before `j`.

Parameters:

**order**sequence of int

**cost**array-like of shape (n, n)

Returns:

float

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use linear_ordering_cost

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared
