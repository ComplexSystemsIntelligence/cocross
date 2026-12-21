> Merge consecutive elements of big sets into groups (one multilevel step). Every set with more than max_size elements is cut along its current order into ceil(n / g) runs of g elements;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html

# cocross.order.coarsen

cocross.order.coarsen(*schema*, *orders*, *max_size=1000*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#coarsen)

Merge consecutive elements of big sets into groups (one multilevel step).

Every set with more than `max_size` elements is cut along its current order into `ceil(n/g)` runs of `g` elements; relations are summed over the groups (`G_s^TWG_t`) and anchors averaged.

Parameters:

**schema**Schema

**orders**dict of str to ndarray

Orders along which runs are formed (e.g. the spectral start).

**max_size**int, default 1000

Largest size of a coarse set.

Returns:

**coarse**Schema

The coarse schema (same set and relation names).

**groups**dict of str to ndarray

Group index of every fine element.

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use coarsen

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
