> Place new elements of a set at their barycentres without refitting. For each relation (by name) touching the set, the links of the new elements as rows: shape (k, n_other) (for a one-mode relation n_other is the old size of the…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html

# cocross.dynamic.insert_elements

cocross.dynamic.insert_elements(*model*, *set_name*, *rows*, *labels=None*, *inplace=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/dynamic.html#insert_elements)

Place new elements of a set at their barycentres without refitting.

Parameters:

**model**CoCross

A fitted model.

**set_name**str

The set that grows.

**rows**dict of str to array-like

For each relation (by name) touching the set, the links of the new elements as rows: shape `(k,n_other)` (for a one-mode relation `n_other` is the old size of the set).

**labels**list of str, optional

Labels of the new elements.

**inplace**bool, default False

Also extend `model.schema_` (a new schema object with the new rows and zero columns where needed), `model.orders_`, `positions_` and the crossing attributes.

Returns:

ndarray of int

The new order of the set; the new elements have indices `n_old..n_old+k-1`. Elements without links go last.

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use insert_elements

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move
