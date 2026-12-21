> Orders read as rankings: direction, Kemeny consensus, intervals and leagues. A seriation order has no direction (its reverse is as good), a ranking has one. oriented() gives an order the direction of a reference score.

Source: https://complexsystemsintelligence.github.io/cocross/api/rank.html

# Rankings

Orders read as rankings: direction, Kemeny consensus, intervals and leagues.

A seriation order has no direction (its reverse is as good), a ranking has one. [`oriented()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented) gives an order the direction of a reference score. Crossing minimisation against a fixed layer is a linear ordering problem: if `C[i,j]` is the cost of putting `i` before `j`, the best order minimises the sum of `C[i,j]` over the pairs in that order. With the rankings of several voters as the fixed layer this is Kemeny’s consensus ([`consensus()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html#cocross.rank.consensus)), which [`kemeny_refine()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html#cocross.rank.kemeny_refine) improves by insertion moves from a Borda start. [`rank_intervals()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals) resamples the link weights and refits `CoCross` to give every element a rank interval, [`leagues()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues) reads cells as leagues, [`serialrank()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html#cocross.rank.serialrank) ranks from pairwise comparisons (Fogel, d’Aspremont and Vojnovic, NIPS 2014) and [`srd()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd) compares rankings by the sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009). [`aggregate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate) combines the rankings of several judges by Borda, Copeland, median rank, the Markov chain MC4, Kemeny or SerialRank, and [`compare_aggregations()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html#cocross.rank.compare_aggregations) puts the methods side by side.

Orientation, Kemeny refinement, consensus, rank aggregation by six methods and their comparison, rank intervals, leagues, SerialRank and the sum of ranking differences.

## Classes

| [`Aggregation`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html#cocross.rank.Aggregation)(order, scores) | Result of [`aggregate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate). |
|---|---|

## Functions

| [`oriented`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented)(order[, reference, ...]) | Give a direction-free order the direction of a reference. |
|---|---|
| [`crossing_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.crossing_matrix.html#cocross.rank.crossing_matrix)(matrix[, fixed_order]) | Pairwise crossing costs of the free layer against a fixed layer. |
| [`linear_ordering_cost`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html#cocross.rank.linear_ordering_cost)(order, cost) | Sum of `cost[i,j]` over the pairs with `i` before `j`. |
| [`kemeny_refine`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html#cocross.rank.kemeny_refine)(order, cost[, max_rounds]) | Insertion local search for the linear ordering problem. |
| [`kemeny_exact`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html#cocross.rank.kemeny_exact)(cost[, max_n]) | Exact linear ordering by dynamic programming over subsets. |
| [`consensus`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html#cocross.rank.consensus)(orders[, weights, method, exact_max_n]) | Consensus of several orders of the same elements. |
| [`rank_intervals`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(schema, set_name[, n_boot, ...]) | Rank intervals of the elements of one set under resampled weights. |
| [`leagues`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues)(cells[, model, reference]) | Read the cells of an order as leagues and the order within as rank. |
| [`serialrank`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html#cocross.rank.serialrank)(pairwise[, return_scores]) | Ranking from pairwise comparisons by spectral seriation (SerialRank). |
| [`srd`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd)(scores_or_orders[, reference, ...]) | Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009). |
| [`srd_random`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html#cocross.rank.srd_random)(n[, n_random, random_state, ...]) | Normalised SRD values (0-100) of random rankings of `n` objects. |
| [`kendall_tau_distance`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)(order_a, order_b[, ...]) | Number of element pairs that two orders put in opposite sequence. |
| [`aggregate`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)(rankings[, method, weights, ...]) | Aggregate the rankings of several judges into one ranking. |
| [`compare_aggregations`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html#cocross.rank.compare_aggregations)(rankings[, methods, ...]) | Compare rank aggregation methods on the same judges. |

## Constants

`AGGREGATION_METHODS`

One of `'borda'`, `'copeland'`, `'median'`, `'mc4'`, `'kemeny'`, `'serialrank'`.
