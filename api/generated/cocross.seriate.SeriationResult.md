> Orders of one table found by seriate(). Element indices first to last; equal for a one-mode table. Weighted crossings of the input table in these orders (product rule, absolute weights, mirror rule when the table is signed).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html

# cocross.seriate.SeriationResult

classcocross.seriate.SeriationResult(*row_order*, *col_order*, *crossings*, *crossing_ratio*, *method*, *time*, *history=<factory>*, *one_mode=False*, *info=<factory>*, *row_labels=None*, *col_labels=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/seriate.html#SeriationResult)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Orders of one table found by [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate).

Attributes:

**row_order, col_order**ndarray of int

Element indices first to last; equal for a one-mode table.

**crossings**float

Weighted crossings of the input table in these orders (product rule, absolute weights, mirror rule when the table is signed). The `weighting` option changes what a method sees, never this count, so results with different weightings compare.

**crossing_ratio**float

`crossings` over their expectation under random orders.

**method**str

Name of the method.

**time**float

Seconds spent ordering (the final counts excluded).

**history**list of float

Objective per iteration where the method iterates: crossings of the weighted table per sweep (`barycenter`, `median`, `greedy_insertion`, `roc`, `exact`), per phase (`anneal`) or before and after the local search (`adjacent`, `sifting`); empty otherwise.

**one_mode**bool

Whether rows and columns share one order.

**info**dict

Method details, e.g. `"optimal"` for `exact`, `"bond_energy"` for `bea`, `"start_crossings"` for `anneal`.

**row_labels, col_labels**list of str or None

Labels in the found order when the input was a labelled table (pandas DataFrame).

apply(*matrix*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/seriate.html#SeriationResult.apply)

Return `matrix` with its rows and columns in the found orders.

Parameters:

**matrix**array-like, sparse matrix or pandas.DataFrame

A table of the same shape (the input or a related one).

Returns:

Same kind as the input.

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use SeriationResult

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
