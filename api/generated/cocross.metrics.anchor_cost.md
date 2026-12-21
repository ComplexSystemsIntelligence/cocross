> Penalty of the soft anchors: how far each anchored set is from its target. For every soft anchor the cost is strength * 2 * d, with d the normalised Kendall distance between the order and the target order (so a random order costs…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html

# cocross.metrics.anchor_cost

cocross.metrics.anchor_cost(*schema*, *orders*, *normalized=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#anchor_cost)

Penalty of the soft anchors: how far each anchored set is from its target.

For every soft anchor the cost is `strength*2*d`, with `d` the normalised Kendall distance between the order and the target order (so a random order costs about `strength`, like a crossing ratio of 1). With `normalized=False` it is scaled by the expected crossings of the set’s active relations. Fixed anchors cost nothing (they are never moved).

Parameters:

**schema**Schema

The schema.

**orders**dict of str to ndarray

Order of every set (element indices first to last).

**normalized**bool, default True

Keep the cost on the crossing-ratio scale.

Returns:

float

Total cost of the soft anchors.

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). Worked examples with parameter studies: [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use anchor_cost

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
