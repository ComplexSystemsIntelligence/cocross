> Chapter 11 of the book reads decision tables through crossings: crossings between criterion axes are trade-offs, crossings between a ranking and the criteria are disagreements, and the ranking with the fewest of them is a linear…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html

# Conflicts, decision chains and the least contradictory ranking

[Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html) reads decision tables through crossings: crossings between criterion axes are trade-offs, crossings between a ranking and the criteria are disagreements, and the ranking with the fewest of them is a linear ordering problem whose row-sum heuristic is the PROMETHEE net flow. This example takes a regional council’s choice among fourteen public investment projects, scored on seven criteria, and walks through the conflict analysis, a stakeholder chain and the comparison of the two rankings, with two parameter studies.

In the book

This page is a worked example of [Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), *Crossings as conflicts in decisions*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#worked-ch11b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). Every function used below links to its page in the API reference.

## The decision matrix

Fourteen projects, seven criteria. Cost and land use (land) are costs; jobs, tax revenue (tax), emissions saved (emissions), accessibility (access) and social inclusion are benefits. Two hidden factors make the problem realistic: an economic factor drives jobs and tax revenue but also cost and land use, and a social factor drives accessibility, inclusion and emissions saved.

```Python
import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), mcdm, rank, viz

[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(12)
[eco](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [soc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)(14), [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)(14)
[e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)((14, 7))
[X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {
        "cost": 50 + 15 * (0.85 * [eco](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.53 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 0]),
        "land": 20 + 6 * (0.8 * [eco](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.6 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 1]),
        "jobs": 300 + 90 * (0.85 * [eco](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.53 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 2]),
        "tax": 4 + 1.2 * (0.85 * [eco](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.53 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 3]),
        "emissions": 10 + 4 * (0.8 * [soc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.6 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 4]),
        "access": 5 + 2 * (0.85 * [soc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.53 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 5]),
        "inclusion": 5 + 2 * (0.85 * [soc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.53 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 6]),
    },
    index=[f"P{i + 1:02d}" for i in range(14)],
).round(1)
[mx](https://docs.python.org/3/builtins/stdtypes.html#list) = [False, False, True, True, True, True, True]
print([X.to_string](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_string.html#pandas.DataFrame.to_string)())

```

```
     cost  land   jobs  tax  emissions  access  inclusion
P01  56.0  14.2  338.8  3.6        5.8     2.0        3.3
P02  61.4  25.7  354.6  5.1       20.0     8.5        7.4
P03  67.0  23.1  385.1  5.1       11.9     4.5        6.1
P04  63.6  22.1  376.3  5.4       11.7     7.9        8.3
P05  79.2  32.0  476.2  7.1       10.3     4.9        5.5
P06  27.4   8.6  165.7  3.0       13.1     4.4        4.0
P07  39.5  16.3  249.7  3.8       15.1     6.4        6.8
P08  24.5   9.4  210.2  3.1       10.6     5.0        5.2
P09  55.1  13.2  256.7  4.2        9.8     2.6        5.4
P10  59.2  24.0  389.5  5.5        6.2     5.9        4.9
P11  43.6  18.9  194.1  3.6        8.5     3.2        3.6
P12  55.2  22.6  386.6  4.5        7.5     4.6        6.2
P13  22.9  12.7   78.6  2.9       10.7     5.9        4.5
P14  43.6  23.9  347.2  3.6        4.1     4.2        3.6

```

## The conflict matrix and the conflict index

`conflict_matrix` counts, for every pair of criteria, the pairs of projects that the two criteria order in opposite directions (91 pairs of projects in all). `conflict_index` divides the total by its expectation for criteria that rank independently: about 1 means unrelated criteria.

```Python
[K](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))
print([K.astype](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html#pandas.DataFrame.astype)(int).to_string())
print("conflict index:", round([mcdm.conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list)), 3))

```

```
           cost  land  jobs  tax  emissions  access  inclusion
cost          0    18    78   77         44      46         57
land         18     0    75   72         40      55         55
jobs         78    75     0    9         53      39         33
tax          77    72     9    0         44      34         26
emissions    44    40    53   44          0      25         25
access       46    55    39   34         25       0         20
inclusion    57    55    33   26         25      20          0
conflict index: 0.99

```

## A conflict map and the axis order

`axis_order` finds the order of the criterion axes with the fewest crossings between neighbours (a shortest Hamiltonian path through the conflict matrix). The map in that order shows the trade-off of the economic factor: its benefits (jobs, tax) stand at one end, its costs (cost, land) at the other, with strong conflict between them, and the social criteria lie in between, agreeing with each other and unrelated to both.

Conflict map of the fourteen projects: the share of the 91 project pairs that each pair of criteria orders in opposite directions, in the axis order with the fewest crossings between neighbours.

```Python
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cost](https://docs.python.org/3/builtins/functions.html#float) = [mcdm.axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html#cocross.mcdm.axis_order)([K](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
[rec](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = sum([K.iloc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html#pandas.DataFrame.iloc)[[k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 1] for [k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in range(6))
print("recorded order, crossings between neighbours:", int([rec](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64)))
print("best order:", ", ".join([X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)]))
print("crossings between neighbours:", int([cost](https://docs.python.org/3/builtins/functions.html#float)))
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html#cocross.viz.conflict_map)(
    [mcdm.conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list), normalized=True), [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
)
[fig.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes)[0].set_title("", loc="left")
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.0, 3.3)

```

![ch11b conflicts](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch11b_conflicts_001.png)

```
recorded order, crossings between neighbours: 191
best order: jobs, tax, inclusion, access, emissions, land, cost
crossings between neighbours: 138

```

## The pairs in the strongest trade-off

`trade_off_pairs` lists the project pairs where neither project dominates and the criteria favouring each side weigh most equally (equal weights here). These are the pairs a council debate will be about.

```Python
[tp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html#cocross.mcdm.trade_off_pairs)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list), top=5)
print([tp](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["a", "b", "a_better", "b_better", "crossings"]].round(3))

```

```
     a    b  a_better  b_better  crossings
0  P02  P04     0.429     0.571         12
1  P02  P10     0.429     0.571         12
2  P02  P12     0.571     0.429         12
3  P03  P05     0.571     0.429         12
4  P03  P06     0.571     0.429         12

```

## How the conflict index depends on the problem size

A parameter study on random problems with unrelated criteria: the conflict index stays near 1 whatever the number of alternatives and criteria, while the raw number of crossings grows with both. This is what makes the index comparable across problems.

```Python
print("alternatives  criteria  mean crossings  mean index")
for [n](https://docs.python.org/3/builtins/functions.html#int) in (6, 12, 24):
    for [m](https://docs.python.org/3/builtins/functions.html#int) in (4, 8):
        [cr](https://docs.python.org/3/builtins/stdtypes.html#list), [ci](https://docs.python.org/3/builtins/stdtypes.html#list) = , 
        for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(20):
            [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)([seed](https://docs.python.org/3/builtins/functions.html#int)).standard_normal(([n](https://docs.python.org/3/builtins/functions.html#int), [m](https://docs.python.org/3/builtins/functions.html#int)))
            [k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mcdm.conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)([g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).to_numpy()
            [cr](https://docs.python.org/3/builtins/stdtypes.html#list).append([np.triu](https://numpy.org/doc/stable/reference/generated/numpy.triu.html#numpy.triu)([k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 1).sum())
            [ci](https://docs.python.org/3/builtins/stdtypes.html#list).append([mcdm.conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)([g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
        print(
            f"{[n](https://docs.python.org/3/builtins/functions.html#int):12d}  {[m](https://docs.python.org/3/builtins/functions.html#int):8d}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([cr](https://docs.python.org/3/builtins/stdtypes.html#list)):14.1f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([ci](https://docs.python.org/3/builtins/stdtypes.html#list)):10.3f}"
        )

```

```
alternatives  criteria  mean crossings  mean index
           6         4            41.5       0.923
           6         8           209.2       0.996
          12         4           196.3       0.991
          12         8           924.1       1.000
          24         4           819.0       0.989
          24         8          3859.7       0.999

```

## Stakeholders as a decision chain

Four groups weigh the criteria differently. `decision_chain` links them to the criteria (weights) and the criteria to the projects (min-max normalised performance); co-ordering the chain places every group next to the criteria it weighs and every criterion next to the projects that are strong on it.

```Python
[W](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    [
        [0.30, 0.10, 0.25, 0.25, 0.05, 0.05, 0.00],
        [0.05, 0.25, 0.00, 0.00, 0.40, 0.15, 0.15],
        [0.10, 0.05, 0.20, 0.05, 0.05, 0.25, 0.30],
        [0.20, 0.10, 0.20, 0.20, 0.10, 0.10, 0.10],
    ],
    index=["business", "environment", "residents", "treasury"],
    columns=[X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index),
)
[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [mcdm.decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html#cocross.mcdm.decision_chain)([W](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [s](https://docs.python.org/3/builtins/stdtypes.html#str) in ("stakeholder", "criterion", "alternative"):
    print(f"{[s](https://docs.python.org/3/builtins/stdtypes.html#str)}:", ", ".join([model.labels](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.labels)([s](https://docs.python.org/3/builtins/stdtypes.html#str))))
print({[k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray): round(v, 3) for [k](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), v in [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.items()})
[R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [chain.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance").matrix.toarray()
[best](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([W.to_numpy](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_numpy.html#pandas.DataFrame.to_numpy)() @ [R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).argmax(axis=1)
for [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [b](https://docs.python.org/3/builtins/stdtypes.html#str) in zip([W.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index), [X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[best](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)]):
    print(f"weighted-sum winner of {[g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)}: {[b](https://docs.python.org/3/builtins/stdtypes.html#str)}")

```

```
stakeholder: environment, residents, treasury, business
criterion: emissions, land, inclusion, access, cost, jobs, tax
alternative: P06, P13, P08, P07, P09, P02, P11, P04, P03, P01, P12, P10, P14, P05
{'weights': 0.46, 'performance': 0.774}
weighted-sum winner of business: P05
weighted-sum winner of environment: P02
weighted-sum winner of residents: P04
weighted-sum winner of treasury: P02

```

## Net flow against the fewest disagreements

With the weights of the treasury, the function `promethee_vs_crossing` compares the PROMETHEE II ranking (usual criterion) with the ranking that minimises the weighted disagreements of the criteria; fourteen projects are solved exactly with `exact_max_n=14`. `table` gives both ranks.

```Python
[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [W.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)["treasury"].to_numpy()
[cmp](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html#cocross.mcdm.PrometheeComparison) = [mcdm.promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list), exact_max_n=14)
print("Kendall distance:", [cmp.kendall_distance](https://docs.python.org/3/builtins/functions.html#float), " exact:", [cmp.exact](https://docs.python.org/3/builtins/functions.html#bool))
[c1](https://docs.python.org/3/builtins/functions.html#float), [c2](https://docs.python.org/3/builtins/functions.html#float) = [cmp.net_flow_cost](https://docs.python.org/3/builtins/functions.html#float), [cmp.crossing_cost](https://docs.python.org/3/builtins/functions.html#float)
print(f"costs: {[c1](https://docs.python.org/3/builtins/functions.html#float):.2f} (net flow), {[c2](https://docs.python.org/3/builtins/functions.html#float):.2f} (best)")
[t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [cmp.table](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html#cocross.mcdm.PrometheeComparison.table)()
print([t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["net_flow_rank"] != [t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["crossing_rank"]].T.to_string())

```

```
Kendall distance: 6.0  exact: True
costs: 33.60 (net flow), 32.40 (best)
               P04  P05  P06  P07  P10  P12  P13
net_flow_rank    1    6   11    2    4    5   10
crossing_rank    2    5   10    4    1    6   11

```

## How often is the net flow optimal?

A parameter study: random problems with unrelated criteria and random weights, 30 per size. With few alternatives the net-flow ranking is often the least contradictory one; as the number of alternatives grows, cycles in the weighted majorities become common and it almost never is, although its excess cost stays small.

```Python
print("alternatives  same ranking  mean Kendall  cost gap (%)")
for [n](https://docs.python.org/3/builtins/functions.html#int) in (4, 6, 8, 10):
    [same](https://docs.python.org/3/builtins/functions.html#int), [dist](https://docs.python.org/3/builtins/stdtypes.html#list), [gap](https://docs.python.org/3/builtins/stdtypes.html#list) = 0, , 
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(30):
        [r](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1000 + [seed](https://docs.python.org/3/builtins/functions.html#int))
        [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [r.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)(([n](https://docs.python.org/3/builtins/functions.html#int), 5))
        [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html#cocross.mcdm.PrometheeComparison) = [mcdm.promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing)([g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [r.dirichlet](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.dirichlet.html#numpy.random.Generator.dirichlet)([np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(5)))
        [same](https://docs.python.org/3/builtins/functions.html#int) += [c.kendall_distance](https://docs.python.org/3/builtins/functions.html#float) == 0
        [dist](https://docs.python.org/3/builtins/stdtypes.html#list).append([c.kendall_distance](https://docs.python.org/3/builtins/functions.html#float))
        [gap](https://docs.python.org/3/builtins/stdtypes.html#list).append(100 * ([c.net_flow_cost](https://docs.python.org/3/builtins/functions.html#float) / [c.crossing_cost](https://docs.python.org/3/builtins/functions.html#float) - 1))
    print(
        f"{[n](https://docs.python.org/3/builtins/functions.html#int):12d}  {[same](https://docs.python.org/3/builtins/functions.html#int) / 30:12.2f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([dist](https://docs.python.org/3/builtins/stdtypes.html#list)):12.2f}"
        f"  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([gap](https://docs.python.org/3/builtins/stdtypes.html#list)):12.2f}"
    )

```

```
alternatives  same ranking  mean Kendall  cost gap (%)
           4          0.47          0.53          4.54
           6          0.13          1.67          8.27
           8          0.10          2.83          6.61
          10          0.03          5.90          7.65

```

## The cycles behind the disagreement

Even the least contradictory ranking overrules a few weighted majorities, and it does so only where the majorities form cycles. The net preference matrix, ordered by that ranking, shows them: entries below zero above the diagonal are majorities that the ranking has to overrule.

```Python
[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [cmp.crossing_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = -[cmp.net_preference](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[np.ix_](https://numpy.org/doc/stable/reference/generated/numpy.ix_.html#numpy.ix_)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))]
[iu](https://docs.python.org/3/builtins/stdtypes.html#tuple) = [np.triu_indices](https://numpy.org/doc/stable/reference/generated/numpy.triu_indices.html#numpy.triu_indices)(len([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), 1)
[bad](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    ([X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[i]], [X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[j]]) for i, j in zip(*[iu](https://docs.python.org/3/builtins/stdtypes.html#tuple)) if [a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[i, j] < 0
]
print("overruled majorities:", len([bad](https://docs.python.org/3/builtins/stdtypes.html#list)), "of", len([iu](https://docs.python.org/3/builtins/stdtypes.html#tuple)[0]), "pairs")
print([bad](https://docs.python.org/3/builtins/stdtypes.html#list)[:6])
print(
    "Kendall distance between the two rankings:", [cmp.kendall_distance](https://docs.python.org/3/builtins/functions.html#float)
)
[d](https://docs.python.org/3/builtins/functions.html#float) = [rank.kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([cmp.net_flow_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cmp.crossing_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("check with rank.kendall_tau_distance:", [d](https://docs.python.org/3/builtins/functions.html#float))

```

```
overruled majorities: 2 of 91 pairs
[('P10', 'P07'), ('P10', 'P05')]
Kendall distance between the two rankings: 6.0
check with rank.kendall_tau_distance: 6.0

```

## Reading the results

The council’s decision is dominated by one trade-off, the benefits of the economic projects against their cost and land use, and the conflict map shows it at a glance; the conflict index alone, an average over all pairs of criteria, says less. The stakeholder chain shows which groups stand behind which side, and the groups’ own winners differ. Even within one group’s weights the net-flow ranking and the least contradictory ranking differ in six pairs, among them the first place, because the weighted preferences are far from additive there. Those pairs, together with the trade-off pairs above, are the agenda of the debate. [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) applies the same tools to a university ranking.

**Total running time of the script:** (0 minutes 0.845 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
