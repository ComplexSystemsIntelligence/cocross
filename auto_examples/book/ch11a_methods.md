> Chapter 11 of the book introduces the classical methods of multi-criteria decision making one by one on four machine-tool offers.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html

# Six decision methods on one supplier selection

[Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html) introduces the classical methods of multi-criteria decision making one by one on four machine-tool offers. This example applies all of them to a larger problem, the choice among ten suppliers of a cast part judged on six criteria, and asks the practical questions: how consistent must pairwise judgements be, how far do the methods agree, and how much do the PROMETHEE thresholds matter?

In the book

This page is a worked example of [Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), *Crossings as conflicts in decisions*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#worked-ch11a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). Every function used below links to its page in the API reference.

## The decision matrix

Ten suppliers, six criteria. Unit cost, defect rate (parts per million) and lead time are costs; delivery reliability, flexibility and sustainability are benefits. The data are generated from one hidden factor: suppliers with a low unit cost also tend to have few defects and short lead times, but score lower on sustainability. `decision_chain` normalises every criterion to [0, 1] with the costs reversed, so that 1 is always best.

```Python
import numpy as np
import pandas as pd

from cocross import mcdm, rank

[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(11)
[z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)(10)
[e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)((10, 6))
[X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {
        "unit cost": 20 + 3 * (0.8 * [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.6 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 0]),
        "defects": 400 - 120 * (-0.7 * [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.7 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 1]),
        "lead time": 30 - 6 * (-0.6 * [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.8 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 2]),
        "reliability": 92 + 3 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 3],
        "flexibility": 6 + 1.5 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 4],
        "sustainability": 5 + 2 * (0.5 * [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) + 0.87 * [e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 5]),
    },
    index=[f"S{i + 1:02d}" for i in range(10)],
).round(1)
[mx](https://docs.python.org/3/builtins/stdtypes.html#list) = [False, False, False, True, True, True]
print([X.to_string](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_string.html#pandas.DataFrame.to_string)())
[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [mcdm.decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html#cocross.mcdm.decision_chain)([np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)((1, 6)), [X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))
[R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [chain.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("performance").matrix.toarray().T
print("normalised, first three suppliers:")
print(
    [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), index=[X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index), columns=[X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)).head(3).round(2)
)

```

```
     unit cost  defects  lead time  reliability  flexibility  sustainability
S01       22.9    411.0       26.9         91.6          5.4             5.8
S02       24.7    531.2       35.6         94.1          4.7             3.7
S03       23.7    559.2       43.6         89.6          5.3             4.1
S04       16.1    354.1       23.9         91.3          4.9             5.2
S05       20.6    400.2       26.3         95.1          5.7             3.3
S06       19.4    334.9       22.8         88.1          5.0             3.0
S07       18.2    437.2       29.5         89.8          8.1             7.0
S08       21.0    361.5       25.2         88.0          6.9             6.0
S09       18.6    433.6       33.9         94.3          5.3             5.7
S10       16.2    318.4       20.5         91.7          6.7             2.2
normalised, first three suppliers:
     unit cost  defects  lead time  reliability  flexibility  sustainability
S01       0.21     0.62       0.72         0.51         0.21            0.75
S02       0.00     0.12       0.35         0.86         0.00            0.31
S03       0.12     0.00       0.00         0.23         0.18            0.40

```

## Criterion weights from pairwise comparisons

The purchasing team compares the six criteria on Saaty’s scale. The eigenvector and the geometric-mean priorities agree to two decimals, and the consistency ratio is well below Saaty’s limit of 0.1. `RANDOM_INDEX` holds the random index used for six items.

```Python
[A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        [1, 2, 3, 4, 5, 5],
        [1 / 2, 1, 2, 3, 4, 4],
        [1 / 3, 1 / 2, 1, 2, 3, 3],
        [1 / 4, 1 / 3, 1 / 2, 1, 2, 2],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
    ]
)
[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cr](https://docs.python.org/3/builtins/functions.html#float) = [mcdm.ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities)([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[wg](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [_](https://docs.python.org/3/builtins/functions.html#int) = [mcdm.ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities)([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), method="geometric")
print("eigenvector:", [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).round(3))
print("geometric:  ", [wg](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).round(3))
print(f"CR = {[cr](https://docs.python.org/3/builtins/functions.html#float):.3f} (RI(6) = {[mcdm.RANDOM_INDEX](https://docs.python.org/3/builtins/stdtypes.html#dict)[6]})")

```

```
eigenvector: [0.381 0.248 0.157 0.097 0.059 0.059]
geometric:   [0.379 0.249 0.157 0.097 0.059 0.059]
CR = 0.013 (RI(6) = 1.24)

```

## How consistent are noisy judgements?

A parameter study: every judgement above the diagonal is multiplied by a random factor exp(sigma * N(0, 1)), rounded to the nearest value of the Saaty scale, and the consistency ratio and the largest change of a priority are recorded over 200 perturbed matrices per noise level. Judgements off by about one step of the scale (sigma near 0.3) keep the ratio acceptable most of the time; at sigma = 0.8, roughly a factor of two in either direction, most matrices would be sent back.

```Python
[scale](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1 / 9, 1 / 7, 1 / 5, 1 / 3, 1, 3, 5, 7, 9])
[scale](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[scale](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 2, 4, 6, 8, 1 / 2, 1 / 4, 1 / 6, 1 / 8]

def perturb([a](https://docs.python.org/3/builtins/stdtypes.html#str), [sigma](https://docs.python.org/3/builtins/functions.html#float), [rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator)):
    [b](https://docs.python.org/3/builtins/stdtypes.html#str) = [np.ones_like](https://numpy.org/doc/stable/reference/generated/numpy.ones_like.html#numpy.ones_like)([a](https://docs.python.org/3/builtins/stdtypes.html#str))
    n = len([a](https://docs.python.org/3/builtins/stdtypes.html#str))
    for i in range(n):
        for j in range(i + 1, n):
            [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [a](https://docs.python.org/3/builtins/stdtypes.html#str)[i, j] * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([sigma](https://docs.python.org/3/builtins/functions.html#float) * [rng.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html#numpy.random.Generator.standard_normal)())
            [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [scale](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[np.argmin](https://numpy.org/doc/stable/reference/generated/numpy.argmin.html#numpy.argmin)([np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([np.log](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([scale](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) - [np.log](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))))]
            [b](https://docs.python.org/3/builtins/stdtypes.html#str)[i, j], [b](https://docs.python.org/3/builtins/stdtypes.html#str)[j, i] = [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 1 / [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    return [b](https://docs.python.org/3/builtins/stdtypes.html#str)

[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
print("sigma  mean CR  share CR > 0.1  max priority change")
for [sigma](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.15, 0.3, 0.5, 0.8):
    [crs](https://docs.python.org/3/builtins/stdtypes.html#list), [dw](https://docs.python.org/3/builtins/stdtypes.html#list) = , 
    for [_](https://docs.python.org/3/builtins/functions.html#int) in range(200):
        [b](https://docs.python.org/3/builtins/stdtypes.html#str) = perturb([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [sigma](https://docs.python.org/3/builtins/functions.html#float), [rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator))
        [crs](https://docs.python.org/3/builtins/stdtypes.html#list).append([mcdm.consistency_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html#cocross.mcdm.consistency_ratio)([b](https://docs.python.org/3/builtins/stdtypes.html#str)))
        [dw](https://docs.python.org/3/builtins/stdtypes.html#list).append([np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([mcdm.ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities)([b](https://docs.python.org/3/builtins/stdtypes.html#str))[0] - [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).max())
    print(
        f"{[sigma](https://docs.python.org/3/builtins/functions.html#float):5.2f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([crs](https://docs.python.org/3/builtins/stdtypes.html#list)):7.3f}"
        f"  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([crs](https://docs.python.org/3/builtins/stdtypes.html#list)) > 0.1):14.2f}"
        f"  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([dw](https://docs.python.org/3/builtins/stdtypes.html#list)):19.3f}"
    )

```

```
sigma  mean CR  share CR > 0.1  max priority change
 0.00    0.013            0.00                0.000
 0.15    0.022            0.00                0.017
 0.30    0.045            0.01                0.036
 0.50    0.091            0.40                0.054
 0.80    0.195            0.90                0.081

```

## A hierarchy with local priorities

For measured criteria the local priorities of the suppliers are the measurements divided by their sum (reciprocals for the costs): the priorities of a consistent ratio matrix. `ahp_tree` returns the hierarchy as a chain schema and `ahp_global_priorities` multiplies the levels.

```Python
[local](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [c](https://docs.python.org/3/builtins/stdtypes.html#str) in enumerate([X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)):
    [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[c](https://docs.python.org/3/builtins/stdtypes.html#str)].to_numpy(float)
    [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) if [mx](https://docs.python.org/3/builtins/stdtypes.html#list)[[k](https://docs.python.org/3/builtins/stdtypes.html#str)] else 1 / [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    [local](https://docs.python.org/3/builtins/stdtypes.html#list).append([mcdm.ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html#cocross.mcdm.ahp_priorities)([g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None] / [g](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[None, :])[0])
[levels](https://docs.python.org/3/builtins/stdtypes.html#list) = [[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[None, :], [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([local](https://docs.python.org/3/builtins/stdtypes.html#list))]
[glob](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mcdm.ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html#cocross.mcdm.ahp_global_priorities)([levels](https://docs.python.org/3/builtins/stdtypes.html#list))
[tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [mcdm.ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html#cocross.mcdm.ahp_tree)(
    [levels](https://docs.python.org/3/builtins/stdtypes.html#list),
    labels={"criterion": list([X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)), "alternative": list([X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index))},
)
print([tree.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), list([tree.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)), [r.name for r in [tree.relations](https://docs.python.org/3/builtins/stdtypes.html#list)])
[best](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)([glob](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), index=[X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)).sort_values(ascending=False)
print([best.head](https://pandas.pydata.org/docs/reference/api/pandas.Series.head.html#pandas.Series.head)().round(3).to_dict())

```

```
star ['goal', 'criterion', 'alternative'] ['goal-criterion', 'criterion-alternative']
{'S10': 0.118, 'S04': 0.114, 'S06': 0.106, 'S07': 0.105, 'S08': 0.104}

```

## Feedback: the network version

In the network the importance of the criteria also depends on the supplier: the team looks harder at the criterion on which a supplier is weakest, so the feedback block adds 0.2 to that criterion before every column is rescaled. `anp_supermatrix` gives the schema, `anp_limit_priorities` the Cesaro limit.

```Python
[weak](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.argmin](https://numpy.org/doc/stable/reference/generated/numpy.argmin.html#numpy.argmin)([R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), axis=1)
[F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.tile](https://numpy.org/doc/stable/reference/generated/numpy.tile.html#numpy.tile)([w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None], (1, 10))
[F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[weak](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(10)] += 0.2
[F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) / [F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(axis=0)
[clusters](https://docs.python.org/3/builtins/stdtypes.html#dict) = {"criterion": list([X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)), "alternative": list([X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index))}
[blocks](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    ("alternative", "criterion"): [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([local](https://docs.python.org/3/builtins/stdtypes.html#list)).T,
    ("criterion", "alternative"): [F](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
}
[net](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [mcdm.anp_supermatrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html#cocross.mcdm.anp_supermatrix)([clusters](https://docs.python.org/3/builtins/stdtypes.html#dict), [blocks](https://docs.python.org/3/builtins/stdtypes.html#dict))
[lim](https://docs.python.org/3/builtins/stdtypes.html#dict) = [mcdm.anp_limit_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html#cocross.mcdm.anp_limit_priorities)([clusters](https://docs.python.org/3/builtins/stdtypes.html#dict), [blocks](https://docs.python.org/3/builtins/stdtypes.html#dict))
print([net.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), [r.name for r in [net.relations](https://docs.python.org/3/builtins/stdtypes.html#list)])
print("criterion weights in the network:", [lim](https://docs.python.org/3/builtins/stdtypes.html#dict)["criterion"].round(3))
[anp](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [lim](https://docs.python.org/3/builtins/stdtypes.html#dict)["alternative"]

```

```
pair ['alternative->criterion', 'criterion->alternative']
criterion weights in the network: [0.332 0.221 0.13  0.133 0.1   0.084]

```

## Outranking with the six preference functions

PROMETHEE II with each generalised criterion. The thresholds are in criterion units: q is a quarter and p one standard deviation of the criterion, the Gaussian spread half of it. The table lists the first three suppliers of each ranking. `preference_matrix` gives the aggregated preferences behind the flows.

```Python
[sd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [X.std](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.std.html#pandas.DataFrame.std)().to_numpy()
[q](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [sg](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = 0.25 * [sd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [sd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 0.5 * [sd](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[pi](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mcdm.preference_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html#cocross.mcdm.preference_matrix)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "v-shape", [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))
print("largest preference:", [pi](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).max().round(3))
[orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [kind](https://docs.python.org/3/builtins/stdtypes.html#str) in [mcdm.PREFERENCE_FUNCTIONS](https://docs.python.org/3/builtins/stdtypes.html#tuple):
    [f](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html#cocross.mcdm.promethee_flows)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kind](https://docs.python.org/3/builtins/stdtypes.html#str), [q](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[q](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), s=[sg](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.lexsort](https://numpy.org/doc/stable/reference/generated/numpy.lexsort.html#numpy.lexsort)(([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(10), -[f](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["phi"].to_numpy()))
    [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)[[kind](https://docs.python.org/3/builtins/stdtypes.html#str)] = [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    print(f"{[kind](https://docs.python.org/3/builtins/stdtypes.html#str):9s}", " ".join([X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:3]]))

```

```
largest preference: 0.941
usual     S10 S04 S06
u-shape   S10 S04 S06
v-shape   S10 S04 S06
level     S10 S04 S06
linear    S10 S04 S06
gaussian  S10 S04 S06

```

## All methods side by side

The weighted sum, the AHP hierarchy, the network, PROMETHEE II with the usual and the linear criterion, and TOPSIS. The table gives the Kendall distance of every ranking to every other (pairs ranked differently, of 45). Five of the six methods put the same supplier first; TOPSIS prefers the runner-up, whose single weakness is small. The largest distances, five pairs, separate TOPSIS from the weighted sum and the network from PROMETHEE with the usual criterion: the network takes its criterion weights from the feedback, and the usual criterion ignores the size of the differences.

```Python
[saw](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [R](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) @ [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mcdm.topsis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html#cocross.mcdm.topsis)([X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list))["closeness"].to_numpy()
[rankings](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "SAW": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[saw](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kind](https://docs.python.org/3/builtins/stdtypes.html#str)="stable"),
    "AHP": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[glob](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kind](https://docs.python.org/3/builtins/stdtypes.html#str)="stable"),
    "ANP": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[anp](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kind](https://docs.python.org/3/builtins/stdtypes.html#str)="stable"),
    "PROM usual": [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["usual"],
    "PROM linear": [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["linear"],
    "TOPSIS": [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [kind](https://docs.python.org/3/builtins/stdtypes.html#str)="stable"),
}
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = list([rankings](https://docs.python.org/3/builtins/stdtypes.html#dict))
[D](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(0, index=[names](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[names](https://docs.python.org/3/builtins/stdtypes.html#list))
for [a](https://docs.python.org/3/builtins/stdtypes.html#str) in [names](https://docs.python.org/3/builtins/stdtypes.html#list):
    for [b](https://docs.python.org/3/builtins/stdtypes.html#str) in [names](https://docs.python.org/3/builtins/stdtypes.html#list):
        [D.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[a](https://docs.python.org/3/builtins/stdtypes.html#str), [b](https://docs.python.org/3/builtins/stdtypes.html#str)] = [rank.kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)(
            [rankings](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)], [rankings](https://docs.python.org/3/builtins/stdtypes.html#dict)[[b](https://docs.python.org/3/builtins/stdtypes.html#str)]
        )
print([D.to_string](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_string.html#pandas.DataFrame.to_string)())
for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [rankings](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    print(f"{[k](https://docs.python.org/3/builtins/stdtypes.html#str):12s} first: {[X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0]]}")

```

```
             SAW  AHP  ANP  PROM usual  PROM linear  TOPSIS
SAW            0    3    3           2            3       5
AHP            3    0    2           3            0       2
ANP            3    2    0           5            2       4
PROM usual     2    3    5           0            3       3
PROM linear    3    0    2           3            0       2
TOPSIS         5    2    4           3            2       0
SAW          first: S10
AHP          first: S10
ANP          first: S10
PROM usual   first: S10
PROM linear  first: S10
TOPSIS       first: S04

```

## How much do the PROMETHEE thresholds matter?

A second parameter study: the preference threshold p of the linear criterion is scaled from a quarter to three standard deviations (q is a quarter of p). The winner, the Kendall distance to the ranking with the usual criterion and to the weighted sum, and the spread of the net flows are printed. The winner never changes. As p grows, every difference counts only in proportion to its size, the flows shrink and the ranking moves from that of the usual criterion to that of the weighted sum, which it reaches at two standard deviations.

```Python
print("p / sd  winner  Kendall to usual  Kendall to SAW  flow range")
for [m](https://docs.python.org/3/builtins/functions.html#float) in (0.25, 0.5, 1.0, 2.0, 3.0):
    [f](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html#cocross.mcdm.promethee_flows)(
        [X](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "linear", [q](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[m](https://docs.python.org/3/builtins/functions.html#float) * [q](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[m](https://docs.python.org/3/builtins/functions.html#float) * [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), maximise=[mx](https://docs.python.org/3/builtins/stdtypes.html#list)
    )
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.lexsort](https://numpy.org/doc/stable/reference/generated/numpy.lexsort.html#numpy.lexsort)(([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(10), -[f](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["phi"].to_numpy()))
    [d1](https://docs.python.org/3/builtins/functions.html#float) = [rank.kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["usual"])
    [d2](https://docs.python.org/3/builtins/functions.html#float) = [rank.kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rankings](https://docs.python.org/3/builtins/stdtypes.html#dict)["SAW"])
    [rng_phi](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.ptp](https://numpy.org/doc/stable/reference/generated/numpy.ptp.html#numpy.ptp)([f](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["phi"])
    print(
        f"{[m](https://docs.python.org/3/builtins/functions.html#float):6.2f}  {[X.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0]]:6s}  {[d1](https://docs.python.org/3/builtins/functions.html#float):16.0f}  {[d2](https://docs.python.org/3/builtins/functions.html#float):14.0f}"
        f"  {[rng_phi](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):10.3f}"
    )

```

```
p / sd  winner  Kendall to usual  Kendall to SAW  flow range
  0.25  S10                    3               3       1.490
  0.50  S10                    3               3       1.448
  1.00  S10                    3               3       1.346
  2.00  S10                    2               0       0.997
  3.00  S10                    2               0       0.655

```

## Influence among the criteria: DEMATEL

The team also rates how the criteria influence each other in the supplier’s operation: a low defect rate needs process discipline that also shortens lead times, flexibility costs money, and so on. DEMATEL separates the drivers from the outcomes.

```Python
[direct](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        [0, 1, 0, 0, 0, 1],
        [2, 0, 2, 3, 0, 1],
        [1, 0, 0, 3, 1, 0],
        [0, 0, 1, 0, 0, 0],
        [2, 0, 2, 2, 0, 0],
        [2, 1, 0, 0, 0, 0],
    ]
)
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [mcdm.dematel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html#cocross.mcdm.dematel)(
    [direct](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), labels=list([X.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)), name="criterion"
)
print([table.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(3).to_string())

```

```
                    D      R    D+R    D-R   group
unit cost       0.530  1.299  1.830 -0.769  effect
defects         1.543  0.471  2.014  1.071   cause
lead time       0.929  1.008  1.936 -0.079  effect
reliability     0.241  1.617  1.858 -1.376  effect
flexibility     1.175  0.251  1.426  0.924   cause
sustainability  0.700  0.471  1.172  0.229   cause

```

## From the needs of the buyer to the criteria: QFD

A house of quality links three needs of the buying plant to the six criteria; `qfd_propagate` turns the importance of the needs into an importance of the criteria, a check on the pairwise weights above, and `qfd_houses` gives the schema with a signed roof (unit cost conflicts with defects and sustainability).

```Python
[house](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        [9, 3, 1, 0, 0, 0],  # low total cost
        [0, 9, 3, 9, 3, 0],  # stable supply
        [0, 1, 0, 0, 1, 9],  # responsible sourcing
    ]
)
[roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)((6, 6))
[roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0, 1] = [roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[1, 0] = -1
[roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0, 5] = [roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[5, 0] = -1
[roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[1, 3] = [roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[3, 1] = 1
[imp](https://docs.python.org/3/builtins/stdtypes.html#list) = [mcdm.qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html#cocross.mcdm.qfd_propagate)([5, 4, 2], [[house](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)])
print("criterion importance from QFD:", [imp](https://docs.python.org/3/builtins/stdtypes.html#list)[1].round(3))
print("criterion weights from AHP:   ", [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).round(3))
[qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [mcdm.qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html#cocross.mcdm.qfd_houses)([[house](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], [roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[roof](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [names](https://docs.python.org/3/builtins/stdtypes.html#list)=["need", "criterion"])
print([qfd.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), [(r.name, r.source, r.target) for r in [qfd.relations](https://docs.python.org/3/builtins/stdtypes.html#list)])

```

```
criterion importance from QFD: [0.246 0.29  0.093 0.197 0.077 0.098]
criterion weights from AHP:    [0.381 0.248 0.157 0.097 0.059 0.059]
pair [('house1', 'need', 'criterion'), ('roof', 'criterion', 'criterion')]

```

## Reading the results

Every method puts the same few suppliers at the top, and their disagreements concern suppliers in the middle that trade cost against quality. Where a method differs, the reason is its assumption: the network takes its criterion weights from the feedback, PROMETHEE with the usual criterion ignores the size of the differences, TOPSIS penalises one large deficit. The natural next step is to look at the trade-offs themselves, which [Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html) does with conflict maps and the worked example that follows.

**Total running time of the script:** (0 minutes 0.248 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
