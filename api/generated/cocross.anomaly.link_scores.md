> Crossing contribution of every link of the relations of a schema. A fitted model or the orders of the sets. Only this relation; default all. Sort by ratio (descending).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html

# cocross.anomaly.link_scores

cocross.anomaly.link_scores(*schema*, *orders*, *relation=None*, *weighted=True*, *sort=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/anomaly.html#link_scores)

Crossing contribution of every link of the relations of a schema.

Parameters:

**schema**Schema

**orders**CoCross or dict of str to ndarray

A fitted model or the orders of the sets.

**relation**str, optional

Only this relation; default all.

**weighted**bool, default True

**sort**bool, default True

Sort by `ratio` (descending).

Returns:

pandas.DataFrame

One row per link: `relation`, `source`, `target` (element indices), `source_label`, `target_label`, `weight`, `crossings` (the drop of the total crossing weight without the link), `expected` (its mean under random orders: half the weight of the links sharing no end with it, times its own weight) and `ratio` (`crossings/expected`).

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). Worked examples with parameter studies: [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use link_scores

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table
