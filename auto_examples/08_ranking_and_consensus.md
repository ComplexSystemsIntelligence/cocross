> A university x indicator table ordered by crossing minimisation gives an order of the universities in which similar profiles sit together.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html

# Orders as rankings: leagues, intervals and consensus

A university x indicator table ordered by crossing minimisation gives an order of the universities in which similar profiles sit together. Turned in the direction of a reference it reads as a ranking that uses *all* indicators, without choosing weights for them. The example reads the order of a synthetic bibliometric ranking (shaped like the CWTS Leiden Ranking) as a ranking, compares it with the indicator rankings by the sum of ranking differences, cuts it into leagues, attaches bootstrap rank intervals, and builds a consensus over five periods.

Run: python examples/08_ranking_and_consensus.py [–plot]

In the book

[Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), *Orders as rankings*, explains the method. Its worked examples, [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np
import pandas as pd
from scipy.stats import [spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)
from cocross.[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) import [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)
from cocross.rank import [consensus](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html#cocross.rank.consensus), [kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance), [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues), [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented), [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals), [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data

Sixty universities, nine indicators (size, impact, collaboration, open access), five fields and five four-year periods. No number comes from the real ranking. The performance relation holds every indicator rescaled to 0-1 by its rank; the field profile enters as context.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)(random_state=0)
[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["performance"][[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["periods"][-1]]
print([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print([perf.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(3).round(3).to_string())

```

```
Schema(sets=[university(60), indicator(9), field(5), stakeholder(4)], relations=[performance[core], profile[context], stakeholder weights[supplementary]], kind='star')
           P  P_top10  P_top1  PP_top10  PP_top1  PP_collab  PP_int_collab  PP_industry  PP_OA
U01   2734.0    180.0    16.0     0.066    0.006      0.941          0.489        0.069  0.563
U02  20403.0   2569.0   255.0     0.126    0.013      0.872          0.572        0.052  0.709
U03   5590.0    597.0    61.0     0.107    0.011      0.839          0.383        0.033  0.628

```

## The crossing-based ranking

The fitted order has no direction. `oriented` turns it so that it agrees with a reference, here the mean indicator rank, and the sum of ranking differences (SRD, 0 = identical to the reference, 100 = reversed) compares it with the ranking by every single indicator. The plain crossing order is far from the mean: it follows the axis along which the profiles change most, which here is the hidden impact of the universities, not their mean.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [schema.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance").matrix.toarray().mean(axis=1)
[impact](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["impact"][-1]

def srd_table([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray): [np.ndarray](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) -> [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame):
    scores = [perf.copy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.copy.html#pandas.DataFrame.copy)()
    scores["cocross"] = -[order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).astype(float)
    return [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd)(scores.to_numpy(), reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), names=list(scores.columns))

[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented)([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"], reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("\nSRD to the mean-rank reference")
print(srd_table([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))["srd_normalized"].round(1).to_frame().T.to_string(index=False))
print(
    f"Spearman correlation with the mean {[spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr)(-[order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).statistic:.2f}, "
    f"with the hidden impact {[spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr)(-[order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [impact](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).statistic:.2f}"
)

```

```
SRD to the mean-rank reference
 P_top1  P_top10    P  PP_top1  PP_top10  PP_collab  PP_int_collab  PP_OA  cocross  PP_industry
   22.6     26.9 39.4     41.1      44.0       45.3           45.6   54.1     54.7         56.6
Spearman correlation with the mean 0.27, with the hidden impact 0.64

```

## A goal-oriented ranking

An anchor pulls the university order towards the mean score with a chosen strength. The table is the trade-off: agreement with the goal against the crossings of the performance table, and the width of the bootstrap rank intervals (median over the universities, 5th to 95th percentile, 20 resamples with 20 per cent multiplicative noise on every link). Without an anchor the order is unstable as a ranking: it has no reason to put the best at one end. A weak anchor (0.3) turns it towards the goal and agrees best with the hidden impact, but the intervals stay wide; from strength 1 the ranks are fixed to within a few places, and the order becomes the mean ranking with the profile blocks as tie-breakers. The analysis below uses strength 1.

```Python
print("\nanchor  Spearman with mean  with impact  performance ratio  stability  interval width")
[anchored](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [strength](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.3, 1.0, 3.0):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [schema.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
    if [strength](https://docs.python.org/3/builtins/functions.html#float):
        [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("university", target=-[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [strength](https://docs.python.org/3/builtins/functions.html#float)=[strength](https://docs.python.org/3/builtins/functions.html#float))
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"], reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [anchored](https://docs.python.org/3/builtins/stdtypes.html#dict)[[strength](https://docs.python.org/3/builtins/functions.html#float)] = ([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "university", n_boot=20, scale=0.2, reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), random_state=0)
    print(
        f"{[strength](https://docs.python.org/3/builtins/functions.html#float):6.1f}  {[spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr)(-[order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).statistic:18.2f}"
        f"  {[spearmanr](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html#scipy.stats.spearmanr)(-[order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [impact](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).statistic:11.2f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['performance']:17.3f}"
        f"  {[iv.attrs](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.attrs.html#pandas.DataFrame.attrs)['stability']:9.2f}  {[iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['width'].median():14.1f}"
    )
[s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [anchored](https://docs.python.org/3/builtins/stdtypes.html#dict)[1.0]
[iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)([s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "university", n_boot=20, scale=0.2, reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), random_state=0)
print("\nanchor 1, the first eight with their rank intervals:")
print([iv.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(8)[["label", "rank", "lower", "upper"]].to_string(index=False))

```

```
anchor  Spearman with mean  with impact  performance ratio  stability  interval width
   0.0                0.27         0.64              0.848       0.86            30.8
   0.3                0.85         0.69              0.876       0.90            16.3
   1.0                0.97         0.62              0.895       0.97             4.1
   3.0                1.00         0.58              0.910       0.99             2.0

anchor 1, the first eight with their rank intervals:
label  rank  lower  upper
  U48     1   1.00   4.00
  U04     2   1.00   2.10
  U17     3   1.00   7.10
  U02     4   2.95   6.00
  U40     5   3.00   7.05
  U56     6   3.00   8.00
  U35     7   4.95  10.25
  U52     8   5.00   9.05

```

## Leagues

Cutting the anchored order into contiguous cells (by the mean squared residue of the performance table) gives leagues: universities in one league share a profile, and the rank inside a league is the position in the order.

```Python
[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    {"university": [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "indicator": [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["indicator"]},
    [schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    on="university",
    relation="performance",
    objective="msr",
    n_cells=4,
)
[lg](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues)([cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), reference=[score](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("\nleague  size  mean PP_top10  mean P")
for [k](https://docs.python.org/3/builtins/functions.html#int), [grp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) in [lg.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("league"):
    [idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [grp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["element"].to_numpy()
    print(
        f"{[k](https://docs.python.org/3/builtins/functions.html#int):6d}  {len([idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):4d}  {[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['PP_top10'].iloc[[idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].mean():13.3f}  {[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['P'].iloc[[idx](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].mean():6.0f}"
    )

```

```
league  size  mean PP_top10  mean P
     1    27          0.113    9356
     2     8          0.105    4727
     3     2          0.140    3188
     4    23          0.081    4362

```

## Consensus over the periods

Every period gives its own anchored order; the Kemeny consensus is the order that disagrees least with all of them. The normalised Kendall distance of each period to the consensus shows how far each period strays.

```Python
[period_orders](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["schemas"]:
    [sc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance").matrix.toarray().mean(axis=1)
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [s.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
    [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("university", target=-[sc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [strength](https://docs.python.org/3/builtins/functions.html#float)=1.0)
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [period_orders](https://docs.python.org/3/builtins/stdtypes.html#list).append([oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"], reference=[sc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
[cons](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [consensus](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html#cocross.rank.consensus)([period_orders](https://docs.python.org/3/builtins/stdtypes.html#list))
print("\nperiod      distance to the consensus")
for [per](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in zip([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["periods"], [period_orders](https://docs.python.org/3/builtins/stdtypes.html#list)):
    print(f"{[per](https://docs.python.org/3/builtins/stdtypes.html#str)}  {[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cons](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), normalized=True):24.3f}")

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html#cocross.viz.rank_intervals)([iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), labels=list([iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["label"])).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "08_intervals.png", dpi=150)
    [viz.rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html#cocross.viz.rank_bump)([period_orders](https://docs.python.org/3/builtins/stdtypes.html#list), labels=list([perf.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)), names=[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["periods"]).savefig(
        [OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "08_bump.png", dpi=150
    )
    print("\nSaved 08_intervals.png and 08_bump.png")

```

- ![Rank intervals: bar from lower to upper bound, dot at the median](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_08_ranking_and_consensus_001.png)- ![Rank changes across orders (1 = first)](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_08_ranking_and_consensus_002.png)```
period      distance to the consensus
2013-2016                     0.056
2014-2017                     0.052
2015-2018                     0.060
2016-2019                     0.041
2017-2020                     0.071

Saved 08_intervals.png and 08_bump.png

```**Total running time of the script:** (0 minutes 9.268 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
