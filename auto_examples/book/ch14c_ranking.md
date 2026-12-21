> The third case of Chapter 14 of the book reads a synthetic bibliometric ranking of 60 universities on nine indicators.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html

# A university ranking: conflicts, consensus and leagues

The third case of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) reads a synthetic bibliometric ranking of 60 universities on nine indicators. This example computes the conflicts between the indicators, the rankings of four stakeholders and their consensus, the uncertainty of the places, and leagues of comparable universities, with a parameter study of the number of leagues and of the size of the perturbation.

In the book

This page is a worked example of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#worked-ch14c) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). Every function used below links to its page in the API reference.

## The data and the model

A star around the universities: the performance table as the core, the publication profile by field as context, the stakeholder weights of the indicators as a supplementary table.

```Python
import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells, datasets, mcdm, rank, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)(random_state=0)
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):20s} {[r.role](https://docs.python.org/3/builtins/stdtypes.html#str):13s} "
        f"ratio {[model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)]:.3f}"
    )

```

```
performance          core          ratio 0.848
profile              context       ratio 0.629
stakeholder weights  supplementary ratio 0.652

```

## Conflicts between indicators

The conflict matrix of [Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html) is the share of pairs of universities that two indicators order differently. The three pairs of indicators with the largest conflict are printed.

```Python
[ind](https://docs.python.org/3/builtins/stdtypes.html#list) = list([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["indicator"].labels)
[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray(), columns=[ind](https://docs.python.org/3/builtins/stdtypes.html#list))
[cm](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), normalized=True)
print(f"conflict index {[mcdm.conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)):.3f}")
[pairs](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [cm.where](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.where.html#pandas.DataFrame.where)([np.triu](https://numpy.org/doc/stable/reference/generated/numpy.triu.html#numpy.triu)([np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)([cm.shape](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html#pandas.DataFrame.shape), bool), 1)).stack()
for ([a](https://docs.python.org/3/builtins/stdtypes.html#str), [b](https://docs.python.org/3/builtins/stdtypes.html#str)), [v](https://docs.python.org/3/builtins/functions.html#float) in [pairs.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.Series.sort_values.html#pandas.Series.sort_values)(ascending=False).head(3).items():
    print(f"{[a](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[b](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[v](https://docs.python.org/3/builtins/functions.html#float):.2f}")

```

```
conflict index 0.823
P             PP_top10      0.51
PP_top1       PP_industry   0.50
PP_top10      PP_industry   0.50

```

The conflict map of the nine indicators, seriated so that compatible indicators are neighbours.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html#cocross.viz.conflict_map)([cm](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), title="")
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.4, 4.0)

```

![ch14c ranking](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14c_ranking_001.png)

## Stakeholders and their consensus

Every stakeholder weights the indicators; the weighted sums give four rankings. `compare_aggregations` computes six consensus rankings and their Kemeny cost (pairwise disagreements with the four rankings).

```Python
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["stakeholder_weights"], float)
[X](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [perf.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)()
[orders](https://docs.python.org/3/builtins/stdtypes.html#list) = [[np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-([X](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) @ w), kind="stable") for w in [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)]
[comp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank.compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html#cocross.rank.compare_aggregations)([orders](https://docs.python.org/3/builtins/stdtypes.html#list))
[uni](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["university"].labels
[comp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["first"] = [[uni](https://docs.python.org/3/builtins/stdtypes.html#list)[int([k](https://docs.python.org/3/builtins/functions.html#int))] for [k](https://docs.python.org/3/builtins/functions.html#int) in [comp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["top"]]
print([comp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["kemeny_cost", "kendall_mean", "first"]].round(1))

```

```
            kemeny_cost  kendall_mean first
method
borda             884.0         221.0   U17
copeland          862.0         215.5   U17
median            918.0         229.5   U17
mc4               868.0         217.0   U17
kemeny            846.0         211.5   U17
serialrank        880.0         220.0   U17

```

## Uncertain places

`rank_intervals` perturbs the performance values and re-fits the model; the width of the interval of places says how much a place is supported. The parameter study varies the perturbation scale.

```Python
print("scale  median width  top-10 median width")
for [scale](https://docs.python.org/3/builtins/functions.html#float) in (0.1, 0.2, 0.3):
    [iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
        "university",
        n_boot=20,
        [scale](https://docs.python.org/3/builtins/functions.html#float)=[scale](https://docs.python.org/3/builtins/functions.html#float),
        random_state=0,
        n_init=2,
    )
    [top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [iv.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html#pandas.DataFrame.sort_values)("rank").head(10)
    print(
        f"{[scale](https://docs.python.org/3/builtins/functions.html#float):5.1f} {[iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['width'].median():13.1f}"
        f" {[top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)['width'].median():20.1f}"
    )

```

```
scale  median width  top-10 median width
  0.1           6.8                  5.3
  0.2          14.2                  8.7
  0.3          18.4                 11.6

```

## Leagues

Leagues are cells of the university order. On a dense value table the grouping efficacy of binary blocks fails and the mean squared residue (MSR) is the objective to use. The parameter study varies the number of leagues and prints their sizes and the MSR of the cut.

```Python
print("objective  leagues  sizes                     msr")
for [obj](https://docs.python.org/3/builtins/stdtypes.html#str) in ("efficacy", "msr"):
    for [k](https://docs.python.org/3/builtins/functions.html#int) in (3, 4, 5, 6):
        [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
            [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
            on="university",
            relation="performance",
            n_cells=[k](https://docs.python.org/3/builtins/functions.html#int),
            objective=[obj](https://docs.python.org/3/builtins/stdtypes.html#str),
        )
        [sizes](https://docs.python.org/3/builtins/stdtypes.html#list) = [len([c.members](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.members)(g)) for g in range([c.n_cells](https://docs.python.org/3/builtins/functions.html#int))]
        [met](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cells.cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), relation="performance")
        print(f"{[obj](https://docs.python.org/3/builtins/stdtypes.html#str):9s} {[k](https://docs.python.org/3/builtins/functions.html#int):7d}  {str([sizes](https://docs.python.org/3/builtins/stdtypes.html#list)):25s} {[met](https://docs.python.org/3/builtins/stdtypes.html#dict)['msr']:.4f}")

```

```
objective  leagues  sizes                     msr
efficacy        3  [1, 1, 58]                0.0560
efficacy        4  [1, 1, 1, 57]             0.0567
efficacy        5  [1, 1, 1, 1, 56]          0.0566
efficacy        6  [1, 1, 1, 1, 1, 55]       0.0562
msr             3  [19, 21, 20]              0.0230
msr             4  [5, 14, 21, 20]           0.0313
msr             5  [5, 11, 3, 21, 20]        0.0395
msr             6  [5, 11, 3, 21, 13, 7]     0.0453

```

Efficacy cuts single universities off the ends of the order, whatever the number of leagues; MSR gives leagues of comparable size and a much lower residue than the efficacy cuts for every number of leagues. Five MSR leagues are a reasonable summary. With the mean indicator value as reference, `leagues` numbers them from the strongest.

Rank intervals of the universities (scale 0.2), coloured by their MSR league.

```Python
[c5](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    on="university",
    relation="performance",
    n_cells=5,
    objective="msr",
)
[lg](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank.leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html#cocross.rank.leagues)([c5](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), reference=[X](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean(1))
[iv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "university", n_boot=20, random_state=0, n_init=2
)
[league](https://docs.python.org/3/builtins/stdtypes.html#dict) = dict(zip([lg](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["element"], [lg](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["league"]))
[top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [iv.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html#pandas.DataFrame.sort_values)("rank").head(25).reset_index(drop=True)
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html#cocross.viz.rank_intervals)(
    [top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), leagues=[[league](https://docs.python.org/3/builtins/stdtypes.html#dict)[e] for e in [top](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["element"]], title=""
)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.9, 3.4)
print([lg.groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html#pandas.DataFrame.groupby)("league").size().to_dict())

```

![ch14c ranking](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14c_ranking_002.png)

```
{1: 5, 2: 11, 3: 3, 4: 21, 5: 20}

```

## What next

A report on the ranking shows the conflict map before any league table, says which indicators it combines, and publishes leagues with their rank intervals instead of single places. A stakeholder who insists on a single ranking gets the Kemeny consensus with the warning that the middle of it is not supported by the data.

**Total running time of the script:** (0 minutes 5.515 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
