> Normalised Kendall distance of two orders of the same elements. The share of element pairs that the two orders put in opposite order: 0 for equal orders, 1 for reversed ones.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html

# cocross.metrics.kendall_distance

cocross.metrics.kendall_distance(*order1*, *order2*, *undirected=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#kendall_distance)

Normalised Kendall distance of two orders of the same elements.

The share of element pairs that the two orders put in opposite order: 0 for equal orders, 1 for reversed ones.

Parameters:

**order1, order2**array of int

Orders (element indices first to last).

**undirected**bool, default False

Treat an order and its reverse as equal (seriation has no direction): returns `min(d,1-d)`.

Returns:

float

The distance, in `[0,1]` (`[0,0.5]` when `undirected`).

Examples

```
>>> kendall_distance(np.array([0, 1, 2]), np.array([2, 1, 0]))
1.0

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use kendall_distance

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Relation weights in a star with a dominant table
