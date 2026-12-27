> Agreement of two orders, direction-free: the absolute Kendall rank correlation of the positions. Orders (element indices, first to last). In [0, 1]; 1 when one order is the other or its reversal.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html

# cocross.datasets.order_agreement

cocross.datasets.order_agreement(*found*, *planted*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#order_agreement)

Agreement of two orders, direction-free: the absolute Kendall rank correlation of the positions.

Parameters:

**found, planted**ndarray of int

Orders (element indices, first to last).

Returns:

float

In `[0,1]`; 1 when one order is the other or its reversal.

Examples

```
>>> import numpy as np
>>> order_agreement(np.array([2, 1, 0]), np.array([0, 1, 2]))
1.0

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use order_agreement

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering
