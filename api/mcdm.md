> Decision problems as linked tables, and crossings as decision conflicts. Most multi-criteria decision methods already work with linked matrices: the decision matrix (alternatives x criteria), stakeholder weights, the levels of an…

Source: https://complexsystemsintelligence.github.io/cocross/api/mcdm.html

# Decisions

Decision problems as linked tables, and crossings as decision conflicts.

Most multi-criteria decision methods already work with linked matrices: the decision matrix (alternatives x criteria), stakeholder weights, the levels of an AHP hierarchy, the blocks of an ANP supermatrix, the houses of quality of QFD and the influence matrix of DEMATEL. The builders here turn each into a `Schema` that `CoCross` can order.

The analysis functions read crossings as conflicts. Drawn as polylines over the criterion axes (parallel coordinates), two alternatives cross between two criteria exactly when the criteria rank them in opposite directions, so the crossing count of a criterion pair is a trade-off count ([`conflict_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)). PROMETHEE II net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647) are, with the usual criterion, the row-sum heuristic of the linear ordering problem whose optimum is the crossing-optimal (weighted Kemeny) ranking of the alternatives; [`promethee_vs_crossing()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing) compares the two. [`preference_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html#cocross.mcdm.preference_matrix) and [`promethee_flows()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html#cocross.mcdm.promethee_flows) offer the six preference function types of Brans and Vincke, [`ahp_priorities()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities) the eigenvector and geometric-mean priorities with Saaty’s [`consistency_ratio()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html#cocross.mcdm.consistency_ratio), and [`topsis()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html#cocross.mcdm.topsis) the closeness to the ideal of Hwang and Yoon (1981).

Conventions: `performance` is always the decision matrix of shape `(n_alternatives,n_criteria)`, larger is better unless `maximise` says otherwise for a criterion.

Decision chains, AHP with its consistency ratio, ANP, QFD and DEMATEL as schemas; PROMETHEE and TOPSIS; the crossing-optimal ranking; the conflict matrix of the criteria.

## Classes

| [`PrometheeComparison`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html#cocross.mcdm.PrometheeComparison)(net_flow_order, ...) | PROMETHEE II net-flow ranking against the crossing-optimal ranking. |
|---|---|

## Functions

| [`decision_chain`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html#cocross.mcdm.decision_chain)(stakeholder_weights, performance) | A stakeholder - criterion - alternative chain. |
|---|---|
| [`ahp_priorities`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities)(pairwise[, method]) | Priorities and consistency ratio of an AHP pairwise comparison matrix. |
| [`consistency_ratio`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html#cocross.mcdm.consistency_ratio)(pairwise) | Saaty's consistency ratio of a pairwise comparison matrix. |
| [`ahp_tree`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html#cocross.mcdm.ahp_tree)(levels[, names, labels]) | An AHP hierarchy as a chain of local priority matrices. |
| [`ahp_global_priorities`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html#cocross.mcdm.ahp_global_priorities)(levels) | Global priorities of the last level: the product of the local levels. |
| [`anp_supermatrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html#cocross.mcdm.anp_supermatrix)(clusters, blocks[, context]) | An ANP network: one set per cluster, one relation per supermatrix block. |
| [`anp_limit_priorities`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html#cocross.mcdm.anp_limit_priorities)(clusters, blocks[, ...]) | Limit priorities of an ANP supermatrix (Cesaro mean of its powers). |
| [`qfd_houses`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html#cocross.mcdm.qfd_houses)(matrices[, roof, names, ...]) | The houses of quality of QFD as a chain with a signed roof. |
| [`qfd_propagate`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html#cocross.mcdm.qfd_propagate)(importance, matrices) | Carry the importance of the needs through the houses. |
| [`dematel`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html#cocross.mcdm.dematel)(direct[, labels, name, threshold]) | DEMATEL total relations as a one-mode schema. |
| [`preference_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html#cocross.mcdm.preference_matrix)(performance[, weights, ...]) | Aggregated PROMETHEE preference `pi[i,j]` of alternative `i` over `j`. |
| [`promethee_flows`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html#cocross.mcdm.promethee_flows)(performance[, weights, ...]) | PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647). |
| [`topsis`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html#cocross.mcdm.topsis)(performance[, weights, maximise]) | TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981). |
| [`promethee_vs_crossing`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing)(performance[, ...]) | Compare the PROMETHEE II ranking with the crossing-optimal ranking. |
| [`conflict_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)(performance[, maximise, ...]) | Crossings between every pair of criterion axes. |
| [`conflict_index`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)(performance[, weights, maximise]) | Normalised conflict of a decision problem. |
| [`axis_order`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html#cocross.mcdm.axis_order)(conflict[, exact_max_n]) | Order of the criterion axes with the fewest crossings between neighbours. |
| [`trade_off_pairs`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html#cocross.mcdm.trade_off_pairs)(performance[, weights, ...]) | Alternative pairs in the strongest trade-off. |

## Constants

`RANDOM_INDEX`

Saaty’s random consistency index by matrix size (Saaty 1990, doi:10.1016/0377-2217(90)90057-i); sizes above 10 use 1.51.

`PREFERENCE_FUNCTIONS`

One of `'usual'`, `'u-shape'`, `'v-shape'`, `'level'`, `'linear'`, `'gaussian'`.
