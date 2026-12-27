> Result of contextual_orders(). Shared order of every set. local[relation][set]: the order of a set as seen by one relation. Normalised Kendall distance of each local order from the consensus.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html

# cocross.context.ContextualOrders

classcocross.context.ContextualOrders(*consensus*, *local*, *bending*, *crossing_ratios*, *coupling*, *meta=<factory>*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#ContextualOrders)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of [`contextual_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders).

Attributes:

**consensus**dict of str to ndarray

Shared order of every set.

**local**dict of str to dict of str to ndarray

`local[relation][set]`: the order of a set as seen by one relation.

**bending**dict of str to dict of str to float

Normalised Kendall distance of each local order from the consensus.

**crossing_ratios**dict of str to float

Crossing ratio of every relation under its local orders.

**coupling**float

In the book

Explained in [Chapter 15, Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use ContextualOrders

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
