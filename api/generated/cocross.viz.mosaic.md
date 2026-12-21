> Matrix of matrices: every relation in its block, every set in its order. The compact layout (default) draws only the blocks that hold a relation: every set is a band of rows, of columns or both, chosen so that the least area…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html

# cocross.viz.mosaic

cocross.viz.mosaic(*model*, *cells=None*, *sets=None*, ***, *mirror=True*, *labels='auto'*, *max_elements=1200*, *layout='compact'*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#mosaic)

Matrix of matrices: every relation in its block, every set in its order.

The compact layout (default) draws only the blocks that hold a relation: every set is a band of rows, of columns or both, chosen so that the least area stays empty, and every relation appears once. A star becomes one row of blocks sharing the centre’s order, a chain a staircase, and a schema with a single relation is drawn by [`heatmap()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap). The full layout puts every set on both axes, as in a multiple-domain matrix, with a one-mode relation on the diagonal and pale transposed copies. Colour intensity is the link weight relative to the strongest link of the same relation; signed relations use the two-colour diverging pair.

Parameters:

**model**CoCross or (Schema, dict) or Schema

A fitted model, or a schema with orders (input orders when missing).

**cells**Cells or dict, optional

Cells to outline (see [`cocross.cells`](https://complexsystemsintelligence.github.io/cocross/api/cells.html#module-cocross.cells)); a `{set:cellidperelement}` dict works too.

**sets**sequence of str, optional

Sets to show and their order on the axes; default all sets.

**mirror**bool, default True

Full layout only: draw the transpose of every two-mode relation, lighter, in the mirrored block.

**labels**bool or “auto”, default “auto”

Write element labels; “auto” when they fit at 5 points or more.

**max_elements**int, default 1200

Above this many elements the links are summed into bins.

**layout**{“compact”, “full”}, default “compact”

Only the blocks that hold a relation, or every set on both axes (see also [`block_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html#cocross.viz.block_matrix)).

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

Examples

```
>>> fig = mosaic(model)

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use mosaic

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table

!

[Weighted links: transforms, heavy tails and relation weights](https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html)

Weighted links: transforms, heavy tails and relation weights

!

[Signed relations: attraction, repulsion and the mirror rule](https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html)

Signed relations: attraction, repulsion and the mirror rule

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults

!

[Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Relation weights in a star with a dominant table

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
