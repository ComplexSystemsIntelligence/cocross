> Crossing load of every element of one set (how tangled it is). The crossing contributions of the links of an element are summed and compared with their random-order expectation;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html

# cocross.anomaly.element_scores

cocross.anomaly.element_scores(*schema*, *orders*, *set_name*, *relation=None*, *weighted=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/anomaly.html#element_scores)

Crossing load of every element of one set (how tangled it is).

The crossing contributions of the links of an element are summed and compared with their random-order expectation; an element with a high ratio sits in the wrong place for its links, or does not belong to any block.

Parameters:

**schema**Schema

**orders**CoCross or dict of str to ndarray

**set_name**str

**relation**str, optional

Only this relation; default every relation touching the set.

**weighted**bool, default True

Returns:

pandas.DataFrame

One row per element: `element`, `label`, `crossings`, `expected`, `ratio`, sorted by `ratio` (descending).

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). Worked examples with parameter studies: [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use element_scores

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table
