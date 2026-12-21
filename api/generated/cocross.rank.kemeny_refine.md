> Insertion local search for the linear ordering problem. Every element in turn is taken out and put back at the position that minimises the total cost; rounds repeat until no move improves.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html

# cocross.rank.kemeny_refine

cocross.rank.kemeny_refine(*order*, *cost*, *max_rounds=50*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#kemeny_refine)

Insertion local search for the linear ordering problem.

Every element in turn is taken out and put back at the position that minimises the total cost; rounds repeat until no move improves.

Parameters:

**order**sequence of int

Start order.

**cost**array-like of shape (n, n)

`cost[i,j]` is the cost of placing `i` before `j`.

**max_rounds**int, default 50

Maximum number of passes over all elements.

Returns:

ndarray of int

A locally optimal order (no single insertion improves it).

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use kemeny_refine

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared
