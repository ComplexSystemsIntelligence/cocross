> A synthetic bibliometric university ranking. The shape follows the CWTS Leiden Ranking: size-dependent indicators (P, P_top10, P_top1), size-independent impact (PP_top10, PP_top1), collaboration (PP_collab, PP_int_collab…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html

# cocross.datasets.university_ranking

cocross.datasets.university_ranking(*n_universities=60*, *n_periods=5*, *random_state=0*, *size_weights=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#university_ranking)

A synthetic bibliometric university ranking.

The shape follows the CWTS Leiden Ranking: size-dependent indicators (`P`, `P_top10`, `P_top1`), size-independent impact (`PP_top10`, `PP_top1`), collaboration (`PP_collab`, `PP_int_collab`, `PP_industry`) and open access (`PP_OA`), for five main fields and for overlapping four-year periods. No value comes from the real ranking. Every university has a profile (comprehensive, technical, medical, social), a region, a size and a latent impact that drifts slowly over the periods, so the indicators agree only in part: size against impact and industry against international collaboration are the built-in conflicts.

Parameters:

**n_universities**int, default 60

**n_periods**int, default 5

**random_state**int, optional, default 0

**size_weights**bool, default False

Give the universities their publication counts as element weights. Off by default: size is already an indicator of the performance table, and as an element weight it would let a few large universities decide the order of the indicators.

Returns:

**schema**Schema

The latest period: `performance` (university x indicator, indicator values rescaled to `[0,1]` by their rank), `profile` (university x field, publication shares, context) and `stakeholderweights` (stakeholder x indicator, supplementary).

**truth**dict

`labels` (profile of the universities, group of the indicators: 0 size, 1 impact, 2 collaboration, 3 openness), `orders` (universities by profile, then by impact; indicators by group), `periods` (names), `schemas` (one per period, performance and profile only), `performance` (raw values per period, DataFrames), `by_field` (latest period, one DataFrame of `PP_top10` and `P` per field), `stakeholder_weights` (DataFrame), `impact` (latent impact per period), `region`, `profiles`, `params`.

Examples

```
>>> s, truth = university_ranking(30, 3)
>>> s.relation("performance").matrix.shape
(30, 9)

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use university_ranking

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

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
