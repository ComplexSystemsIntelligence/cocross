> Weighted sum of relation crossings, the quantity CoCross minimises. Use crossing ratios so relations of different size compare. "active" skips supplementary relations.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html

# cocross.metrics.total_objective

cocross.metrics.total_objective(*schema*, *orders*, *normalized=True*, *include='active'*, *element_weights=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#total_objective)

Weighted sum of relation crossings, the quantity CoCross minimises.

Parameters:

**schema**Schema

**orders**dict of str to ndarray

**normalized**bool, default True

Use crossing ratios so relations of different size compare.

**include**{“active”, “all”}

`"active"` skips supplementary relations.

**element_weights**bool, default False

Element-weighted crossings: every link `(i,j)` weighs `w_ijv_iu_j` with the set weights normalised to mean 1 (as `CoCross(element_weights=True)` minimises).

Returns:

float

Sum over the included relations of their strength times their crossings (or crossing ratio).

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use total_objective

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
