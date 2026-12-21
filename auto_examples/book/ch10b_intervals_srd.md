> Chapter 10 of the book asks how certain the places of a ranking are, which elements are comparable, and how far a ranking lies from a reference.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html

# Rank intervals, leagues and SRD for a university ranking

[Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html) asks how certain the places of a ranking are, which elements are comparable, and how far a ranking lies from a reference. This example takes the synthetic university data, orients the co-ordered order, computes rank intervals under growing noise, cuts the ranking into leagues and compares the indicators and two aggregations by the sum of ranking differences with its randomisation test.

In the book

This page is a worked example of [Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), *Orders as rankings*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#worked-ch10b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py). Every function used below links to its page in the API reference.

## The data and the orientation

Sixty universities, nine indicators, five fields and four stakeholder groups in a star. Co-ordering gives an order without a direction; `oriented` turns it so that the mean indicator value falls along it.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), viz
from cocross.cells import [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)
from cocross.rank import (
    [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate),
    [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues),
    [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented),
    [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals),
    [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd),
    [srd_random](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html#cocross.rank.srd_random),
)

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)(random_state=0)
[perf](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance").matrix.toarray()
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"].labels
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [perf](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean(axis=1)
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html#cocross.rank.oriented)([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"], reference=[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("first five:", [[names](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:5]])
print("last five: ", [[names](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[-5:]])

```

```
Schema(sets=[university(60), indicator(9), field(5), stakeholder(4)], relations=[performance[core], profile[context], stakeholder weights[supplementary]], kind='star')
first five: ['U28', 'U38', 'U39', 'U10', 'U27']
last five:  ['U05', 'U34', 'U58', 'U08', 'U11']

```

## Rank intervals

Thirty resamples with ten per cent multiplicative noise on the link values; for every university its baseline place, the median and the fifth and ninety-fifth percentile of its places.

```Python
[ri](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    "university",
    n_boot=30,
    [scale](https://docs.python.org/3/builtins/functions.html#float)=0.1,
    reference=[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
    random_state=0,
)
print([ri.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(8).round(1).to_string(index=False))
print(f"stability {[ri.attrs.get](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.attrs.html#pandas.DataFrame.attrs)('stability', float('nan')):.3f}")

```

```
 element label  rank  median  lower  upper  mean  width
      27   U28     1     1.0    1.0    2.5   1.4    1.5
      37   U38     2     3.0    2.0    5.0   3.2    3.0
      38   U39     3     3.0    1.0    4.0   2.7    3.0
       9   U10     4     3.0    1.5    5.0   3.1    3.6
      26   U27     5     5.0    4.0    5.0   4.7    1.0
      12   U13     6     6.5    6.0    8.0   6.7    2.0
      15   U16     7     7.0    6.0    8.0   7.2    2.0
      16   U17     8     8.0    6.0    9.0   8.0    3.0
stability 0.952

```

## How the noise widens the intervals

The mean width of the intervals of the ten best and of all universities for growing noise. Up to ten per cent noise the top of the ranking is far more certain than its middle. At twenty per cent the intervals of the top suddenly span most of the ranking: in some resamples the co-ordered order changes character, and the oriented order then puts other universities first. A ranking read from a seriation is stable only while the dominant gradient of the table stays dominant.

```Python
print("scale  width top 10  width all  stability")
for [scale](https://docs.python.org/3/builtins/functions.html#float) in (0.05, 0.1, 0.2, 0.4):
    [r](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
        "university",
        n_boot=20,
        [scale](https://docs.python.org/3/builtins/functions.html#float)=[scale](https://docs.python.org/3/builtins/functions.html#float),
        reference=[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
        random_state=0,
    )
    print(
        f"{[scale](https://docs.python.org/3/builtins/functions.html#float):5.2f}  {[r.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(10)['width'].mean():12.1f}"
        f"  {[r](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['width'].mean():9.1f}"
        f"  {[r.attrs.get](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.attrs.html#pandas.DataFrame.attrs)('stability', float('nan')):9.3f}"
    )

```

```
scale  width top 10  width all  stability
 0.05           1.3        4.0      0.975
 0.10           3.2        7.6      0.951
 0.20          44.7       31.9      0.855
 0.40          45.3       35.5      0.787

```

## Leagues

The universities ranked by their mean value are cut by the residue objective into leagues of at least four. The table gives the league, the place within the league and the overall place.

```Python
[ranking](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "university": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), kind="stable"),
    "indicator": [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["indicator"],
}
[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    [ranking](https://docs.python.org/3/builtins/stdtypes.html#dict),
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    on="university",
    relation="performance",
    objective="msr",
    min_size=4,
)
[lg](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues)([c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), [ranking](https://docs.python.org/3/builtins/stdtypes.html#dict), reference=[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print([lg.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(10).to_string(index=False))
print("league sizes:", [lg.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("league").size().tolist())

```

```
 element label  league  rank_in_league  rank
      16   U17       1               1     1
       1   U02       1               2     2
      39   U40       1               3     3
       3   U04       1               4     4
      47   U48       1               5     5
      44   U45       1               6     6
      34   U35       1               7     7
      55   U56       1               8     8
      45   U46       1               9     9
      48   U49       1              10    10
league sizes: [12, 7, 6, 4, 9, 7, 6, 9]

```

## League means

The mean indicator value of every league falls from the first league to the last, so the leagues are ordered groups of comparable universities.

```Python
for [L](https://docs.python.org/3/builtins/functions.html#int), [grp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) in [lg.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("league"):
    print(
        f"league {[L](https://docs.python.org/3/builtins/functions.html#int)}: {len([grp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)):2d} universities, "
        f"mean {[mean](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[grp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['element']].mean():.3f}"
    )

```

```
league 1: 12 universities, mean 0.737
league 2:  7 universities, mean 0.626
league 3:  6 universities, mean 0.568
league 4:  4 universities, mean 0.519
league 5:  9 universities, mean 0.483
league 6:  7 universities, mean 0.428
league 7:  6 universities, mean 0.362
league 8:  9 universities, mean 0.252

```

## The sum of ranking differences

Every indicator ranks the universities; Borda and Kemeny aggregate the indicators. The reference is the mean value. `p_random` is the share of random rankings that come at least as close to the reference.

```Python
[X](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [
        [perf](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
        [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([perf.T](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "borda").scores,
        [aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate)([perf.T](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "kemeny").scores,
    ]
)
[labels](https://docs.python.org/3/builtins/stdtypes.html#list) = list([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["indicator"].labels) + ["Borda", "Kemeny"]
[tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html#cocross.rank.srd)(
    [X](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), reference="mean", [names](https://docs.python.org/3/builtins/stdtypes.html#list)=[labels](https://docs.python.org/3/builtins/stdtypes.html#list), n_random=2000, random_state=0
)
print([tab.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html#pandas.DataFrame.sort_values)("srd_normalized").round(3).to_string())

```

```
                  srd  srd_normalized  p_random
method
Kemeny           74.0           4.111     0.000
Borda           121.0           6.722     0.000
P_top1          318.0          17.667     0.000
P_top10         394.0          21.889     0.000
P               650.0          36.111     0.000
PP_top1         722.0          40.111     0.000
PP_top10        770.0          42.778     0.000
PP_collab       832.0          46.222     0.000
PP_int_collab   878.0          48.778     0.001
PP_OA           998.0          55.444     0.017
PP_industry    1054.0          58.556     0.066

```

## The random reference

The distribution of the normalised SRD of random rankings of sixty items: a ranking beyond its fifth percentile is no closer to the reference than chance.

```Python
[rnd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [srd_random](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html#cocross.rank.srd_random)(60, n_random=5000, random_state=0)
print(
    f"random SRD: mean {[rnd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean():.1f}, "
    f"5th percentile {[np.percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html#numpy.percentile)([rnd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 5):.1f}"
)

```

```
random SRD: mean 66.5, 5th percentile 57.4

```

## The intervals drawn

Rank intervals of the twenty best universities: bars from the fifth to the ninety-fifth percentile of the places, dots at the median place.

```Python
[top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [ri.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(20).set_index("label")
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html#cocross.viz.rank_intervals)(
    [top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["lower", "upper", "median"]],
    title="The twenty best universities",
)

```

![The twenty best universities](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch10b_intervals_srd_001.png)

## What next

Report a ranking with its intervals or its leagues, never as bare places, and check every single indicator against the consensus with SRD before using it alone. [Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html) turns the conflicts between indicators into a decision problem.

**Total running time of the script:** (0 minutes 7.043 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
