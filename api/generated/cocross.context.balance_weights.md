> Tune relation weights until every relation carries a similar tension. Each step fits CoCross, then multiplies the weight of every active relation by tension ** eta (strained relations pull harder next time) and rescales the…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html

# cocross.context.balance_weights

cocross.context.balance_weights(*schema*, *n_iter=3*, *eta=1.0*, ***cocross_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#balance_weights)

Tune relation weights until every relation carries a similar tension.

Each step fits `CoCross`, then multiplies the weight of every active relation by `tension**eta` (strained relations pull harder next time) and rescales the weights to their original total.

Parameters:

**schema**Schema

The schema.

**n_iter**int, default 3

Number of fit-and-reweight steps.

**eta**float, default 1.0

Exponent of the tension in the update.

****cocross_kw**

Passed to `CoCross`.

Returns:

Schema

A copy with new relation weights.

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). Worked examples with parameter studies: [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use balance_weights

!

[Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Relation weights in a star with a dominant table
