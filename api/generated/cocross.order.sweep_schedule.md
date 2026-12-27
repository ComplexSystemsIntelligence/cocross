> Order in which sets are updated within one sweep. Breadth-first from the most connected set, then back again (a forward and a backward sweep, as in the Sugiyama framework). Fixed anchors and sets without active links are skipped.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html

# cocross.order.sweep_schedule

cocross.order.sweep_schedule(*schema*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#sweep_schedule)

Order in which sets are updated within one sweep.

Breadth-first from the most connected set, then back again (a forward and a backward sweep, as in the Sugiyama framework). Fixed anchors and sets without active links are skipped.

Parameters:

**schema**Schema

The schema.

Returns:

list of str

Set names in update order (a set may appear twice).

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use sweep_schedule

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
