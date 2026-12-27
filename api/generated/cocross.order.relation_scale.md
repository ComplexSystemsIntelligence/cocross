> Multiplier that balances relations of different size. "equal_mass" divides by the mean absolute link weight per element so each relation pulls about as hard as any other; "inverse_size" is the 1/N weighting of Pigler et al.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html

# cocross.order.relation_scale

cocross.order.relation_scale(*relation*, *schema*, *how='equal_mass'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#relation_scale)

Multiplier that balances relations of different size.

`"equal_mass"` divides by the mean absolute link weight per element so each relation pulls about as hard as any other; `"inverse_size"` is the 1/N weighting of Pigler et al. (2016, doi:10.12700/aph.13.2.2016.2.12); `"none"` keeps raw weights.

Parameters:

**relation**Relation

The relation to scale.

**schema**Schema

The schema.

**how**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

The balancing rule.

Returns:

float

Factor applied to the link weights of the relation.

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use relation_scale

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults
