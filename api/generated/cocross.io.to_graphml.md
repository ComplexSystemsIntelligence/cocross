> Write a schema (or a fitted model) as GraphML. The graph is the one of to_networkx(); Gephi, yEd and Cytoscape read it with the node types, labels, positions and edge weights.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html

# cocross.io.to_graphml

cocross.io.to_graphml(*schema_or_model*, *path*, *include='all'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#to_graphml)

Write a schema (or a fitted model) as GraphML.

The graph is the one of [`to_networkx()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html#cocross.io.to_networkx); Gephi, yEd and Cytoscape read it with the node types, labels, positions and edge weights.

Parameters:

**schema_or_model**Schema or CoCross

**path**str or path-like

**include**{“all”, “active”}, default “all”

Returns:

str

The path written.

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use to_graphml

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices
