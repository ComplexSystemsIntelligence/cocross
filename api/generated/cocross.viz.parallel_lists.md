> Sets as vertical lists in their orders, links drawn between neighbours. Fitted model or schema with orders. The columns, left to right; links are drawn between neighbouring columns that share a relation.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html

# cocross.viz.parallel_lists

cocross.viz.parallel_lists(*model*, *sets*, *bundles=None*, *sankey=False*, *max_edges=3000*, ***, *labels='auto'*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#parallel_lists)

Sets as vertical lists in their orders, links drawn between neighbours.

Parameters:

**model**CoCross or (Schema, dict)

Fitted model or schema with orders.

**sets**sequence of str

The columns, left to right; links are drawn between neighbouring columns that share a relation.

**bundles**Cells or dict, optional

Cells: links are coloured by the cell of their left end and every column gets a bar of cell segments.

**sankey**bool, default False

Curved bands whose width follows the link weight; otherwise straight lines whose opacity follows the weight.

**max_edges**int, default 3000

Keep at most this many links (the heaviest) in total.

**labels**bool or “auto”, default “auto”

Write element labels; “auto” up to 40 elements per column and when they fit at 5 points or more (the font follows the spacing).

**title**str, optional

Figure title.

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**figsize**(float, float), optional

Figure size in inches (new figure only).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
