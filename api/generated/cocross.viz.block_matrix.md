> The structured block matrix (supra-adjacency) of a multipartite graph. All sets are stacked on both axes, each in its order and separated by a grid line;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html

# cocross.viz.block_matrix

cocross.viz.block_matrix(*model_or_schema*, ***, *orders=None*, *cells=None*, *sets=None*, *mode='links'*, *symmetric=True*, *labels='auto'*, *max_elements=1200*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#block_matrix)

The structured block matrix (supra-adjacency) of a multipartite graph.

All sets are stacked on both axes, each in its order and separated by a grid line; a relation between two sets fills their off-diagonal block (and, when `symmetric`, its transpose fills the mirrored block), a one-mode relation sits on the diagonal, and blocks without a relation are light grey. The arrangement of the filled blocks shows the shape of the schema: a star gives an arrowhead, a chain a block-tridiagonal matrix, a cycle a block-cyclic one, one-mode tables a block diagonal.

Parameters:

**model_or_schema**CoCross or (Schema, dict) or Schema

Fitted model or schema (input orders when no orders are known).

**orders**dict of str to sequence of int, optional

Orders that override those of the model.

**cells**Cells or dict, optional

Cells outlined in every block.

**sets**sequence of str, optional

Sets and their order along the axes; default the schema order.

**mode**{“links”, “blocks”}, default “links”

Draw every link, or only the pattern of filled blocks with the relation names (for small multiples of schema shapes).

**symmetric**bool, default True

Fill the mirrored block of every two-mode relation too.

**labels**bool or “auto”, default “auto”

Element labels; “auto” when they fit at 5 points or more.

**max_elements**int, default 1200

Above this many elements the links are summed into bins.

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use block_matrix

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas
