> Measure of effectiveness (bond energy) of an ordered matrix. McCormick, Schweitzer and White (1972) score an arrangement by ME = 1/2 sum_ij a_ij (a_i,j-1 + a_i,j+1 + a_i-1,j + a_i+1,j), which is the sum of the products of…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html

# cocross.metrics.bond_energy

cocross.metrics.bond_energy(*matrix*, *row_order=None*, *col_order=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#bond_energy)

Measure of effectiveness (bond energy) of an ordered matrix.

McCormick, Schweitzer and White (1972) score an arrangement by `ME=1/2sum_ija_ij(a_i,j-1+a_i,j+1+a_i-1,j+a_i+1,j)`, which is the sum of the products of horizontally and vertically adjacent entries (each adjacent pair once). Large values mean that big entries sit next to big entries; the horizontal part depends only on the column order and the vertical part only on the row order. The values are used as given; for a signed matrix pass `abs(matrix)` to get the classical measure.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

The matrix to score.

**row_order, col_order**array of int, optional

Orders of the rows and columns; identity when omitted.

Returns:

float

The bond energy of the reordered matrix.

References

McCormick, W. T., Schweitzer, P. J. and White, T. W. (1972). Problem decomposition and data reorganization by a clustering technique. *Operations Research* 20(5), 993-1009. doi:10.1287/opre.20.5.993

Examples

```
>>> bond_energy(np.array([[1, 1], [0, 1]]))
2.0

```

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
