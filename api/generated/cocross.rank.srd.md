> Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009). Every method (column) ranks the objects (rows); ties get average ranks.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html

# cocross.rank.srd

cocross.rank.srd(*scores_or_orders*, *reference='mean'*, *from_orders=None*, *names=None*, *n_random=0*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#srd)

Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009).

Every method (column) ranks the objects (rows); ties get average ranks. The SRD of a method is the sum over objects of the absolute difference between its rank and the rank by the reference; it is normalised by the largest possible value (the reversed ranking) to 0-100.

Parameters:

**scores_or_orders**array-like of shape (n_objects, n_methods), DataFrame or list of orders

Scores per object and method, or a list of orders (element indices, first to last; position 1 is the best).

**reference**{“mean”, “median”, “max”, “min”} or array-like of shape (n_objects,), default “mean”

The reference ranking: a row statistic of the scores (the usual consensus choice) or given scores. For orders the row statistic is taken over positions.

**from_orders**bool, optional

Treat the input as a list of orders; guessed when omitted (a list of permutations).

**names**sequence of str, optional

Method names; defaults to the DataFrame columns or `m0,m1,...`.

**n_random**int, default 0

With a positive value, also compare every SRD with the SRDs of `n_random` random rankings (the CRRN validation of Héberger and Kollar-Hunek): column `p_random` is the share of random rankings at least as close to the reference.

**random_state**int or None

Returns:

pandas.DataFrame

Indexed by method, with `srd` and `srd_normalized` (0-100) (and `p_random`), sorted by `srd`.

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use srd

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking
