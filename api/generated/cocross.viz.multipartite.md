> k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders. Neighbouring layers are joined by the links of the relations between their sets (parallel relations in different colours), one-mode relations are…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html

# cocross.viz.multipartite

cocross.viz.multipartite(*model*, ***, *layers=None*, *one_mode='arcs'*, *show_crossings=True*, *cells=None*, *labels='auto'*, *weights='width'*, *element_weights=None*, *max_links=3000*, *orientation='vertical'*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/layered.html#multipartite)

k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders.

Neighbouring layers are joined by the links of the relations between their sets (parallel relations in different colours), one-mode relations are drawn as arcs beside their layer, and the number of crossings of every relation is written in the margin above its gap. Relations between sets that are not neighbouring layers are listed in the note (repeat a set in `layers` to draw them).

Parameters:

**model**CoCross or (Schema, dict) or Schema

Fitted model or schema with orders.

**layers**sequence of str, optional

Sets from left to right (a set may appear twice); default the order that puts as many relations as possible between neighbouring layers.

**one_mode**{“arcs”, “none”}, default “arcs”

Draw one-mode relations as arcs beside their layer, or not at all.

**show_crossings**bool, default True

Dots on the crossings and counts in the margin.

**cells**Cells or dict, optional

Colour the nodes by cell.

**labels**bool or “auto”, default “auto”

Element labels; “auto” when they fit at 5 points or more.

**weights**{“width”, “shade”, “both”} or None, default “width”

How link weights are drawn.

**element_weights**None or dict, optional

Node sizes per set (default the element weights of the schema).

**max_links**int, default 3000

Draw at most this many links per relation (the heaviest).

**orientation**{“vertical”, “horizontal”}, default “vertical”

Direction of the layers.

**title**str, optional

Axes title.

**figsize**(float, float), optional

Figure size in inches.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py), [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use multipartite

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
