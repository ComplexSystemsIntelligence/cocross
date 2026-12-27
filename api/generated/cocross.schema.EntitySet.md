> Names of the elements, in input order. Element weights (volume, importance). None means unit weights. Explained in Chapter 2, Linked tables, labelled graphs and schemas.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html

# cocross.schema.EntitySet

classcocross.schema.EntitySet(*name*, *labels*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#EntitySet)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A named set of elements.

Parameters:

**name**str

Name of the set.

**labels**list of str

Names of the elements, in input order.

**weights**ndarray of shape (n,), optional

Element weights (volume, importance). `None` means unit weights.

propertyn

Number of elements.

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use EntitySet

!

[Weighted links: transforms, heavy tails and relation weights](https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html)

Weighted links: transforms, heavy tails and relation weights

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
