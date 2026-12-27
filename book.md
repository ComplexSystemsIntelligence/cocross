> Seeing Structure in Linked Tables: Co-Ordering Many Matrices by Crossing Minimisation (János Abonyi) is the companion book of the package.

Source: https://complexsystemsintelligence.github.io/cocross/book.html

# The book

[![Cover of Seeing Structure in Linked Tables](https://complexsystemsintelligence.github.io/cocross/_images/book-cover.png)](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf)

*Seeing Structure in Linked Tables: Co-Ordering Many Matrices by Crossing Minimisation* (János Abonyi) is the companion book of the package. It starts from one table whose structure appears once its rows and columns are put in order, and goes from one table to many linked tables, to knowledge graphs, cells, rankings, decisions and views. Every figure and every quoted number is computed with the package by `book/build_figures.py`. The book is published under the CC BY 4.0 licence: [read it online](https://complexsystemsintelligence.github.io/cocross/book/index.html), or download the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf) or the [EPUB](https://complexsystemsintelligence.github.io/cocross/cocross-book.epub) edition.

## What the book covers

The fifteen chapters are grouped into four parts.

- **Foundations** (Chapters 1 to 4) shows why a good order reveals the structure of a table, how linked tables, labelled graphs and RDF knowledge graphs become one schema, the kinds of bipartite and multipartite graphs and their drawings, and how crossings are counted and turned into one objective.

- **Algorithms** (Chapters 5 and 6) orders a single table with fifteen methods and says which to use when, then co-orders many tables of any schema and keeps modules whole when they should stay together.

- **Extensions** (Chapters 7 to 13) adds weights, signs and uncertainty; context tables, anchors and time; cells and their measures; orders read as rankings and merged into one; decision methods such as AHP, PROMETHEE and TOPSIS read as linked tables; a catalogue of views; and anomalies and statistical tests.

- **Applications and evaluation** (Chapters 14 and 15) tells seven case studies, from tool magazines and requirements traceability to an RDF product graph and Les Misérables, and measures how close the methods come to the optimum, how they scale and where they stop working.

## Contents

Each chapter gives the idea on a small example, the algorithm, the functions with their parameters, and ends with one to three worked examples that are run from the first line to the last. The worked examples are the pages of the [second part of the gallery](https://complexsystemsintelligence.github.io/cocross/auto_examples/index.html): the book prints their code and output, and the gallery offers them as scripts and notebooks. A worked example is named after its chapter, so `ch06b` is the second worked example of Chapter 6.

### Part I: Foundations

|  | Chapter | Worked examples |
|---|---|---|
| 1 | [Seeing structure by ordering](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html): why an order reveals structure, a table as a drawing, the barycentre, cells, the Southern Women | - [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py) |
| 2 | [Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html): tables as graphs, entity sets and relations in code, labelled graphs, RDF knowledge graphs, roles | - [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py) - [Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html#sphx-glr-auto-examples-book-ch02b-long-tables-py) |
| 3 | [Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html): kinds of bipartite graphs, one-mode tables, three drawings of a multipartite graph, block matrices | - [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py) |
| 4 | [Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html): counting crossings, weights and signs, the linear ordering problem, barycentric coordinates, energy | - [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py) - [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py) |

### Part II: Algorithms

|  | Chapter | Worked examples |
|---|---|---|
| 5 | [Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html): the one-sided problem, alternation, fifteen seriation methods, weighting a table, which method when | - [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py) - [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py) |
| 6 | [Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html): the star algorithm by hand, any schema, starts and restarts, refinement, targeted co-ordering, modules | - [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py) - [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py) - [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py) |

### Part III: Extensions

|  | Chapter | Worked examples |
|---|---|---|
| 7 | [Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html): relation weights, transforms and correspondence analysis, the mirror rule, element and uncertain weights | - [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py) - [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py) |
| 8 | [Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html): context and supplementary tables, anchors, contextual orders, derived relations, time, new elements | - [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py) - [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py) |
| 9 | [From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html): cells and their measures, exact cuts, the number of cells, joint cuts, capacity, tool switching | - [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py) - [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py) |
| 10 | [Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html): Borda, Copeland, Kemeny and SerialRank, crossings as disagreements, rank intervals, leagues, SRD | - [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py) - [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py) |
| 11 | [Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html): AHP, ANP, DEMATEL, PROMETHEE, TOPSIS and QFD as linked tables; crossings as trade-offs | - [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py) - [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py) |
| 12 | [A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html): two-layer, matrix and multipartite views, diagnostics, rankings, component maps, interactive pages | - [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py) |
| 13 | [Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html): links and elements that do not fit, planted exceptions, a permutation test of structure | - [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py) |

### Part IV: Applications and evaluation

|  | Chapter | Worked examples |
|---|---|---|
| 14 | [Case studies](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html): tool magazines, requirements traceability, a university ranking, an RDF product graph, Les Misérables, a signed interaction table, suppliers over time | - [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py) - [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py) - [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py) |
| 15 | [Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html): optimality gaps, planted schemas, single-table methods side by side, scale, limits, software design | - [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py) |

Appendices: the package at a glance; every function at a glance, with the chapter that explains it; data sets and generators; the parameter reference, which tabulates the call and the parameters of every public class and function; and the proofs.

## How the book, the gallery and the API reference are linked

- Every page of the [API reference](https://complexsystemsintelligence.github.io/cocross/api/index.html) names the chapter that explains the class or function, lists the worked examples that use it, and shows the gallery examples in which it appears.

- Every page of the gallery links to its chapter, and every function called in its code links to the API reference.

- In the web edition of the book, the names of the package link to the API reference, and every worked example links to its gallery page and its notebook.
