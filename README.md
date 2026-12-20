<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/cocross/main/docs/_static/banner.png" alt="cocross: co-ordering many linked matrices"></p>

# cocross

[![tests](https://github.com/ComplexSystemsIntelligence/cocross/actions/workflows/ci.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/cocross/actions/workflows/ci.yml)
[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/cocross)
[![book](https://img.shields.io/badge/book-PDF%20%C2%B7%20EPUB%20%C2%B7%20web-D55E00)](https://complexsystemsintelligence.github.io/cocross/book.html)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25237855.svg)](https://doi.org/10.5281/zenodo.25237855)
[![PyPI](https://img.shields.io/pypi/v/cocross.svg)](https://pypi.org/project/cocross/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/cocross/blob/main/LICENSE)

Co-ordering many linked matrices by crossing minimisation.

How does cocross compare with other packages for reordering linked matrices? See [choosing a package](https://complexsystemsintelligence.github.io/cocross/choosing.html).

Parts use tools, tools fit machines, machines belong to cells; requirements map to
functions, functions to components, components to tests.  Each table shows its
structure only when its rows and columns are in a good order, and because the tables
share their entity sets, one order has to serve all of them at once.  `cocross` finds
that order: every entity set gets one order so that every relation of the schema, be
it a star, a chain, a cycle or any graph, shows its blocks with as few crossing links
as possible.  The orders can then be cut into cells, read as rankings, interpreted as
the conflicts of a decision problem, and drawn as linked views.

```bash
pip install cocross             # NumPy, SciPy, scikit-learn, pandas and NetworkX
pip install "cocross[plot]"     # with matplotlib for the static views
```

```python
import numpy as np
from cocross import CoCross, Schema

rng = np.random.default_rng(0)
uses = np.kron(np.eye(3), np.ones((4, 3)))       # parts x tools: three planted blocks
fits = np.kron(np.eye(3), np.ones((3, 2)))       # tools x machines
p, t, m = rng.permutation(12), rng.permutation(9), rng.permutation(6)

s = Schema()                                     # the same blocks with shuffled rows and columns
s.add_relation("part", "tool", uses[p][:, t], name="uses")
s.add_relation("tool", "machine", fits[t][:, m], name="fits")

model = CoCross(random_state=0).fit(s)
print(model.summary())
print(model.reordered("uses").astype(int))
```

```text
CoCross: schema star, objective 0.3429, sweeps 3
  uses                         core          crossings         54.0  ratio 0.200
  fits                         core          crossings          9.0  ratio 0.143
[[1 1 1 0 0 0 0 0 0]
 [1 1 1 0 0 0 0 0 0]
 [1 1 1 0 0 0 0 0 0]
 [1 1 1 0 0 0 0 0 0]
 [0 0 0 1 1 1 0 0 0]
 [0 0 0 1 1 1 0 0 0]
 [0 0 0 1 1 1 0 0 0]
 [0 0 0 1 1 1 0 0 0]
 [0 0 0 0 0 0 1 1 1]
 [0 0 0 0 0 0 1 1 1]
 [0 0 0 0 0 0 1 1 1]
 [0 0 0 0 0 0 1 1 1]]
```

The ratio compares the crossings of a relation with their expected number under random
orders: the closer it is to zero, the clearer the blocks.

## What is in the package

| Task | Module | Tools |
|---|---|---|
| Describe the data | `cocross.schema` | `Schema` with entity sets, relations (core, context, supplementary; weighted, signed, one-mode), anchors; `Schema.from_matrices`, `Schema.from_long`; the whole schema as one structured block matrix (`Schema.block_matrix`) or one multipartite graph (`Schema.to_multipartite`) |
| Order many tables | `cocross.estimator`, `cocross.order` | `CoCross` (barycentre or median sweeps, joint spectral start, anchors, restarts, multilevel mode for large sets, scikit-learn interface); update rules, spectral coordinates, starts, coarsening |
| Order one table | `cocross.seriate` | fifteen methods in one call: barycentre, median, greedy insertion, adjacent exchange, sifting, exact, simulated annealing, spectral, reciprocal averaging, rank order clustering, bond energy, optimal leaf ordering and baselines; `seriate.compare` puts them side by side |
| Count and compare | `cocross.metrics` | weighted and signed crossings (fast), expected crossings, crossing ratio, the total objective; crossings of hyperedges and of walks along a chain; block measures, Kendall distance, stability |
| Improve and certify | `cocross.refine`, `cocross.exact` | adjacent exchange and sifting, the crossings of every element; exact one-sided crossing minimisation as a linear ordering problem |
| Weights and uncertainty | `cocross.weights` | transforms (log, rank, binary, row and column profiles, chi-square), signed helpers, resampled weights |
| Context and time | `cocross.context`, `cocross.dynamic` | contextual orders tied to a consensus, tension per relation, derived relations; stable orders over time, temporal drift, incremental placement |
| From orders to cells | `cocross.cells` | optimal segmentation of an order by dynamic programming, a catalogue of cell measures (`cell_metrics`), capacity limits, Pareto fronts, joint segmentation, tool switches; co-ordering that keeps every cell whole (`cohesive_order`) |
| Orders as rankings | `cocross.rank` | orientation, Kemeny refinement, consensus; rank aggregation by Borda, Copeland, median rank, MC4, Kemeny and SerialRank (`aggregate`, `compare_aggregations`); rank intervals, leagues, sum of ranking differences |
| Decisions | `cocross.mcdm` | decision chains, AHP with its consistency ratio, ANP, QFD houses and DEMATEL as schemas; PROMETHEE and TOPSIS; PROMETHEE flows against the crossing-optimal ranking; conflict matrix and trade-offs |
| Anomalies and tests | `cocross.anomaly` | crossing contribution of every link, permutation test of block structure |
| Views | `cocross.viz` | two-layer drawings and their comparison, the steps of a sweep, heatmaps, block matrices, multipartite and alluvial drawings, matrix mosaic, chain and star layouts, parallel lists, radial layout, schema graph, rank bumps and intervals, conflict map, goal-oriented component maps, captions, self-contained interactive HTML; colour-blind safe themes |
| Data | `cocross.datasets`, `cocross.io` | the Southern Women, Les Misérables and a product knowledge graph; planted star, chain, cycle, DSM, multipartite, signed and temporal generators and a gallery of bipartite patterns; tool assignment, traceability, university ranking and supplier timeline instances; RDF triples and Turtle files, Excel, NetworkX, GraphML and OCEL input and output |

`CoCross` follows the scikit-learn conventions for parameters (`get_params`,
`set_params`, `clone`); its input is a `Schema` instead of an array.

## Examples

Twelve scripts in `examples/` run in seconds each and print their results; what they
print is recorded in `examples/output/`.  The scripts in `examples/book/` are the worked
examples of the book, one to three per chapter (`ch06b_*.py` is the second of Chapter 6): each
takes one algorithm or analysis through a small parameter study and reads the results.  The documentation shows both sets as a
gallery with their figures, and every API page links to the chapter and the examples that
use the class or function.

| Script | Subject |
|---|---|
| `01_quickstart.py` | one order per set, blocks in every table of a star schema |
| `02_weighted_links.py` | weighted links: transforms, heavy tails and relation weights |
| `03_signed_relations.py` | signed relations: attraction, repulsion and the mirror rule |
| `04_context_and_anchors.py` | context tables and anchors: who shapes the order |
| `05_cyclic_schema.py` | cyclic schemas: when the tables close a loop |
| `06_dsm_mdm.py` | design structure matrices and multi-domain matrices |
| `07_cells_and_capacity.py` | cells under a capacity limit: assigning tools to machines |
| `08_ranking_and_consensus.py` | orders as rankings: leagues, intervals and consensus |
| `09_mcdm_conflict_map.py` | crossings as conflicts: a decision chain and its conflict map |
| `10_component_maps.py` | goal-oriented component maps |
| `11_anomalies.py` | links that do not fit, and whether there is structure at all |
| `12_temporal_orders.py` | orders over time: stable pictures of drifting blocks |

## Documentation and book

- Documentation with an example gallery and the API reference: <https://complexsystemsintelligence.github.io/cocross>
- The companion book, *Seeing Structure in Linked Tables: Co-Ordering Many Matrices by
  Crossing Minimisation* (CC BY 4.0), in four parts and fifteen chapters: foundations
  (ordering one table, schemas and knowledge graphs, multipartite graphs, crossings),
  algorithms (single-table seriation, co-ordering many tables), extensions (weights and
  signs, context and time, cells, rankings, decisions, views, anomalies) and applications
  with an evaluation of the methods and their limits. Every chapter ends with worked
  examples that are also pages of the gallery. Read it as
  [web edition](https://complexsystemsintelligence.github.io/cocross/book/),
  [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf) or
  [EPUB](https://complexsystemsintelligence.github.io/cocross/cocross-book.epub). Its sources are in `book/`;
  `python book/build_figures.py && python book/build_numbers.py` recomputes every figure and number.
- The examples as notebooks, e.g. the
  [quickstart in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/01_quickstart.ipynb).

## Where the method comes from

The package generalises the co-crossing minimisation of a star-shaped schema to any
relational schema, with weights, signs, context relations, anchors and the reading of
crossings as rankings and conflicts:

- Pigler, Fogarassy-Vathy, J. Abonyi, "Scalable co-clustering using a crossing
  minimization – Application to production flow analysis", *Acta Polytechnica Hungarica*
  13(2), 2016, [doi:10.12700/aph.13.2.2016.2.12](https://doi.org/10.12700/aph.13.2.2016.2.12).

The layered-drawing heuristics follow Sugiyama, Tagawa and Toda (1981), Eades and Wormald
(1994) and Jünger and Mutzel (1997); simultaneous orderings of graph collections follow
van Beusekom, Meulemans and Speckmann (2022); the docstrings and the book give the
references.

## Citing

J. Abonyi, *cocross: co-ordering many linked matrices by crossing minimisation*, 2026,
[doi:10.5281/zenodo.25237855](https://doi.org/10.5281/zenodo.25237855) (all versions; version 1.0: [doi:10.5281/zenodo.25237856](https://doi.org/10.5281/zenodo.25237856)).
Please cite also the original publications of the methods you use; see `CITATION.cff` and the
[citing page](https://complexsystemsintelligence.github.io/cocross/citing.html).

## Author, funding and licence

János Abonyi, University of Pannonia, Veszprém, Hungary.  MIT licence; the book is
released under CC BY 4.0.

Supported by the National Research, Development and Innovation Office (NKFIH), project ADVANCED_26 – 157695.
