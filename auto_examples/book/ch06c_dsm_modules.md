> A design structure matrix (DSM) records which components of a product interact. Engineers look for modules, dense groups of components, and for buses, components linked to almost every module.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html

# Keeping the modules of a DSM whole

A design structure matrix (DSM) records which components of a product interact. Engineers look for modules, dense groups of components, and for buses, components linked to almost every module. Crossing minimisation alone tends to interleave the modules. This example measures the breakup, repairs it with `cells.cohesive_order`, studies its cell objective and tolerance over several DSMs, applies it to a star, and finishes with the min-max refinement.

In the book

This page is a worked example of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#worked-ch06c) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). Every function used below links to its page in the API reference.

## The data

`make_dsm` plants four modules among forty components, two buses and three per cent noise, and shuffles the components. The truth gives the planted module of every component (the buses get a label of their own).

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), cells, datasets, metrics, refine, viz

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm)(random_state=0)
[lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"]
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
print([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "links:", [rel.matrix.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz) // 2, "buses:", [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["buses"])
[planted](https://docs.python.org/3/builtins/stdtypes.html#dict) = {"component": [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["orders"]["component"]}
print("planted ratio:", round([metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [planted](https://docs.python.org/3/builtins/stdtypes.html#dict)), 3))

```

```
Schema(sets=[component(40)], relations=[component-component[core]], kind='pair') links: 159 buses: [17 33]
planted ratio: 0.762

```

## The breakup

CoCross finds far fewer crossings than the planted order, but only part of every module stays one run. `cells.segment` cuts the order into cells and `cells.cell_metrics` measures them.

```Python
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"]
print("CoCross ratio:", round([m.objective_](https://docs.python.org/3/builtins/functions.html#float), 3))
print("contiguity:", round([datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), 2))
[seg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) = [cells.segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)="modularity")
[cm](https://docs.python.org/3/builtins/stdtypes.html#dict) = [cells.cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html#cocross.cells.cell_metrics)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [seg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells))
print(
    "cells:",
    [cm](https://docs.python.org/3/builtins/stdtypes.html#dict)["n_cells"],
    " modularity:",
    round([cm](https://docs.python.org/3/builtins/stdtypes.html#dict)["modularity"], 3),
    " efficacy:",
    round([cm](https://docs.python.org/3/builtins/stdtypes.html#dict)["grouping_efficacy"], 3),
)

```

```
CoCross ratio: 0.458
contiguity: 0.44
cells: 4  modularity: 0.372  efficacy: 0.376

```

## Cell-preserving co-ordering

`cohesive_order` starts from the fitted model and alternates the segmentation, the ordering of whole cells and the ordering inside the cells. Its history has one row per round; round 0 is the start, and a round is accepted only if its crossing objective stays within `tolerance` (5 per cent by default) of the start.

```Python
for [objective](https://docs.python.org/3/builtins/stdtypes.html#str) in ("efficacy", "modularity"):
    [res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)=[objective](https://docs.python.org/3/builtins/stdtypes.html#str))
    [oc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [res.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"]
    print(
        f"{[objective](https://docs.python.org/3/builtins/stdtypes.html#str):10s} ratio {[res.objective_](https://docs.python.org/3/builtins/functions.html#float):.3f}"
        f"  contiguity {[datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([oc](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):.2f}"
        f"  cells {[res.cells_](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'].n_cells}"
        f"  buses {sorted([res.buses_](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'].tolist())}"
    )
print([res.history_.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(3).to_string())

```

```
efficacy   ratio 0.443  contiguity 0.80  cells 7  buses [17, 33]
modularity ratio 0.446  contiguity 1.00  cells 5  buses [17, 33]
   round  objective  score  n_cells  n_buses  accepted
0      0      0.458  0.575        4        2      True
1      1      0.446  0.587        5        2      True
2      2      0.446  0.587        5        2     False
3      3      0.446  0.587        5        2     False
4      4      0.446  0.587        5        2     False
5      5      0.446  0.587        5        2     False

```

## Five DSMs

One DSM can be lucky. Over five seeds, with and without buses, the mean contiguity of CoCross and of the two cell objectives, and the mean crossing ratio.

```Python
print("buses  order        ratio  contiguity")
for [buses](https://docs.python.org/3/builtins/functions.html#int) in (2, 0):
    [acc](https://docs.python.org/3/builtins/stdtypes.html#dict) = {"CoCross": , "efficacy": , "modularity": }
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(5):
        [sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [td](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm)(random_state=[seed](https://docs.python.org/3/builtins/functions.html#int), [buses](https://docs.python.org/3/builtins/functions.html#int)=[buses](https://docs.python.org/3/builtins/functions.html#int))
        [ld](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [td](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["component"]
        [md](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [acc](https://docs.python.org/3/builtins/stdtypes.html#dict)["CoCross"].append(
            (
                [md.objective_](https://docs.python.org/3/builtins/functions.html#float),
                [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([md.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"], [ld](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
            )
        )
        for [objective](https://docs.python.org/3/builtins/stdtypes.html#str) in ("efficacy", "modularity"):
            [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([md](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)=[objective](https://docs.python.org/3/builtins/stdtypes.html#str))
            [acc](https://docs.python.org/3/builtins/stdtypes.html#dict)[[objective](https://docs.python.org/3/builtins/stdtypes.html#str)].append(
                (
                    [r.objective_](https://docs.python.org/3/builtins/functions.html#float),
                    [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(
                        [r.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"], [ld](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
                    ),
                )
            )
    for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [acc](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
        [v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
        print(
            f"{[buses](https://docs.python.org/3/builtins/functions.html#int):5d}  {[k](https://docs.python.org/3/builtins/stdtypes.html#str):11s}  {[v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 0].mean():.3f}"
            f"  {[v](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 1].mean():10.2f}"
        )

```

```
buses  order        ratio  contiguity
    2  CoCross      0.472        0.46
    2  efficacy     0.470        0.68
    2  modularity   0.471        0.81
    0  CoCross      0.274        0.46
    0  efficacy     0.266        0.66
    0  modularity   0.263        0.77

```

## The same steps on a star

`cohesive_order` accepts any fitted model. On a noisy star the planted blocks of every set become runs more often, at a tiny cost in crossings.

```Python
[st](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [tst](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(
    60, (30, 20, 25), noise=0.1, random_state=0
)
[ms](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([st](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[rs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([ms](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)="modularity", n_cells=4)

def star_contig(orders):
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        [
            [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(orders[[k](https://docs.python.org/3/builtins/stdtypes.html#str)], [tst](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][[k](https://docs.python.org/3/builtins/stdtypes.html#str)])
            for [k](https://docs.python.org/3/builtins/stdtypes.html#str) in [st.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)
        ]
    )

print(
    "CoCross  ratio",
    round([ms.objective_](https://docs.python.org/3/builtins/functions.html#float), 3),
    " contiguity",
    round(star_contig([ms.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)), 2),
)
print(
    "cohesive ratio",
    round([rs.objective_](https://docs.python.org/3/builtins/functions.html#float), 3),
    " contiguity",
    round(star_contig([rs.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)), 2),
)

```

```
CoCross  ratio 1.529  contiguity 0.73
cohesive ratio 1.512  contiguity 1.0

```

## Min-max refinement

On a DSM without buses the most entangled component can often be relieved. `refine_orders(objective="max")` lowers the largest per-element count while the total stays within two per cent; with buses nothing changes, because a bus is linked to every module.

```Python
for [buses](https://docs.python.org/3/builtins/functions.html#int) in (0, 2):
    [sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html#cocross.datasets.make_dsm)(random_state=1, [buses](https://docs.python.org/3/builtins/functions.html#int)=[buses](https://docs.python.org/3/builtins/functions.html#int))
    [md](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(refine="sifting", random_state=0).fit([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [o2](https://docs.python.org/3/builtins/stdtypes.html#dict) = [refine.refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html#cocross.refine.refine_orders)([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [md.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)="max")
    [e1](https://docs.python.org/3/builtins/stdtypes.html#dict) = [refine.element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [md.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=True)
    [e2](https://docs.python.org/3/builtins/stdtypes.html#dict) = [refine.element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [o2](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=True)
    print(
        f"buses {[buses](https://docs.python.org/3/builtins/functions.html#int)}: worst {[e1](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'].max():.4f}"
        f" -> {[e2](https://docs.python.org/3/builtins/stdtypes.html#dict)['component'].max():.4f},  total"
        f" {[metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [md.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)):.3f}"
        f" -> {[metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([sd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [o2](https://docs.python.org/3/builtins/stdtypes.html#dict)):.3f}"
    )

```

```
buses 0: worst 0.0695 -> 0.0684,  total 0.261 -> 0.262
buses 2: worst 0.2455 -> 0.2455,  total 0.465 -> 0.465

```

## The repaired DSM

The design structure matrix after the cell-preserving co-ordering with modularity, with the cells framed.

```Python
[res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder) = [cells.cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html#cocross.cells.cohesive_order)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [objective](https://docs.python.org/3/builtins/stdtypes.html#str)="modularity")
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
    [res](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html#cocross.cells.CohesiveOrder),
    cells=[res.cells_](https://docs.python.org/3/builtins/stdtypes.html#dict)["component"],
    labels=False,
    title="",
    figsize=(3.4, 3.4),
)

```

![ch06c dsm modules](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch06c_dsm_modules_001.png)

## What to do next

The cells of the result are a `Cells` object ([Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html)): its table lists the members, the exceptional links and the voids of every module. For a product with several domains (components, functions, teams), put the DSM into a schema with the other tables and segment all sets at once with `cohesive_order(on=[...])`.

**Total running time of the script:** (0 minutes 9.241 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
