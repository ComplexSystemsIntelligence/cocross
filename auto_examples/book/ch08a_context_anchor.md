> The product knowledge graph of Chapter 2 of the book links fourteen products of four families to their components, standards and markets, and the components to materials, suppliers and substitutes.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html

# Roles, a supplementary test and a goal in a product knowledge graph

The product knowledge graph of [Chapter 2 of the book](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html) links fourteen products of four families to their components, standards and markets, and the components to materials, suppliers and substitutes. This example gives the tables the roles of [Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html): the bill of materials is core, the standards are context, the markets are only shown. It tests whether the markets agree with the order, anchors the products to their annual volume and reads which products resist the goal.

In the book

This page is a worked example of [Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), *Context, anchors and time*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#worked-ch08a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). Every function used below links to its page in the API reference.

## The data

Six sets and six relations, read from the Turtle file that ships with the package. The families of the products and components are stored in the schema metadata; annual volumes are element weights of the products.

```Python
import textwrap

import numpy as np
from scipy.stats import [kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html#scipy.stats.kendalltau)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), context, datasets, metrics, seriate

[kg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [datasets.product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html#cocross.datasets.product_knowledge_graph)()
for [r](https://docs.python.org/3/builtins/stdtypes.html#dict) in [kg.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict):13s} {[r.source](https://docs.python.org/3/builtins/stdtypes.html#dict):>9s} - {[r.target](https://docs.python.org/3/builtins/stdtypes.html#dict):<9s} links {[r.matrix.nnz](https://docs.python.org/3/builtins/stdtypes.html#dict)}"
    )
[family](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([kg.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["families"]["Product"])
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = [kg.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["family_names"]
[products](https://docs.python.org/3/builtins/stdtypes.html#list) = [kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"].labels
[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"].weights)

```

```
hasComponent    Product - Component links 59
compliesWith    Product - Standard  links 20
soldIn          Product - Market    links 19
madeOf        Component - Material  links 20
suppliedBy    Component - Supplier  links 21
substitutes   Component - Component links 8

```

## Giving the tables their roles

The question is about the bill of materials (products, components and what the components are made of and supplied by). Standards are background and become context; markets are only drawn. The function `roles` returns a copy of the graph with the standards at a given coupling.

```Python
def roles([kappa](https://docs.python.org/3/builtins/functions.html#float)):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [kg.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
    [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("soldIn").role = "supplementary"
    std = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("compliesWith")
    if [kappa](https://docs.python.org/3/builtins/functions.html#float) == 0:
        std.role = "supplementary"
    elif [kappa](https://docs.python.org/3/builtins/functions.html#float) < 1:
        std.role, std.coupling = "context", [kappa](https://docs.python.org/3/builtins/functions.html#float)
    return [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)

def family_runs(order):
    return [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(order, [family](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))

print("kappa  hasComponent  compliesWith  soldIn  product families")
for [kappa](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.25, 0.5, 1.0):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(roles([kappa](https://docs.python.org/3/builtins/functions.html#float)))
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)
    print(
        f"{[kappa](https://docs.python.org/3/builtins/functions.html#float):5.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['hasComponent']:12.3f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['compliesWith']:12.3f}"
        f"  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['soldIn']:6.3f}  {family_runs([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product']):.2f}"
    )

```

```
kappa  hasComponent  compliesWith  soldIn  product families
 0.00         0.278         0.252   0.263  0.75
 0.25         0.232         0.093   0.088  1.00
 0.50         0.234         0.093   0.088  1.00
 1.00         0.234         0.093   0.088  1.00

```

## Reading the coupling study

The standards are an ally of the bill of materials: as soon as they pull, even weakly, the component table becomes cleaner and the four product families come out whole. Beyond a coupling of 0.25 nothing changes, so the choice is easy; 0.5 is kept. The markets, never fitted, are nevertheless almost free of crossings in the finished order, and the products run family by family.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(roles(0.5))
print(
    [textwrap.fill](https://docs.python.org/3/library/textwrap.html#textwrap.fill)(
        ", ".join([products](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"]),
        width=70,
    )
)

```

```
Blender, CoffeeMaker, Toaster, Kettle, LeafBlower, HedgeTrimmer,
Lawnmower, KickScooter, SeatedScooter, CommuterScooter, CargoBike,
CityBike, FoldingBike, TrekkingBike

```

## Testing the supplementary market table

Does the order explain the markets? The crossing ratio of the market table in the fitted product order is compared with 500 random product orders, each with the markets placed by one barycentre step.

```Python
[M](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [kg.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("soldIn").matrix.toarray()
[observed](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)(
    [M](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"], [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Market"]
)
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
[rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = 
for [_](https://docs.python.org/3/builtins/functions.html#int) in range(500):
    [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)(len([products](https://docs.python.org/3/builtins/stdtypes.html#list)))
    [rand.append](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)(
        [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)(
            [M](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [seriate.one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided)([M](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [p](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), side="col")
        )
    )
[rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print(
    f"observed {[observed](https://docs.python.org/3/builtins/functions.html#float):.3f}  random mean {[rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean():.3f}"
    f"  share of random orders as good: {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([rand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) <= [observed](https://docs.python.org/3/builtins/functions.html#float)):.3f}"
)

```

```
observed 0.088  random mean 0.615  share of random orders as good: 0.000

```

## A goal: high volume first

The product manager wants the products ordered by annual volume, the biggest first, but not at any price. The anchor strength is swept; the table gives the agreement with the volume order, whether the families stay whole, the ratio of the component table and the anchor cost. Up to strength 0.5 the families move as blocks, so the agreement depends on which block comes first and need not grow; from strength 1 on the families break up and the component table pays.

```Python
print("strength  tau  families  hasComponent  anchor cost")
for [mu](https://docs.python.org/3/builtins/stdtypes.html#str) in (0.0, 0.25, 0.5, 1.0, 2.0, "fixed"):
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = roles(0.5)
    if [mu](https://docs.python.org/3/builtins/stdtypes.html#str) == "fixed":
        [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("Product", target=-[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), fixed=True)
    elif [mu](https://docs.python.org/3/builtins/stdtypes.html#str) > 0:
        [s.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("Product", target=-[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), strength=[mu](https://docs.python.org/3/builtins/stdtypes.html#str))
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [tau](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [kendalltau](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html#scipy.stats.kendalltau)([m.positions_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"], -[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).statistic
    [cost](https://docs.python.org/3/builtins/functions.html#float) = [metrics.anchor_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html#cocross.metrics.anchor_cost)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
    print(
        f"{[mu](https://docs.python.org/3/builtins/stdtypes.html#str)!s:>8}  {[tau](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):4.2f}  {family_runs([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product']):8.2f}"
        f"  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['hasComponent']:12.3f}  {[cost](https://docs.python.org/3/builtins/functions.html#float):11.3f}"
    )

```

```
strength  tau  families  hasComponent  anchor cost
     0.0  0.52      1.00         0.234        0.000
    0.25  0.65      1.00         0.266        0.088
     0.5  0.54      1.00         0.237        0.231
     1.0  0.85      0.38         0.378        0.154
     2.0  0.91      0.38         0.450        0.176
   fixed  1.00      0.33         0.502        0.000

```

## Which products resist the goal?

At strength 1 the products are listed with their volume rank and their position. A product far from its volume rank is held back by its components: it shares them with products of quite different volume.

```Python
[s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = roles(0.5)
[s1.anchor](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.anchor)("Product", target=-[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), strength=1.0)
[m1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[vrank](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-[volume](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
for [pos](https://docs.python.org/3/builtins/functions.html#int), [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in enumerate([m1.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"]):
    print(
        f"{[pos](https://docs.python.org/3/builtins/functions.html#int):2d}  {[products](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:16s} {[names](https://docs.python.org/3/builtins/stdtypes.html#list)[[family](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]]:10s}"
        f" volume rank {[vrank](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:2d}"
    )

```

```
 0  Kettle           kitchen    volume rank  0
 1  Blender          kitchen    volume rank  1
 2  Toaster          kitchen    volume rank  2
 3  CoffeeMaker      kitchen    volume rank  3
 4  HedgeTrimmer     garden     volume rank  6
 5  KickScooter      e-scooter  volume rank  4
 6  LeafBlower       garden     volume rank  7
 7  CommuterScooter  e-scooter  volume rank  8
 8  Lawnmower        garden     volume rank 10
 9  CityBike         bicycle    volume rank  5
10  TrekkingBike     bicycle    volume rank  9
11  SeatedScooter    e-scooter  volume rank 12
12  FoldingBike      bicycle    volume rank 11
13  CargoBike        bicycle    volume rank 13

```

## One order for all tables?

Contextual orders let every table keep its own product order, tied to a consensus. The bending of the product order shows which table would like a different picture; the tension tells the same in crossings. Even when every table is ordered on its own (coupling 0) the component and standard tables give exactly the consensus order of the products: one order for all tables loses nothing here. The tension is highest for the substitutes, a sparse one-mode table that links components across families, and for the component table, which carries most links.

```Python
[co](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html#cocross.context.ContextualOrders) = [context.contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders)(roles(0.5), coupling=0.0, random_state=0)
for [rel](https://docs.python.org/3/builtins/stdtypes.html#str), [bend](https://docs.python.org/3/builtins/stdtypes.html#dict) in [co](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html#cocross.context.ContextualOrders).bending.items():
    if "Product" in [bend](https://docs.python.org/3/builtins/stdtypes.html#dict):
        print(
            f"{[rel](https://docs.python.org/3/builtins/stdtypes.html#str):13s} bending of the product order {[bend](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product']:.3f}"
        )
[t](https://docs.python.org/3/builtins/stdtypes.html#dict) = [context.tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([model.schema_](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
print(
    "tension:",
    [textwrap.fill](https://docs.python.org/3/library/textwrap.html#textwrap.fill)(
        ", ".join(f"{k} {v:.2f}" for k, v in [t](https://docs.python.org/3/builtins/stdtypes.html#dict).items()),
        width=60,
        subsequent_indent="  ",
    ),
)

```

```
hasComponent  bending of the product order 0.000
compliesWith  bending of the product order 0.000
tension: hasComponent 1.69, compliesWith 0.67, soldIn 0.64, madeOf
  0.17, suppliedBy 0.22, substitutes 2.07

```

## The picture

The products anchored to their volume (strength 1) are drawn with their components and their markets. The component table shows where the families were broken up to follow the goal; the market table, still supplementary, shows that markets follow the families, not the volume.

Products anchored to their annual volume (strength 1), with their components (left) and their markets (right) in the fitted orders.

```Python
import matplotlib.pyplot as plt

from cocross import viz

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [axs](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    1, 2, figsize=(4.98, 3.2), gridspec_kw={"width_ratios": [20, 6]}
)
[viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [m1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), relation="hasComponent", ax=[axs](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0], colorbar=False, title=""
)
[viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)([m1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), relation="soldIn", ax=[axs](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[1], colorbar=False, title="")
[axs](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[1].set_yticklabels()
[fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![ch08a context anchor](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch08a_context_anchor_001.png)

## What to do next

The anchored view answers the product manager’s question and shows the exceptions in one picture. To follow the products over several years, fit one graph per year with `dynamic.fit_sequence` ([Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html)); to decide which components to standardise, cut the component order into cells ([Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html)).

**Total running time of the script:** (0 minutes 5.643 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
