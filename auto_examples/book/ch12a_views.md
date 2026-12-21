> Chapter 12 of the book is a catalogue of views. This example draws one co-ordered model, a cell-formation star of machines, parts and operators, in a view of every family: a two-layer drawing, a heat map with cells, the compact…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html

# One model, every family of view

[Chapter 12 of the book](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html) is a catalogue of views. This example draws one co-ordered model, a cell-formation star of machines, parts and operators, in a view of every family: a two-layer drawing, a heat map with cells, the compact and the full mosaic, a multipartite drawing and a schema graph. It then measures how far each view scales, by counting the labels a heat map can still print as the table grows, and ends with the aggregated view and the interactive page for a table too large for any static view.

In the book

This page is a worked example of [Chapter 12 of the book](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), *A catalogue of views*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#worked-ch12a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). Every function used below links to its page in the API reference.

## The model

The generator plants four cells of machines and parts, adds voids and exceptional parts, and links every machine to the operators qualified for it. Co-ordering gives one order per set; the cells are cut on the machines, jointly for both relations of the machines.

```Python
import tempfile
import time
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import matplotlib.pyplot as plt

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells, datasets, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(
    n_machines=16, n_parts=30, n_cells=4, n_operators=8, random_state=3
)
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html#cocross.cells.joint_segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="machine")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [ratio](https://docs.python.org/3/builtins/functions.html#float) in [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.items():
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):14s} crossing ratio {[ratio](https://docs.python.org/3/builtins/functions.html#float):.3f}")
print(f"{[c.n_cells](https://docs.python.org/3/builtins/functions.html#int)} machine cells")

```

```
routing        crossing ratio 0.245
qualification  crossing ratio 0.130
4 machine cells

```

## Two layers of nodes

The qualification table is small enough for the two-layer drawing. Every crossing gets a dot, and `annotate="crossings"` writes the crossings of each element; their sum is four times the total.

The qualification table (machines by operators) as two layers of nodes in the co-ordered orders, with the crossings of each element.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html#cocross.viz.bipartite)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    relation="qualification",
    annotate="crossings",
    figsize=(4.9, 3.6),
)
print([viz.caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html#cocross.viz.caption)([fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure)))

```

![qualification: 24 crossings](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_001.png)

```
Two-layer drawing: machine on the left layer, operator on the right layer, each in its order (first at the top); a dot marks every crossing of two links; numbers: crossings each element's links take part in.

```

## One relation as a matrix

The routing table is drawn as a heat map with the machine cells. The cell metrics of [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) say how good the cells are; the view says where the exceptional links and the voids are.

The routing table co-ordered, with the machine cells, exceptional links (outlined) and voids (circles).

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    relation="routing",
    cells=[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells),
    highlight_exceptions="all",
    figsize=(4.9, 3.0),
)
[m](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cells.cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), relation="routing")
for [key](https://docs.python.org/3/builtins/stdtypes.html#str) in ("exceptional", "voids", "grouping_efficacy", "modularity"):
    print(f"{[key](https://docs.python.org/3/builtins/stdtypes.html#str):18s} {[m](https://docs.python.org/3/builtins/stdtypes.html#dict)[[key](https://docs.python.org/3/builtins/stdtypes.html#str)]:.3f}")

```

![routing: 712 crossings, ratio 0.25](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_002.png)

```
exceptional        11.000
voids              18.000
grouping_efficacy  0.779
modularity         0.652

```

## Many relations: compact against full mosaic

The compact mosaic draws only the blocks that hold a relation; the full layout puts every set on both axes in a single matrix. Counting the matrix axes of the two figures shows the difference.

The compact mosaic of the star: routing and qualification in one machine order, cells framed in both blocks.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells=[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), figsize=(4.9, 2.9))
[full](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells=[c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells), layout="full", figsize=(4.9, 4.9))
[n_compact](https://docs.python.org/3/builtins/functions.html#int) = len([a for a in [fig.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes) if a.images])
[n_full](https://docs.python.org/3/builtins/functions.html#int) = len([a for a in [full.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes) if a.images])
print(f"compact: {[n_compact](https://docs.python.org/3/builtins/functions.html#int)} block axes, full: {[n_full](https://docs.python.org/3/builtins/functions.html#int)} matrix")
[plt.close](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.close.html#matplotlib.pyplot.close)([full](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure))

```

![2 relations among 3 sets in their co-ordered orders](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_003.png)

```
compact: 2 block axes, full: 1 matrix

```

## Many layers of nodes

The multipartite drawing puts the machines in the middle, the parts on one side and the operators on the other, and counts the crossings of every relation above its gap. `cells` colours the machines by cell.

The star as a three-layer drawing, machines coloured by cell.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html#cocross.viz.multipartite)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells={"machine": [c.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"]}, figsize=(4.9, 3.6)
)
print([viz.caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html#cocross.viz.caption)([fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure)))

```

![Multipartite drawing: 3 layers, 2 relations](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_004.png)

```
Each layer lists a set in its order (first at the top); straight lines join neighbouring layers; dots mark crossings, the margin gives the crossings of every relation; crossings: qualification 24, routing 712; node colour: cell.

```

## Diagnosis

The schema graph colours every relation by its crossing ratio. With `metric="tension"` it shows the share of the objective carried by a relation over its share of the weight, so values above one mark the relation that the shared orders serve worse than average.

The schema graph of the model, relations coloured by their crossing ratio.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html#cocross.viz.schema_graph)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="", figsize=(4.9, 2.8))
from cocross.context import [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)

for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [value](https://docs.python.org/3/builtins/functions.html#float) in [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)).items():
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):14s} tension {[value](https://docs.python.org/3/builtins/functions.html#float):.2f}")

```

![ch12a views](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_005.png)

```
routing        tension 1.31
qualification  tension 0.69

```

## How far a heat map scales

Labels are printed only when they fit at five points or more, and above `max_elements` rows and columns are binned. Drawing the routing table of growing instances at a fixed size shows where labels stop and where binning starts.

```Python
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [n](https://docs.python.org/3/builtins/functions.html#int) in (10, 20, 40, 80, 160, 320):
    [big](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html#cocross.datasets.make_cell_formation)(
        n_machines=[n](https://docs.python.org/3/builtins/functions.html#int), n_parts=2 * [n](https://docs.python.org/3/builtins/functions.html#int), n_cells=4, random_state=0
    )
    [mdl](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(n_init=2, random_state=0).fit([big](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [t0](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)()
    [f](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)([mdl](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), figsize=(4.9, 3.0), max_elements=400)
    [dt](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)() - [t0](https://docs.python.org/3/builtins/functions.html#float)
    [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) = [f.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes)[0]
    [shown](https://docs.python.org/3/builtins/functions.html#int) = sum(1 for t in [ax.get_yticklabels](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.get_yticklabels.html#matplotlib.axes.Axes.get_yticklabels)() if t.get_text())
    [shown](https://docs.python.org/3/builtins/functions.html#int) += sum(1 for t in [ax.get_xticklabels](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.get_xticklabels.html#matplotlib.axes.Axes.get_xticklabels)() if t.get_text())
    [binned](https://docs.python.org/3/builtins/functions.html#bool) = [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes).images[0].get_array().shape[:2] != ([n](https://docs.python.org/3/builtins/functions.html#int), 2 * [n](https://docs.python.org/3/builtins/functions.html#int))
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append(([n](https://docs.python.org/3/builtins/functions.html#int), 2 * [n](https://docs.python.org/3/builtins/functions.html#int), [shown](https://docs.python.org/3/builtins/functions.html#int), [binned](https://docs.python.org/3/builtins/functions.html#bool), [dt](https://docs.python.org/3/builtins/functions.html#float)))
    [plt.close](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.close.html#matplotlib.pyplot.close)([f](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure))
print(" rows  cols  labels  binned  seconds")
for [n](https://docs.python.org/3/builtins/functions.html#int), [k](https://docs.python.org/3/builtins/functions.html#int), [shown](https://docs.python.org/3/builtins/functions.html#int), [binned](https://docs.python.org/3/builtins/functions.html#bool), [dt](https://docs.python.org/3/builtins/functions.html#float) in [rows](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(f"{[n](https://docs.python.org/3/builtins/functions.html#int):5d} {[k](https://docs.python.org/3/builtins/functions.html#int):5d} {[shown](https://docs.python.org/3/builtins/functions.html#int):7d}  {str([binned](https://docs.python.org/3/builtins/functions.html#bool)):6s} {[dt](https://docs.python.org/3/builtins/functions.html#float):7.2f}")

```

```
rows  cols  labels  binned  seconds
  10    20      30  False     0.05
  20    40      60  False     0.11
  40    80       0  False     0.01
  80   160       0  False     0.02
 160   320       0  True      0.03
 320   640       0  True      0.11

```

Up to a few dozen elements per set every label is printed; beyond that the view hides them rather than overlapping them, and above `max_elements` it bins the table. Labels hidden for lack of space are not lost: the interactive page shows them in its tooltips.

## The aggregated view

For the largest instance the aggregated view sums the table over 20 equal bins of each order. The diagonal blocks survive because the orders put similar machines and parts together.

The aggregated view of the routing table of 320 machines and 640 parts in 20 bins per set.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html#cocross.viz.aggregated)([mdl](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), n_bins=20)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.9, 2.6)
print(f"{[mdl.schema_.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix.nnz} links in the large table")

```

![Aggregated view: link density of every pair of cells, routing  ratio 0.37](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch12a_views_006.png)

```
47092 links in the large table

```

## The interactive page

`to_html` writes one self-contained file: the mosaic and the layered drawing with linked highlighting, tooltips and click-to-pin re-ordering. Re-ordering in the browser is offered for unbinned schemas of at most 2000 elements, so the small model can be pinned and the large one only explored.

```Python
[out](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([tempfile.mkdtemp](https://docs.python.org/3/library/tempfile.html#tempfile.mkdtemp)())
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [mdl_](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cc in (("small", [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [c](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells)), ("large", [mdl](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), None)):
    [path](https://docs.python.org/3/builtins/stdtypes.html#str) = [viz.to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html#cocross.viz.to_html)([mdl_](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [out](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str)}.html", cells=cc)
    [text](https://docs.python.org/3/builtins/stdtypes.html#str) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([path](https://docs.python.org/3/builtins/stdtypes.html#str)).read_text(encoding="utf-8")
    [pin](https://docs.python.org/3/builtins/functions.html#bool) = '"canPin": true' in [text](https://docs.python.org/3/builtins/stdtypes.html#str) or '"canPin":true' in [text](https://docs.python.org/3/builtins/stdtypes.html#str)
    [size](https://docs.python.org/3/builtins/functions.html#float) = len([text](https://docs.python.org/3/builtins/stdtypes.html#str).encode()) / 1024
    print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):6s} {[size](https://docs.python.org/3/builtins/functions.html#float):8.0f} kB  re-ordering offered: {[pin](https://docs.python.org/3/builtins/functions.html#bool)}")

```

```
small        32 kB  re-ordering offered: True
large       358 kB  re-ordering offered: False

```

## What next

The views that a report needs follow from the questions: the heat map with cells for the analyst, the multipartite drawing to follow an operator through machines and parts, the schema graph to explain why the qualification table looks cleaner than the routing table. For the readers of the report the captions come from `viz.caption`, and the interactive page goes with it as an attachment.

**Total running time of the script:** (0 minutes 3.482 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
