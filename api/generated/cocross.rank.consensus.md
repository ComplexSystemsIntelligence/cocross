> Consensus of several orders of the same elements. Orders (element indices, first to last), e.g. one per voter, period or bootstrap run. Weight of every order; equal when omitted.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html

# cocross.rank.consensus

cocross.rank.consensus(*orders*, *weights=None*, *method='kemeny'*, *exact_max_n=9*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#consensus)

Consensus of several orders of the same elements.

Parameters:

**orders**sequence of sequences of int

Orders (element indices, first to last), e.g. one per voter, period or bootstrap run.

**weights**sequence of float, optional

Weight of every order; equal when omitted.

**method**{“kemeny”, “borda”}, default “kemeny”

`"borda"` sorts by weighted mean position; `"kemeny"` starts from Borda and minimises the weighted number of disagreeing pairs (insertion local search, exact by dynamic programming when `n<=exact_max_n`).

**exact_max_n**int, default 9

Largest `n` solved exactly by [`kemeny_exact()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html#cocross.rank.kemeny_exact).

Returns:

ndarray of int

The consensus order.

Examples

```
>>> consensus([[0, 1, 2], [0, 2, 1], [0, 1, 2]]).tolist()
[0, 1, 2]

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use consensus

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus
