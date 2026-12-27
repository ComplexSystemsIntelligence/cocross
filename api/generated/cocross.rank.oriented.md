> Give a direction-free order the direction of a reference. An order (element indices, first to last). A score per element (an ideal alternative, a target variable, an anchor).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html

# cocross.rank.oriented

cocross.rank.oriented(*order*, *reference=None*, *reference_order=None*, *descending=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#oriented)

Give a direction-free order the direction of a reference.

Parameters:

**order**sequence of int

An order (element indices, first to last).

**reference**sequence of float, optional

A score per element (an ideal alternative, a target variable, an anchor). With `descending=True` the order is turned so that high scores come first.

**reference_order**sequence of int, optional

A reference order instead of scores; the result runs in its direction.

**descending**bool, default True

Put high reference scores first (a ranking); False puts them last.

Returns:

ndarray of int

`order` or its reverse, whichever agrees better (Spearman correlation) with the reference.

Examples

```
>>> oriented([0, 1, 2], reference=[1.0, 2.0, 3.0]).tolist()
[2, 1, 0]

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use oriented

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking
