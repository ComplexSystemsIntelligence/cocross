> One relation as a heat map in its co-ordered orders. The rows and the columns are shown in their orders (a one-mode relation uses one order on both axes), the shade of a square is the link weight (a diverging pair for signed…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html

# cocross.viz.heatmap

cocross.viz.heatmap(*obj*, *row_order=None*, *col_order=None*, ***, *relation=None*, *cells=None*, *signed=None*, *labels='auto'*, *highlight_exceptions=True*, *colorbar=True*, *ax=None*, *one_mode=None*, *annotate='auto'*, *row_labels=None*, *col_labels=None*, *max_elements=1200*, *title=None*, *figsize=None*, *theme=None*, *group_cells=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#heatmap)

One relation as a heat map in its co-ordered orders.

The rows and the columns are shown in their orders (a one-mode relation uses one order on both axes), the shade of a square is the link weight (a diverging pair for signed relations, white for no link), cells are framed, and links that fall outside every cell (exceptional elements in the language of cell formation) are outlined. Labels are written when they fit at 5 points or more.

Parameters:

**obj**CoCross, (Schema, dict), Schema, Relation, array-like, sparse matrix or DataFrame

A fitted model or schema (with `relation`), one relation, or a plain table (a DataFrame gives the labels).

**row_order, col_order**sequence of int, optional

Orders (element indices first to last); default the model orders or the input order. A one-mode relation uses `row_order` on both axes.

**relation**str, optional

Relation of a model or schema; default the core relation with the most links.

**cells**Cells, dict, array or (array, array), optional

Cells to frame: a `Cells` result, `{set:cellperelement}`, or for a plain table the cell of every row and of every column.

**signed**bool, optional

Draw with the diverging pair; default from the relation (negative entries present).

**labels**bool or “auto”, default “auto”

Element labels; “auto” writes them when they fit at 5 points or more, True always (at least 5 points), False never.

**highlight_exceptions**bool or “all”, default True

Outline links outside the cells; “all” also marks the voids (empty squares inside a cell) with a small circle.

**colorbar**bool, default True

Colour bar of the weights (not drawn for binary links; signed binary links get a two-entry key instead).

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**one_mode**bool, optional

Treat a plain square table as one-mode (one order); default when it is symmetric.

**annotate**bool or “auto”, default “auto”

Write the weight in every non-empty square; “auto” for weighted tables of at most 15 x 15.

**row_labels, col_labels**sequence, optional

Labels of a plain table.

**max_elements**int, default 1200

Above this many rows plus columns the links are summed into bins.

**title**str, optional

Axes title; default the relation name with its crossings.

**figsize**(float, float), optional

Figure size in inches (new figure only).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

**group_cells**bool, default False

With `cells`, draw the rows and columns grouped by cell (cells in the order of their first member, members in their order), so that a segmentation whose cells are not runs of the order (e.g. a joint segmentation) reads as a block diagonal. Only the display changes.

Returns:

matplotlib.figure.Figure

Examples

```
>>> import numpy as np
>>> fig = heatmap(np.eye(4)[[2, 0, 3, 1]])

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use heatmap

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph

!

[Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

Cell measures and objectives, weighted and binarised

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
