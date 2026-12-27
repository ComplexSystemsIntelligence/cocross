> Crossing-based anomaly scores and a test for the presence of structure. Every link of an ordered relation crosses some other links.

Source: https://complexsystemsintelligence.github.io/cocross/api/anomaly.html

# Anomalies and tests

Crossing-based anomaly scores and a test for the presence of structure.

Every link of an ordered relation crosses some other links. Removing link `e` removes exactly the crossings it takes part in, so its *crossing contribution*`w_e*sum_fw_f[eandfcross]` is the drop of the total crossing weight without it. [`link_scores()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores) gives it for every link at once from a summed-area table of the link weights in position space (two quadrant sums per link), and divides it by its expectation under random orders. Links with a large contribution run against the block structure: unusual routes, exceptions or errors.

[`structure_test()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test) asks whether a relation has block structure at all: the crossing ratio after co-ordering is compared with its distribution when the entries of every row are shuffled (a permutation test that keeps the row sums).

The crossing contribution of every link and a permutation test of block structure.

## Classes

| [`StructureTest`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest)(statistic, null, p_value, z, ...) | Result of [`structure_test()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test). |
|---|---|

## Functions

| [`link_crossings`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html#cocross.anomaly.link_crossings)(matrix[, row_order, ...]) | Crossing weight of every link of a two-layer drawing. |
|---|---|
| [`link_scores`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores)(schema, orders[, relation, ...]) | Crossing contribution of every link of the relations of a schema. |
| [`element_scores`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores)(schema, orders, set_name[, ...]) | Crossing load of every element of one set (how tangled it is). |
| [`structure_test`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test)(matrix_or_relation[, n_perm, ...]) | Permutation test of block structure through the crossing ratio. |
