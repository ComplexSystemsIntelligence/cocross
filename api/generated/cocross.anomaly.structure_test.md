> Permutation test of block structure through the crossing ratio. The matrix is co-ordered and its crossing ratio (crossings over their random-order expectation) recorded.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html

# cocross.anomaly.structure_test

cocross.anomaly.structure_test(*matrix_or_relation*, *n_perm=199*, *random_state=None*, ***cocross_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/anomaly.html#structure_test)

Permutation test of block structure through the crossing ratio.

The matrix is co-ordered and its crossing ratio (crossings over their random-order expectation) recorded. Under the null hypothesis the entries of every row are exchangeable, so the entries of each row are shuffled independently (row sums and the weight distribution are kept), the shuffled matrix is co-ordered the same way, and its ratio recorded. The p-value is the share of shuffled ratios at or below the observed one.

Parameters:

**matrix_or_relation**array-like, sparse matrix, DataFrame or Relation

The relation to test; a one-mode relation keeps rows and columns in one order (its rows are shuffled off the diagonal).

**n_perm**int, default 199

Number of shuffles.

**random_state**int or None

****cocross_kw**

Passed to `CoCross` (default `n_init=2`, `max_iter=15`).

Returns:

StructureTest

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use structure_test

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
