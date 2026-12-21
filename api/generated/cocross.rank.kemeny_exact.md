> Exact linear ordering by dynamic programming over subsets. cost[i, j] is the cost of placing i before j. Refuse larger problems (the work grows as 2**n * n).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html

# cocross.rank.kemeny_exact

cocross.rank.kemeny_exact(*cost*, *max_n=14*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#kemeny_exact)

Exact linear ordering by dynamic programming over subsets.

Parameters:

**cost**array-like of shape (n, n)

`cost[i,j]` is the cost of placing `i` before `j`.

**max_n**int, default 14

Refuse larger problems (the work grows as `2**n*n`).

Returns:

ndarray of int

An optimal order.

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use kemeny_exact

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared
