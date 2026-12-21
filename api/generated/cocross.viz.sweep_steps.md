> The barycentre heuristic step by step: a row of two-layer drawings. The first panel shows the start orders;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html

# cocross.viz.sweep_steps

cocross.viz.sweep_steps(*matrix*, ***, *n_steps=4*, *start=None*, *method='barycenter'*, *first='rows'*, *relation=None*, *row_labels=None*, *col_labels=None*, *labels='auto'*, *ncols=None*, *title=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/layered.html#sweep_steps)

The barycentre heuristic step by step: a row of two-layer drawings.

The first panel shows the start orders; every further panel shows the drawing after one half-step, in which one layer is kept fixed and the other is re-sorted by the barycentres of its elements (the weighted mean position of their partners; `method="median"` takes the weighted median). The fixed layer carries its positions (1 = first) and the moved layer its barycentres, so every number can be checked by hand; the first panel shows the barycentres before they are sorted. Elements without links keep their place; ties keep their previous order.

Parameters:

**matrix**array-like, DataFrame, Relation, Schema or CoCross

The table (with `relation` for a schema or model).

**n_steps**int, default 4

Number of half-steps.

**start**(row_order, col_order), optional

Start orders; default the input order.

**method**{“barycenter”, “barycentre”, “median”}, default “barycenter”

Sorting key of a half-step.

**first**{“rows”, “columns”}, default “rows”

The layer moved in the first half-step.

**relation**str, optional

Relation of a schema or model.

**row_labels, col_labels**sequence, optional

Labels of a plain table.

**labels**bool or “auto”, default “auto”

Element labels.

**ncols**int, optional

Panels per row; default one row up to four panels, otherwise two rows.

**title**str, optional

Figure title.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

Examples

```
>>> import numpy as np
>>> fig = sweep_steps(np.array([[1, 0, 1], [0, 1, 0], [1, 1, 0]]), n_steps=2)

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
