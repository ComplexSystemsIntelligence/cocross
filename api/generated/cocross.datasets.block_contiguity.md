> How contiguous the planted blocks are along an order. The score is (k - 1) / c, where k is the number of blocks and c the number of label changes between neighbours of the order.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html

# cocross.datasets.block_contiguity

cocross.datasets.block_contiguity(*order*, *labels*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#block_contiguity)

How contiguous the planted blocks are along an order.

The score is `(k-1)/c`, where `k` is the number of blocks and `c` the number of label changes between neighbours of the order. It is 1 when every block is one run, whatever the sequence of the blocks, and it falls as misplaced elements split the runs. Elements with a negative label (buses, orphans) are skipped.

Parameters:

**order**ndarray of int

Element indices, first to last.

**labels**ndarray of int

Planted block label of every element.

Returns:

float

In `(0,1]`.

Examples

```
>>> import numpy as np
>>> block_contiguity(np.array([0, 2, 1, 3]), np.array([0, 1, 0, 1]))
1.0

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py), [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use block_contiguity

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

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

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

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
