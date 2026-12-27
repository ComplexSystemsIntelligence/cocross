> Order of the criterion axes with the fewest crossings between neighbours. In parallel coordinates only adjacent axes are compared, so the best axis order is a shortest Hamiltonian path through the conflict matrix: it puts…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html

# cocross.mcdm.axis_order

cocross.mcdm.axis_order(*conflict*, *exact_max_n=12*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#axis_order)

Order of the criterion axes with the fewest crossings between neighbours.

In parallel coordinates only adjacent axes are compared, so the best axis order is a shortest Hamiltonian path through the conflict matrix: it puts criteria that agree next to each other and shows every trade-off between neighbours only once.

Parameters:

**conflict**array-like or DataFrame of shape (m, m)

Symmetric conflict (crossing) matrix with a zero diagonal, e.g. from [`conflict_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix); anything else is read as a decision matrix of shape `(n_alternatives,m)` and its conflict matrix is used.

**exact_max_n**int, default 12

Held-Karp dynamic programme up to this size; nearest-neighbour starts with 2-opt improvement above it.

Returns:

**order**ndarray of int

Axis (criterion) order.

**crossings**float

Sum of the conflicts of adjacent axes.

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use axis_order

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking
