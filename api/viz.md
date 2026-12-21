> Views of co-ordered matrices: static figures and interactive HTML. The static views (cocross.viz.static) need matplotlib (pip install cocross[plot]); they are imported lazily, so import cocross never needs it.

Source: https://complexsystemsintelligence.github.io/cocross/api/viz.html

# Views

Views of co-ordered matrices: static figures and interactive HTML.

The static views (`cocross.viz.static`) need matplotlib (`pipinstallcocross[plot]`); they are imported lazily, so `importcocross` never needs it. [`to_html()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html#cocross.viz.to_html) writes a self-contained page (inline SVG and plain JavaScript, no network access) and needs nothing beyond numpy.

Every view takes a fitted `CoCross` model or the plain pieces (a schema and a dict of orders) and returns a matplotlib Figure, or the written path for [`to_html()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html#cocross.viz.to_html). `theme="pe"` switches to the colours of the University of Pannonia.

Static views drawn with matplotlib (install `cocross[plot]`): two-layer drawings, heatmaps, block matrices, multipartite and alluvial drawings, mosaics, chains, stars, rank and decision views, captions and themes; and self-contained interactive HTML.

## Classes

| [`Theme`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html#cocross.viz.Theme)(name, categorical, ink, muted, grid, ...) | A set of colours used by every view. |
|---|---|

## Functions

| [`bipartite`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html#cocross.viz.bipartite)(obj[, row_order, col_order, ...]) | Two-layer drawing of one relation with every crossing marked. |
|---|---|
| [`bipartite_compare`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html#cocross.viz.bipartite_compare)(matrix, orders[, ncols, ...]) | Small multiples: one table drawn in several orders, crossings counted per panel. |
| [`sweep_steps`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html#cocross.viz.sweep_steps)(matrix, *[, n_steps, start, ...]) | The barycentre heuristic step by step: a row of two-layer drawings. |
| [`heatmap`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(obj[, row_order, col_order, ...]) | One relation as a heat map in its co-ordered orders. |
| [`block_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html#cocross.viz.block_matrix)(model_or_schema, *[, orders, ...]) | The structured block matrix (supra-adjacency) of a multipartite graph. |
| [`multipartite`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html#cocross.viz.multipartite)(model, *[, layers, one_mode, ...]) | k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders. |
| [`alluvial`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html#cocross.viz.alluvial)(orders_by_time[, labels, ...]) | Rank flows across periods: every element is a band from its rank in one period to the next. |
| [`mosaic`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)(model[, cells, sets, mirror, labels, ...]) | Matrix of matrices: every relation in its block, every set in its order. |
| [`chain`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html#cocross.viz.chain)(model, path[, cells, title, figsize, ...]) | Staircase of the relations along a path of sets, shared axes aligned. |
| [`star`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html#cocross.viz.star)(model, centre[, cells, sets, title, ...]) | The centre set as shared rows, every attribute matrix beside it. |
| [`parallel_lists`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html#cocross.viz.parallel_lists)(model, sets[, bundles, ...]) | Sets as vertical lists in their orders, links drawn between neighbours. |
| [`radial`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html#cocross.viz.radial)(model[, sets, cells, labels, ...]) | Radial (hive) layout: one axis per set around the centre, for cyclic schemas. |
| [`schema_graph`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html#cocross.viz.schema_graph)(schema_or_model[, values, ...]) | The schema as a graph: sets are nodes, relations are edges. |
| [`convergence`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html#cocross.viz.convergence)(model_or_models[, names, title, ...]) | Objective after every sweep, for one model or several. |
| [`before_after`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html#cocross.viz.before_after)(schema, model[, relation, ...]) | One relation in its input order and in the co-ordered order, side by side. |
| [`rank_bump`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html#cocross.viz.rank_bump)(orders_list[, labels, names, ...]) | Bump chart: the rank of every element across several orders. |
| [`rank_intervals`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html#cocross.viz.rank_intervals)(intervals[, labels, point, ...]) | Per-element rank intervals as horizontal bars, best first. |
| [`conflict_map`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html#cocross.viz.conflict_map)(conflict_matrix[, labels, ...]) | Heat map of criterion-pair conflicts (crossings), seriated. |
| [`component_maps`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html#cocross.viz.component_maps)(X[, labels, goal, row_order, ...]) | Goal-oriented component maps: one panel per variable, ordered panels. |
| [`component_order`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html#cocross.viz.component_order)(X[, goal, labels, balance]) | Panel order of the goal-oriented component maps. |
| [`srd`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.srd.html#cocross.viz.srd)(values, reference[, normalize]) | Sum of ranking differences of every column to a reference column. |
| [`small_multiples`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html#cocross.viz.small_multiples)(models[, relation, names, ...]) | One relation over time: a panel per period with stable orders. |
| [`aggregated`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html#cocross.viz.aggregated)(model[, cells, relations, ...]) | Cell-summed blocks for large data: the density of every cell pair. |
| [`to_html`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html#cocross.viz.to_html)(model, path[, cells, title, sets, ...]) | Write a self-contained interactive HTML page of a co-ordered schema. |
| [`caption`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html#cocross.viz.caption)(fig) | The explanatory note a view attached to its figure. |
| [`show_captions`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.show_captions.html#cocross.viz.show_captions)([show]) | Switch drawing the explanatory notes under the figures on or off. |
| [`get_theme`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.get_theme.html#cocross.viz.get_theme)([theme]) | Resolve a theme name (`None`, `"default"`, `"pe"`) or pass a Theme through. |

## Constants

`DEFAULT`

Default theme: Okabe–Ito series colours, book ink and brand blue.

`PE`

University of Pannonia theme: dark blue and turquoise.
