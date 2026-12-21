> Number of anti-Robinson events of a symmetric matrix in an order. For a similarity matrix S an event is a triple i < j < k (in the order) with S[i, k] > S[i, j] or S[i, k] > S[j, k]: the values do not fall off away from the…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anti_robinson_events.html

# cocross.metrics.anti_robinson_events

cocross.metrics.anti_robinson_events(*matrix*, *order=None*, *similarity=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#anti_robinson_events)

Number of anti-Robinson events of a symmetric matrix in an order.

For a similarity matrix `S` an event is a triple `i<j<k` (in the order) with `S[i,k]>S[i,j]` or `S[i,k]>S[j,k]`: the values do not fall off away from the diagonal. For a dissimilarity the inequalities flip. O(n^3); intended for n of a few hundred.

Parameters:

**matrix**array-like or sparse, square

Symmetric similarity or dissimilarity matrix.

**order**array of int, optional

Order of the elements; identity when omitted.

**similarity**bool, default True

Whether `matrix` holds similarities (False: dissimilarities).

Returns:

int

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
