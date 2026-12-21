> Radial (hive) layout: one axis per set around the centre, for cyclic schemas. Elements sit on their set’s axis from the centre outwards in their order, and every link is a curve between two axes;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html

# cocross.viz.radial

cocross.viz.radial(*model*, *sets=None*, *cells=None*, ***, *labels='auto'*, *max_edges=3000*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#radial)

Radial (hive) layout: one axis per set around the centre, for cyclic schemas.

Elements sit on their set’s axis from the centre outwards in their order, and every link is a curve between two axes; two links between adjacent axes cross exactly when they cross in the two-layer drawing, so a cycle of relations closes without breaking any of them.

Parameters:

**model**CoCross or (Schema, dict)

Fitted model or schema with orders.

**sets**sequence of str, optional

Sets clockwise from the top; default follows the cycle of the schema.

**cells**Cells or dict, optional

Links coloured by the cell of their source element.

**labels**bool or “auto”, default “auto”

Element labels along the axes; “auto” up to 18 per set. The font follows the spacing of the elements (at least 5 points); when they are too close, every second (third) label is written, and labels near the centre are shortened or left out where the neighbouring axis leaves no room.

**max_edges**int, default 3000

Keep at most this many links (the heaviest).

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

## Examples that use radial

!

[Cyclic schemas: when the tables close a loop](https://complexsystemsintelligence.github.io/cocross/auto_examples/05_cyclic_schema.html)

Cyclic schemas: when the tables close a loop
