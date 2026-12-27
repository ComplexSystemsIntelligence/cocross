> The schema as a graph: sets are nodes, relations are edges. Sets are boxes (name and size), relations are lines between them (a loop for a one-mode relation), whose width follows the number of links and, for a fitted model, whose…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html

# cocross.viz.schema_graph

cocross.viz.schema_graph(*schema_or_model*, *values=None*, *metric='ratio'*, ***, *pos=None*, *legend=None*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#schema_graph)

The schema as a graph: sets are nodes, relations are edges.

Sets are boxes (name and size), relations are lines between them (a loop for a one-mode relation), whose width follows the number of links and, for a fitted model, whose colour shows the crossing ratio or the tension. A star is drawn around its centre, a chain as a zigzag, a tree in levels from its centre (so that no two boxes overlap), a cycle on a circle; the drawing is stretched to fill the axes, and the font shrinks (down to 5 points) until no two boxes overlap.

Parameters:

**schema_or_model**Schema or CoCross or (Schema, dict)

A schema (edges in plain ink) or a fitted model (edges coloured).

**values**dict of str to float, optional

A value per relation name for the edge colour; overrides `metric`.

**metric**{“ratio”, “tension”}, default “ratio”

Crossing ratio (0 clean blocks, 1 random), or tension: the share of the objective carried by a relation over its share of the weight (above 1 means the relation is served worse than average).

**pos**dict of str to (float, float), optional

Positions of (some of) the sets in any units; the drawing is scaled to fill the axes, and sets without a position are placed by a spring layout around the given ones.

**legend**bool, optional

Key of the line styles of the relation roles; default only when a context or supplementary relation is present.

**title**str, optional

Axes title.

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**figsize**(float, float), optional

Figure size in inches (new figure only); the drawing fills it.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

Examples

```
>>> fig = schema_graph(model, figsize=(5, 2.8))

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). Worked examples with parameter studies: [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use schema_graph

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
