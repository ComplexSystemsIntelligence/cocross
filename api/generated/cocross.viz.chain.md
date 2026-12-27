> Staircase of the relations along a path of sets, shared axes aligned. For a path A, B, C, D the blocks are A x B, then C x B below it (the columns of B line up), then C x D to its right (the rows of C line up), and so on, like…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html

# cocross.viz.chain

cocross.viz.chain(*model*, *path*, *cells=None*, ***, *title=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#chain)

Staircase of the relations along a path of sets, shared axes aligned.

For a path `A,B,C,D` the blocks are A x B, then C x B below it (the columns of B line up), then C x D to its right (the rows of C line up), and so on, like the chained houses of quality function deployment or the levels of a bill of materials.

Parameters:

**model**CoCross or (Schema, dict)

Fitted model or schema with orders.

**path**sequence of str

At least two sets; consecutive sets must share a relation.

**cells**Cells or dict, optional

Cells drawn as boundaries and outlines in every block.

**title**str, optional

Figure title.

**figsize**(float, float), optional

Figure size in inches; the blocks fill it and the labels follow the space per element (at least 5 points, else not written).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use chain

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
