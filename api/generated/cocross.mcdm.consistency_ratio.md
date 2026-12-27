> Saaty’s consistency ratio of a pairwise comparison matrix. The principal eigenvalue lambda_max of a positive reciprocal matrix is at least n and equals n exactly when the judgements are consistent (a_ij a_jk = a_ik).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html

# cocross.mcdm.consistency_ratio

cocross.mcdm.consistency_ratio(*pairwise*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#consistency_ratio)

Saaty’s consistency ratio of a pairwise comparison matrix.

The principal eigenvalue `lambda_max` of a positive reciprocal matrix is at least `n` and equals `n` exactly when the judgements are consistent (`a_ija_jk=a_ik`). The consistency index is `CI=(lambda_max-n)/(n-1)` and the ratio divides it by the random index `RI(n)`, the mean `CI` of random reciprocal matrices (`RANDOM_INDEX`, Saaty’s table; 1.51 above ten items). Saaty’s rule of thumb accepts `CR<=0.1`.

Parameters:

**pairwise**array-like of shape (n, n)

Reciprocal matrix, `a_ij` = how many times `i` is preferred to `j`.

Returns:

float

The consistency ratio (0 for `n<=2`, which is always consistent).

References

Saaty, T. L. (1977). A scaling method for priorities in hierarchical structures. *J. Mathematical Psychology* 15(3), 234-281. doi:10.1016/0022-2496(77)90033-5

Saaty, T. L. (1990). How to make a decision: the analytic hierarchy process. *European J. Operational Research*. doi:10.1016/0377-2217(90)90057-i

Examples

One inconsistent judgement: A is 2 times B, B is 2 times C, but A only 2 times C. `lambda_max=3.054`, `CI=0.027`, `CR=0.027/0.58`.

```
>>> round(consistency_ratio([[1, 2, 2], [1/2, 1, 2], [1/2, 1/2, 1]]), 3)
0.046
>>> consistency_ratio([[1, 2, 4], [1/2, 1, 2], [1/4, 1/2, 1]]) < 1e-12
True

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use consistency_ratio

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
