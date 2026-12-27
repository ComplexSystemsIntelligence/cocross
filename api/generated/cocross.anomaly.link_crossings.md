> Crossing weight of every link of a two-layer drawing. Orders of the two layers; identity when omitted. Draw negative links to the mirror position of their column, as in cocross.metrics.crossings().

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html

# cocross.anomaly.link_crossings

cocross.anomaly.link_crossings(*matrix*, *row_order=None*, *col_order=None*, *signed=False*, *weighted=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/anomaly.html#link_crossings)

Crossing weight of every link of a two-layer drawing.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

**row_order, col_order**array of int, optional

Orders of the two layers; identity when omitted.

**signed**bool, default False

Draw negative links to the mirror position of their column, as in [`cocross.metrics.crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings).

**weighted**bool, default True

Weight crossings by the product of the link weights.

Returns:

**rows, cols**ndarray of int

Element indices of the links.

**weights**ndarray

Link weights (as stored, signed).

**contribution**ndarray

Crossing weight of every link; their sum is twice the total.

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). Worked examples with parameter studies: [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use link_crossings

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table
