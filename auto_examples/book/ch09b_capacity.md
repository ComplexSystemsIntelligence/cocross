> Chapter 9 of the book adds a capacity to the segmentation and reads an order as a production sequence.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html

# Tool magazines: capacity, Pareto front and tool switches

[Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) adds a capacity to the segmentation and reads an order as a production sequence. This example follows the tool assignment problem: products need tools, every cell of products must fit a machine’s tool magazine, and the products of a cell are made one after another, so the number of tool switches depends on their order. It co-orders the product–tool table, cuts it with and without the magazine, computes the Pareto front between the number of cells and the magazine, and counts the tool switches of several sequences.

In the book

This page is a worked example of [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), *From orders to cells*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#worked-ch09b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py). Every function used below links to its page in the API reference.

## The data

Sixty products, a hundred and twenty tools and six machines. Products come in families with their own tool kits, and some general tools are needed by many families. The second relation says which tool fits which machine; it is a context relation with a small coupling.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), viz
from cocross.cells import [pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front), [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment), [tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)
from cocross.datasets import [tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)(random_state=0)
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("magazine:", [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["magazine"], " families:", [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["n_blocks"])
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print(
    "crossing ratios:",
    {[k](https://docs.python.org/3/builtins/functions.html#int): round(v, 3) for [k](https://docs.python.org/3/builtins/functions.html#int), v in [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.items()},
)

```

```
Schema(sets=[product(60), tool(120), machine(6)], relations=[uses[core], fits[context]], kind='star')
magazine: 40  families: 8
crossing ratios: {'uses': 0.35, 'fits': 0.798}

```

## Cells without a limit

The co-ordered product order is cut by the efficacy objective. The table of the result lists every cell with its positions, size, the number of tools assigned to it and its voids.

```Python
[free](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses")
print([free](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells))
print([free.table.to_string](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_string.html#pandas.DataFrame.to_string)(index=False))

```

```
Cells(on='product', objective='efficacy', n_cells=11, sizes=[8, 7, 6, 1, 9, 8, 8, 6, 1, 1, 5], score=0.4670, efficacy=0.4670)
 cell  first  last  size  n_tool  weight_in  voids
    0      0     7     8      14       79.0     33
    1      8    14     7      16       63.0     49
    2     15    20     6      15       59.0     31
    3     21    21     1       0        0.0      0
    4     22    30     9      18       95.0     67
    5     31    38     8      15       69.0     51
    6     39    46     8      15       69.0     51
    7     47    52     6      14       51.0     33
    8     53    53     1       0        0.0      0
    9     54    54     1       0        0.0      0
   10     55    59     5      13       46.0     19

```

## The load of every cell

The load is the number of distinct tools a cell needs. Passing a very large capacity returns the loads without changing the cut.

```Python
[loads](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    on="product",
    relation="uses",
    n_cells=[free.n_cells](https://docs.python.org/3/builtins/functions.html#int),
    capacity=10**6,
).loads
print("loads:", [loads](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).tolist(), " largest:", int([loads](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).max()))

```

```
loads: [27, 27, 24, 10, 38, 22, 34, 33, 10, 11, 23]  largest: 38

```

## The Pareto front

For every number of cells the front gives the smallest magazine that admits a segmentation, the total load and the extra load (tools loaded into more than one cell). More cells need smaller magazines but duplicate more tools.

```Python
[front](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", capacity_relation="uses", max_cells=12
)
print(
    [front](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[
        ["n_cells", "min_capacity", "total_load", "extra_load"]
    ].to_string(index=False)
)

```

```
n_cells  min_capacity  total_load  extra_load
      1         120.0       120.0         0.0
      2          69.0       131.0        11.0
      3          56.0       140.0        20.0
      4          47.0       152.0        32.0
      5          41.0       162.0        42.0
      6          39.0       176.0        56.0
      7          38.0       186.0        66.0
      8          36.0       197.0        77.0
      9          33.0       207.0        87.0
     10          32.0       217.0        97.0
     11          31.0       229.0       109.0
     12          30.0       239.0       119.0

```

## A parameter study on the magazine

For a range of magazines the front gives the fewest cells, and the dynamic programme then cuts that many cells under the limit, exactly. A larger magazine allows fewer, larger cells, which hold more voids, so the efficacy falls as the magazine grows.

```Python
print("magazine  cells  largest load  efficacy")
for [cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) in (30, 35, 40, 50, 70):
    [k](https://docs.python.org/3/builtins/functions.html#int) = int([front.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[front](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["min_capacity"] <= [cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), "n_cells"].min())
    [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
        [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses", capacity=[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), n_cells=[k](https://docs.python.org/3/builtins/functions.html#int)
    )
    print(
        f"{[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells):8d}  {[k](https://docs.python.org/3/builtins/functions.html#int):5d}  {int([c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells).loads.max()):12d}  {[c.efficacy](https://docs.python.org/3/builtins/functions.html#float):8.3f}"
    )

```

```
magazine  cells  largest load  efficacy
      30     12            30     0.458
      35      9            34     0.459
      40      6            40     0.365
      50      4            47     0.300
      70      2            69     0.183

```

## Tool switches of the co-ordered sequence

Read the product order as a production sequence. `tool_switches` applies the keep-tool-needed-soonest policy, optimal for a fixed sequence, and also reports the breaks: runs of consecutive products per tool, minus one.

```Python
for [cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) in (30, 40, 60):
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)(
        [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses", capacity=[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)
    )
    print(
        f"magazine {[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)}: switches {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['switches']}, "
        f"breaks {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['breaks']}, initial load {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['initial']}"
    )

```

```
magazine 30: switches 96, breaks 316, initial load 30
magazine 40: switches 80, breaks 316, initial load 40
magazine 60: switches 60, breaks 316, initial load 60

```

## Against random sequences

Random product sequences need far more switches, because their tool columns are broken into many runs.

```Python
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
print("magazine  co-ordered  random (mean of 20)")
for [cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) in (30, 40, 60):
    [cc](https://docs.python.org/3/builtins/functions.html#int) = [tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)(
        [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses", capacity=[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)
    )["switches"]
    [rand](https://docs.python.org/3/builtins/stdtypes.html#list) = 
    for [_](https://docs.python.org/3/builtins/functions.html#int) in range(20):
        [orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = dict([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
        [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"] = [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)(len([orders](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"]))
        [rand](https://docs.python.org/3/builtins/stdtypes.html#list).append(
            [tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)(
                [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), on="product", relation="uses", capacity=[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)
            )["switches"]
        )
    print(f"{[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells):8d}  {[cc](https://docs.python.org/3/builtins/functions.html#int):10d}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([rand](https://docs.python.org/3/builtins/stdtypes.html#list)):19.1f}")

```

```
magazine  co-ordered  random (mean of 20)
      30          96                335.4
      40          80                253.4
      60          60                141.2

```

## The capacity-bound cells drawn

The co-ordered product–tool table cut into the fewest cells that fit a magazine of thirty tools. The vertical stripes are general tools used by many families.

```Python
[k](https://docs.python.org/3/builtins/functions.html#int) = int([front.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[front](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["min_capacity"] <= 30, "n_cells"].min())
[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", relation="uses", capacity=30, n_cells=[k](https://docs.python.org/3/builtins/functions.html#int)
)
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    relation="uses",
    cells=[cap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells),
    labels=False,
    colorbar=False,
    highlight_exceptions=False,
    group_cells=True,
)

```

![uses: 58,006 crossings, ratio 0.37](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch09b_capacity_001.png)

## What next

The front tells the planner how many machines a magazine size implies; the switches tell the shop floor how good the co-ordered sequence is. A local search on the switches themselves, started from the co-ordered sequence, is the natural next step, and [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) develops the case with element weights (product volumes).

**Total running time of the script:** (0 minutes 0.499 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
