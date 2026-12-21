> Limit priorities of an ANP supermatrix (Cesaro mean of its powers). As in anp_supermatrix(); blocks[(a, b)] is the supermatrix block of rows a and columns b.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html

# cocross.mcdm.anp_limit_priorities

cocross.mcdm.anp_limit_priorities(*clusters*, *blocks*, *cluster_weights=None*, *max_power=1000*, *tol=1e-12*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#anp_limit_priorities)

Limit priorities of an ANP supermatrix (Cesaro mean of its powers).

Parameters:

**clusters, blocks**

As in [`anp_supermatrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html#cocross.mcdm.anp_supermatrix); `blocks[(a,b)]` is the supermatrix block of rows `a` and columns `b`.

**cluster_weights**dict of (str, str) to float, optional

Weights of the blocks; by default every column is simply normalised.

**max_power**int, default 1000

**tol**float, default 1e-12

Returns:

dict of str to ndarray

Priorities of every cluster’s elements (normalised within the cluster).

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use anp_limit_priorities

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
