> The second case of Chapter 14 of the book follows the requirements of an electric bicycle drive through functions and components to tests, with a house of quality and its signed roof on the customer side.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html

# Traceability with a house of quality

The second case of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html) follows the requirements of an electric bicycle drive through functions and components to tests, with a house of quality and its signed roof on the customer side. This example fits the model, reads the crossing ratios, cuts the components into cells, finds the planted defects, propagates the customer importance through the house of quality, and studies how the coupling of the roof and the sweep method change the result.

In the book

This page is a worked example of [Chapter 14 of the book](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#worked-ch14b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). Every function used below links to its page in the API reference.

## The model

Five sets and six relations: the chain requirement - function - component - test, the house of quality (requirements by characteristics), the signed roof (a context relation) and the interface matrix of the components.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), cells, datasets, mcdm, viz

[full](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd)(random_state=0)
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [es](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html#cocross.schema.EntitySet) in [full](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema).sets.items():
    [s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)(
        [name](https://docs.python.org/3/builtins/stdtypes.html#str),
        labels=[x.split()[0] for x in [es.labels](https://docs.python.org/3/builtins/stdtypes.html#list)],
        weights=[es](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html#cocross.schema.EntitySet).weights,
    )
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [full.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    [s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)(
        [r.source](https://docs.python.org/3/builtins/stdtypes.html#str),
        [r.target](https://docs.python.org/3/builtins/stdtypes.html#str),
        [r.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix),
        [name](https://docs.python.org/3/builtins/stdtypes.html#str)=[r.name](https://docs.python.org/3/builtins/stdtypes.html#str),
        role=[r.role](https://docs.python.org/3/builtins/stdtypes.html#str),
        [coupling](https://docs.python.org/3/builtins/functions.html#float)=[r.coupling](https://docs.python.org/3/builtins/functions.html#float),
        signed=[r.signed](https://docs.python.org/3/builtins/functions.html#bool),
    )
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):12s} {[r.source](https://docs.python.org/3/builtins/stdtypes.html#str):14s} x {[r.target](https://docs.python.org/3/builtins/stdtypes.html#str):14s} {[r.role](https://docs.python.org/3/builtins/stdtypes.html#str)}")

```

```
qfd          requirement    x characteristic core
roof         characteristic x characteristic context
allocation   requirement    x function       core
realisation  function       x component      core
interfaces   component      x component      core
verification component      x test           core

```

## Co-ordering

Weighted median sweeps are less sensitive than barycentres to the few long links of a sparse chain. The ratios separate the relations that follow the subsystems from those that cut across them.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)="median", random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [ratio](https://docs.python.org/3/builtins/functions.html#float) in [model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):12s} {[ratio](https://docs.python.org/3/builtins/functions.html#float):.3f}")

```

```
qfd          0.174
roof         0.809
allocation   0.244
realisation  0.080
interfaces   0.472
verification 0.144

```

## Cells along the chain

One segmentation of the components over all their relations gives cells that hold in the realisation, the interfaces and the verification at once.

```Python
[comp](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html#cocross.cells.joint_segment)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="component", n_cells=4)
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"].labels
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"]
[lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([comp.labels](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"])
for [k](https://docs.python.org/3/builtins/functions.html#int) in range([comp.n_cells](https://docs.python.org/3/builtins/functions.html#int)):
    print([k](https://docs.python.org/3/builtins/functions.html#int), [[names](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) if [lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] == [k](https://docs.python.org/3/builtins/functions.html#int)])

```

```
0 ['K15', 'K14', 'K06', 'K13', 'K07']
1 ['K05', 'K01', 'K02', 'K10']
2 ['K03', 'K16', 'K04']
3 ['K09', 'K08', 'K12', 'K11']

```

The staircase of the chain shows the cells framed in both blocks of the components.

The traceability chain as a staircase: allocation, realisation and verification, component cells framed.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html#cocross.viz.chain)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    path=["requirement", "function", "component", "test"],
    cells=[comp](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells),
    title="",
)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(4.9, 4.8)

```

![, allocation   ratio 0.24, realisation   ratio 0.08, verification   ratio 0.14](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14b_traceability_001.png)

## Defects

A requirement is tested when some path requirement - function - component - test exists, which the product of the three tables says. A test that reaches no component verifies nothing.

```Python
[mat](https://docs.python.org/3/builtins/stdtypes.html#dict) = {[r.name](https://docs.python.org/3/builtins/stdtypes.html#str): [r.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)() for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)}
[reach](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mat](https://docs.python.org/3/builtins/stdtypes.html#dict)["allocation"] @ [mat](https://docs.python.org/3/builtins/stdtypes.html#dict)["realisation"] @ [mat](https://docs.python.org/3/builtins/stdtypes.html#dict)["verification"]
[req](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["requirement"].labels
[tests](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["test"].labels
print("untested:", [[req](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)([reach](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum(1) == 0)])
print(
    "verify nothing:",
    [[tests](https://docs.python.org/3/builtins/stdtypes.html#list)[j] for j in [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)([mat](https://docs.python.org/3/builtins/stdtypes.html#dict)["verification"].sum(0) == 0)],
)
print("planted:", [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["untested_requirements"], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orphan_tests"])

```

```
untested: ['R11']
verify nothing: ['T15']
planted: ['R11 Theft protection'] ['T15 Kickstand load test']

```

## The house of quality

The customer importance of the requirements (element weights) propagated through the house gives the technical importance of the characteristics.

```Python
[imp](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["requirement"].weights, float)
[tech](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [mcdm.qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html#cocross.mcdm.qfd_propagate)([imp](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [[mat](https://docs.python.org/3/builtins/stdtypes.html#dict)["qfd"]])[-1]
[char](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"].labels
for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"]:
    print(f"{[char](https://docs.python.org/3/builtins/stdtypes.html#list)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]} {[tech](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] / [tech](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).max():.2f}")

```

```
C11 0.33
C09 0.54
C07 0.67
C01 1.00
C04 0.22
C03 0.83
C05 0.61
C08 0.40
C02 0.33
C10 0.25
C06 0.33

```

## Parameter study: roof coupling and sweep method

The roof is a context relation: its coupling decides how much the synergies and conflicts of the characteristics may pull their order away from the house of quality. The table gives the ratios of the house and the roof, and the Kendall distance of the characteristic order to the order without roof, for both sweep methods.

```Python
from cocross.rank import [kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)

[base](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = None
print("method      coupling   qfd   roof  distance")
for [method](https://docs.python.org/3/builtins/stdtypes.html#str) in ("median", "barycenter"):
    for [coupling](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.25, 0.5, 1.0):
        [s2](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [s.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
        [roof](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = next([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s2.relations](https://docs.python.org/3/builtins/stdtypes.html#list) if [r.name](https://docs.python.org/3/builtins/stdtypes.html#str) == "roof")
        [roof.coupling](https://docs.python.org/3/builtins/functions.html#float) = [coupling](https://docs.python.org/3/builtins/functions.html#float)
        [m2](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)([method](https://docs.python.org/3/builtins/stdtypes.html#str)=[method](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).fit([s2](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [m2.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"]
        if [base](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) is None:
            [base](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
        [d](https://docs.python.org/3/builtins/functions.html#float) = [kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html#cocross.rank.kendall_tau_distance)([base](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), normalized=True)
        [d](https://docs.python.org/3/builtins/functions.html#float) = min([d](https://docs.python.org/3/builtins/functions.html#float), 1 - [d](https://docs.python.org/3/builtins/functions.html#float))
        [rat](https://docs.python.org/3/builtins/stdtypes.html#dict) = [m2.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)
        print(
            f"{[method](https://docs.python.org/3/builtins/stdtypes.html#str):10s} {[coupling](https://docs.python.org/3/builtins/functions.html#float):8.2f} {[rat](https://docs.python.org/3/builtins/stdtypes.html#dict)['qfd']:6.3f}"
            f" {[rat](https://docs.python.org/3/builtins/stdtypes.html#dict)['roof']:6.3f} {[d](https://docs.python.org/3/builtins/functions.html#float):8.2f}"
        )

```

```
method      coupling   qfd   roof  distance
median         0.00  0.172  0.809     0.00
median         0.25  0.195  0.917     0.07
median         0.50  0.174  0.809     0.05
median         1.00  0.462  0.363     0.29
barycenter     0.00  0.124  0.632     0.07
barycenter     0.25  0.141  0.603     0.09
barycenter     0.50  0.197  0.569     0.16
barycenter     1.00  0.230  0.377     0.15

```

Up to a coupling of 0.5 the house of quality keeps a low ratio and the roof stays close to random. At full coupling the two relations compete for one order of the characteristics: with median sweeps the roof improves to about 0.36 and the house degrades to about 0.46. A weak coupling keeps the house in charge, which is the intended reading. On this small model the barycentre sweeps give lower ratios for both relations at every coupling, so the median sweeps of the case study are a choice of robustness, not of quality, and either method may be used.

## The interface matrix

The cell-preserving order with the modularity objective shows the modules of the design as square blocks.

The interface matrix in the cell-preserving order with its cells.

```Python
[coh](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), on="component", objective="modularity", random_state=0
)
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [coh](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder),
    relation="interfaces",
    cells=[coh.cells_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"],
    figsize=(3.6, 3.4),
)
print(
    f"{[coh.cells_](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'].n_cells} cells, ratio "
    f"{[model.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['interfaces']:.3f} -> "
    f"{[coh.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['interfaces']:.3f}"
)

```

![interfaces: 254 crossings, ratio 0.52](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch14b_traceability_002.png)

```
6 cells, ratio 0.472 -> 0.516

```

## What next

A review takes the crossings of the allocation and the house of quality one by one: each is a requirement served by two subsystems, to be confirmed or removed. The defects go to the test plan, and the component cells to the discussion of module boundaries.

**Total running time of the script:** (0 minutes 4.664 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
