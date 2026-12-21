> Two-layer drawing of one relation with every crossing marked. The rows sit on one layer and the columns on a parallel layer, each in its order, and every link is a straight line.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html

# cocross.viz.bipartite

cocross.viz.bipartite(*obj*, *row_order=None*, *col_order=None*, ***, *relation=None*, *orientation='vertical'*, *highlight='crossings'*, *annotate=None*, *weights='width'*, *element_weights=None*, *labels='auto'*, *cells=None*, *ax=None*, *signed=None*, *one_mode=None*, *row_labels=None*, *col_labels=None*, *max_links=4000*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/layered.html#bipartite)

Two-layer drawing of one relation with every crossing marked.

The rows sit on one layer and the columns on a parallel layer, each in its order, and every link is a straight line. Two links cross exactly when their ends come in opposite orders on the two layers; each crossing is marked with a small dot and the count is written in the title, so the drawing shows what the crossing number of an order counts. Node size can follow element weights (volumes, capacities), line width or shade the link weights; negative links of a signed relation are dashed in the second colour (their crossings follow the mirror rule and are not dotted).

Parameters:

**obj**CoCross, (Schema, dict), Schema, Relation, array-like or DataFrame

A fitted model or schema (with `relation`), one relation, or a plain table (a DataFrame gives the labels).

**row_order, col_order**sequence of int, optional

Orders of the two layers (element indices first to last); default the model orders or the input order.

**relation**str, optional

Relation of a model or schema; default the core relation with the most links.

**orientation**{“vertical”, “horizontal”}, default “vertical”

Direction of the two layers: vertical layers side by side (rows left, columns right) or horizontal layers (rows on top, columns below).

**highlight**“crossings”, None or sequence of str, default “crossings”

Mark every crossing with a dot; None draws no dots; a list of element labels emphasises the links of those elements and dots only the crossings they take part in.

**annotate**{None, “positions”, “barycentres”, “crossings”}, optional

Write next to every node its position (1 = first), its barycentre (the weighted mean position of its partners on the other layer) or the number of crossings its links take part in.

**weights**{“width”, “shade”, “both”} or None, default “width”

How link weights are drawn (binary links are drawn plainly).

**element_weights**None, “degree”, dict, (array, array) or array, optional

Node size: default the element weights of the schema sets (equal size when there are none); “degree” uses the weighted degree.

**labels**bool or “auto”, default “auto”

Element labels; “auto” when they fit at 5 points or more.

**cells**Cells, dict or (array, array), optional

Colour the nodes by cell.

**ax**matplotlib Axes, optional

Draw into this axes.

**signed**bool, optional

Treat negative entries as repulsive links; default from the relation.

**one_mode**bool, optional

For a plain square table: draw one set on both layers with one order.

**row_labels, col_labels**sequence, optional

Labels of a plain table.

**max_links**int, default 4000

Draw at most this many links (the heaviest).

**title**str, optional

Axes title; default the crossing count.

**figsize**(float, float), optional

Figure size in inches (new figure only).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

Examples

```
>>> import numpy as np
>>> fig = bipartite(np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0]]), annotate="positions")

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use bipartite

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
