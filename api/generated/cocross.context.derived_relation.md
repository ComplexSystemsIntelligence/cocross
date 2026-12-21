> Compose a chain A-B-C into an A-C matrix: W_AC = W_AB @ W_BC. Set names; relations a-b and b-c may be stored either way round. Names of the relations to use when several link the same sets.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html

# cocross.context.derived_relation

cocross.context.derived_relation(*schema*, *a*, *b*, *c*, *first=None*, *second=None*, *normalize='none'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#derived_relation)

Compose a chain `A-B-C` into an `A-C` matrix: `W_AC=W_AB@W_BC`.

Parameters:

**schema**Schema

**a, b, c**str

Set names; relations `a-b` and `b-c` may be stored either way round.

**first, second**str, optional

Names of the relations to use when several link the same sets.

**normalize**{“none”, “row”, “mean”}, default “none”

`"row"` divides `W_AB` by its absolute row sums first (an average over the middle set), `"mean"` divides by the size of `b`.

Returns:

scipy.sparse.csr_matrix of shape (n_a, n_c)

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
