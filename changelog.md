> Release history of cocross: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/cocross/changelog.html

# Changelog

## Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

### 1.0 - 2026-12-15

First public release, together with the first edition of the companion book *Seeing Structure in Linked Tables: Co-Ordering Many Matrices by Crossing Minimisation*. Author: János Abonyi.

#### Added

- **Relational schemas.**`Schema` holds entity sets with labels and weights and the relations between them: two-mode or one-mode (design structure matrices), weighted or signed, in the role of core, context (weaker coupling) or supplementary (placed, not pulling) relations, and anchors that tie a set to a target order or score. `Schema.from_matrices` and `Schema.from_long` build a schema from a dictionary of matrices or from a long table. Stars, chains, cycles and general graphs are recognised.

- **Co-ordering.**`CoCross` orders every set at once: weighted barycentre or median sweeps as block Gauss–Seidel steps of one placement energy, a joint spectral start (one Fiedler vector per connected component), damping on cyclic schemas, balancing of relations of different size, soft and fixed anchors, several restarts, optional local refinement by adjacent exchange or sifting (`cocross.refine`), and a multilevel mode for large sets (`multilevel=`). The estimator follows the scikit-learn conventions for its parameters.

- **Measures** (`cocross.metrics`): weighted and signed crossing counts by a vectorised inversion count (a hundred thousand links in a fraction of a second), their expectation under random orders and the crossing ratio, the total objective of a schema with the cost of soft anchors, crossings of probabilistic links, of hyperedges across parallel axes and of walks along a chain, block measures (Q measure, grouping efficacy, Moran’s I, bandwidth, anti-Robinson events, mean squared residue) and distances between orders.

- **Exact one-sided solution** (`cocross.exact`): one-sided crossing minimisation as a linear ordering problem with a mixed-integer programme for small sets, and the crossing matrix.

- **Weights, signs and uncertainty** (`cocross.weights`): transforms of the link weights, signed helpers and resampled weights for rank intervals.

- **Context and time** (`cocross.context`, `cocross.dynamic`): contextual orders tied to a consensus order, tension per relation, derived relations through a chain, stable orders over a sequence of schemas, temporal drift and incremental placement of new elements.

- **Ordering a single table** (`cocross.seriate`): fifteen methods behind one call (identity, random, degree, alternating barycentre and median, greedy insertion, adjacent exchange, sifting, exact, spectral seriation, reciprocal averaging, rank order clustering, bond energy, optimal leaf ordering, simulated annealing), the one-sided problem, and a comparison table of crossings, bond energy and Moran’s I; pair rules for weighted crossings (product, minimum, maximum, unit), per-element crossings and the bond energy.

- **Cells** (`cocross.cells`): optimal segmentation of an order by dynamic programming, with capacity limits, Pareto fronts, joint segmentation across relations and the tool switches of a sequence; a catalogue of unweighted and weighted cell measures (`cell_metrics`: exceptional elements, voids, grouping efficiency and efficacy, weighted efficacy, density, mean squared residue, modularity, bond energy); and the cell-preserving co-ordering `cohesive_order`, which keeps planted modules whole where plain crossing minimisation breaks them up.

- **Local refinement**: a min-max objective that lowers the largest per-element crossing count (`refine_orders(objective="max")`, `CoCross(refine="max")`).

- **Rankings** (`cocross.rank`): orientation of an order, Kemeny refinement, consensus of several orders, rank aggregation by Borda, Copeland, median rank, MC4, Kemeny and SerialRank with a comparison table, rank intervals, leagues and the sum of ranking differences.

- **Decisions** (`cocross.mcdm`): decision chains, AHP priorities (eigenvector or geometric mean) with the consistency ratio, AHP trees, ANP supermatrices, QFD houses and DEMATEL as schemas; PROMETHEE flows with six preference-function types, compared with the crossing-optimal ranking; TOPSIS; the conflict matrix of criteria and trade-off pairs.

- **Anomalies and tests** (`cocross.anomaly`): the crossing contribution of every link and a permutation test of block structure.

- **Views** (`cocross.viz`): two-layer drawings with every crossing marked, side-by-side comparisons of orders and step-by-step barycentre sweeps, heat maps with cells and unobserved entries, block (supra-adjacency) matrices of multipartite graphs, multi-layer drawings, alluvial rank flows, a compact matrix mosaic, chain and star layouts, parallel lists, radial layout of cyclic schemas, schema graph, convergence, before and after, rank bumps and rank intervals, conflict map, goal-oriented component maps, small multiples, aggregated views of large data, and self-contained interactive HTML with linked highlighting.

- **Data and input/output** (`cocross.datasets`, `cocross.io`): generators with planted structure for stars, chains, cycles, general multipartite schemas, design structure matrices, signed and temporal data and nine kinds of bipartite pattern; Davis’ Southern Women and the Les Misérables co-appearances (through NetworkX); a product knowledge graph in Turtle; the tool assignment, traceability with QFD and university ranking instances; RDF triples and Turtle (`from_triples`, `from_rdf`, `to_triples`), Excel, NetworkX, GraphML and OCEL input and output; `Schema.block_matrix` and `Schema.to_multipartite`.

- **Examples and book.** Gallery scripts in `examples/` with recorded outputs, one to three worked examples per book chapter in `examples/book/`, the LaTeX sources of the book in `book/` with scripts that recompute every figure and number, and the documentation in `docs/` with an example gallery, an API reference cross-linked with the book, and the book in web, PDF and EPUB form.

- Release tooling: continuous integration on Linux, Windows and macOS with Python 3.10 to 3.13, documentation on GitHub Pages, publication on PyPI through trusted publishing, Zenodo metadata, `CITATION.cff` and a conda-forge recipe.
