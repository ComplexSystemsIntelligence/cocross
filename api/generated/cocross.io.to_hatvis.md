> The schema as a hypergraph incidence dictionary. Every element of the set edges becomes a hyperedge whose nodes are the elements it is linked to (with a weight above threshold) in any relation; nodes are named "set:label".

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html

# cocross.io.to_hatvis

cocross.io.to_hatvis(*schema_or_model*, *edges=None*, *threshold=0.0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#to_hatvis)

The schema as a hypergraph incidence dictionary.

Every element of the set `edges` becomes a hyperedge whose nodes are the elements it is linked to (with a weight above `threshold`) in any relation; nodes are named `"set:label"`. This is the incidence format `{edge:[node,...]}` that the hatvis hypergraph package (and most hypergraph libraries) read. For a fitted model the hyperedges and their nodes follow the found orders.

Parameters:

**schema_or_model**Schema or CoCross

**edges**str, optional

The set whose elements are the hyperedges; default the set with the most relations (the centre of a star).

**threshold**float, default 0.0

Minimum absolute link weight.

Returns:

dict of str to list of str

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("product", "tool", np.array([[1, 0], [1, 1]]))
>>> to_hatvis(s, edges="product")
{'product[0]': ['tool:tool[0]'], 'product[1]': ['tool:tool[0]', 'tool:tool[1]']}

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
