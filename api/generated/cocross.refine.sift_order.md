> Sifting on a pairwise cost matrix: move each element to its best slot. cost[u, v]: cost of putting u before v. Maximum number of passes over all elements.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html

# cocross.refine.sift_order

cocross.refine.sift_order(*order*, *cost*, *max_rounds=10*, *groups=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/refine.html#sift_order)

Sifting on a pairwise cost matrix: move each element to its best slot.

Parameters:

**order**array of int

Start order.

**cost**ndarray of shape (n, n)

`cost[u,v]`: cost of putting `u` before `v`.

**max_rounds**int, default 10

Maximum number of passes over all elements.

**groups**array of int, optional

Group label of every element; an element then moves only inside the run of its own group around it, so groups that are runs stay runs.

Returns:

**order**ndarray

Improved order.

**gain**float

Decrease of `sum_{ubeforev}cost[u,v]` (non-negative).

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use sift_order

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
