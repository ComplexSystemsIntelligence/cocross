> A copy of a schema with transformed relation weights. Relations to transform (all by default). New schema; sets and anchors are shared, matrices are new.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html

# cocross.weights.apply_transform

cocross.weights.apply_transform(*schema*, *how='log1p'*, *relations=None*, *threshold=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#apply_transform)

A copy of a schema with transformed relation weights.

Parameters:

**schema**Schema

**how**str, default “log1p”

See [`transform_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix).

**relations**list of str, optional

Relations to transform (all by default).

**threshold**float, optional

Returns:

Schema

New schema; sets and anchors are shared, matrices are new.

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use apply_transform

!

[Weighted links: transforms, heavy tails and relation weights](https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html)

Weighted links: transforms, heavy tails and relation weights
