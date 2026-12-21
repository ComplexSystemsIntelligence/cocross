> Crossings of n-ary records drawn as polylines across ordered axes. Every record (a row of a table such as case - activity - resource) is a polyline through one element of every axis, as in categorical parallel coordinates.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html

# cocross.metrics.hyperedge_crossings

cocross.metrics.hyperedge_crossings(*records*, *orders*, *axes=None*, *weight=None*, *per_gap=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#hyperedge_crossings)

Crossings of n-ary records drawn as polylines across ordered axes.

Every record (a row of a table such as case - activity - resource) is a polyline through one element of every axis, as in categorical parallel coordinates. Two polylines cross between two neighbouring axes when they swap order there; the total is the sum over the gaps. Between axes `k` and `k+1` this equals the weighted crossing number of the contingency table of the two columns, because records with the same pair of elements never cross and the weight of two crossing records is the product of their weights.

Parameters:

**records**pandas.DataFrame

One row per record; the axis columns hold element indices `0..n-1` of the axis set (integers).

**orders**dict of str to ndarray

Order of every axis (keyed by column name).

**axes**list of str, optional

Axis sequence; the keys of `orders` present in `records` by default.

**weight**str, optional

Column of record weights.

**per_gap**bool, default False

Return the crossings of every gap instead of the total.

Returns:

float or dict of (str, str) to float

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use hyperedge_crossings

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links
