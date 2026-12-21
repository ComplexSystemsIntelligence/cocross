> Chapter 13 of the book turns crossings into evidence: a structure test first, then crossing scores for links and elements.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html

# Auditing a supplier-part table

[Chapter 13 of the book](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html) turns crossings into evidence: a structure test first, then crossing scores for links and elements. This example audits a table of order volumes between 24 suppliers and 40 parts, into which mis-keyed orders and one corrupted supplier record were planted. It asks whether the table has a structure, which links and suppliers do not fit it, how the answer depends on the number and the size of the errors, and how the crossing scores compare with a residual against the cells.

In the book

This page is a worked example of [Chapter 13 of the book](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), *Anomalies and statistical tests*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#worked-ch13a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). Every function used below links to its page in the API reference.

## A clean table and planted errors

`supplier_timeline` draws supplier x part order volumes (counts from 1 to 10) in four families; its first period without noise is the clean table. Twelve mis-keyed orders are planted between suppliers and parts of different families, with volumes drawn like the real ones, and the record of supplier 0 is replaced by orders for random parts.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), anomaly, cells, datasets

[schemas](https://docs.python.org/3/builtins/stdtypes.html#list), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html#cocross.datasets.supplier_timeline)(
    n_periods=2, noise=0.0, random_state=3
)
[A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[0].relations[0].matrix.toarray()
[fam_s](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][0]["supplier"])
[fam_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][0]["part"])

def plant([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [n_err](https://docs.python.org/3/builtins/functions.html#int), [scale](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int)):
    rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)([seed](https://docs.python.org/3/builtins/functions.html#int))
    B = [A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).copy()
    cand = [np.argwhere](https://numpy.org/doc/stable/reference/generated/numpy.argwhere.html#numpy.argwhere)(([fam_s](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None] != [fam_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[None, :]) & (B == 0))
    cand = cand[cand[:, 0] != 0]
    pick = cand[rng.choice(len(cand), [n_err](https://docs.python.org/3/builtins/functions.html#int), replace=False)]
    [vals](https://docs.python.org/3/builtins/stdtypes.html#list) = rng.choice([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0], [n_err](https://docs.python.org/3/builtins/functions.html#int)) * [scale](https://docs.python.org/3/builtins/functions.html#float)
    B[pick[:, 0], pick[:, 1]] = [np.maximum](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)(1, [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([vals](https://docs.python.org/3/builtins/stdtypes.html#list)))
    [k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) = int((B[0] > 0).sum())
    B[0] = 0
    B[0, rng.choice(B.shape[1], [k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64), replace=False)] = rng.integers(
        1, 8, [k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)
    )
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    [s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("supplier", [f"S{i:02d}" for i in range(B.shape[0])])
    [s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("part", [f"P{j:02d}" for j in range(B.shape[1])])
    [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("supplier", "part", B, name="orders")
    return [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), {(int(i), int(j)) for i, j in pick}

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [errors](https://docs.python.org/3/builtins/stdtypes.html#set) = plant([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 12, 1.0, 0)
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("orders").matrix.toarray()
print(
    f"{[W.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[0]} suppliers, {[W.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1]} parts, {int(([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0).sum())}"
    f" links, {len([errors](https://docs.python.org/3/builtins/stdtypes.html#set))} planted errors"
)

```

```
24 suppliers, 40 parts, 148 links, 12 planted errors

```

## Is there a structure at all?

The structure test co-orders the table and 49 row-shuffled copies. A small p-value and an effect clearly below 1 say that the families are real and worth reading; only then do the scores below mean anything.

```Python
[res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest) = [anomaly.structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test)(
    [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("orders"), n_perm=49, random_state=0
)
print([res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest))
print(
    "null ratios: mean",
    [res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest).null.mean().round(3),
    " min",
    [res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html#cocross.anomaly.StructureTest).null.min().round(3),
)

```

```
StructureTest(statistic=0.1741, p_value=0.0200, z=10.47, effect=0.438, n_perm=49)
null ratios: mean 0.398  min 0.354

```

## Co-ordering and the most suspicious links

`link_scores` ranks every link by its crossing ratio. The table marks the planted errors: seven of the first twelve links are planted, and a link of the corrupted supplier S00 also appears, because its random orders run against the families.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [anomaly.link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
[sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["planted"] = [([a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64)) in [errors](https://docs.python.org/3/builtins/stdtypes.html#set) for [a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) in zip([sc.source](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series), [sc.target](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series))]
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    "source_label",
    "target_label",
    "weight",
    "crossings",
    "expected",
    "ratio",
    "planted",
]
print([sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[cols](https://docs.python.org/3/builtins/stdtypes.html#list)].head(12).round(2).to_string())

```

```
   source_label target_label  weight  crossings  expected  ratio  planted
0           S01          P38     3.0      510.0     810.0   0.63     True
1           S21          P39     4.0      652.0    1040.0   0.63     True
2           S19          P26     2.0      314.0     529.0   0.59     True
3           S00          P01     4.0      636.0    1086.0   0.59    False
4           S07          P05     6.0      906.0    1617.0   0.56     True
5           S01          P15     3.0      417.0     775.5   0.54     True
6           S12          P05     4.0      488.0    1066.0   0.46    False
7           S14          P15     2.0      228.0     515.0   0.44    False
8           S15          P35     4.0      460.0    1074.0   0.43     True
9           S14          P14     3.0      318.0     804.0   0.40    False
10          S21          P20     6.0      594.0    1539.0   0.39    False
11          S06          P01     3.0      294.0     802.5   0.37    False

```

## The scores from the matrix alone

`link_crossings` computes the same contributions from the matrix and the two orders; their sum is twice the weighted number of crossings, and the contribution of the top link agrees with `link_scores`.

```Python
[o_s](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["supplier"], [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"]
[r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [c](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [contrib](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [anomaly.link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html#cocross.anomaly.link_crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o_s](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[top](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [sc.iloc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html#pandas.DataFrame.iloc)[0]
[k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(([r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == [top.source](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int32)) & ([c](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) == [top.target](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int32)))[0]
print("weighted crossings:", [contrib](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum() / 2)
print("top link:", [contrib](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)], "=", [top.crossings](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64))

```

```
weighted crossings: 13517.0
top link: 510.0 = 510.0

```

## Suppliers that do not fit

`element_scores` adds the contributions of every supplier’s links. The corrupted record S00 has no place in any family and comes first; some suppliers with a planted error follow, their one wrong order diluted by their correct ones.

```Python
[es](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [anomaly.element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html#cocross.anomaly.element_scores)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "supplier")
[with_err](https://docs.python.org/3/builtins/stdtypes.html#set) = {[a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) for [a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), _ in [errors](https://docs.python.org/3/builtins/stdtypes.html#set)}
[es](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["has error"] = [e in [with_err](https://docs.python.org/3/builtins/stdtypes.html#set) for e in [es.element](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)]
print([es.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(6).round(2).to_string())

```

```
   element label  crossings  expected  ratio  has error
0        0   S00      924.0    3275.0   0.28      False
1       21   S21     2929.0   11610.5   0.25       True
2       19   S19     2236.0    8919.0   0.25       True
3        6   S06     1241.0    5146.0   0.24      False
4        4   S04     1159.0    4841.5   0.24      False
5       12   S12     1881.0    7948.0   0.24       True

```

## How many errors can be found?

A parameter study: 4 to 40 planted errors, five tables each. The precision at k (k = number of errors, the links of S00 excluded) is given for the crossing ratio and for the block residual, which scores a link by one minus the density of its block among the cells found by `cells.segment`. Here the families are clear cells, and the block residual is the better detector at every level, as in [Chapter 13 of the book](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). The crossing ratio improves as errors become common: with few errors, links at the edges of the families compete with them for the top places; with many, the errors fill the top of the list.

```Python
def block_residual([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):
    """One minus the link density of the block of every link."""
    cl = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    B = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("orders").matrix.toarray() > 0
    lr, lc = cl.labels["supplier"], cl.labels["part"]
    [out](https://docs.python.org/3/builtins/stdtypes.html#list) = {}
    for [a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) in zip(*[np.nonzero](https://numpy.org/doc/stable/reference/generated/numpy.nonzero.html#numpy.nonzero)(B)):
        block = B[[np.ix_](https://numpy.org/doc/stable/reference/generated/numpy.ix_.html#numpy.ix_)(lr == lr[[a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64)], lc == lc[[b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64)])]
        [out](https://docs.python.org/3/builtins/stdtypes.html#list)[([a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64))] = 1 - block.mean()
    return [out](https://docs.python.org/3/builtins/stdtypes.html#list)

def precision([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [errors](https://docs.python.org/3/builtins/stdtypes.html#set), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):
    [sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [anomaly.link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
    [sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [sc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[sc.source](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) != 0]
    [k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) = len([errors](https://docs.python.org/3/builtins/stdtypes.html#set))
    [keys](https://docs.python.org/3/builtins/stdtypes.html#list) = list(zip([sc.source](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series), [sc.target](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)))
    p_cross = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([x in [errors](https://docs.python.org/3/builtins/stdtypes.html#set) for x in [keys](https://docs.python.org/3/builtins/stdtypes.html#list)[:[k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]])
    br = block_residual([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
    br = {x: v for x, v in br.items() if x[0] != 0}
    best = sorted(br, [key](https://docs.python.org/3/builtins/stdtypes.html#str)=lambda x: -br[x])[:[k](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]
    return p_cross, [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([x in [errors](https://docs.python.org/3/builtins/stdtypes.html#set) for x in best])

print("errors  crossing ratio  block residual")
for [n_err](https://docs.python.org/3/builtins/functions.html#int) in (4, 12, 24, 40):
    [vals](https://docs.python.org/3/builtins/stdtypes.html#list) = 
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(5):
        [si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [ei](https://docs.python.org/3/builtins/stdtypes.html#set) = plant([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [n_err](https://docs.python.org/3/builtins/functions.html#int), 1.0, [seed](https://docs.python.org/3/builtins/functions.html#int))
        [mi](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [vals](https://docs.python.org/3/builtins/stdtypes.html#list).append(precision([si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [ei](https://docs.python.org/3/builtins/stdtypes.html#set), [mi](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)))
    [pc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [pb](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([vals](https://docs.python.org/3/builtins/stdtypes.html#list), axis=0)
    print(f"{[n_err](https://docs.python.org/3/builtins/functions.html#int):6d}  {[pc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):14.2f}  {[pb](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):14.2f}")

```

```
errors  crossing ratio  block residual
     4            0.35            0.95
    12            0.47            0.78
    24            0.57            0.88
    40            0.58            0.73

```

## Small and large errors, weighted and unweighted

A second study: the planted volumes are scaled from a tenth to three times the typical volume. The two scores react in opposite ways. The weighted barycentre pulls the ends of a heavy link together, so the order bends towards heavy errors and they cross less: their ratio falls. The raw contribution multiplies by the weight and still favours them. Light errors are ignored by the order, stay long and have high ratios but small contributions. The unweighted ratio (`weighted=False`) counts crossings only and follows the ratio, because the orders are the same.

```Python
print("scale  contribution  ratio  unweighted ratio")
for [scale](https://docs.python.org/3/builtins/functions.html#float) in (0.1, 0.5, 1.0, 3.0):
    [out](https://docs.python.org/3/builtins/stdtypes.html#list) = 
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(5):
        [si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [ei](https://docs.python.org/3/builtins/stdtypes.html#set) = plant([A](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 12, [scale](https://docs.python.org/3/builtins/functions.html#float), [seed](https://docs.python.org/3/builtins/functions.html#int))
        [mi](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [row](https://docs.python.org/3/builtins/stdtypes.html#list) = 
        for [key](https://docs.python.org/3/builtins/stdtypes.html#str), [wtd](https://docs.python.org/3/builtins/functions.html#bool) in (
            ("crossings", True),
            ("ratio", True),
            ("ratio", False),
        ):
            [t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [anomaly.link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html#cocross.anomaly.link_scores)([si](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [mi](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), weighted=[wtd](https://docs.python.org/3/builtins/functions.html#bool), sort=False)
            [t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [t](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[[t.source](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) != 0].sort_values([key](https://docs.python.org/3/builtins/stdtypes.html#str), ascending=False)
            [keys](https://docs.python.org/3/builtins/stdtypes.html#list) = list(zip([t.source](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series), [t.target](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)))[:12]
            [row](https://docs.python.org/3/builtins/stdtypes.html#list).append([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([x in [ei](https://docs.python.org/3/builtins/stdtypes.html#set) for x in [keys](https://docs.python.org/3/builtins/stdtypes.html#list)]))
        [out](https://docs.python.org/3/builtins/stdtypes.html#list).append([row](https://docs.python.org/3/builtins/stdtypes.html#list))
    [a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [c](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([out](https://docs.python.org/3/builtins/stdtypes.html#list), axis=0)
    print(f"{[scale](https://docs.python.org/3/builtins/functions.html#float):5.1f}  {[a](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):12.2f}  {[b](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):5.2f}  {[c](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):16.2f}")

```

```
scale  contribution  ratio  unweighted ratio
  0.1          0.08   0.68              0.65
  0.5          0.27   0.53              0.55
  1.0          0.35   0.47              0.47
  3.0          0.63   0.27              0.27

```

## Reading the results

The audit runs in three steps. The structure test confirms that the supplier families are real. The link scores then rank the mis-keyed orders that cross families, together with the orders of the corrupted supplier record, which the element scores single out on their own. With clear families, the residual against the cells is the stronger detector; the crossing scores need no segmentation and stay useful when the families are less crisp. The choice between ratios and raw contributions decides whether small or large errors come first, so an audit should look at both lists. In a real audit the next step is to look at the flagged orders in the co-ordered heat map ([Chapter 12 of the book](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html)) and to check the corresponding records.

**Total running time of the script:** (0 minutes 6.848 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
