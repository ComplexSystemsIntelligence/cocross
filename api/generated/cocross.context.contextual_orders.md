> Per-relation local orders tied to a consensus order. 0: every relation ordered alone; 1: one shared order.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html

# cocross.context.contextual_orders

cocross.context.contextual_orders(*schema*, *coupling=0.5*, *n_iter=2*, *consensus=None*, ***cocross_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#contextual_orders)

Per-relation local orders tied to a consensus order.

Parameters:

**schema**Schema

**coupling**float in [0, 1], default 0.5

0: every relation ordered alone; 1: one shared order. The local fit of a relation anchors each of its sets to the consensus with strength `coupling/(1-coupling)` (a fixed anchor at 1).

**n_iter**int, default 2

Alternations: local orders, then the consensus as the strength weighted mean position (Borda) of the local orders.

**consensus**dict, optional

Start consensus; by default a `CoCross` fit.

****cocross_kw**

Passed to every `CoCross` (e.g. `random_state`).

Returns:

ContextualOrders

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use contextual_orders

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
