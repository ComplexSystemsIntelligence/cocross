> PROMETHEE II net-flow ranking against the crossing-optimal ranking. Alternatives by decreasing net flow. Order minimising the weighted number of disagreeing criteria (exact for small problems, local optimum otherwise).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html

# cocross.mcdm.PrometheeComparison

classcocross.mcdm.PrometheeComparison(*net_flow_order*, *crossing_order*, *kendall_distance*, *net_flow_cost*, *crossing_cost*, *cost*, *net_preference*, *exact*, *labels*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#PrometheeComparison)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

PROMETHEE II net-flow ranking against the crossing-optimal ranking.

Attributes:

**net_flow_order**ndarray of int

Alternatives by decreasing net flow.

**crossing_order**ndarray of int

Order minimising the weighted number of disagreeing criteria (exact for small problems, local optimum otherwise).

**kendall_distance**float

Pairs ranked differently by the two orders.

**net_flow_cost, crossing_cost**float

Linear ordering cost `sum_{ibeforej}c_ij` of the two orders.

**cost**ndarray of shape (n, n)

`c_ij`: weight of the criteria preferring `j` over `i`.

**net_preference**ndarray of shape (n, n)

`a_ij=c_ij-c_ji`; sorting by its row sums gives the net flows.

**exact**bool

Whether the crossing order is proven optimal.

**labels**list of str

Alternative names.

table()[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#PrometheeComparison.table)

Ranks of every alternative under both orders.

Returns:

pandas.DataFrame

Columns `net_flow_rank` and `crossing_rank`, indexed by label.

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use PrometheeComparison

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking
