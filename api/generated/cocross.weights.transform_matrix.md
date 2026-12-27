> Rescale the weights of one matrix, keeping signs. Link weights. The output has the same kind (dense or sparse). "none"; "log1p" (sign * log(1 + |w|)); "sqrt"; "rank" (rank of |w| among the links, scaled to (0, 1]);

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html

# cocross.weights.transform_matrix

cocross.weights.transform_matrix(*matrix*, *how='log1p'*, *threshold=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#transform_matrix)

Rescale the weights of one matrix, keeping signs.

Parameters:

**matrix**array-like or sparse matrix

Link weights. The output has the same kind (dense or sparse).

**how**str, default “log1p”

`"none"`; `"log1p"` (`sign*log(1+|w|)`); `"sqrt"`; `"rank"` (rank of `|w|` among the links, scaled to `(0,1]`); `"binary"` (`sign(w)`); `"row"` / `"col"` (divide by the absolute row / column sums); `"chi2"` (`w/sqrt(r_ic_j)` rescaled to the original total, the correspondence-analysis scaling); `"residual"` (standardised chi-square residuals `(p_ij-r_ic_j)/sqrt(r_ic_j)`, a dense signed matrix).

**threshold**float, optional

Entries with `|w|<=threshold` are dropped first.

Returns:

ndarray or scipy.sparse.csr_matrix

Examples

```
>>> transform_matrix(np.array([[0.0, 3.0], [-1.0, 0.0]]), "binary")
array([[ 0.,  1.],
       [-1.,  0.]])

```

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use transform_matrix

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering
