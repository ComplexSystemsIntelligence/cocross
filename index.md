> Co-ordering many linked matrices by crossing minimisation: one order per entity set so that every relation of a star, chain, cycle or any schema shows its blocks; cells, rankings, decision conflicts and views.

Source: https://complexsystemsintelligence.github.io/cocross/

# cocross: co-ordering many linked matrices

![cocross](https://complexsystemsintelligence.github.io/cocross/_images/banner.png)

**cocross** orders many linked tables at once. Parts use tools, tools fit machines; requirements map to functions, functions to components; alternatives are scored on criteria that stakeholders weigh. Each table shows its structure only when its rows and columns are in a good order, and because the tables share their entity sets, one order has to serve all of them. The package gives every entity set one order so that every relation of the schema, a star, a chain, a cycle, a design structure matrix or any graph, shows its blocks with as few crossing links as possible. It generalises the co-crossing minimisation of a star schema (Pigler, Fogarassy-Vathy and Abonyi, 2016) through one weighted placement energy whose set-wise minimiser is the barycentre.

The same ideas work at both ends of the scale. A single table can be ordered by fifteen methods, from crossing minimisation to spectral orders and the bond energy algorithm, and the methods can be compared side by side. A knowledge graph read from RDF triples becomes a schema of linked tables, which can be laid out as one block matrix or drawn layer by layer. The orders can then be cut into cells and measured, kept whole when the groups matter, read as rankings and merged with other rankings, interpreted as the conflicts of a decision problem, tested, and drawn as linked views.

```python
import cocross as cx

s = cx.Schema()
s.add_relation("part", "tool", uses)               # any two-mode table
s.add_relation("tool", "machine", fits)            # a second table that shares the tools
model = cx.CoCross(random_state=0).fit(s)
model.orders_["tool"]                              # one order per entity set
model.reordered("uses")                            # the table in that order
print(model.summary())                             # crossings and ratios per relation

cx.seriate.compare(uses, ["barycenter", "spectral", "bea"])   # one table, several methods

```

Co-ordering many tables

The estimator that gives every entity set one order at once, for any shape of schema, with restarts, local refinement and an exact solution for small sets.

[Co-ordering](https://complexsystemsintelligence.github.io/cocross/api/estimator.html)

Ordering one table

Fifteen methods for a single table: crossing minimisation, spectral and correspondence orders, rank order clustering, bond energy and optimal leaf ordering, with a table that compares them.

[Ordering a single table](https://complexsystemsintelligence.github.io/cocross/api/seriate.html)

Schemas and block matrices

Entity sets and weighted, signed or one-mode relations. A whole schema can be laid out as one structured block matrix or turned into a multipartite graph.

[Schemas](https://complexsystemsintelligence.github.io/cocross/api/schema.html)

Knowledge graphs and files

RDF triples and Turtle files in and out, so that a knowledge graph is read as linked tables; Excel, NetworkX, GraphML and event logs as well.

[Input and output](https://complexsystemsintelligence.github.io/cocross/api/io.html)

Weights and context

Transforms of the weights and resampling; context and supplementary tables, anchors, contextual orders, derived relations and orders over time.

[Weights, signs and uncertainty](https://complexsystemsintelligence.github.io/cocross/api/weights.html)

Cells

Cutting an order into cells, a catalogue of measures of how good the cells are, capacity limits, and orders that keep given groups whole while removing crossings.

[Cells](https://complexsystemsintelligence.github.io/cocross/api/cells.html)

Rankings

An order as a ranking: Kemeny refinement, rank intervals and leagues; merging the rankings of several judges by six methods and comparing the results.

[Rankings](https://complexsystemsintelligence.github.io/cocross/api/rank.html)

Decisions

AHP with its consistency check, ANP, DEMATEL, QFD, PROMETHEE and TOPSIS as linked tables; crossings between criteria read as trade-offs.

[Decisions](https://complexsystemsintelligence.github.io/cocross/api/mcdm.html)

Views

Two-layer drawings, heatmaps, block matrices, multipartite and alluvial drawings, the steps of a sweep, rank and decision views, captions, and self-contained interactive pages.

[Views](https://complexsystemsintelligence.github.io/cocross/api/viz.html)

Data sets

The Southern Women, Les Misérables and a product knowledge graph; the cases of the book; generators with planted blocks for every pattern and every shape of schema.

[Data sets](https://complexsystemsintelligence.github.io/cocross/api/datasets.html)

Anomalies and tests

The crossing contribution of every link and a permutation test of whether a block structure exists at all.

[Anomalies and tests](https://complexsystemsintelligence.github.io/cocross/api/anomaly.html)

The book

*Seeing Structure in Linked Tables*: four parts and fifteen chapters, with worked examples in every chapter, online, as PDF and as EPUB.

[The book](https://complexsystemsintelligence.github.io/cocross/book.html)
