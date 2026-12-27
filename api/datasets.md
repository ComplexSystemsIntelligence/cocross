> Generators with planted structure and flagship instances. Every function returns (schema, truth): a Schema ready for CoCross and a dictionary with what was planted, so a fitted order can be checked against it.

Source: https://complexsystemsintelligence.github.io/cocross/api/datasets.html

# Data sets

Generators with planted structure and flagship instances.

Every function returns `(schema,truth)`: a `Schema` ready for `CoCross` and a dictionary with what was planted, so a fitted order can be checked against it. The common keys of `truth` are

`"labels"`

block label of every element, per set (`dict[str,ndarray]`);

`"orders"`

a planted order per set (element indices, first to last) under which every relation shows its blocks;

`"cells"`

the planted blocks as lists of element indices, per set;

`"params"`

the arguments of the call.

The generators ([`make_star()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star), [`make_chain()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html#cocross.datasets.make_chain), [`make_cycle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle), [`make_dsm()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm), [`make_signed()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html#cocross.datasets.make_signed), [`make_temporal()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html#cocross.datasets.make_temporal), [`make_overlapping()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html#cocross.datasets.make_overlapping), [`make_cell_formation()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)) plant aligned blocks: block `b` of one set is linked to block `b` of every neighbouring set. A link inside a block appears with probability `density`, a link outside with probability `noise`. Weights are binary, counts (Poisson) or log-normal; links inside a block are heavier than noise links. With `shuffle=True` (the default) the elements are presented in a random order, which is what an ordering method has to undo.

The flagship instances are synthetic but shaped like real cases: [`tool_assignment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment) (flexible manufacturing, product families sharing tool kits, a tool-magazine capacity), [`traceability_qfd()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd) (a systems-engineering V-model with a QFD house of quality and its roof, an electric bicycle), [`university_ranking()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking) (a bibliometric ranking with indicators, fields, periods and stakeholder weights) and [`flavour_network_synthetic()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html#cocross.datasets.flavour_network_synthetic) (recipes, ingredients and flavour compounds); [`make_ocel_log()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html#cocross.datasets.make_ocel_log) writes a small object-centric event log for [`cocross.io.from_ocel()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html#cocross.io.from_ocel). Every function is deterministic for a given `random_state`.

Three small real or shipped data sets return a `Schema` whose `meta` names the source: [`davis_southern_women()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html#cocross.datasets.davis_southern_women) (women x events), [`les_miserables()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html#cocross.datasets.les_miserables) (co-appearance of characters, one-mode) and [`product_knowledge_graph()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html#cocross.datasets.product_knowledge_graph) (an RDF graph in Turtle shipped with the package). [`bipartite_pattern()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html#cocross.datasets.bipartite_pattern) draws the classical kinds of bipartite graphs (blocks, nested, banded, staircase, checkerboard, …) as a single matrix, [`make_multipartite()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html#cocross.datasets.make_multipartite) plants aligned blocks on any schema graph and [`supplier_timeline()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html#cocross.datasets.supplier_timeline) gives a sequence of supplier x part tables with slow drift and one structural break.

Real data sets (the Southern Women, Les Misérables, a product knowledge graph), the instances of the case studies, and generators with planted structure for every pattern and schema type.

## Functions

| [`make_star`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)([n_centre, leaf_sizes, n_blocks, ...]) | A star schema: one central set linked to several attribute sets. |
|---|---|
| [`make_chain`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html#cocross.datasets.make_chain)([sizes, n_blocks, density, ...]) | A chain schema `A-B-C-...` with aligned blocks. |
| [`make_cycle`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)([sizes, n_blocks, density, ...]) | A cyclic schema whose last relation links back to the first set. |
| [`make_dsm`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm)([n, n_blocks, density, noise, ...]) | A design structure matrix (one-mode relation) with modules and buses. |
| [`make_signed`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html#cocross.datasets.make_signed)([n_rows, n_cols, n_blocks, ...]) | A signed relation: attraction inside the blocks, repulsion between opposite blocks. |
| [`make_temporal`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html#cocross.datasets.make_temporal)([n_periods, n_rows, n_cols, ...]) | A sequence of schemas whose row blocks drift over time. |
| [`make_overlapping`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html#cocross.datasets.make_overlapping)([n_rows, n_cols, n_blocks, ...]) | Overlapping blocks: neighbouring blocks share some rows and columns. |
| [`make_cell_formation`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)([n_machines, n_parts, ...]) | A machine-part incidence matrix for cell formation. |
| [`tool_assignment`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)([n_products, n_tools, ...]) | Products, cutting tools and machines of a flexible manufacturing cell. |
| [`traceability_qfd`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd)([random_state, shuffle]) | Systems-engineering traceability with a QFD house of quality. |
| [`university_ranking`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)([n_universities, ...]) | A synthetic bibliometric university ranking. |
| [`flavour_network_synthetic`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html#cocross.datasets.flavour_network_synthetic)([n_recipes, ...]) | Recipes, ingredients and flavour compounds: a teaching example. |
| [`make_ocel_log`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html#cocross.datasets.make_ocel_log)([n_customers, n_orders, ...]) | A small synthetic object-centric event log in OCEL 2.0 JSON form. |
| [`order_agreement`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html#cocross.datasets.order_agreement)(found, planted) | Agreement of two orders, direction-free: the absolute Kendall rank correlation of the positions. |
| [`block_contiguity`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(order, labels) | How contiguous the planted blocks are along an order. |
| [`davis_southern_women`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html#cocross.datasets.davis_southern_women)([shuffle, random_state]) | Davis' Southern Women: 18 women and the 14 social events they attended. |
| [`les_miserables`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html#cocross.datasets.les_miserables)([shuffle, random_state]) | Co-appearance of the 77 characters of Victor Hugo's *Les Misérables*. |
| [`product_knowledge_graph`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html#cocross.datasets.product_knowledge_graph)([as_triples]) | A small product knowledge graph shipped as an RDF (Turtle) file. |
| [`bipartite_pattern`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html#cocross.datasets.bipartite_pattern)(kind[, n_rows, n_cols, k, ...]) | One table drawn from a classical kind of bipartite graph. |
| [`make_multipartite`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html#cocross.datasets.make_multipartite)(schema_spec, *[, k, ...]) | Aligned blocks planted on any schema graph (a multipartite graph). |
| [`supplier_timeline`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html#cocross.datasets.supplier_timeline)([n_periods, n_suppliers, ...]) | Supplier x part tables over time: slow drift and one structural break. |

## Constants

`PATTERN_KINDS`

One of `'blocks'`, `'biclique'`, `'complete'`, `'nested'`, `'banded'`, `'staircase'`, `'checkerboard'`, `'random'`, `'powerlaw'`, `'robinson'`.
