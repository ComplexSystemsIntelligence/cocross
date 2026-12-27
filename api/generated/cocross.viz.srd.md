> Sum of ranking differences of every column to a reference column. The objects are ranked by every column (ties share their average rank) and by the reference; the SRD of a column is the sum of absolute rank differences.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.srd.html

# cocross.viz.srd

cocross.viz.srd(*values*, *reference*, *normalize=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#srd)

Sum of ranking differences of every column to a reference column.

The objects are ranked by every column (ties share their average rank) and by the reference; the SRD of a column is the sum of absolute rank differences. Normalised, it is divided by its largest possible value (`floor(n**2/2)`), so 0 means the same ranking and 1 the reversed one.

Parameters:

**values**array-like of shape (n,) or (n, k)

Scores of `n` objects in `k` columns.

**reference**array-like of shape (n,)

Reference scores (the goal).

**normalize**bool, default True

Divide by the largest possible SRD.

Returns:

ndarray of shape (k,)

Examples

```
>>> srd([[1, 3], [2, 2], [3, 1]], [1, 2, 3])
array([0., 1.])

```

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use srd

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking
