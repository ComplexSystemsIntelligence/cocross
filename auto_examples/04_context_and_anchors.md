> Not every table should shape the orders equally. The question decides which tables are core; background tables enter as context with a coupling strength between 0 and 1;

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html

# Context tables and anchors: who shapes the order

Not every table should shape the orders equally. The question decides which tables are *core*; background tables enter as *context* with a coupling strength between 0 and 1; tables kept only for reading are *supplementary* and are placed after the fit. An *anchor* pulls one set towards a target order, which turns a neutral ordering into a goal-oriented view. The example uses a machine x part routing table as the core, a machine x operator table whose groups cut across the cells as context, and a machine age as the goal.

Run: python examples/04_context_and_anchors.py [–plot]

In the book

[Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), *Context, anchors and time*, explains the method. Its worked examples, [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np
from scipy.stats import [kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html#scipy.stats.kendalltau)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.context import [contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders), [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data

Twenty machines in four cells, forty parts. Eight operators are qualified by machine *type* (turning or milling), and the two types alternate along the planted order, so the operator groups cut straight across the cells. A machine x cost type table is kept for reading only.

```Python
[routing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(20, 40, 4, voids=0.15, exceptional=0.03, random_state=0)
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
[pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.empty](https://numpy.org/doc/stable/reference/generated/numpy.empty.html#numpy.empty)(20, int)
[pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"]["machine"]] = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(20)
[mtype](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([pos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) % 2).astype(int)  # alternating types along the planted order
[qual](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)((20, 8))
for [i](https://docs.python.org/3/builtins/functions.html#int) in range(20):
    [pool](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4) + 4 * [mtype](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://docs.python.org/3/builtins/functions.html#int)]
    [qual](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://docs.python.org/3/builtins/functions.html#int), [rng.choice](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.choice.html#numpy.random.Generator.choice)([pool](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), size=3, replace=False)] = 1
[cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.lognormal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.lognormal.html#numpy.random.Generator.lognormal)(3, 0.4, size=(20, 3))

def build(coupling: float) -> [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "part", [routing.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("routing").matrix, name="routing")
    [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"].labels = [routing.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"].labels
    [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"].labels = [routing.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["part"].labels
    if coupling > 0:
        [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "operator", [qual](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), name="qualification", role="context", coupling=coupling)
    else:
        [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "operator", [qual](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), name="qualification", role="supplementary")
    [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "cost type", [cost](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), name="maintenance cost", role="supplementary")
    return [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)

def by_type(order: [np.ndarray](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) -> float:
    """Contiguity of the machine types along an order."""
    return [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(order, [mtype](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))

```

## Coupling of the context table

At coupling 0 the operator table is supplementary: it is drawn but does not move the machines. A weak coupling lowers the crossings of the qualification table while the cells stay whole; from about 0.6 on the cells start to break up, and at full coupling the two tables share the machine order as equals, which neither of them likes.

```Python
print("coupling  routing ratio  qualification ratio  cells contiguity  type contiguity")
for [c](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.1, 0.3, 0.6, 1.0):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(build([c](https://docs.python.org/3/builtins/functions.html#float)))
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"]
    print(
        f"{[c](https://docs.python.org/3/builtins/functions.html#float):8.1f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['routing']:13.3f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['qualification']:19.3f}"
        f"  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['machine']):16.2f}  {by_type([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):15.2f}"
    )

```

```
coupling  routing ratio  qualification ratio  cells contiguity  type contiguity
     0.0          0.190                0.777              1.00             0.09
     0.1          0.195                0.727              1.00             0.09
     0.3          0.205                0.668              1.00             0.14
     0.6          0.210                0.655              0.60             0.11
     1.0          0.324                0.519              0.43             0.33

```

## Tension

The tension of a relation is its share of the crossings relative to its share of the weight: above 1 it is the relation that disagrees with the common orders most. The routing table is relaxed, the qualification table is under tension, and the supplementary cost table, which has no block structure at all, shows the largest value.

```Python
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = build(0.3)
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("\ntension at coupling 0.3:", {k: round(v, 2) for k, v in [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)).items()})

```

```
tension at coupling 0.3: {'routing': 0.66, 'qualification': 2.14, 'maintenance cost': 3.08}

```

## An anchor

The machine age is the goal: the analyst wants the oldest machines first, as long as the cells stay readable. A soft anchor of growing strength pulls the machine order towards the age order; `fixed=True` keeps it exactly and orders only the parts. The table is the trade-off curve: a strength of 0.5 already gives a clear age gradient for a modest loss of block structure, while strong anchors buy the last bit of agreement with much clutter.

```Python
[age](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.uniform](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.uniform.html#numpy.random.Generator.uniform)(1, 25, size=20)
print("\nanchor strength  Kendall tau with age  routing ratio")
for [strength](https://docs.python.org/3/builtins/stdtypes.html#str) in (0.0, 0.5, 1.0, 2.0, 5.0, "fixed"):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = build(0.0)
    if [strength](https://docs.python.org/3/builtins/stdtypes.html#str) == "fixed":
        [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("machine", target=-[age](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), fixed=True)
    elif [strength](https://docs.python.org/3/builtins/stdtypes.html#str) > 0:
        [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("machine", target=-[age](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [strength](https://docs.python.org/3/builtins/stdtypes.html#str)=[strength](https://docs.python.org/3/builtins/stdtypes.html#str))
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [tau](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html#scipy.stats.kendalltau)([m.positions_](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"], [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[age](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))).statistic
    print(f"{str([strength](https://docs.python.org/3/builtins/stdtypes.html#str)):>15s}  {[tau](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):20.2f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['routing']:13.3f}")

```

```
anchor strength  Kendall tau with age  routing ratio
            0.0                 -0.16          0.190
            0.5                  0.57          0.268
            1.0                  0.77          0.454
            2.0                  0.86          0.533
            5.0                  0.97          0.638
          fixed                  1.00          0.664

```

## Contextual orders

Instead of one order per set, every relation may keep a local order tied to the shared one. The bending is the normalised Kendall distance of a local order from the consensus; the table that bends most is the one that would like a different picture. At coupling 0.8 both tables accept the consensus; at 0.2 both bend the machine order a little.

```Python
[both](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = build(1.0)
for [c](https://docs.python.org/3/builtins/functions.html#float) in (0.2, 0.8):
    [co](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html#cocross.context.ContextualOrders) = [contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders)([both](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), coupling=[c](https://docs.python.org/3/builtins/functions.html#float), random_state=0)
    [bend](https://docs.python.org/3/builtins/stdtypes.html#dict) = {r: round(v["machine"], 2) for r, v in [co](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html#cocross.context.ContextualOrders).bending.items()}
    print(f"coupling {[c](https://docs.python.org/3/builtins/functions.html#float)}: bending of the machine order {[bend](https://docs.python.org/3/builtins/stdtypes.html#dict)}")

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(build(0.3))
    [viz.star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html#cocross.viz.star)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "machine").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "04_star.png", dpi=150)
    [viz.schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html#cocross.viz.schema_graph)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "04_schema.png", dpi=150)
    print("\nSaved 04_star.png and 04_schema.png")

```

- ![Star around machine: all blocks share its order, routing ratio 0.21, qualification ratio 0.67, maintenanc… ratio 0.96](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_04_context_and_anchors_001.png)- ![Schema: 4 sets, 3 relations (star)](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_04_context_and_anchors_002.png)```
coupling 0.2: bending of the machine order {'routing': 0.09, 'qualification': 0.11}
coupling 0.8: bending of the machine order {'routing': 0.0, 'qualification': 0.0}

Saved 04_star.png and 04_schema.png

```**Total running time of the script:** (0 minutes 3.277 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
