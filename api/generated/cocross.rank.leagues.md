> Read the cells of an order as leagues and the order within as rank. Result of cocross.cells.segment() on the ranked set. Source of the order; default the order stored in cells.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html

# cocross.rank.leagues

cocross.rank.leagues(*cells*, *model=None*, *reference=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#leagues)

Read the cells of an order as leagues and the order within as rank.

Parameters:

**cells**Cells

Result of [`cocross.cells.segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment) on the ranked set.

**model**CoCross or dict of orders, optional

Source of the order; default the order stored in `cells`.

**reference**sequence of float, optional

Scores giving the direction (high first); the league order and the ranks follow it.

Returns:

pandas.DataFrame

One row per element in ranking order with `element`, `label`, `league` (1 = top), `rank_in_league` and `rank`.

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use leagues

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
