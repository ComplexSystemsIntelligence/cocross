> Cell-summed blocks for large data: the density of every cell pair. Each relation becomes a small matrix of cell pairs whose widths and heights follow the cell sizes, coloured by density (sum of weights over the number of possible…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html

# cocross.viz.aggregated

cocross.viz.aggregated(*model*, *cells=None*, *relations=None*, *n_bins=30*, ***, *ncols=None*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#aggregated)

Cell-summed blocks for large data: the density of every cell pair.

Each relation becomes a small matrix of cell pairs whose widths and heights follow the cell sizes, coloured by density (sum of weights over the number of possible links). Sets without cells are cut into `n_bins` equal runs along their order, which gives a density heat map of the ordered matrix.

Parameters:

**model**CoCross or (Schema, dict)

Fitted model or schema with orders.

**cells**Cells or dict, optional

Cells per set.

**relations**sequence of str, optional

Relations to draw (default all).

**n_bins**int, default 30

Runs per set without cells.

**ncols**int, optional

Panels per row (default up to 3).

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches; the panels fill it, and titles and values shrink to the space (values are left out below 5 points).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use aggregated

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
