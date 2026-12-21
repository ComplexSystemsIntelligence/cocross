> Expected crossing weight when both layers are ordered at random. Two links that share no end cross with probability one half, so the expectation is half the cost of the disjoint pairs.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html

# cocross.metrics.expected_crossings

cocross.metrics.expected_crossings(*matrix*, *weighted=True*, *pair='product'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#expected_crossings)

Expected crossing weight when both layers are ordered at random.

Two links that share no end cross with probability one half, so the expectation is half the cost of the disjoint pairs. For the product rule this is `(S**2-sumr_i**2-sumc_j**2+sumw**2)/4` with `S` the total weight, `r` and `c` the row and column sums; for `"min"` and `"max"` the pair sums over all links, over links sharing a row and over links sharing a column are taken from the sorted weights.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

Link weights; zero means no link.

**weighted**bool, default True

Weight a pair of links by the product of their weights; with False every link counts 1.

**pair**{“product”, “min”, “max”, “unit”}, default “product”

Cost of one crossing (see [`crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)).

Returns:

float

The expected (weighted) crossing number under random orders.

Examples

```
>>> expected_crossings(np.eye(3))
1.5

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use expected_crossings

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
