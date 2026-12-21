> Davis, Gardner and Gardner recorded in the 1930s which of eighteen women of a Southern town attended which of fourteen social events.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html

# A first look at the Southern Women

Davis, Gardner and Gardner recorded in the 1930s which of eighteen women of a Southern town attended which of fourteen social events. This example takes the table from the shipped data, measures how readable it is in two given orders, co-orders it, compares the co-ordered result with other ways of ordering one table, cuts it into cells and reads the groups and the women who bridge them. It repeats in code the analysis of the last section of [Chapter 1 of the book](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html).

In the book

This page is a worked example of [Chapter 1 of the book](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), *Seeing structure by ordering*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#worked-ch01a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). Every function used below links to its page in the API reference.

## Loading the table

The data set is a schema with two entity sets, `woman` and `event`, and one relation, `attends`. The women are listed in the order in which Davis and his co-authors printed them, the events by date.

```Python
import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells, datasets, metrics, seriate

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [datasets.davis_southern_women](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html#cocross.datasets.davis_southern_women)()
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()
[women](https://docs.python.org/3/builtins/stdtypes.html#list) = [w.split()[0] for w in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"].labels]
[events](https://docs.python.org/3/builtins/stdtypes.html#list) = list([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["event"].labels)
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("attendances:", int([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum()), " density:", round([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean(), 3))

```

```
Schema(sets=[woman(18), event(14)], relations=[attends[core]], kind='pair')
attendances: 89  density: 0.353

```

## A first inspection

Before ordering anything it helps to know how busy each element is. The number of events of a woman and the number of guests of an event are the degrees of the two sets; a few very busy elements would dominate any picture, and elements without links could not be placed.

```Python
[deg_w](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(1), index=[women](https://docs.python.org/3/builtins/stdtypes.html#list)).sort_values(ascending=False)
[deg_e](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(0), index=[events](https://docs.python.org/3/builtins/stdtypes.html#list)).sort_values(ascending=False)
print("events per woman:", [deg_w.head](https://pandas.pydata.org/docs/reference/api/pandas.Series.head.html#pandas.Series.head)(4).to_dict(), "...")
print("guests per event:", [deg_e.head](https://pandas.pydata.org/docs/reference/api/pandas.Series.head.html#pandas.Series.head)(4).to_dict(), "...")
print("smallest degrees:", int([deg_w.min](https://pandas.pydata.org/docs/reference/api/pandas.Series.min.html#pandas.Series.min)()), int([deg_e.min](https://pandas.pydata.org/docs/reference/api/pandas.Series.min.html#pandas.Series.min)()))

```

```
events per woman: {'Evelyn': 8.0, 'Theresa': 8.0, 'Nora': 8.0, 'Laura': 7.0} ...
guests per event: {'E8': 14.0, 'E9': 12.0, 'E7': 10.0, 'E5': 8.0} ...
smallest degrees: 2 3

```

## How readable are the given orders?

The crossings of the two-layer drawing measure how far an order is from showing the structure, and the crossing ratio divides them by their expectation under random orders. The published order is compared with an alphabetical order of the women by surname.

```Python
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = list([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"].labels)
[alpha](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(sorted(range(18), key=lambda i: [names](https://docs.python.org/3/builtins/stdtypes.html#list)[i].split()[1]))
[cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([W.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1])
print("expected crossings:", [metrics.expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html#cocross.metrics.expected_crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [rows](https://docs.python.org/3/builtins/stdtypes.html#dict) in [
    ("published", [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(18)),
    ("alphabetical", [alpha](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
]:
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://docs.python.org/3/builtins/stdtypes.html#dict), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [r](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://docs.python.org/3/builtins/stdtypes.html#dict), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):>12}: {[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells):5.0f} crossings, ratio {[r](https://docs.python.org/3/builtins/functions.html#float):.2f}")

```

```
expected crossings: 1690.0
   published:   728 crossings, ratio 0.43
alphabetical:  1625 crossings, ratio 0.96

```

## Co-ordering the table

The estimator orders both sets. With one relation it alternates barycentre sorts of the two sets from several starts and keeps the best result. The orders are returned as indices in `orders_` and as labels by `labels`.

```Python
import textwrap

[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"], [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["event"]
print("crossings:", [model.crossings_](https://docs.python.org/3/builtins/stdtypes.html#dict)["attends"])
print("ratio:", round([metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), 3))
print([textwrap.fill](https://docs.python.org/3/library/textwrap.html#textwrap.fill)("women: " + " ".join([women](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), 70))
print("events:", " ".join([events](https://docs.python.org/3/builtins/stdtypes.html#list)[j] for j in [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))

```

```
crossings: 605.0
ratio: 0.358
women: Charlotte Brenda Evelyn Laura Theresa Frances Eleanor Ruth
Pearl Dorothy Verne Olivia Flora Helen Myra Nora Sylvia Katherina
events: E4 E1 E3 E2 E5 E6 E7 E8 E9 E11 E12 E10 E14 E13

```

## Other ways to order one table

`seriate.compare` runs several single-table methods on the same table and reports the crossings and ratio of each, the bond energy (the sum of products of neighbouring entries, which the bond energy algorithm maximises) and the time. The crossing minimisers find the fewest crossings; the classical methods optimise other criteria, and [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html) explains each of them.

```Python
[methods](https://docs.python.org/3/builtins/stdtypes.html#list) = ["identity", "random", "degree", "barycenter"]
[methods](https://docs.python.org/3/builtins/stdtypes.html#list) += ["spectral", "ra", "bea", "olo"]
[table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [seriate.compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html#cocross.seriate.compare)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [methods](https://docs.python.org/3/builtins/stdtypes.html#list), random_state=0)
print([table](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["crossings", "ratio", "bond_energy"]].round(2))

```

```
            crossings  ratio  bond_energy
method
identity       728.00   0.43       116.00
random        1594.33   0.94        59.67
degree        2036.00   1.20        92.00
barycenter     605.67   0.36       115.00
spectral       731.00   0.43       115.00
ra             619.00   0.37       118.00
bea            736.00   0.44       125.00
olo           1176.00   0.70       118.00

```

## Does the result depend on the start?

The barycentre heuristic can end in different local optima from different starting orders. Running the estimator with one start and with eight starts for five seeds shows how stable the result is. A single start is the spectral order, whatever the seed, and stops a few crossings above the best result; eight starts reach the same order for every seed.

```Python
[study](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [n_init](https://docs.python.org/3/builtins/functions.html#int) in (1, 8):
    [fits](https://docs.python.org/3/builtins/stdtypes.html#list) = [[CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([n_init](https://docs.python.org/3/builtins/functions.html#int)=[n_init](https://docs.python.org/3/builtins/functions.html#int), random_state=[k](https://docs.python.org/3/builtins/functions.html#int)) for [k](https://docs.python.org/3/builtins/functions.html#int) in range(5)]
    [study](https://docs.python.org/3/builtins/stdtypes.html#dict)[[n_init](https://docs.python.org/3/builtins/functions.html#int)] = [f.fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).crossings_["attends"] for f in [fits](https://docs.python.org/3/builtins/stdtypes.html#list)]
[seeds](https://docs.python.org/3/builtins/stdtypes.html#list) = [f"seed {[k](https://docs.python.org/3/builtins/functions.html#int)}" for [k](https://docs.python.org/3/builtins/functions.html#int) in range(5)]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([study](https://docs.python.org/3/builtins/stdtypes.html#dict), index=[seeds](https://docs.python.org/3/builtins/stdtypes.html#list)).T.rename_axis("n_init"))

```

```
        seed 0  seed 1  seed 2  seed 3  seed 4
n_init
1        610.0   610.0   610.0   610.0   610.0
8        605.0   605.0   605.0   605.0   605.0

```

## Cutting the orders into cells

A segmentation cuts both orders at the same places, so that every cell is a run of women with a run of events. Trying two to four cells shows the trade-off: more cells are tighter, with fewer empty squares inside them (voids), but cut off more attendances (exceptional elements). The grouping efficacy weighs both and rises slightly with three or four cells; the two-cell cut is the one that matches the two circles of the fieldwork, and the rest of the example uses it.

```Python
[rows](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [k](https://docs.python.org/3/builtins/functions.html#int) in (2, 3, 4):
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), n_cells=[k](https://docs.python.org/3/builtins/functions.html#int))
    [rows](https://docs.python.org/3/builtins/stdtypes.html#dict)[[k](https://docs.python.org/3/builtins/functions.html#int)] = {
        "sizes": [c.sizes](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.sizes),
        "efficacy": round([c.efficacy](https://docs.python.org/3/builtins/functions.html#float), 3),
        "exceptional": len([c.exceptional](https://docs.python.org/3/builtins/stdtypes.html#dict)["attends"]),
        "voids": [c.voids](https://docs.python.org/3/builtins/stdtypes.html#dict)["attends"],
    }
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#dict)).T.rename_axis("cells"))

```

```
              sizes efficacy exceptional voids
cells
2            [9, 9]    0.525          15    52
3         [7, 6, 5]    0.566          25    24
4      [8, 3, 3, 4]    0.571          25    23

```

## Reading the two circles

With two cells the women split into the two social circles. The data set keeps the groups that Davis and his co-authors described from their fieldwork in `meta`, so the cut can be checked against them.

```Python
[c2](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), n_cells=2)
[lab_w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab_e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [c2.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["woman"], [c2.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["event"]
for [k](https://docs.python.org/3/builtins/functions.html#int) in range(2):
    [who](https://docs.python.org/3/builtins/stdtypes.html#str) = " ".join([women](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) if [lab_w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[i] == [k](https://docs.python.org/3/builtins/functions.html#int))
    [what](https://docs.python.org/3/builtins/stdtypes.html#str) = " ".join([events](https://docs.python.org/3/builtins/stdtypes.html#list)[j] for j in [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) if [lab_e](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[j] == [k](https://docs.python.org/3/builtins/functions.html#int))
    print([textwrap.fill](https://docs.python.org/3/library/textwrap.html#textwrap.fill)(f"circle {[k](https://docs.python.org/3/builtins/functions.html#int) + 1}: {[who](https://docs.python.org/3/builtins/stdtypes.html#str)}", 70))
    print("  events:", [what](https://docs.python.org/3/builtins/stdtypes.html#str))
[truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["groups"]["woman"]
print("same split as Davis:", len(set(zip([truth](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab_w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))) == 2)

```

```
circle 1: Charlotte Brenda Evelyn Laura Theresa Frances Eleanor Ruth
Pearl
  events: E4 E1 E3 E2 E5 E6 E7 E8
circle 2: Dorothy Verne Olivia Flora Helen Myra Nora Sylvia Katherina
  events: E9 E11 E12 E10 E14 E13
same split as Davis: True

```

## Where do the crossings sit?

Every crossing involves two links, and each link has a woman at one end and an event at the other. Counting, for every element, the crossings in which its links take part shows where the remaining crossings sit. Among the events, the shared events in the middle of the order carry the most, also per attendance: the circles meet there. Among the women the counts follow the number of events, so the busiest women carry the most.

```Python
[pw](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [pe](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [metrics.per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html#cocross.metrics.per_element_crossings)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
[ev](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {"crossings": [pe](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "per_link": [pe](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) / [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(0)}, index=[events](https://docs.python.org/3/builtins/stdtypes.html#list)
)
print([ev.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html#pandas.DataFrame.sort_values)("per_link", ascending=False).head(5).round(1))
[wo](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series) = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)([pw](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), index=[women](https://docs.python.org/3/builtins/stdtypes.html#list)).sort_values(ascending=False)
print([wo.head](https://pandas.pydata.org/docs/reference/api/pandas.Series.head.html#pandas.Series.head)(4).astype(int).to_dict())

```

```
    crossings  per_link
E7      202.0      20.2
E6      134.0      16.8
E8      233.0      16.6
E9      176.0      14.7
E5      108.0      13.5
{'Evelyn': 127, 'Theresa': 127, 'Nora': 121, 'Laura': 101}

```

## The co-ordered table with its cells

The heat map draws the table in the co-ordered orders with the two cells framed and the attendances outside the cells outlined. A data frame with the first names as row labels keeps the labels short.

The Southern Women co-ordered and cut into two cells. The attendances outside the cells are outlined; most of them fall on the events in the middle, which both circles attend.

```Python
from cocross import viz

[frame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
    index=[pd.Index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)([women](https://docs.python.org/3/builtins/stdtypes.html#list), name="woman"),
    columns=[pd.Index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)([events](https://docs.python.org/3/builtins/stdtypes.html#list), name="event"),
)
[size](https://docs.python.org/3/builtins/stdtypes.html#tuple) = (4.9, 4.6)
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)([frame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), cells=[c2](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), title="", figsize=[size](https://docs.python.org/3/builtins/stdtypes.html#tuple))

```

![ch01a first look](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch01a_first_look_001.png)

## What to do next

The same steps work for any table of two sets: load it as a schema ([Chapter 2 of the book](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html)), co-order it, compare the order with a few alternatives, cut it into cells and read the groups, the exceptions and the bridges. [Chapter 4 of the book](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html) explains what the crossings and the ratio measure, [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) how the cells are chosen, and [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) returns to the Southern Women as a full case study.

**Total running time of the script:** (0 minutes 0.788 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
