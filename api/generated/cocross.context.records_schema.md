> A chain schema from n-ary records (categorical parallel coordinates). Every axis column becomes a set (its distinct values, sorted, are the elements) and every pair of neighbouring axes a relation holding the contingency table of…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html

# cocross.context.records_schema

cocross.context.records_schema(*records*, *axes*, *weight=None*, *cyclic=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#records_schema)

A chain schema from n-ary records (categorical parallel coordinates).

Every axis column becomes a set (its distinct values, sorted, are the elements) and every pair of neighbouring axes a relation holding the contingency table of the records. Fitting the schema orders the axes so that the record polylines cross little; the crossings of the fitted orders are [`cocross.metrics.hyperedge_crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html#cocross.metrics.hyperedge_crossings) of the codes.

Parameters:

**records**pandas.DataFrame

One row per record (event, case, transaction).

**axes**list of str

Axis columns in drawing order.

**weight**str, optional

Column of record weights.

**cyclic**bool, default False

Also link the last axis to the first.

Returns:

**schema**Schema

**codes**pandas.DataFrame

The axis columns as element indices (and the weight column).

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use records_schema

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links
