> Pairwise crossing matrix of the rows of matrix against fixed columns. C[u, v] is the weighted number of crossings between the links of rows u and v when u is placed before v.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html

# cocross.refine.pairwise_cost

cocross.refine.pairwise_cost(*matrix*, *other_order*, *signed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/refine.html#pairwise_cost)

Pairwise crossing matrix of the rows of `matrix` against fixed columns.

`C[u,v]` is the weighted number of crossings between the links of rows `u` and `v` when `u` is placed before `v`. Negative links of a signed relation are drawn to the mirrored column.

Parameters:

**matrix**array-like or sparse, shape (n, k)

Free layer on the rows.

**other_order**array of int

Order of the fixed columns.

**signed**bool, default False

Returns:

ndarray of shape (n, n)

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use pairwise_cost

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
