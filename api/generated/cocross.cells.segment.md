> Cut the order of one set into cells by dynamic programming. A fitted model, a dict of orders (with schema), or a matrix already in its order (rows are segmented).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html

# cocross.cells.segment

cocross.cells.segment(*model_or_orders*, *schema=None*, *on=None*, *objective='efficacy'*, *n_cells='auto'*, *capacity=None*, *capacity_relation=None*, *min_size=1*, *relation=None*, *max_cells=20*, *max_positions=1500*, *refine_rounds=5*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#segment)

Cut the order of one set into cells by dynamic programming.

Parameters:

**model_or_orders**CoCross, dict of str to ndarray, or 2-D array-like

A fitted model, a dict of orders (with `schema`), or a matrix already in its order (rows are segmented).

**schema**Schema, optional

Needed with a dict of orders; defaults to the model’s schema.

**on**str, optional

The set to segment; default the source of the relation used.

**objective**{“efficacy”, “density”, “modularity”, “msr”}, default “efficacy”

See the module notes.

**n_cells**int or “auto”, default “auto”

Number of cells, or chosen by the objective (`"msr"`: elbow).

**capacity**int, optional

Largest number of distinct elements of the capacity relation that one cell may link to (tool magazine size).

**capacity_relation**str, optional

The capacity relation; default the relation used.

**min_size**int, default 1

Smallest number of elements of `on` in a cell.

**relation**str, optional

The relation to segment by; default the first active relation of `on` (two-mode preferred). Use [`joint_segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html#cocross.cells.joint_segment) for all.

**max_cells**int, default 20

Largest `K` tried with `n_cells="auto"`.

**max_positions**int, default 1500

Cuts are allowed every `ceil(n/max_positions)` positions, which bounds the work for very long orders (a coarse grid).

**refine_rounds**int, default 5

Alternating rounds of exact re-cutting for the assigned linked elements (0 keeps the first dynamic programme’s cuts).

Returns:

Cells

Examples

```
>>> import numpy as np
>>> m = np.kron(np.eye(3), np.ones((2, 2)))
>>> segment(m).n_cells
3

```

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use segment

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

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
