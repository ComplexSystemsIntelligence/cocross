> Goal-oriented component maps: one panel per variable, ordered panels. Every panel shows one variable along the common object order (top to bottom), so variables that move together look alike.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html

# cocross.viz.component_maps

cocross.viz.component_maps(*X*, *labels=None*, *goal=None*, *row_order=None*, *cells=None*, *ncols=None*, *extra=None*, ***, *on=None*, *second=None*, *object_labels=None*, *balance=True*, *max_panels=40*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#component_maps)

Goal-oriented component maps: one panel per variable, ordered panels.

Every panel shows one variable along the common object order (top to bottom), so variables that move together look alike. Panels are ordered so that neighbours have few crossings between their rank orders; with a goal the goal panel is in the centre and the others sit left or right of it by their SRD distance (see [`component_order()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html#cocross.viz.component_order)). Context panels (`extra`) use the same object order and a lighter dashed frame; cell boundaries are drawn identically on every panel.

Parameters:

**X**DataFrame, array of shape (n_objects, n_variables), (array, labels) pair, or CoCross

The data. A fitted model with `on` gives the matrices of every relation of set `on` side by side (one variable per element of the other sets).

**labels**sequence of str, optional

Variable names for an array.

**goal**str or int, optional

Goal variable: centre panel, and the default object order.

**row_order**sequence of int, optional

Common object order; default the model order of `on`, else the goal ranking (highest first), else the first principal component.

**cells**Cells or dict or array, optional

Cells of the objects: an assignment per object or cut positions.

**ncols**int, optional

Panels per row; default all in one row up to 9 panels.

**extra**DataFrame or array, optional

Context variables (same objects), drawn after the ordered panels.

**on**str, optional

Set of the objects when `X` is a model.

**second**dict of str to array of shape (n_objects, m), optional

A second axis per variable (time, another set): the panel becomes a heat strip with `m` columns.

**object_labels**sequence of str, optional

Object names (default the DataFrame index).

**balance**bool, default True

Even split of panels around the goal.

**max_panels**int, default 40

Keep at most this many variables: those nearest the goal (by SRD), or the most variable ones without a goal.

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches; the panels fill it, and titles and labels shrink to the panel size (at least 5 points, else not written).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use component_maps

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps
