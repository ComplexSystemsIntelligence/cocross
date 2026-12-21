> Each relation’s share of the crossings relative to its share of weight. tension_r = ratio_r / (sum_s lambda_s ratio_s / sum_s lambda_s) over the active relations, with ratio the crossing ratio (or raw crossings when…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html

# cocross.context.tension

cocross.context.tension(*schema*, *orders*, *normalized=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#tension)

Each relation’s share of the crossings relative to its share of weight.

`tension_r=ratio_r/(sum_slambda_sratio_s/sum_slambda_s)` over the active relations, with `ratio` the crossing ratio (or raw crossings when `normalized=False`) and `lambda` the strength. 1 is an average share; above 1 the relation is strained by the others. Supplementary relations are compared with the same active mean.

Parameters:

**schema**Schema

The schema whose relations are compared.

**orders**dict of str to ndarray

Order of every set.

**normalized**bool, default True

Compare crossing ratios; with False, raw weighted crossings.

Returns:

dict of str to float

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use tension

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[Cyclic schemas: when the tables close a loop](https://complexsystemsintelligence.github.io/cocross/auto_examples/05_cyclic_schema.html)

Cyclic schemas: when the tables close a loop

!

[Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Relation weights in a star with a dominant table

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
