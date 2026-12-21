> Small multiples: one table drawn in several orders, crossings counted per panel. The table (with relation for a schema or model). Panel name and the two orders; panels appear in the dict order.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html

# cocross.viz.bipartite_compare

cocross.viz.bipartite_compare(*matrix*, *orders*, *ncols=3*, ***, *annotate=None*, *labels='auto'*, *figsize=None*, *weights='width'*, *element_weights=None*, *highlight='crossings'*, *row_labels=None*, *col_labels=None*, *relation=None*, *title=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/layered.html#bipartite_compare)

Small multiples: one table drawn in several orders, crossings counted per panel.

Parameters:

**matrix**array-like, DataFrame, Relation, Schema or CoCross

The table (with `relation` for a schema or model).

**orders**dict of str to (row_order, col_order)

Panel name and the two orders; panels appear in the dict order.

**ncols**int, default 3

Panels per row.

**annotate**{None, “positions”, “barycentres”, “crossings”}, optional

Numbers next to the nodes (see [`bipartite()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html#cocross.viz.bipartite)).

**labels**bool or “auto”, default “auto”

Element labels.

**figsize**(float, float), optional

Size of the whole figure in inches; by default it follows the table size.

**weights**{“width”, “shade”, “both”} or None, default “width”

How link weights are drawn.

**element_weights**optional

Node sizes (see [`bipartite()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html#cocross.viz.bipartite)).

**highlight**“crossings” or None, default “crossings”

Dots on the crossings.

**row_labels, col_labels**sequence, optional

Labels of a plain table.

**relation**str, optional

Relation of a schema or model.

**title**str, optional

Figure title.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
