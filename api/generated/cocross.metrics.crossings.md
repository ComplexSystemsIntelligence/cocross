> Number (or weight) of crossings of a two-layer drawing. Link weights; zero means no link. Orders of the two layers (element indices first to last); identity when omitted. For a one-mode relation pass the same order twice.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html

# cocross.metrics.crossings

cocross.metrics.crossings(*matrix*, *row_order=None*, *col_order=None*, *signed=False*, *weighted=True*, *row_weights=None*, *col_weights=None*, *pair='product'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#crossings)

Number (or weight) of crossings of a two-layer drawing.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

Link weights; zero means no link.

**row_order, col_order**array of int, optional

Orders of the two layers (element indices first to last); identity when omitted. For a one-mode relation pass the same order twice.

**signed**bool, default False

Draw negative links to the mirror position of their column.

**weighted**bool, default True

Two crossing links cost the product of their weights; with False every link counts 1.

**row_weights, col_weights**array of float, optional

Element weights of the rows and columns (element-weighted crossings): link `(i,j)` then weighs `w_ij*row_weights[i]*col_weights[j]`, so a crossing between links `(a,b)` and `(c,d)` costs `w_abw_cdr_ac_br_cc_d`. With weights on one side only this is link weight times the weight of its endpoint on that side.

**pair**{“product”, “min”, “max”, “unit”}, default “product”

Cost of one crossing of links with weights `a` and `b`: `a*b`, `min(a,b)`, `max(a,b)` or 1 (`"unit"` is the same as `weighted=False`). `"min"` charges a crossing by its weaker link, so one heavy link crossing many light ones costs little; `"max"` by its stronger link. The product rule is the fastest; the other two take about 20 times longer (still a few seconds for 1e5 links).

Returns:

float

The (weighted) crossing number.

Examples

```
>>> crossings(np.array([[0, 1], [1, 0]]))
1.0
>>> crossings(np.array([[0, 2], [3, 0]]), pair="min")
2.0

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py), [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py), [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use crossings

!

[Signed relations: attraction, repulsion and the mirror rule](https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html)

Signed relations: attraction, repulsion and the mirror rule

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
