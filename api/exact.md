> Exact one-sided crossing minimisation as a linear ordering problem. With one layer fixed, the crossings between the links of two free elements i and j depend only on which of them comes first: c_ij when i precedes j and c_ji…

Source: https://complexsystemsintelligence.github.io/cocross/api/exact.html

# Exact one-sided ordering

Exact one-sided crossing minimisation as a linear ordering problem.

With one layer fixed, the crossings between the links of two free elements `i` and `j` depend only on which of them comes first: `c_ij` when `i` precedes `j` and `c_ji` otherwise. The best order of the free layer is therefore the solution of a linear ordering problem (LOP; Jünger and Mutzel 1997, doi:10.7155/jgaa.00001):

```python
min  sum_{i<j} c_ij x_ij + c_ji (1 - x_ij)
s.t. 0 <= x_ij + x_jk - x_ik <= 1     for all i < j < k
     x_ij in {0, 1}

```

which [`scipy.optimize.milp()`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html#scipy.optimize.milp) (HiGHS) solves to optimality for a few dozen elements. The same matrix `C` is the Kemeny tournament of the fixed layer’s “votes”, which links crossing minimisation to rank aggregation.

One-sided crossing minimisation as a linear ordering problem, solved exactly for small sets.

## Functions

| [`crossing_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html#cocross.exact.crossing_matrix)(matrix, fixed_order[, side, ...]) | Pairwise crossing matrix of the free layer. |
|---|---|
| [`solve_lop`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html#cocross.exact.solve_lop)(cost[, time_limit]) | Solve a linear ordering problem exactly with [`scipy.optimize.milp()`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html#scipy.optimize.milp). |
| [`one_sided_exact`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html#cocross.exact.one_sided_exact)(matrix, fixed_order[, side, ...]) | Optimal order of the free layer for a fixed order of the other layer. |
| [`one_sided_bruteforce`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html#cocross.exact.one_sided_bruteforce)(matrix, fixed_order[, ...]) | Optimal free-layer order by trying every permutation (n <= 9; for tests). |
| [`order_cost`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html#cocross.exact.order_cost)(order, cost) | `sum_{ubeforev}cost[u,v]` for an order. |
