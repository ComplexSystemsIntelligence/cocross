> Trade-off between the number of cells, magazine size and extra load. For every number of cells K two exact dynamic programmes run along the order of on: the smallest magazine (largest number of distinct linked elements in a cell)…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html

# cocross.cells.pareto_front

cocross.cells.pareto_front(*model_or_orders*, *schema=None*, *on=None*, *capacity_relation=None*, *capacity=None*, *max_cells=None*, *min_size=1*, *max_positions=1500*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#pareto_front)

Trade-off between the number of cells, magazine size and extra load.

For every number of cells `K` two exact dynamic programmes run along the order of `on`: the smallest magazine (largest number of distinct linked elements in a cell) that `K` cells need, and the smallest total load (sum over cells of the distinct linked elements) under the capacity limit. The extra load is the total load minus the number of distinct linked elements, i.e. the duplicate tools. More cells need a smaller magazine but load more duplicates; the `pareto` column marks the numbers of cells that no other `K` beats in both.

Parameters:

**model_or_orders**CoCross, dict of str to ndarray, or 2-D array-like

**schema**Schema, optional

**on**str, optional

The set to segment (products); default the source of the relation.

**capacity_relation**str, optional

The relation whose distinct columns load a cell (product x tool); default the first relation of `on`.

**capacity**int, optional

Magazine size; `None` leaves the load unconstrained.

**max_cells**int, optional

Largest `K`; default `min(n,30)`.

**min_size**int, default 1

**max_positions**int, default 1500

Returns:

pandas.DataFrame

Columns `n_cells`, `min_capacity`, `total_load`, `extra_load`, `max_load`, `feasible` and `pareto`.

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use pareto_front

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches
