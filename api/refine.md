> Local search that polishes the orders found by the sweeps. One set is improved at a time while every other set keeps its order.

Source: https://complexsystemsintelligence.github.io/cocross/api/refine.html

# Local refinement

Local search that polishes the orders found by the sweeps.

One set is improved at a time while every other set keeps its order. For a set `S` and a two-mode relation in which `S` is drawn on a layer whose positions are not mirrored, the crossings between the links of two elements `u` and `v` depend only on which of them comes first, so the relation adds `c_uv` (the crossings when `u` precedes `v`) to a pairwise cost matrix `C`; this is the linear-ordering view of one-sided crossing minimisation. With `C` an adjacent exchange changes the objective by `C[v,u]-C[u,v]` and moving an element to every other slot (sifting, Matuszewski, Schoenfeld and Molitor 1999, doi:10.1007/3-540-46648-7_22) is one cumulative sum.

Relations that are not pairwise in `S` – one-mode relations (rows and columns move together) and signed relations whose mirrored side is `S` – are evaluated exactly for every tried move: for an unsigned one-mode relation only the crossings of the links touching the moved element change; otherwise the relation is recounted. A move is taken only when it lowers the objective, so the local search never makes the result worse.

Two options change what is searched. `groups` restricts every element to the run of its group (cell), so cells that are runs stay runs. `objective="max"` is a local min-max refinement: it lowers the largest per-element crossing count ([`element_crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)), letting the total grow by at most `tolerance`.

Adjacent exchange and sifting on the total objective, and the crossings of every element.

## Functions

| [`refine_orders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html#cocross.refine.refine_orders)(schema, orders[, method, ...]) | Polish orders by local search on the crossings. |
|---|---|
| [`pairwise_cost`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html#cocross.refine.pairwise_cost)(matrix, other_order[, signed]) | Pairwise crossing matrix of the rows of `matrix` against fixed columns. |
| [`sift_order`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html#cocross.refine.sift_order)(order, cost[, max_rounds, groups]) | Sifting on a pairwise cost matrix: move each element to its best slot. |
| [`adjacent_exchange`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html#cocross.refine.adjacent_exchange)(order, cost[, max_rounds]) | Odd-even adjacent exchange on a pairwise cost matrix. |
| [`element_crossings`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)(schema, orders[, ...]) | Crossings carried by every element: the weighted crossings of its links. |
