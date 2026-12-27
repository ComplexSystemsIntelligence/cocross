> Convert a schema into a typed networkx graph. Nodes are "set:label" strings with attributes type (the set), label, weight (element weight, when given) and, for a fitted model, position (place in the found order).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html

# cocross.io.to_networkx

cocross.io.to_networkx(*schema_or_model*, *include='all'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#to_networkx)

Convert a schema into a typed networkx graph.

Nodes are `"set:label"` strings with attributes `type` (the set), `label`, `weight` (element weight, when given) and, for a fitted model, `position` (place in the found order). Every non-zero entry of a relation is an edge with attributes `weight` and `relation`. A [`networkx.MultiGraph`](https://networkx.org/documentation/stable/reference/classes/multigraph.html#networkx.MultiGraph) is returned when two relations join the same pair of sets; otherwise a [`networkx.Graph`](https://networkx.org/documentation/stable/reference/classes/graph.html#networkx.Graph).

Parameters:

**schema_or_model**Schema or CoCross

**include**{“all”, “active”}, default “all”

`"active"` leaves out supplementary relations.

Returns:

networkx.Graph or networkx.MultiGraph

Examples

```
>>> from cocross.datasets import make_chain
>>> s, _ = make_chain((4, 3, 2), n_blocks=2, random_state=0)
>>> G = to_networkx(s)
>>> G.number_of_nodes()
9

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
