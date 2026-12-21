> Cells cut along the order of one set. Cut positions along the order of on: cell k holds positions boundaries[k] to boundaries[k + 1] - 1. The order of on (element indices, first to last).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html

# cocross.cells.Cells

classcocross.cells.Cells(*on*, *objective*, *n_cells*, *boundaries*, *order*, *labels*, *set_labels*, *orders*, *relations*, *exceptional*, *voids*, *profiles*, *score*, *efficacy*, *relation_efficacy*, *curve=None*, *loads=None*, *capacity=None*, *table=<factory>*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#Cells)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Cells cut along the order of one set.

Attributes:

**on**str

The segmented set.

**objective**str

The objective used.

**n_cells**int

Number of cells `K`.

**boundaries**ndarray of int, shape (K + 1,)

Cut positions along the order of `on`: cell `k` holds positions `boundaries[k]` to `boundaries[k+1]-1`.

**order**ndarray of int

The order of `on` (element indices, first to last).

**labels**dict of str to ndarray of int

Cell of every element (indexed by element), for `on` and for every linked set; `-1` marks an element with no link to `on`.

**set_labels**dict of str to list of str

Element names of the labelled sets.

**orders**dict of str to ndarray

Orders of the labelled sets.

**relations**list of str

Relations used.

**exceptional**dict of str to pandas.DataFrame

Links outside the cells per relation (`source`, `target`, `weight`; element indices of the relation’s sets).

**voids**dict of str to int

Empty entries inside the cells per relation.

**profiles**dict of str to pandas.DataFrame

Mean link weight of every cell to every element of the other set (cells x elements, the other set in its order).

**score**float

Value of the objective for the reported cells (higher is better, except for `"msr"`, where it is the mean squared residue).

**efficacy**float

Pooled grouping efficacy over the relations (binarised links).

**relation_efficacy**dict of str to float

Grouping efficacy of every relation.

**curve**pandas.DataFrame or None

Score of the best segmentation for every number of cells tried.

**loads**ndarray of int or None

Distinct linked elements of the capacity relation per cell.

**capacity**int or None

The capacity limit used.

**table**pandas.DataFrame

One row per cell: positions, sizes, in-cell weight, voids, load.

members(*k*, *set_name=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#Cells.members)

Elements of cell `k` of a set (`on` by default), in order.

Parameters:

**k**int

Cell index, `0<=k<n_cells`.

**set_name**str, optional

A labelled set; default `on`.

Returns:

ndarray of int

propertysizes

Number of elements of `on` in every cell.

to_frame()[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#Cells.to_frame)

Cell of every element as a long table.

Returns:

pandas.DataFrame

Columns `set`, `element`, `label`, `cell` (-1 = none), one row per element in the found order.

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use Cells

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

Cell measures and objectives, weighted and binarised

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
