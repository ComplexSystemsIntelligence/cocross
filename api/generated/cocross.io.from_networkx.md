> Build a schema from a typed graph. Every node carries its entity set in the attribute type_attr.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html

# cocross.io.from_networkx

cocross.io.from_networkx(*G*, *type_attr='type'*, *weight='weight'*, *relation_attr=None*, *label_attr='label'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_networkx)

Build a schema from a typed graph.

Every node carries its entity set in the attribute `type_attr`. The edges between nodes of types `a` and `b` become the relation `a-b` (in the order the types are first met, or in the direction of the edges of a directed graph); edges inside one type become a one-mode relation. With `relation_attr` the edges are further split by that attribute (parallel relations).

Parameters:

**G**networkx.Graph, DiGraph, MultiGraph or MultiDiGraph

**type_attr**str, default “type”

Node attribute naming the entity set.

**weight**str, default “weight”

Edge attribute with the link weight (1 when missing). Parallel edges of a multigraph are summed.

**relation_attr**str, optional

Edge attribute naming the relation.

**label_attr**str, optional, default “label”

Node attribute with the element label; the node itself when missing.

Returns:

Schema

Examples

```
>>> import networkx as nx
>>> G = nx.Graph()
>>> G.add_node("m1", type="machine"); G.add_node("p1", type="part")
>>> G.add_edge("m1", "p1", weight=2.0)
>>> from_networkx(G).relations[0].matrix.toarray()
array([[2.]])

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
