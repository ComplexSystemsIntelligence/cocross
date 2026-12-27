> Weighted pull on every element of a set from its neighbours. The set whose elements are pulled. Scaled position (in [0, 1]) of every element of every set.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html

# cocross.order.set_pull

cocross.order.set_pull(*schema*, *name*, *x*, *relation_weighting='equal_mass'*, *use_median=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#set_pull)

Weighted pull on every element of a set from its neighbours.

Parameters:

**schema**Schema

The schema.

**name**str

The set whose elements are pulled.

**x**dict of str to ndarray

Scaled position (in `[0,1]`) of every element of every set.

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

How relations of different size are balanced (see [`relation_scale()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)).

**use_median**bool, default False

Accepted for compatibility; not used.

Returns:

**num**ndarray

Sum of weight times neighbour position (barycentre numerator).

**den**ndarray

Sum of absolute weights (barycentre denominator).

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html); also used in [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use set_pull

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults
