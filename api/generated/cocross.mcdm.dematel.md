> DEMATEL total relations as a one-mode schema. The direct influence matrix A is scaled by the larger of its largest row and column sums, X = A / s; the total relation matrix is T = X (I - X)^-1;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html

# cocross.mcdm.dematel

cocross.mcdm.dematel(*direct*, *labels=None*, *name='factor'*, *threshold=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#dematel)

DEMATEL total relations as a one-mode schema.

The direct influence matrix `A` is scaled by the larger of its largest row and column sums, `X=A/s`; the total relation matrix is `T=X(I-X)^-1`; `D` and `R` are its row and column sums. `D+R` (prominence) and `D-R` (relation: causes positive, effects negative) are returned with the schema.

Parameters:

**direct**array-like of shape (n, n)

Direct influence of factor `i` on factor `j`.

**labels**sequence of str, optional

**name**str, default “factor”

Set name.

**threshold**float or “mean”, optional

Drop the total relations below it (`"mean"`: the mean of `T`).

Returns:

**schema**Schema

One set, one one-mode relation `"total"`.

**table**pandas.DataFrame

`D`, `R`, `D+R`, `D-R` and `group` (cause / effect) per factor.

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use dematel

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
