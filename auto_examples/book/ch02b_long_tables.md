> Operational data usually arrive as long tables, one record per line: which part was routed to which machine and for how many minutes, which operator is qualified on which machine.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html

# Long tables and a spreadsheet round trip

Operational data usually arrive as long tables, one record per line: which part was routed to which machine and for how many minutes, which operator is qualified on which machine. This example builds a schema from such records with `Schema.from_long`, co-orders it, writes it to an Excel workbook with one sheet per matrix in the found orders, reads the workbook back, and checks that nothing was lost.

In the book

This page is a worked example of [Chapter 2 of the book](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), *Linked tables, labelled graphs and schemas*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#worked-ch02b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). Every function used below links to its page in the API reference.

## Records of a small machine shop

A routing table with one line per operation and a qualification table with one line per operator and machine. The routings are generated from two planted groups of machines and parts so that the result can be checked; in practice they would come from `pd.read_csv`.

```Python
import pathlib
import tempfile

import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), io

[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(7)
[machines](https://docs.python.org/3/builtins/stdtypes.html#list) = [f"M{k:02d}" for k in range(1, 11)]
[parts](https://docs.python.org/3/builtins/stdtypes.html#list) = [f"P{k:02d}" for k in range(1, 16)]
[group_m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0] * 5 + [1] * 5)
[group_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0] * 8 + [1] * 7)
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [j](https://docs.python.org/3/builtins/functions.html#int), [p](https://docs.python.org/3/builtins/stdtypes.html#str) in enumerate([parts](https://docs.python.org/3/builtins/stdtypes.html#list)):
    for [i](https://docs.python.org/3/builtins/functions.html#int), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) in enumerate([machines](https://docs.python.org/3/builtins/stdtypes.html#list)):
        [same](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.bool) = [group_m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://docs.python.org/3/builtins/functions.html#int)] == [group_p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[j](https://docs.python.org/3/builtins/functions.html#int)]
        if [rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)() < (0.55 if [same](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.bool) else 0.05):
            for [_](https://docs.python.org/3/builtins/functions.html#int) in range([rng.integers](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html#numpy.random.Generator.integers)(1, 3)):
                [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append(([p](https://docs.python.org/3/builtins/stdtypes.html#str), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), int([rng.integers](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html#numpy.random.Generator.integers)(5, 40))))
[routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list), columns=["part", "machine", "minutes"])
[routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [routes.sample](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sample.html#pandas.DataFrame.sample)(frac=1.0, random_state=1)  # recorded order
print([routes.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)())
print(len([routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)), "operations")

```

```
   part machine  minutes
65  P15     M04       15
26  P07     M03       35
67  P15     M06       20
54  P12     M07       15
27  P07     M09       35
71 operations

```

## A long table becomes a relation

`from_long` uses the two named columns as sets, with the labels sorted, and sums the value column over repeated pairs. Without `value` it would count the records instead.

```Python
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema.from_long](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_long)(
    [routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), source="part", target="machine", value="minutes"
)
[r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
print([s.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), {k: v.n for k, v in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
print("links:", [r.matrix.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz), " total minutes:", [r.matrix.sum](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.sum.html#scipy.sparse.csr_matrix.sum)())
print("first parts:", [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"].labels[:5])

```

```
pair {'part': 15, 'machine': 10}
links: 45  total minutes: 1590.0
first parts: ['P01', 'P02', 'P03', 'P04', 'P05']

```

## Adding a second long table

`schema=` adds the qualification table to the same schema; the machines are shared because the column holds the same labels.

```Python
[quals](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [i](https://docs.python.org/3/builtins/functions.html#int), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) in enumerate([machines](https://docs.python.org/3/builtins/stdtypes.html#list)):
    for [o](https://docs.python.org/3/builtins/functions.html#int) in range(4):
        if [rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)() < (
            0.8 if ([o](https://docs.python.org/3/builtins/functions.html#int) < 2) == ([group_m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://docs.python.org/3/builtins/functions.html#int)] == 0) else 0.1
        ):
            [quals](https://docs.python.org/3/builtins/stdtypes.html#list).append((f"O{[o](https://docs.python.org/3/builtins/functions.html#int) + 1}", [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)))
[qual](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([quals](https://docs.python.org/3/builtins/stdtypes.html#list), columns=["operator", "machine"])
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema.from_long](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_long)(
    [qual](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), source="operator", target="machine", schema=[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
)
print([s.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), [[r.name](https://docs.python.org/3/builtins/stdtypes.html#str) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)])

```

```
star ['part-machine', 'operator-machine']

```

## Counting records or summing values

The choice of the link value matters. The study fits the routing table alone with three link values: the number of records, the summed minutes, and a binary table, and prints the crossing ratio of each and whether the two machine groups come out as two runs.

```Python
[variants](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "records": [Schema.from_long](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_long)(
        [routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), source="part", target="machine"
    ),
    "minutes": [Schema.from_long](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_long)(
        [routes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), source="part", target="machine", value="minutes"
    ),
}
[b](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [variants](https://docs.python.org/3/builtins/stdtypes.html#dict)["records"].relations[0].matrix.copy()
[b.data](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:] = 1.0
[binary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
[binary.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("part", [labels](https://docs.python.org/3/builtins/stdtypes.html#list)=[variants](https://docs.python.org/3/builtins/stdtypes.html#dict)["records"].sets["part"].labels)
[binary.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)(
    "machine", [labels](https://docs.python.org/3/builtins/stdtypes.html#list)=[variants](https://docs.python.org/3/builtins/stdtypes.html#dict)["records"].sets["machine"].labels
)
[binary.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("part", "machine", [b](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix))
[variants](https://docs.python.org/3/builtins/stdtypes.html#dict)["binary"] = [binary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
print(f"{'link value':>10s} {'ratio':>6s} {'machine runs':>13s}")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [sch](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in [variants](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([sch](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [labels](https://docs.python.org/3/builtins/stdtypes.html#list) = [sch.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"].labels
    [g](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [group_m](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[machines](https://docs.python.org/3/builtins/stdtypes.html#list).index([labels](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://docs.python.org/3/builtins/functions.html#int)])] for [i](https://docs.python.org/3/builtins/functions.html#int) in [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"]
    ]
    [runs](https://docs.python.org/3/builtins/functions.html#int) = 1 + int([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([g](https://docs.python.org/3/builtins/stdtypes.html#list)) != 0))
    [ratio](https://docs.python.org/3/builtins/functions.html#float) = list([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.values())[0]
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):>10s} {[ratio](https://docs.python.org/3/builtins/functions.html#float):6.3f} {[runs](https://docs.python.org/3/builtins/functions.html#int):13d}")

```

```
link value  ratio  machine runs
   records  0.225             2
   minutes  0.217             2
    binary  0.243             2

```

## Co-ordering the two tables

All three link values of the study find the two machine groups as two runs. The summed minutes give the lowest crossing ratio, because long operations pull their machines and parts together most strongly, and the binary table, which treats a short visit like a long one, the highest. Both tables are now fitted together, so that one machine order serves the routings and the qualifications at once. The summary reports a lower ratio for the qualification table than for the routings: the operators follow the machine groups more closely than the parts do, because every operator is qualified mostly within one group.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print([model.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())
print("machines:", [model.labels](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.labels)("machine"))

```

```
CoCross: schema star, objective 0.3776, sweeps 4
  part-machine                 core          crossings     113379.0  ratio 0.217
  operator-machine             core          crossings          7.0  ratio 0.161
machines: ['M02', 'M05', 'M03', 'M01', 'M04', 'M08', 'M09', 'M06', 'M10', 'M07']

```

## Writing the workbook

`to_excel_mdm` writes one sheet per relation, rows and columns in the found orders, so that the blocks are visible when the file is opened, and a few sheets whose names start with an underscore that describe the sets, the relations and the orders.

```Python
[tmp](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [pathlib.Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([tempfile.mkdtemp](https://docs.python.org/3/library/tempfile.html#tempfile.mkdtemp)())
[path](https://docs.python.org/3/builtins/stdtypes.html#str) = [io.to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [tmp](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "shop.xlsx")
[book](https://docs.python.org/3/builtins/stdtypes.html#dict) = [pd.read_excel](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html#pandas.read_excel)([path](https://docs.python.org/3/builtins/stdtypes.html#str), sheet_name=None, index_col=0)
print(list([book](https://docs.python.org/3/builtins/stdtypes.html#dict)))
[routing](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [book](https://docs.python.org/3/builtins/stdtypes.html#dict)["part-machine"]
print([routing.shape](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html#pandas.DataFrame.shape))
print([routing.iloc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html#pandas.DataFrame.iloc)[:6, :6])

```

```
['_sets', '_relations', 'part-machine', 'operator-machine', '_orders']
(15, 10)
     M02  M05  M03  M01  M04  M08
P04   71   23    0    0    0    0
P08   48   30   28   20    0    0
P05    0    0   25   28    0    0
P06    0    0   28   41   35    0
P03    0    0   36   54   13   26
P07    0    0   53   42    0    0

```

## Reading it back

The workbook holds the routing matrix with machines and parts in their found orders, so the two blocks of minutes are visible as soon as the file is opened. `from_excel_mdm` rebuilds a schema from the workbook. The sets and links are the same; the elements now come in the found orders, which is what a colleague who receives the file sees.

```Python
[back](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [io.from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html#cocross.io.from_excel_mdm)([path](https://docs.python.org/3/builtins/stdtypes.html#str))
print([back.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), {k: v.n for k, v in [back.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
print("parts as read back:", [back.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"].labels[:6])
for [r0](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    [r1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [
        x
        for x in [back.relations](https://docs.python.org/3/builtins/stdtypes.html#list)
        if {x.source, x.target} == {[r0.source](https://docs.python.org/3/builtins/stdtypes.html#str), [r0.target](https://docs.python.org/3/builtins/stdtypes.html#str)}
    ][0]
    print([r0.name](https://docs.python.org/3/builtins/stdtypes.html#str), [r0.matrix.sum](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.sum.html#scipy.sparse.csr_matrix.sum)(), [r1.matrix.sum](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.sum.html#scipy.sparse.csr_matrix.sum)())

```

```
star {'part': 15, 'machine': 10, 'operator': 4}
parts as read back: ['P04', 'P08', 'P05', 'P06', 'P03', 'P07']
part-machine 1590.0 1590.0
operator-machine 16.0 16.0

```

## What to do next

The reordered matrix of a relation is also available directly, for a report or a further analysis; [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) turns the orders into cells.

```Python
[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.reordered](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.reordered)("part-machine")
print([w.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple))
print(([w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:6, :5] > 0).astype(int))

```

```
(15, 10)
[[1 1 0 0 0]
 [1 1 1 1 0]
 [0 0 1 1 0]
 [0 0 1 1 1]
 [0 0 1 1 1]
 [0 0 1 1 0]]

```

**Total running time of the script:** (0 minutes 0.384 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
