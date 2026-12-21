> New order of one set from the weighted barycentres of its neighbours. Elements without active links keep their place. An anchor adds its target position with its strength;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html

# cocross.order.barycenter_update

cocross.order.barycenter_update(*schema*, *name*, *orders*, *relation_weighting='equal_mass'*, *damping=0.0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#barycenter_update)

New order of one set from the weighted barycentres of its neighbours.

Elements without active links keep their place. An anchor adds its target position with its strength; `damping` mixes in the current position (useful on cyclic schemas).

Parameters:

**schema**Schema

The schema.

**name**str

The set to reorder.

**orders**dict of str to ndarray

Order of every set (element indices first to last).

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

How relations of different size are balanced (see [`relation_scale()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)).

**damping**float, default 0.0

Weight of the current position in the update.

Returns:

ndarray of int

The new order (element indices first to last).

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use barycenter_update

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults
