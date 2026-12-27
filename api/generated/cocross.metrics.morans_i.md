> Moran’s I of the ordered matrix on its grid (rook neighbours). Spatial autocorrelation of the entries: high when similar values sit next to each other (blocks), about -1 / (N - 1) for a random arrangement.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.morans_i.html

# cocross.metrics.morans_i

cocross.metrics.morans_i(*matrix*, *row_order=None*, *col_order=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#morans_i)

Moran’s I of the ordered matrix on its grid (rook neighbours).

Spatial autocorrelation of the entries: high when similar values sit next to each other (blocks), about `-1/(N-1)` for a random arrangement.

`I=(N/W)*sum_{p~q}(z_pz_q)/sum_pz_p^2` with `z` the entries minus their mean, `p~q` the ordered pairs of horizontally or vertically adjacent cells and `W` their number.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

The matrix to score.

**row_order, col_order**array of int, optional

Orders of the rows and columns; identity when omitted.

Returns:

float

Moran’s I of the reordered matrix.

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
