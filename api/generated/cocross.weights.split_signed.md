> Split a signed matrix into its attractive and repulsive parts. Both non-negative; matrix = positive - negative. Explained in Chapter 7, Weights, signs and uncertainty in multipartite networks.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html

# cocross.weights.split_signed

cocross.weights.split_signed(*matrix*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#split_signed)

Split a signed matrix into its attractive and repulsive parts.

Parameters:

**matrix**array-like or sparse

Signed link weights.

Returns:

**positive, negative**scipy.sparse.csr_matrix

Both non-negative; `matrix=positive-negative`.

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use split_signed

!

[Signed relations: attraction, repulsion and the mirror rule](https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html)

Signed relations: attraction, repulsion and the mirror rule

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain
