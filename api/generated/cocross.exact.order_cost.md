> sum_{u before v} cost[u, v] for an order. Element indices, first to last. cost[u, v]: cost of putting u before v. Explained in Chapter 4, Crossings and barycentric coordinates; also used in Chapter 5.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html

# cocross.exact.order_cost

cocross.exact.order_cost(*order*, *cost*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/exact.html#order_cost)

`sum_{ubeforev}cost[u,v]` for an order.

Parameters:

**order**array of int

Element indices, first to last.

**cost**ndarray of shape (n, n)

`cost[u,v]`: cost of putting `u` before `v`.

Returns:

float

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use order_cost

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
