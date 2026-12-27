> New order of one set from the weighted medians of neighbour positions. Robust to a few stray links (the median heuristic of Eades and Wormald 1994, doi:10.1007/bf01187020, with link weights). Signed links use mirrored positions.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html

# cocross.order.median_update

cocross.order.median_update(*schema*, *name*, *orders*, *relation_weighting='equal_mass'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#median_update)

New order of one set from the weighted medians of neighbour positions.

Robust to a few stray links (the median heuristic of Eades and Wormald 1994, doi:10.1007/bf01187020, with link weights). Signed links use mirrored positions.

Parameters:

**schema**Schema

The schema.

**name**str

The set to reorder.

**orders**dict of str to ndarray

Order of every set (element indices first to last).

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

How relations of different size are balanced (see [`relation_scale()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)).

Returns:

ndarray of int

The new order (element indices first to last).

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use median_update

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults
