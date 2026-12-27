> Pairwise crossing matrix of the free layer. Order of the fixed layer (the columns when side="row"). Draw negative links to the mirrored column (only with side="row", where the cost stays pairwise).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html

# cocross.exact.crossing_matrix

cocross.exact.crossing_matrix(*matrix*, *fixed_order*, *side='row'*, *signed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/exact.html#crossing_matrix)

Pairwise crossing matrix of the free layer.

Parameters:

**matrix**array-like or sparse, shape (n_rows, n_cols)

Link weights.

**fixed_order**array of int

Order of the fixed layer (the columns when `side="row"`).

**side**{“row”, “col”}, default “row”

Which layer is free.

**signed**bool, default False

Draw negative links to the mirrored column (only with `side="row"`, where the cost stays pairwise).

Returns:

ndarray of shape (n_free, n_free)

`C[i,j]` = weighted crossings between the links of `i` and `j` when `i` precedes `j`.

Examples

```
>>> crossing_matrix(np.array([[0, 1], [1, 0]]), np.array([0, 1]))
array([[0., 1.],
       [0., 0.]])

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use crossing_matrix

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics
