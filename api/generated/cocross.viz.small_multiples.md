> One relation over time: a panel per period with stable orders. The note under a panel gives the share of element pairs of the row set swapped since the previous period;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html

# cocross.viz.small_multiples

cocross.viz.small_multiples(*models*, *relation=None*, *names=None*, ***, *common='own'*, *ncols=None*, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#small_multiples)

One relation over time: a panel per period with stable orders.

The note under a panel gives the share of element pairs of the row set swapped since the previous period; panel titles and notes shrink (and wrap) to fit the panel width.

Parameters:

**models**list of CoCross or list of (Schema, dict)

One fitted model per period (for example from [`cocross.dynamic.fit_sequence()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence)).

**relation**str, optional

Relation name, present in every period; default the first relation.

**names**sequence of str, optional

Period names.

**common**{“own”, “first”, “last”}, default “own”

Use every period’s own orders, or one period’s orders for all.

**ncols**int, optional

Panels per row (default up to 6).

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches; the panels fill it.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). Worked examples with parameter studies: [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use small_multiples

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move
