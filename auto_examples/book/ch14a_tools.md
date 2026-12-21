> The first case of Chapter 14 of the book assigns 60 products to the tool magazines of a flexible manufacturing cell.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html

# Tool magazines: groups, Pareto front and switches

The first case of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) assigns 60 products to the tool magazines of a flexible manufacturing cell. This example repeats the analysis step by step: it co-orders the product–tool and tool–machine tables, cuts the products into groups that fit a magazine, lists the Pareto front of groups against magazine size, and studies how the number of groups and the tool switches of the co-ordered production sequence change with the magazine.

In the book

This page is a worked example of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#worked-ch14a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). Every function used below links to its page in the API reference.

## The data

`tool_assignment` plants product families with their own tool kits, a few common tools, special tools and borrowed tools. The tool–machine table is a context relation with a weak coupling, so the products decide the order of the tools.

```Python
import matplotlib.pyplot as plt
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells, datasets, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html#cocross.datasets.tool_assignment)(random_state=0)
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):5s} {[r.source](https://docs.python.org/3/builtins/stdtypes.html#str):8s} x {[r.target](https://docs.python.org/3/builtins/stdtypes.html#str):8s} role {[r.role](https://docs.python.org/3/builtins/stdtypes.html#str):8s}"
        f" coupling {[r.coupling](https://docs.python.org/3/builtins/functions.html#float)}"
    )
[U](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.toarray()
print(f"{int([U](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum())} links, magazine {[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['magazine']} tools")

```

```
uses  product  x tool     role core     coupling 1.0
fits  tool     x machine  role context  coupling 0.1
803 links, magazine 40 tools

```

## Co-ordering and the capacity cut

The default estimator orders all three sets. The segmentation of [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) then cuts the product order into groups whose distinct tools fit the magazine (`capacity` counts distinct linked tools of the `capacity_relation`).

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print({[k](https://docs.python.org/3/builtins/functions.html#int): round(v, 3) for [k](https://docs.python.org/3/builtins/functions.html#int), v in [model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
[groups](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", capacity=40, capacity_relation="uses"
)
[loads](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    int(([U](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[groups.members](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.members)([k](https://docs.python.org/3/builtins/functions.html#int))].sum(0) > 0).sum())
    for [k](https://docs.python.org/3/builtins/functions.html#int) in range([groups.n_cells](https://docs.python.org/3/builtins/functions.html#int))
]
print(f"{[groups.n_cells](https://docs.python.org/3/builtins/functions.html#int)} groups, loads {[loads](https://docs.python.org/3/builtins/stdtypes.html#list)}")

```

```
{'uses': 0.35, 'fits': 0.798}
11 groups, loads [27, 27, 24, 10, 38, 22, 34, 33, 10, 11, 23]

```

The groups on the usage table: the common tools are exceptional links of almost every group, which is why they must be loaded into every magazine.

The usage table co-ordered, with the capacity groups of the products and their exceptional links.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), relation="uses", cells=[groups](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), figsize=(4.9, 2.9)
)

```

![uses: 54,676 crossings, ratio 0.35](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14a_tools_001.png)

## The Pareto front

The efficacy-optimal cut uses more groups than needed. The Pareto front lists, for every number of groups, the smallest magazine that a contiguous cut of the product order needs and the tools loaded more than once.

```Python
[pf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [cells.pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html#cocross.cells.pareto_front)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", capacity_relation="uses", max_cells=12
)
print(
    [pf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["n_cells", "min_capacity", "extra_load", "pareto"]].to_string(
        index=False
    )
)

```

```
n_cells  min_capacity  extra_load  pareto
      1         120.0         0.0    True
      2          69.0        11.0    True
      3          56.0        20.0    True
      4          47.0        32.0    True
      5          41.0        42.0    True
      6          39.0        56.0    True
      7          38.0        66.0    True
      8          36.0        77.0    True
      9          33.0        87.0    True
     10          32.0        97.0    True
     11          31.0       109.0    True
     12          30.0       119.0    True

```

## Parameter study: the magazine size

For magazines of 30 to 70 tools the table gives the number of groups of the capacity cut, the smallest feasible number of groups from the Pareto front, and the tool switches (Keep Tool Needed Soonest) of the recorded and the co-ordered product sequence. The lower bound of the switches is the number of tools minus the magazine.

```Python
[coh](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", random_state=0)
[seqs](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "recorded": [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([U.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[0]),
    "co-ordered": [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"],
    "cell-preserving": [coh.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["product"],
}
print("magazine groups min-groups bound recorded co-ord cell-pres")
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [cap](https://docs.python.org/3/builtins/functions.html#int) in (30, 40, 50, 60, 70):
    [g](https://docs.python.org/3/builtins/functions.html#int) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)(
        [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="product", capacity=[cap](https://docs.python.org/3/builtins/functions.html#int), capacity_relation="uses"
    ).n_cells
    [kmin](https://docs.python.org/3/builtins/functions.html#int) = int([pf.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)[[pf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["min_capacity"] <= [cap](https://docs.python.org/3/builtins/functions.html#int), "n_cells"].min())
    [sw](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [cells.tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html#cocross.cells.tool_switches)([U](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], capacity=[cap](https://docs.python.org/3/builtins/functions.html#int))["switches"]
        for [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [seqs](https://docs.python.org/3/builtins/stdtypes.html#dict).values()
    ]
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append(([cap](https://docs.python.org/3/builtins/functions.html#int), [sw](https://docs.python.org/3/builtins/stdtypes.html#list)))
    print(
        f"{[cap](https://docs.python.org/3/builtins/functions.html#int):8d} {[g](https://docs.python.org/3/builtins/functions.html#int):6d} {[kmin](https://docs.python.org/3/builtins/functions.html#int):10d} {[U.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1] - [cap](https://docs.python.org/3/builtins/functions.html#int):5d}"
        f" {[sw](https://docs.python.org/3/builtins/stdtypes.html#list)[0]:8d} {[sw](https://docs.python.org/3/builtins/stdtypes.html#list)[1]:6d} {[sw](https://docs.python.org/3/builtins/stdtypes.html#list)[2]:9d}"
    )

```

```
magazine groups min-groups bound recorded co-ord cell-pres
      30     15         12    90      343     96        90
      40     11          6    80      259     80        80
      50     11          4    70      195     70        70
      60     11          3    60      148     60        60
      70     11          2    50      108     50        50

```

Reading the study: the capacity cut always uses more groups than the minimum, because it maximises grouping efficacy, which prefers groups that follow the families. Both co-ordered sequences stay at or near the lower bound for every magazine, while the recorded sequence needs two to four times as many switches.

Tool switches of three product sequences against the magazine size; the dashed line is the lower bound.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.4, 2.6))
[caps](https://docs.python.org/3/builtins/stdtypes.html#list) = [c for c, _ in [rows](https://docs.python.org/3/builtins/stdtypes.html#list)]
for [k](https://docs.python.org/3/builtins/functions.html#int), [name](https://docs.python.org/3/builtins/stdtypes.html#str) in enumerate([seqs](https://docs.python.org/3/builtins/stdtypes.html#dict)):
    [ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)([caps](https://docs.python.org/3/builtins/stdtypes.html#list), [[sw](https://docs.python.org/3/builtins/stdtypes.html#list)[[k](https://docs.python.org/3/builtins/functions.html#int)] for _, [sw](https://docs.python.org/3/builtins/stdtypes.html#list) in [rows](https://docs.python.org/3/builtins/stdtypes.html#list)], "o-", ms=3, label=[name](https://docs.python.org/3/builtins/stdtypes.html#str))
[ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)(
    [caps](https://docs.python.org/3/builtins/stdtypes.html#list),
    [[U.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1] - c for c in [caps](https://docs.python.org/3/builtins/stdtypes.html#list)],
    "k--",
    lw=0.8,
    label="lower bound",
)
[ax.set_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html#matplotlib.axes.Axes.set_xlabel)("magazine (tools)")
[ax.set_ylabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_ylabel.html#matplotlib.axes.Axes.set_ylabel)("tool switches")
[ax.legend](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.legend.html#matplotlib.axes.Axes.legend)(frameon=False, fontsize=7)
[fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![ch14a tools](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14a_tools_002.png)

## Families kept whole

The switches cannot tell whether a family is split in two. The contiguity of the planted families along the product order can, and the cell-preserving order of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) keeps them whole at the same crossing ratio.

```Python
[lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["product"])
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [seqs](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [cont](https://docs.python.org/3/builtins/functions.html#float) = [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), [lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):16s} family contiguity {[cont](https://docs.python.org/3/builtins/functions.html#float):.2f}")
print(
    f"ratio co-ordered {[model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:.3f}, "
    f"cell-preserving {[coh.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:.3f}"
)

```

```
recorded         family contiguity 0.12
co-ordered       family contiguity 0.44
cell-preserving  family contiguity 1.00
ratio co-ordered 0.350, cell-preserving 0.348

```

## What next

A planner chooses a point of the Pareto front by the price of a larger magazine against the price of duplicated tools, runs the products in the cell-preserving order, and loads the tools of each group. The same analysis applies to any jobs-by-resources table with a resource limit: dies in presses, reagents in analysers, software licences in teams.

**Total running time of the script:** (0 minutes 0.893 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
