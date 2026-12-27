> Odd-even adjacent exchange on a pairwise cost matrix. Swaps neighbours u, v whenever cost[v, u] < cost[u, v], in alternating odd and even passes until no swap helps.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html

# cocross.refine.adjacent_exchange

cocross.refine.adjacent_exchange(*order*, *cost*, *max_rounds=50*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/refine.html#adjacent_exchange)

Odd-even adjacent exchange on a pairwise cost matrix.

Swaps neighbours `u,v` whenever `cost[v,u]<cost[u,v]`, in alternating odd and even passes until no swap helps.

Parameters:

**order**array of int

Start order.

**cost**ndarray of shape (n, n)

`cost[u,v]`: cost of putting `u` before `v`.

**max_rounds**int, default 50

Maximum number of odd-even rounds.

Returns:

**order**ndarray

Improved order.

**gain**float

Decrease of `sum_{ubeforev}cost[u,v]` (non-negative).

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use adjacent_exchange

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
