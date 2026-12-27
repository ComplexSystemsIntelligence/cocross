> Joint spectral start: the Fiedler vector of the whole schema graph. All elements of all sets become vertices of one graph; every active relation adds its (absolute, balanced) weights as edges.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html

# cocross.order.spectral_orders

cocross.order.spectral_orders(*schema*, *relation_weighting='equal_mass'*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#spectral_orders)

Joint spectral start: the Fiedler vector of the whole schema graph.

All elements of all sets become vertices of one graph; every active relation adds its (absolute, balanced) weights as edges. The second eigenvector of the normalised Laplacian is the continuous relaxation of the placement energy, and sorting it set by set gives the start orders. Every connected component gets its own Fiedler vector and the components are laid side by side (largest first); isolated elements go last.

Parameters:

**schema**Schema

The schema.

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

How relations of different size are balanced (see [`relation_scale()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)).

**seed**int, default 0

Seed of the eigensolver start vector.

Returns:

dict of str to ndarray

Start order of every set.

In the book

Explained in [Chapter 15, Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html); also used in [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use spectral_orders

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
