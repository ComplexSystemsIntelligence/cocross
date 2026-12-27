> Rank intervals of the elements of one set under resampled weights. The schema is fitted once;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html

# cocross.rank.rank_intervals

cocross.rank.rank_intervals(*schema*, *set_name*, *n_boot=50*, *noise='multiplicative'*, *scale=0.2*, *percentiles=(5.0,95.0)*, *reference=None*, *random_state=None*, ***cocross_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#rank_intervals)

Rank intervals of the elements of one set under resampled weights.

The schema is fitted once; then the link weights are perturbed `n_boot` times, CoCross is refitted, every refitted order is turned to the direction of the reference (or of the baseline order) and the ranks are collected.

Parameters:

**schema**Schema

**set_name**str

The set to rank.

**n_boot**int, default 50

Number of resamples.

**noise**{“multiplicative”, “bootstrap”, “interval”, “fuzzy”}, default “multiplicative”

Log-normal multiplicative noise of log-standard deviation `scale` on every link, a bootstrap of the links, or (through [`cocross.weights.sample_weights()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights)) interval or fuzzy weights.

**scale**float, default 0.2

Spread of the multiplicative noise.

**percentiles**tuple of float, default (5, 95)

Lower and upper rank percentiles.

**reference**sequence of float, optional

Scores giving the direction (high first); default the baseline order.

**random_state**int or None

****cocross_kw**

Passed to `CoCross` (default `n_init=2`).

Returns:

pandas.DataFrame

One row per element (in baseline rank order) with columns `label`, `rank` (baseline, 1 = first), `median`, `lower`, `upper`, `mean` and `width`. `attrs["stability"]` is one minus the mean normalised Kendall distance of the resampled orders to the baseline.

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use rank_intervals

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
