> Agreement of several orders: one minus their mean pairwise Kendall distance. Orders from restarts, resamples or periods. With dicts the result is given per set.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html

# cocross.metrics.stability

cocross.metrics.stability(*orders_list*, *undirected=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#stability)

Agreement of several orders: one minus their mean pairwise Kendall distance.

Parameters:

**orders_list**list of arrays, or list of dicts of str to arrays

Orders from restarts, resamples or periods. With dicts the result is given per set.

**undirected**bool, default False

Ignore the direction of the orders.

Returns:

float or dict of str to float

1 when all orders agree.

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use stability

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain
