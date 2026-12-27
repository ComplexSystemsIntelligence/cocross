> Weighted number of inversions of a sequence. Sums w[i] * w[j] over all pairs i < j with values[i] > values[j] by a vectorised bottom-up merge (no Python loop over elements).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.weighted_inversions.html

# cocross.metrics.weighted_inversions

cocross.metrics.weighted_inversions(*values*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#weighted_inversions)

Weighted number of inversions of a sequence.

Sums `w[i]*w[j]` over all pairs `i<j` with `values[i]>values[j]` by a vectorised bottom-up merge (no Python loop over elements).

Parameters:

**values**array of int

The sequence (non-negative integers, e.g. positions).

**weights**array of float, optional

Element weights; unit weights when omitted.

Returns:

float

The weighted inversion count.

Examples

```
>>> weighted_inversions(np.array([2, 0, 1]))
2.0

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
