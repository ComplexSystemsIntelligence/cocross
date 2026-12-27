> An ANP network: one set per cluster, one relation per supermatrix block. Element names (or the number of elements) of every cluster.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html

# cocross.mcdm.anp_supermatrix

cocross.mcdm.anp_supermatrix(*clusters*, *blocks*, *context=()*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#anp_supermatrix)

An ANP network: one set per cluster, one relation per supermatrix block.

Parameters:

**clusters**dict of str to sequence of str or int

Element names (or the number of elements) of every cluster.

**blocks**dict of (str, str) to array-like

`blocks[(a,b)]` has shape `(n_a,n_b)`: the influence between the elements of cluster `a` and of cluster `b` (in the ANP supermatrix this is the block of rows `a` and columns `b`). `(a,a)` gives an inner-dependence (one-mode) relation. Feedback makes the schema a cycle or a general graph.

**context**sequence of (str, str)

Blocks to add with the `"context"` role (weaker pull).

Returns:

Schema

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use anp_supermatrix

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
