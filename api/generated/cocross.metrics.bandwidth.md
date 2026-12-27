> Bandwidth (or mean band) of a one-mode matrix in an order. The largest |pos(i) - pos(j)| over off-diagonal links, or its weighted mean (a profile-like score).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bandwidth.html

# cocross.metrics.bandwidth

cocross.metrics.bandwidth(*matrix*, *order=None*, *kind='max'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#bandwidth)

Bandwidth (or mean band) of a one-mode matrix in an order.

Parameters:

**matrix**array-like or sparse, square

**order**array of int, optional

**kind**{“max”, “mean”}, default “max”

The largest `|pos(i)-pos(j)|` over off-diagonal links, or its weighted mean (a profile-like score).

Returns:

float

The bandwidth (`kind="max"`) or mean band (`kind="mean"`).

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
