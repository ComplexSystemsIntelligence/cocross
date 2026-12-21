> Cut the order of one set into cells valid for all its relations. The cut positions of on hold for every relation touching it;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html

# cocross.cells.joint_segment

cocross.cells.joint_segment(*model_or_orders*, *schema=None*, *on=None*, *relations=None*, *weights=None*, *objective='efficacy'*, *n_cells='auto'*, *capacity=None*, *capacity_relation=None*, *min_size=1*, *include='active'*, *max_cells=20*, *max_positions=1500*, *refine_rounds=5*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#joint_segment)

Cut the order of one set into cells valid for all its relations.

The cut positions of `on` hold for every relation touching it; the objective is the weighted sum of the per-relation objectives (each relation normalised by its total), and every linked set is assigned by its weight in the cells.

Parameters:

**model_or_orders**CoCross or dict of str to ndarray

**schema**Schema, optional

**on**str, optional

The set to segment; default the set with most relations.

**relations**sequence of str, optional

Relations to use; default every relation touching `on`.

**weights**sequence of float, optional

Relation weights; default the relation strengths (1 for supplementary ones when `include="all"`).

**objective, n_cells, capacity, capacity_relation, min_size, max_cells, max_positions, refine_rounds**

As in [`segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment).

**include**{“active”, “all”}, default “active”

Whether supplementary relations take part.

Returns:

Cells

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use joint_segment

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
