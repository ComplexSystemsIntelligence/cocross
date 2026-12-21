> Normalised Kendall distance between consecutive orders. Orders per period. With fitted models the elements are matched by label and only elements present in both periods count; with plain dicts the sets must keep their size.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html

# cocross.dynamic.temporal_drift

cocross.dynamic.temporal_drift(*orders_list*, *set_name=None*, *undirected=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/dynamic.html#temporal_drift)

Normalised Kendall distance between consecutive orders.

Parameters:

**orders_list**list of dict or list of fitted CoCross

Orders per period. With fitted models the elements are matched by label and only elements present in both periods count; with plain dicts the sets must keep their size.

**set_name**str, optional

One set; all sets present everywhere by default.

**undirected**bool, default False

Ignore a reversal.

Returns:

ndarray of shape (T - 1,), or dict of str to such arrays

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use temporal_drift

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move
