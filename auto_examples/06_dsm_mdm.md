> A design structure matrix (DSM) is a one-mode relation: the components of a product on both axes, an entry for every interface.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html

# Design structure matrices and multi-domain matrices

A design structure matrix (DSM) is a one-mode relation: the components of a product on both axes, an entry for every interface. Ordering it reveals the modules as blocks on the diagonal and the *buses* (a wiring harness, a frame) as rows and columns linked to everything. A multi-domain matrix (MDM) puts several DSMs and the two-mode tables between them into one picture. The example orders a planted DSM, then the MDM of an electric bicycle drive (requirements, characteristics, functions, components and tests), and writes it to an Excel workbook, the format engineers exchange.

Run: python examples/06_dsm_mdm.py [–plot]

In the book

[Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, explains the method. Its worked examples, [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
import tempfile
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from sklearn.metrics import [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
from cocross.[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) import [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm), [traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd)
from cocross.io import [from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html#cocross.io.from_excel_mdm), [to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm), [to_graphml](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html#cocross.io.to_graphml)
from cocross.metrics import [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## A design structure matrix

Forty components in four modules plus two buses. The modules have dense internal interfaces; the buses are linked to most components.

```Python
[dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm)(40, n_blocks=4, buses=2, random_state=0)
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"][[m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"]]
[modules](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"] == 4, -1, [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"])
print("modules along the order (4 = bus):", "".join(str(v) for v in [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
print(f"positions of the buses: {sorted([m.positions_](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'][[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['buses']].tolist())} of 0-39")

```

```
modules along the order (4 = bus): 1111111111333333342242222322230000000000
positions of the buses: [17, 20] of 0-39

```

## Crossings and modules

A bus is linked to every module, so its barycentre lies in the middle of the order. The modules come out as runs, but not perfectly: the found order has far fewer crossings than the planted one, because crossing minimisation also sorts the components *inside* the modules into a band, and an element with noise interfaces to a neighbouring module may sit between the two. The planted order is a block order, not a crossing optimum, and no cheap extra term in the objective restores the modules without giving up crossings.

```Python
[M](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [dsm.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix
[planted](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"]["component"]
print("\norder    crossings  module contiguity")
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in (("planted", [planted](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), ("found", [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"])):
    print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):7s}  {[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([M](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):9.0f}  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [modules](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):17.2f}")

```

```
order    crossings  module contiguity
planted      17971               1.00
found        10809               0.50

```

## Cutting the modules

The modules are better read from cells than from runs. `segment` cuts the component order into contiguous cells by dynamic programming; the number of cells is chosen by the grouping efficacy. The adjusted Rand index compares the cells with the planted modules (buses left out): the cells find the modules well although the runs were broken, and a few stray elements and the buses join the cell they sit in.

```Python
[cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="component", relation="component-component")
[inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"] < 4
[ari](https://docs.python.org/3/builtins/functions.html#float) = [adjusted_rand_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html#sklearn.metrics.adjusted_rand_score)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"][[inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], [cells.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"][[inside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)])
print(f"\n{[cells.n_cells](https://docs.python.org/3/builtins/functions.html#int)} cells, adjusted Rand index with the modules {[ari](https://docs.python.org/3/builtins/functions.html#float):.2f}")
for [k](https://docs.python.org/3/builtins/functions.html#int) in range([cells.n_cells](https://docs.python.org/3/builtins/functions.html#int)):
    [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"][[cells.members](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells.members)([k](https://docs.python.org/3/builtins/functions.html#int))]
    print(f"  cell {[k](https://docs.python.org/3/builtins/functions.html#int)}: modules {''.join(str(v) for v in [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))}")

```

```
5 cells, adjusted Rand index with the modules 0.90
  cell 0: modules 1111111111
  cell 1: modules 3333333
  cell 2: modules 422422223222
  cell 3: modules 3
  cell 4: modules 0000000000

```

## A multi-domain matrix

The bicycle drive has five sets and six relations: the QFD house of quality (requirement x characteristic) and its signed roof, the allocation of requirements to functions, the realisation of functions by components, the component interfaces and the verification of components by tests. The four subsystems (energy, drive, control and display, structure and safety) come out as a few runs in every set; the tables are small and the subsystems share elements, so the runs are not perfect. The requirements carry their customer importance as element weights, so important requirements pull their characteristics and functions harder; the summary reports the plain crossing ratios, not the importance-weighted objective that was minimised.

```Python
[mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [t](https://docs.python.org/3/builtins/stdtypes.html#dict) = [traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd)(random_state=0)
[fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=8).fit([mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("\n" + [fit.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())
print("\nset             subsystem contiguity")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str) in [mdm.sets](https://docs.python.org/3/builtins/stdtypes.html#dict):
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):14s}  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([fit.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)], [t](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels'][[name](https://docs.python.org/3/builtins/stdtypes.html#str)]):20.2f}")

```

```
CoCross: schema chain, objective 1.3202, sweeps 5
  qfd                          core          crossings        717.0  ratio 0.197
  roof                         context       crossings        116.0  ratio 0.569
  allocation                   core          crossings         18.0  ratio 0.293
  realisation                  core          crossings          8.0  ratio 0.091
  interfaces                   core          crossings        230.0  ratio 0.467
  verification                 core          crossings          8.0  ratio 0.082

set             subsystem contiguity
requirement                     0.43
characteristic                  0.60
function                        0.43
component                       0.33
test                            0.43

```

## Exchange formats

`to_excel_mdm` writes one sheet per relation in the found orders plus index sheets; `from_excel_mdm` reads it back; `to_graphml` writes the typed graph for Gephi, yEd or Cytoscape.

```Python
with [tempfile.TemporaryDirectory](https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory)() as [tmp](https://docs.python.org/3/builtins/stdtypes.html#str):
    [xlsx](https://docs.python.org/3/builtins/stdtypes.html#str) = [to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm)([fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([tmp](https://docs.python.org/3/builtins/stdtypes.html#str)) / "bicycle_mdm.xlsx")
    [back](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html#cocross.io.from_excel_mdm)([xlsx](https://docs.python.org/3/builtins/stdtypes.html#str))
    [same](https://docs.python.org/3/builtins/functions.html#bool) = all(
        [np.allclose](https://numpy.org/doc/stable/reference/generated/numpy.allclose.html#numpy.allclose)([back.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)(r.name).matrix.toarray(), [fit.reordered](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.reordered)(r.name)) for r in [mdm.relations](https://docs.python.org/3/builtins/stdtypes.html#list)
    )
    print(f"\nExcel round trip: {len([back.relations](https://docs.python.org/3/builtins/stdtypes.html#list))} sheets, matrices identical in the found order: {[same](https://docs.python.org/3/builtins/functions.html#bool)}")
    [gml](https://docs.python.org/3/builtins/stdtypes.html#str) = [to_graphml](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html#cocross.io.to_graphml)([fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([tmp](https://docs.python.org/3/builtins/stdtypes.html#str)) / "bicycle.graphml")
    print(f"GraphML written: {[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)([gml](https://docs.python.org/3/builtins/stdtypes.html#str)).stat().st_size > 0}")

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="design structure matrix").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "06_dsm.png", dpi=150)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([fit](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="multi-domain matrix").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "06_mdm.png", dpi=150)
    print("\nSaved 06_dsm.png and 06_mdm.png")

```

- ![design structure matrix](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_06_dsm_mdm_001.png)- ![multi-domain matrix](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_06_dsm_mdm_002.png)```
Excel round trip: 6 sheets, matrices identical in the found order: True
GraphML written: True

Saved 06_dsm.png and 06_mdm.png

```**Total running time of the script:** (0 minutes 4.005 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
