> Crossings of one relation under a dict of orders. Order of every set (element indices first to last). Return the crossing ratio instead of the weighted crossings.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html

# cocross.metrics.relation_crossings

cocross.metrics.relation_crossings(*relation*, *orders*, *normalized=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#relation_crossings)

Crossings of one relation under a dict of orders.

Parameters:

**relation**Relation

The relation.

**orders**dict of str to ndarray

Order of every set (element indices first to last).

**normalized**bool, default False

Return the crossing ratio instead of the weighted crossings.

Returns:

float

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use relation_crossings

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links
