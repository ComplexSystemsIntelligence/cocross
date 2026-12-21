> One relation in its input order and in the co-ordered order, side by side. The schema in input order. Fitted model, or the orders themselves. Relation name; default the core relation with the most links.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html

# cocross.viz.before_after

cocross.viz.before_after(*schema*, *model*, *relation=None*, ***, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#before_after)

One relation in its input order and in the co-ordered order, side by side.

Parameters:

**schema**Schema

The schema in input order.

**model**CoCross or dict of str to ndarray

Fitted model, or the orders themselves.

**relation**str, optional

Relation name; default the core relation with the most links.

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches; the two panels fill it (squares need not stay square) and the labels follow the space per element.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use before_after

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table
