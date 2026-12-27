> Ordering building blocks: barycentre and median updates, spectral start, coarsening. The update of one set is the minimiser of the quadratic placement energy

Source: https://complexsystemsintelligence.github.io/cocross/api/order.html

# Update rules and starts

Ordering building blocks: barycentre and median updates, spectral start, coarsening.

The update of one set is the minimiser of the quadratic placement energy

E(x) = sum_m lambda_m sum_{(i,j) in R_m} w_ij (x_i - x_j)^2

in the coordinates of that set with every other set fixed, i.e. the weighted mean (barycentre) of the scaled positions of its neighbours; the result is then turned back into ranks. Negative (repulsive) links pull towards the mirror position `1-x_j`. Relations are balanced so that every active relation brings the same total mass (`relation_weighting="equal_mass"`).

For big sets [`coarsen()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html#cocross.order.coarsen) merges runs of consecutive elements into groups (one multilevel step) and [`expand_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html#cocross.order.expand_orders) maps a coarse order back; `CoCross(multilevel=...)` uses both.

Barycentre and median updates of one set, the joint spectral start and its coordinates, random starts and the sweep schedule of a schema.

## Functions

| [`relation_scale`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)(relation, schema[, how]) | Multiplier that balances relations of different size. |
|---|---|
| [`set_pull`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html#cocross.order.set_pull)(schema, name, x[, ...]) | Weighted pull on every element of a set from its neighbours. |
| [`barycenter_update`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html#cocross.order.barycenter_update)(schema, name, orders[, ...]) | New order of one set from the weighted barycentres of its neighbours. |
| [`median_update`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html#cocross.order.median_update)(schema, name, orders[, ...]) | New order of one set from the weighted medians of neighbour positions. |
| [`spectral_orders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders)(schema[, ...]) | Joint spectral start: the Fiedler vector of the whole schema graph. |
| [`spectral_coordinates`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_coordinates.html#cocross.order.spectral_coordinates)(schema[, ...]) | Spectral coordinate of every element: the joint Fiedler vector, set by set. |
| [`random_orders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.random_orders.html#cocross.order.random_orders)(schema, rng) | A random permutation of every set. |
| [`sweep_schedule`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html#cocross.order.sweep_schedule)(schema) | Order in which sets are updated within one sweep. |
| [`coarsen`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html#cocross.order.coarsen)(schema, orders[, max_size]) | Merge consecutive elements of big sets into groups (one multilevel step). |
| [`expand_orders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html#cocross.order.expand_orders)(coarse_orders, groups, fine_orders) | Fine orders from coarse ones: groups in coarse order, members in fine order. |
