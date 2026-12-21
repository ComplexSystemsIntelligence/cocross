> A table of fifty units and thirty features is recorded in five periods. Between two periods five units change their group; everything else stays, apart from noise.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html

# Finding the elements that move

A table of fifty units and thirty features is recorded in five periods. Between two periods five units change their group; everything else stays, apart from noise. This example co-orders the periods as a sequence, as [Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html) explains, and asks a question with a known answer: do the largest jumps in the linked orders point at the units that really moved? The temporal coupling is chosen by that criterion, and a unit that arrives late is placed without a refit.

In the book

This page is a worked example of [Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), *Context, anchors and time*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#worked-ch08b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py). Every function used below links to its page in the API reference.

## The data

`datasets.make_temporal` plants four groups of units and features and moves a share of 0.1 of the units to a neighbouring group between consecutive periods. The truth records which units moved.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), datasets, dynamic

[schemas](https://docs.python.org/3/builtins/stdtypes.html#list), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_temporal](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html#cocross.datasets.make_temporal)(random_state=0)
[labels](https://docs.python.org/3/builtins/stdtypes.html#list) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[0].sets["unit"].labels
print(len([schemas](https://docs.python.org/3/builtins/stdtypes.html#list)), "periods;", [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[0])
for [t](https://docs.python.org/3/builtins/functions.html#int), [moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in enumerate([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["moved"]):
    print(
        f"periods {[t](https://docs.python.org/3/builtins/functions.html#int) + 1}-{[t](https://docs.python.org/3/builtins/functions.html#int) + 2}: moved units {sorted([moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).tolist())}"
    )

```

```
5 periods; Schema(sets=[unit(50), feature(30)], relations=[unit-feature[core]], kind='pair')
periods 1-2: moved units [11, 25, 34, 35, 43]
periods 2-3: moved units [11, 17, 21, 23, 31]
periods 3-4: moved units [4, 19, 35, 43, 47]
periods 4-5: moved units [8, 17, 19, 31, 47]

```

## Alone or linked

Every period is co-ordered on its own, and the five periods are fitted as a sequence with a temporal coupling of 0.25. The drift is the normalised Kendall distance between consecutive unit orders, ignoring their direction.

```Python
[alone](https://docs.python.org/3/builtins/stdtypes.html#list) = [[CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(s) for s in [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)]
[linked](https://docs.python.org/3/builtins/stdtypes.html#list) = [dynamic.fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence)(
    [schemas](https://docs.python.org/3/builtins/stdtypes.html#list), temporal_coupling=0.25, random_state=0
)
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [ms](https://docs.python.org/3/builtins/stdtypes.html#list) in (("alone", [alone](https://docs.python.org/3/builtins/stdtypes.html#list)), ("linked", [linked](https://docs.python.org/3/builtins/stdtypes.html#list))):
    [d](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [dynamic.temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html#cocross.dynamic.temporal_drift)([ms](https://docs.python.org/3/builtins/stdtypes.html#list), "unit", undirected=True)
    [r](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([m.crossing_ratios_["unit-feature"] for m in [ms](https://docs.python.org/3/builtins/stdtypes.html#list)])
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):6s} drift {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([d](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 3)}  mean ratio {[r](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):.3f}")

```

```
alone  drift [0.436 0.42  0.468 0.424]  mean ratio 0.330
linked drift [0.14  0.188 0.164 0.188]  mean ratio 0.358

```

## Jumps and their precision

The positions of every period are turned to agree with the previous period. The jump of a unit between two periods is the number of positions it moves; the five largest jumps of a transition are the suspects, and their precision is the share of suspects that really moved.

```Python
def positions(models):
    out, prev = , None
    for m in models:
        pos = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(m.orders_["unit"]).astype(float)
        if prev is not None and [np.corrcoef](https://numpy.org/doc/stable/reference/generated/numpy.corrcoef.html#numpy.corrcoef)(pos, prev)[0, 1] < 0:
            pos = len(pos) - 1 - pos
        out.append(pos)
        prev = pos
    return [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(out)

def precision([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [k](https://docs.python.org/3/builtins/functions.html#int)=5):
    [J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), axis=0))
    [hits](https://docs.python.org/3/builtins/functions.html#int) = [
        len(set([np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[t](https://docs.python.org/3/builtins/functions.html#int)])[:[k](https://docs.python.org/3/builtins/functions.html#int)]) & set([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["moved"][[t](https://docs.python.org/3/builtins/functions.html#int)]))
        for [t](https://docs.python.org/3/builtins/functions.html#int) in range(len([J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
    ]
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([hits](https://docs.python.org/3/builtins/functions.html#int)) / [k](https://docs.python.org/3/builtins/functions.html#int)

```

## Parameter study: the temporal coupling

For six couplings the table gives the swaps of the unit order over the four transitions, the mean crossing ratio within the periods and the precision of the five largest jumps.

```Python
print("coupling  swaps  ratio  precision")
[fits](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [mu](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
    [ms](https://docs.python.org/3/builtins/stdtypes.html#list) = (
        [alone](https://docs.python.org/3/builtins/stdtypes.html#list)
        if [mu](https://docs.python.org/3/builtins/functions.html#float) == 0
        else [dynamic.fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence)(
            [schemas](https://docs.python.org/3/builtins/stdtypes.html#list), temporal_coupling=[mu](https://docs.python.org/3/builtins/functions.html#float), random_state=0
        )
    )
    [fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[[mu](https://docs.python.org/3/builtins/functions.html#float)] = [ms](https://docs.python.org/3/builtins/stdtypes.html#list)
    [P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = positions([ms](https://docs.python.org/3/builtins/stdtypes.html#list))
    [swaps](https://docs.python.org/3/builtins/functions.html#int) = sum(
        [dynamic.temporal_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html#cocross.dynamic.temporal_crossings)(
            [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[t](https://docs.python.org/3/builtins/functions.html#int)]), [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[t](https://docs.python.org/3/builtins/functions.html#int) + 1])
        )
        for [t](https://docs.python.org/3/builtins/functions.html#int) in range(len([ms](https://docs.python.org/3/builtins/stdtypes.html#list)) - 1)
    )
    [ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([m.crossing_ratios_["unit-feature"] for m in [ms](https://docs.python.org/3/builtins/stdtypes.html#list)])
    print(f"{[mu](https://docs.python.org/3/builtins/functions.html#float):8.2f}  {[swaps](https://docs.python.org/3/builtins/functions.html#int):5d}  {[ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):.3f}  {precision([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):9.2f}")

```

```
coupling  swaps  ratio  precision
    0.00   2140  0.330       0.20
    0.10   1003  0.348       0.85
    0.25    833  0.358       0.90
    0.50    191  0.485       0.20
    1.00      0  0.543       0.05
    2.00      0  0.543       0.05

```

## Reading the study

Independent orders swap thousands of pairs, and the movers drown in the noise: only one suspect in five is a true mover. A coupling between 0.1 and 0.25 removes half of the swaps and lets the true movers stand out. Stronger couplings hold the movers in place as well, the precision collapses, and from coupling 1 on the orders are frozen. The criterion picks 0.25.

## The suspects of every transition

With the chosen coupling the five largest jumps of every transition are listed, with a star for a true mover.

```Python
[P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = positions([fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.25])
[J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), axis=0))
for [t](https://docs.python.org/3/builtins/functions.html#int) in range(len([J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))):
    [top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[t](https://docs.python.org/3/builtins/functions.html#int)])[:5]
    [marks](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        f"{[labels](https://docs.python.org/3/builtins/stdtypes.html#list)[i]}({int([J](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[t](https://docs.python.org/3/builtins/functions.html#int), i])}){'*' if i in [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['moved'][[t](https://docs.python.org/3/builtins/functions.html#int)] else ''}"
        for i in [top](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    ]
    print(f"periods {[t](https://docs.python.org/3/builtins/functions.html#int) + 1}-{[t](https://docs.python.org/3/builtins/functions.html#int) + 2}: " + "  ".join([marks](https://docs.python.org/3/builtins/stdtypes.html#list)))

```

```
periods 1-2: unit_35(20)*  unit_11(19)*  unit_34(12)*  unit_43(12)*  unit_26(11)
periods 2-3: unit_17(30)*  unit_21(28)*  unit_23(20)*  unit_11(19)*  unit_31(19)*
periods 3-4: unit_47(31)*  unit_43(30)*  unit_4(28)*  unit_19(14)*  unit_35(13)*
periods 4-5: unit_17(27)*  unit_31(22)*  unit_8(21)*  unit_19(18)*  unit_48(16)

```

## The picture

The linked tables look alike from period to period; the movers are the few rows that leave one block and appear in the neighbouring one.

The unit-feature table of five periods linked by a temporal coupling of 0.25, as small multiples.

```Python
from cocross import viz

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html#cocross.viz.small_multiples)(
    [fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.25],
    relation="unit-feature",
    names=[f"period {[t](https://docs.python.org/3/builtins/functions.html#int) + 1}" for [t](https://docs.python.org/3/builtins/functions.html#int) in range(5)],
    ncols=3,
    title="",
)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.98, 3.4)
for [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) in [fig.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes):  # shorter notes under the panels
    [ax.set_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html#matplotlib.axes.Axes.set_xlabel)(
        [ax.get_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.get_xlabel.html#matplotlib.axes.Axes.get_xlabel)().replace("order change of unit: ", "change ")
    )

```

![, period 1  ratio 0.32, period 2  ratio 0.37, period 3  ratio 0.38, period 4  ratio 0.36, period 5  ratio 0.36](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch08b_time_001.png)

## Units that arrive late

Suppose a unit is recorded only from the last period on. The last period is fitted without it and its row is inserted at its barycentre. Repeating this for every unit in turn (leave one out) measures how often a unit lands next to a unit of its own planted group, compared with the full refit of the last period.

```Python
[last](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[-1]
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [last.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray()
[group](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][-1]["unit"])

def same_group_neighbour([seq](https://docs.python.org/3/builtins/stdtypes.html#list), [k](https://docs.python.org/3/builtins/functions.html#int)):
    """Is a neighbour of element k in the sequence from k's group?"""
    p = list([seq](https://docs.python.org/3/builtins/stdtypes.html#list)).index([k](https://docs.python.org/3/builtins/functions.html#int))
    nb = [[seq](https://docs.python.org/3/builtins/stdtypes.html#list)[q] for q in (p - 1, p + 1) if 0 <= q < len([seq](https://docs.python.org/3/builtins/stdtypes.html#list))]
    return any([group](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[j] == [group](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[k](https://docs.python.org/3/builtins/functions.html#int)] for j in nb)

[hits](https://docs.python.org/3/builtins/functions.html#int) = 0
for [k](https://docs.python.org/3/builtins/functions.html#int) in range(len([labels](https://docs.python.org/3/builtins/stdtypes.html#list))):
    [keep](https://docs.python.org/3/builtins/stdtypes.html#list) = [i for i in range(len([labels](https://docs.python.org/3/builtins/stdtypes.html#list))) if i != [k](https://docs.python.org/3/builtins/functions.html#int)]
    [old](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    [old.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("unit", [labels](https://docs.python.org/3/builtins/stdtypes.html#list)=[[labels](https://docs.python.org/3/builtins/stdtypes.html#list)[i] for i in [keep](https://docs.python.org/3/builtins/stdtypes.html#list)])
    [old.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("feature", [labels](https://docs.python.org/3/builtins/stdtypes.html#list)=[last.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["feature"].labels)
    [old.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("unit", "feature", [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[keep](https://docs.python.org/3/builtins/stdtypes.html#list)], [name](https://docs.python.org/3/builtins/stdtypes.html#str)="unit-feature")
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=2).fit([old](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [dynamic.insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html#cocross.dynamic.insert_elements)(
        [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "unit", {"unit-feature": [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[[k](https://docs.python.org/3/builtins/functions.html#int)]]}
    )
    [seq](https://docs.python.org/3/builtins/stdtypes.html#list) = [[keep](https://docs.python.org/3/builtins/stdtypes.html#list)[i] if i < len([keep](https://docs.python.org/3/builtins/stdtypes.html#list)) else [k](https://docs.python.org/3/builtins/functions.html#int) for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)]
    [hits](https://docs.python.org/3/builtins/functions.html#int) += same_group_neighbour([seq](https://docs.python.org/3/builtins/stdtypes.html#list), [k](https://docs.python.org/3/builtins/functions.html#int))
[full](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([last](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_["unit"]
[ref](https://docs.python.org/3/builtins/functions.html#int) = sum(
    same_group_neighbour(list([full](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [k](https://docs.python.org/3/builtins/functions.html#int)) for [k](https://docs.python.org/3/builtins/functions.html#int) in range(len([labels](https://docs.python.org/3/builtins/stdtypes.html#list)))
)
print(f"inserted: {[hits](https://docs.python.org/3/builtins/functions.html#int)}/{len([labels](https://docs.python.org/3/builtins/stdtypes.html#list))} units next to their own group")
print(f"refit:    {[ref](https://docs.python.org/3/builtins/functions.html#int)}/{len([labels](https://docs.python.org/3/builtins/stdtypes.html#list))} units next to their own group")

```

```
inserted: 39/50 units next to their own group
refit:    43/50 units next to their own group

```

## What to do next

A precision of 0.9 means that the largest jumps of a well linked sequence are worth a look, one by one. A late unit placed at its barycentre lands next to its own group almost as often as in a full refit, so single arrivals can wait for the next refit of the sequence. On real data the truth is not known; the same study can be run on a copy of the data with planted moves (move a few rows to another group and refit) to choose the coupling before the real movers are read.

**Total running time of the script:** (0 minutes 5.490 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
