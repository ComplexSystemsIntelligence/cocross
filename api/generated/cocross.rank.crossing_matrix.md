> Pairwise crossing costs of the free layer against a fixed layer. C[i, j] is the weighted number of crossings between the links of row i and the links of row j when i is placed before j and the columns stay in fixed_order.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.crossing_matrix.html

# cocross.rank.crossing_matrix

cocross.rank.crossing_matrix(*matrix*, *fixed_order=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#crossing_matrix)

Pairwise crossing costs of the free layer against a fixed layer.

`C[i,j]` is the weighted number of crossings between the links of row `i` and the links of row `j` when `i` is placed before `j` and the columns stay in `fixed_order`. Minimising the sum of `C[i,j]` over the pairs of an order of the rows is the linear ordering form of one-sided crossing minimisation.

Parameters:

**matrix**array-like or sparse matrix of shape (n_free, n_fixed)

Link weights; rows are the free layer. Absolute values are used.

**fixed_order**sequence of int, optional

Order of the columns; identity when omitted.

Returns:

ndarray of shape (n_free, n_free)

The cost matrix (zero diagonal).

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use crossing_matrix

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics
