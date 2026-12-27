> TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981). Each criterion column is divided by its Euclidean norm (vector normalisation, r_ij = x_ij / sqrt(sum_i x_ij**2)) and multiplied by its weight.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html

# cocross.mcdm.topsis

cocross.mcdm.topsis(*performance*, *weights=None*, *maximise=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#topsis)

TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981).

Each criterion column is divided by its Euclidean norm (vector normalisation, `r_ij=x_ij/sqrt(sum_ix_ij**2)`) and multiplied by its weight. The ideal alternative takes the best value of every column (largest for a benefit criterion, smallest for a cost criterion), the anti-ideal the worst. `d_plus` and `d_minus` are the Euclidean distances to them and the closeness `d_minus/(d_plus+d_minus)` is 1 for the ideal and 0 for the anti-ideal; higher is better.

Parameters:

**performance**array-like or DataFrame of shape (n_alternatives, n_criteria)

The decision matrix (raw values; costs are not to be negated).

**weights**array-like of shape (n_criteria,), optional

Normalised to sum one; equal when omitted.

**maximise**bool or sequence of bool, optional

Benefit (True, default) or cost (False) criteria.

Returns:

pandas.DataFrame

`d_plus`, `d_minus`, `closeness` and `rank` (1 = best) per alternative.

References

Hwang, C.-L. and Yoon, K. (1981). *Multiple Attribute Decision Making: Methods and Applications.* Lecture Notes in Economics and Mathematical Systems 186, Springer. doi:10.1007/978-3-642-48318-9

Examples

Two benefit criteria with equal weight. After normalisation and weighting, `b` = (0.401, 0.436) is best on both, so it is the ideal; the anti-ideal is (0.134, 0.109). `a` lies 0.345 from the ideal and 0.109 from the anti-ideal, closeness 0.109 / 0.454 = 0.240.

```
>>> t = topsis([[1, 2], [3, 4], [2, 1]])
>>> t["closeness"].round(3).tolist(), t["rank"].tolist()
([0.24, 1.0, 0.274], [3, 1, 2])

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use topsis

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
