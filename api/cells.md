> Cells cut from an order: optimal one-dimensional segmentation. An order is not yet a grouping.

Source: https://complexsystemsintelligence.github.io/cocross/api/cells.html

# Cells

Cells cut from an order: optimal one-dimensional segmentation.

An order is not yet a grouping. The cells are cut along the order of one set (`on`) by dynamic programming, which is exact because the order is fixed: a segmentation into `K` consecutive runs is a shortest path over the `n+1` cut positions, found in `O(n**2K)` time from prefix sums.

The elements of a set linked to `on` are put, inside the dynamic programme, into the run that holds the weighted median of their links (so an element with most of its weight in a run always belongs to it); this keeps the value of a run independent of the other runs, so the optimum is exact for that rule. The reported cells assign every linked element to the cell where it carries most weight. A few alternating rounds then refine the cuts: with these assignments fixed, the value of a run depends only on its cell index, so a second, exact dynamic programme over (cell, cut) finds the best cuts for them; the elements are reassigned and the round is kept while the score improves. All reported measures (score, grouping efficacy, exceptional elements, voids) are computed for the final assignment.

Objectives

`"efficacy"`

grouping efficacy of Kumar and Chandrasekharan (1990, doi:10.1080/00207549008942706), `(e-e_out)/(e+e_void)` on the binarised links; a ratio, maximised exactly by Dinkelbach’s parametric method (Dinkelbach 1967, doi:10.1287/mnsc.13.7.492).

`"density"`

its weighted form `W_in/(W+w_bar*voids)`, a void costing one link of mean weight.

`"modularity"`

bipartite modularity (Barber 2007, doi:10.1103/physreve.76.066102) of the cells; Newman’s modularity of the symmetrised matrix for a one-mode relation.

`"msr"`

the Cheng-Church mean squared residue of every run of rows taken over all columns (additive coherence of a band of rows); minimised.

Number of cells

`n_cells="auto"` takes the `K<=max_cells` with the best score for the ratio objectives and for modularity (they peak at an interior `K`); for `"msr"`, which always falls with `K`, it takes the elbow of the residue curve (the point farthest below the chord from `K=1` to `K=max_cells`).

Capacity

With a capacity relation (product x tool) the number of distinct linked columns of every cell may not exceed `capacity` (a tool magazine, as in Darányi et al. 2023, doi:10.1016/j.cirpj.2023.02.002); [`pareto_front()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front) gives the trade-off between the number of cells, the magazine size they need and the extra (duplicate) tool load.

Cell measures

[`cell_metrics()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics) reports the classical block measures of a given assignment (exceptional elements, voids, density, grouping efficiency and efficacy, mean squared residue, modularity, bond energy) in an unweighted and a weighted version.

Cell-preserving ordering

[`cohesive_order()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order) alternates segmentation, ordering of the cells as units and ordering inside the cells, so that the cells stay runs of the orders (modules of a design structure matrix are kept whole).

Tool switching

When the order of `on` is a production sequence, [`tool_switches()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches) counts the tool switches with the KTNS policy (keep tool needed soonest), which is optimal for a fixed sequence (Tang and Denardo 1988, doi:10.1287/opre.36.5.767), and the breaks of the consecutive-ones property of the tool columns.

Optimal segmentation of an order into cells, measures of the cells, capacity limits, Pareto fronts, joint segmentation, and co-ordering that keeps given groups whole.

## Classes

| [`Cells`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)(on, objective, n_cells, boundaries, ...) | Cells cut along the order of one set. |
|---|---|
| [`CohesiveOrder`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder)(orders_, positions_, cells_, ...) | Result of [`cohesive_order()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order): orders in which every cell is a run. |

## Functions

| [`segment`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(model_or_orders[, schema, on, ...]) | Cut the order of one set into cells by dynamic programming. |
|---|---|
| [`joint_segment`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html#cocross.cells.joint_segment)(model_or_orders[, schema, on, ...]) | Cut the order of one set into cells valid for all its relations. |
| [`pareto_front`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front)(model_or_orders[, schema, on, ...]) | Trade-off between the number of cells, magazine size and extra load. |
| [`tool_switches`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)(model_or_orders[, schema, on, ...]) | Tool switches of a job sequence with a limited magazine (KTNS policy). |
| [`cell_metrics`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)(matrix_or_relation[, ...]) | Catalogue of cell (block) measures, unweighted and weighted. |
| [`cohesive_order`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)(model, *[, on, n_cells, ...]) | Cell-preserving co-ordering: orders in which every cell stays whole. |

## Constants

`OBJECTIVES`

One of `'efficacy'`, `'density'`, `'modularity'`, `'msr'`.
