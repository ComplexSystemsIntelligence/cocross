> Crossings divided by their random-order expectation. Near 0 means a clean block or band structure, near 1 means no more structure than a random order shows. Returns 0 when no crossing is possible.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html

# cocross.metrics.crossing_ratio

cocross.metrics.crossing_ratio(*matrix*, *row_order=None*, *col_order=None*, *signed=False*, *weighted=True*, *row_weights=None*, *col_weights=None*, *pair='product'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#crossing_ratio)

Crossings divided by their random-order expectation.

Near 0 means a clean block or band structure, near 1 means no more structure than a random order shows. Returns 0 when no crossing is possible. `row_weights` and `col_weights` give element-weighted crossings (see [`crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)); the expectation uses the same weights and the same `pair` rule.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

Link weights; zero means no link.

**row_order, col_order**array of int, optional

Orders of the two layers; identity when omitted.

**signed**bool, default False

Draw negative links to the mirror position of their column.

**weighted**bool, default True

Two crossing links cost the product of their weights.

**row_weights, col_weights**array of float, optional

Element weights of the rows and columns.

**pair**{“product”, “min”, “max”, “unit”}, default “product”

Cost of one crossing (see [`crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)).

Returns:

float

Crossings over their random-order expectation; 0 when no crossing is possible.

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use crossing_ratio

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
