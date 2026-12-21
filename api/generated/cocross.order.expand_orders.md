> Fine orders from coarse ones: groups in coarse order, members in fine order. Order of the groups of every set. Group index of every element. Order of the elements, used within each group.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html

# cocross.order.expand_orders

cocross.order.expand_orders(*coarse_orders*, *groups*, *fine_orders*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#expand_orders)

Fine orders from coarse ones: groups in coarse order, members in fine order.

Parameters:

**coarse_orders**dict of str to ndarray

Order of the groups of every set.

**groups**dict of str to ndarray

Group index of every element.

**fine_orders**dict of str to ndarray

Order of the elements, used within each group.

Returns:

dict of str to ndarray

Order of the elements of every set.

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use expand_orders

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
