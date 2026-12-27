> Result of cohesive_order(): orders in which every cell is a run. It behaves like a fitted CoCross (orders_ and schema_), so segment(), the views and the ranking functions accept it.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html

# cocross.cells.CohesiveOrder

classcocross.cells.CohesiveOrder(*orders_*, *positions_*, *cells_*, *buses_*, *history_*, *schema_*, *objective*, *objective_*, *score_*, *crossings_*, *crossing_ratios_*, *n_iter_*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#CohesiveOrder)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of [`cohesive_order()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order): orders in which every cell is a run.

It behaves like a fitted `CoCross` (`orders_` and `schema_`), so [`segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment), the views and the ranking functions accept it.

Attributes:

**orders_**dict of str to ndarray

Order of every set (element indices, first to last).

**positions_**dict of str to ndarray

Position of every element.

**cells_**dict of str to Cells

The cells of every segmented set (runs of the returned order; a run of bus elements is a cell of its own).

**buses_**dict of str to ndarray

Indices of the bus elements of every segmented set (empty when none).

**history_**pandas.DataFrame

One row per round (round 0 is the start): `objective` (crossing objective), `score` (mean cell objective without the buses), `n_cells`, `n_buses` and `accepted` (best so far within the crossing tolerance).

**schema_**Schema

The schema.

**objective**str

The cell objective.

**objective_**float

Crossing objective of the returned orders, as CoCross minimises it.

**score_**float

Mean cell objective of the returned cells, buses left out.

**crossings_, crossing_ratios_**dict of str to float

Weighted crossings and crossing ratio of every relation.

**n_iter_**int

Number of rounds run.

labels(*set_name*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#CohesiveOrder.labels)

Element labels of a set in the found order.

Parameters:

**set_name**str

Name of the set.

Returns:

list of str

reordered(*relation*, *dense=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#CohesiveOrder.reordered)

The matrix of a relation with rows and columns in the found orders.

Parameters:

**relation**str

Name of the relation.

**dense**bool, default True

Return a dense array; with False, the sparse matrix.

Returns:

ndarray or scipy.sparse.csr_matrix

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use CohesiveOrder

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
