> A set of entity sets and the weighted relations between them. Add a relation between two sets (creating the sets when needed). Row set and column set; equal for a one-mode relation.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html

# cocross.schema.Schema

classcocross.schema.Schema[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A set of entity sets and the weighted relations between them.

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> s.add_relation("machine", "part", np.eye(3))
Relation(name='machine-part', ...)

```

add_relation(*source*, *target*, *matrix*, *name=None*, *role='core'*, *coupling=None*, *weight=1.0*, *signed=None*, *mask=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.add_relation)

Add a relation between two sets (creating the sets when needed).

Parameters:

**source, target**str

Row set and column set; equal for a one-mode relation.

**matrix**array-like, sparse matrix or pandas.DataFrame

Weights of shape `(n_source,n_target)`. A DataFrame gives the labels of new sets. NaN entries are treated as missing.

**name**str, optional

Defaults to `"source-target"` (made unique).

**role**{“core”, “context”, “supplementary”}, default “core”

**coupling**float, optional

Strength of a context relation; default 0.5 for context, 1 for core.

**weight**float, default 1.0

Importance of the relation.

**signed**bool, optional

Defaults to True when the matrix has negative entries.

**mask**array-like of bool, optional

Observed entries. Defaults to the non-NaN entries of a dense input, or to all entries.

Returns:

Relation

add_set(*name*, *labels=None*, *n=None*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.add_set)

Add an entity set (or update the labels of an existing one).

Parameters:

**name**str

Name of the set.

**labels**sequence, optional

Element names; defaults to `name[0]`, `name[1]`, …

**n**int, optional

Number of elements when no labels are given.

**weights**iterable of float, optional

Element weights.

Returns:

EntitySet

anchor(*set_name*, *target=None*, *order=None*, *strength=1.0*, *fixed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.anchor)

Anchor a set to a target order (goal-oriented ordering).

Parameters:

**set_name**str

The anchored set.

**target**sequence of float, optional

A score per element; the target order sorts it ascending (give `-score` to put the highest first).

**order**sequence of int, optional

The target order itself (element indices, first to last).

**strength**float, default 1.0

Pull towards the target, relative to the links of the set.

**fixed**bool, default False

Keep the target order exactly.

Returns:

Anchor

block_matrix(*orders=None*, *sets=None*, *symmetric=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.block_matrix)

The structured block matrix (supra-adjacency) of the schema.

All entity sets are stacked along both axes, one after the other, so the relation between sets `a` and `b` becomes the block in the rows of `a` and the columns of `b`. A two-mode relation fills that block and, with `symmetric=True`, its transpose fills the mirror block; a one-mode relation (a design structure matrix) sits on the diagonal. The shape of the schema graph shows in the pattern of non-empty blocks: a star gives an arrowhead, a chain a block-tridiagonal matrix, a cycle a block-cyclic one, and one-mode tables on the diagonal give the multi-domain matrix (MDM) of Lindemann, Maurer and Braun (2009, doi:10.1007/978-3-540-87889-6).

Parameters:

**orders**dict of str to array of int, or fitted CoCross, optional

Order of every set (element indices, first to last); sets without an order keep their input order. A fitted model gives its `orders_`.

**sets**sequence of str, optional

The sets to include, in this sequence; default every set in the order of `sets`. Relations with a set outside the list are left out.

**symmetric**bool, default True

Fill both off-diagonal blocks of a two-mode relation (the adjacency matrix of the undirected multipartite graph); with False only the block of the relation’s own direction is filled.

Returns:

**matrix**scipy.sparse.csr_matrix

Square matrix of size `sumofsetsizes`. Parallel relations between the same two sets are added up.

**offsets**dict of str to (int, int)

Rows (and columns) `start:stop` of every set.

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("a", "b", np.array([[1, 0], [0, 1]]))
>>> _ = s.add_relation("b", "c", np.array([[1], [1]]))
>>> B, off = s.block_matrix()
>>> B.shape, off["c"]
((5, 5), (4, 5))

```

copy()[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.copy)

A copy whose sets, relations and anchors can be changed independently.

The entity sets, relations and anchors are new objects, so changing the role, coupling or weight of a relation of the copy leaves the original untouched; the matrices and label lists themselves are shared (they are treated as read only).

Returns:

Schema

classmethodfrom_long(*frame*, *source*, *target*, *value=None*, *schema=None*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.from_long)

Add a relation from a long table (one row per link).

Parameters:

**frame**pandas.DataFrame

Long table.

**source, target**str

Column names holding the element labels; also used as set names.

**value**str, optional

Column of weights; 1 for every row when omitted. Repeated pairs are summed.

**schema**Schema, optional

Add to this schema instead of a new one.

****kwargs**

Passed to [`add_relation()`].

Returns:

Schema

The new schema, or `schema` with the relation added.

classmethodfrom_matrices(*relations*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.from_matrices)

Build a schema from `{(source,target):matrix}`.

Parameters:

**relations**dict of (str, str) to array-like

Matrix of every relation, keyed by its source and target sets.

****kwargs**

Passed to every [`add_relation()`].

Returns:

Schema

incident(*set_name*, *active_only=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.incident)

Relations touching a set, with the side the set is on.

Parameters:

**set_name**str

Name of the set.

**active_only**bool, default True

Skip relations without pull (strength 0, e.g. supplementary).

Returns:

list of (Relation, str)

Each relation with `"row"`, `"col"` or `"both"` (one-mode).

kind()[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.kind)

Shape of the active schema graph.

Returns:

str

`"pair"`, `"star"`, `"chain"`, `"tree"`, `"cycle"` or `"general"`.

neighbours(*set_name*, *active_only=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.neighbours)

Sets linked to `set_name` by a relation (itself for a self-loop).

Parameters:

**set_name**str

Name of the set.

**active_only**bool, default True

Skip relations without pull (strength 0, e.g. supplementary).

Returns:

list of str

relation(*name*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.relation)

Return the relation called `name`.

Parameters:

**name**str

Name of the relation.

Returns:

Relation

Raises:

KeyError

If no relation has that name.

to_multipartite()[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Schema.to_multipartite)

The schema as one multipartite (k-partite) networkx graph.

Every element becomes a node `"set:label"` with the attributes `set` (its entity set), `label`, `index` (position in the input order), `subset` (the number of its set, for `networkx.multipartite_layout()`) and `weight` when the set has element weights. Every non-zero entry of a relation becomes an edge with the attributes `relation` and `weight`. A one-mode relation gives edges inside its set; a directed one (an asymmetric matrix) is added up over both directions. When several relations join the same two elements the weights are added and `relation` names the first, while `relations` lists them all.

Returns:

networkx.Graph

With the graph attributes `sets` (set names in order) and `kind` (the shape of the schema graph, see [`kind()`]).

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("woman", "event", np.array([[1, 1], [0, 1]]))
>>> G = s.to_multipartite()
>>> G.number_of_nodes(), G.number_of_edges(), G.nodes["woman:woman[0]"]["set"]
(4, 3, 'woman')

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html#sphx-glr-auto-examples-book-ch02b-long-tables-py), [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use Schema

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table

!

[Weighted links: transforms, heavy tails and relation weights](https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html)

Weighted links: transforms, heavy tails and relation weights

!

[Signed relations: attraction, repulsion and the mirror rule](https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html)

Signed relations: attraction, repulsion and the mirror rule

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[Cyclic schemas: when the tables close a loop](https://complexsystemsintelligence.github.io/cocross/auto_examples/05_cyclic_schema.html)

Cyclic schemas: when the tables close a loop

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph

!

[Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html)

Long tables and a spreadsheet round trip

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Relation weights in a star with a dominant table

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move

!

[Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

Cell measures and objectives, weighted and binarised

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
