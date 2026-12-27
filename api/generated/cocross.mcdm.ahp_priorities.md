> Priorities and consistency ratio of an AHP pairwise comparison matrix. "eigen" (Saaty) takes the principal right eigenvector of the matrix;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html

# cocross.mcdm.ahp_priorities

cocross.mcdm.ahp_priorities(*pairwise*, *method='eigen'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#ahp_priorities)

Priorities and consistency ratio of an AHP pairwise comparison matrix.

`"eigen"` (Saaty) takes the principal right eigenvector of the matrix; `"geometric"` takes the geometric mean of every row (the logarithmic least-squares solution of Crawford and Williams 1985, doi:10.1016/0022-2496(85)90002-1). Both are scaled to sum to one and coincide for a consistent matrix. The consistency ratio is Saaty’s ([`consistency_ratio()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html#cocross.mcdm.consistency_ratio)), a property of the matrix, whichever priorities are used.

Parameters:

**pairwise**array-like of shape (n, n)

Reciprocal matrix, `a_ij` = how many times `i` is preferred to `j`.

**method**{“eigen”, “geometric”}, default “eigen”

Returns:

**priorities**ndarray of shape (n,)

Summing to one.

**consistency_ratio**float

Saaty’s CR (0 for `n<=2`).

Examples

```
>>> a = [[1, 3, 5], [1/3, 1, 3], [1/5, 1/3, 1]]
>>> w, cr = ahp_priorities(a, method="geometric")
>>> w.round(3).tolist(), round(cr, 3)
([0.637, 0.258, 0.105], 0.033)

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use ahp_priorities

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
