> A chain passes the structure of one end to the other through the sets in between, and a cycle can send a change around and back to where it started.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html

# Co-ordering chains and cycles

A chain passes the structure of one end to the other through the sets in between, and a cycle can send a change around and back to where it started. This example co-orders a chain of four sets and a consistent and a twisted cycle, prints their sweep schedules, compares a random with the spectral start, studies the damping on twisted cycles, measures the local refinements, and runs one multilevel step by hand.

In the book

This page is a worked example of [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#worked-ch06b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked examples: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). Every function used below links to its page in the API reference.

## The data

Three generated schemas with four planted blocks: a chain A-B-C-D, a cycle A-B-C-D-A whose relations agree, and a twisted cycle whose closing relation links the first block of D to the second block of A. The kind of a schema decides the default damping.

```Python
import time

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), datasets, order, refine, viz

[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [ct](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html#cocross.datasets.make_chain)(
    (40, 50, 30, 40), noise=0.08, random_state=1
)
[cyc](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [yt](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)(
    (30, 40, 30, 40), noise=0.05, random_state=3
)
[twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [tt](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)(
    (30, 40, 30, 40), [twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)=True, noise=0.05, random_state=3
)
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in (("chain", [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), ("cycle", [cyc](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), ("twist", [twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))):
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):6s} {[s.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)():6s}", [order.sweep_schedule](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html#cocross.order.sweep_schedule)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)))

```

```
chain  chain  ['B', 'A', 'C', 'D', 'C', 'A', 'B']
cycle  cycle  ['A', 'B', 'D', 'C', 'D', 'B', 'A']
twist  cycle  ['A', 'B', 'D', 'C', 'D', 'B', 'A']

```

## Random and spectral starts on the chain

`order.random_orders` and `order.spectral_orders` produce the two starts. The table gives the objective of the start itself and after the sweeps of one run, and the mean contiguity of the planted blocks.

```Python
def contig(model_orders, truth):
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        [
            [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(
                model_orders[k], truth["labels"][k]
            )
            for k in model_orders
        ]
    )

[starts](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "random": [order.random_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.random_orders.html#cocross.order.random_orders)([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)),
    "spectral": [order.spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders)([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)),
}
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://docs.python.org/3/builtins/stdtypes.html#dict) in [starts](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(init=[o](https://docs.python.org/3/builtins/stdtypes.html#dict), n_init=1).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    print(
        f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):8s} start {[m.history_](https://docs.python.org/3/builtins/stdtypes.html#list)[0]:.3f}  end {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):.3f}"
        f"  contiguity {contig([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [ct](https://docs.python.org/3/builtins/stdtypes.html#dict)):.2f}"
    )

```

```
random   start 2.987  end 1.484  contiguity 0.41
spectral start 1.432  end 1.367  contiguity 0.54

```

## Which relation carries the twist

In the consistent cycle every relation can show its blocks. In the twisted cycle no orders avoid the crossings between blocks in every relation. The per-relation ratios show that the fit does not leave the twist to one relation: it spreads the extra crossings over all four, and every ratio is a few hundredths higher than in the consistent cycle.

```Python
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in (("cycle", [cyc](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), ("twist", [twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [ratios](https://docs.python.org/3/builtins/stdtypes.html#dict) = {k: round(v, 2) for k, v in [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.items()}
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):6s} objective {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):.3f}", [ratios](https://docs.python.org/3/builtins/stdtypes.html#dict))

```

```
cycle  objective 1.574 {'A-B': 0.39, 'B-C': 0.43, 'C-D': 0.36, 'D-A': 0.4}
twist  objective 1.745 {'A-B': 0.43, 'B-C': 0.48, 'C-D': 0.41, 'D-A': 0.42}

```

## A damping study

Damping mixes the current position into every barycentre. On ten twisted cycles, single runs from random starts with four damping values: the mean best objective, the mean number of sweeps that still changed the objective, and the runs still moving in their last five sweeps. On these cycles a mild damping changes little, and a strong one ends worse, because every update moves too little to leave the neighbourhood of the start.

```Python
print("damping  best   changes  still moving")
for [d](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.15, 0.3, 0.5):
    [best](https://docs.python.org/3/builtins/stdtypes.html#list), [changes](https://docs.python.org/3/builtins/stdtypes.html#list), [moving](https://docs.python.org/3/builtins/functions.html#int) = , , 0
    for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(10):
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)(
            (30, 40, 30, 40), [twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)=True, noise=0.05, random_state=[seed](https://docs.python.org/3/builtins/functions.html#int)
        )
        [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(
            init="random",
            n_init=1,
            damping=[d](https://docs.python.org/3/builtins/functions.html#float),
            max_iter=25,
            patience=25,
            random_state=[seed](https://docs.python.org/3/builtins/functions.html#int),
        ).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
        [h](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([m.history_](https://docs.python.org/3/builtins/stdtypes.html#list))
        [best](https://docs.python.org/3/builtins/stdtypes.html#list).append([h](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).min())
        [changes](https://docs.python.org/3/builtins/stdtypes.html#list).append(int([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)([np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([h](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))) > 1e-9)))
        [moving](https://docs.python.org/3/builtins/functions.html#int) += int([np.any](https://numpy.org/doc/stable/reference/generated/numpy.any.html#numpy.any)([np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([h](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[-6:])) > 1e-9))
    print(
        f"{[d](https://docs.python.org/3/builtins/functions.html#float):7.2f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([best](https://docs.python.org/3/builtins/stdtypes.html#list)):.3f}  {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([changes](https://docs.python.org/3/builtins/stdtypes.html#list)):7.1f}"
        f"  {[moving](https://docs.python.org/3/builtins/functions.html#int):12d}"
    )

```

```
damping  best   changes  still moving
   0.00  1.865     11.1             1
   0.15  1.868     10.6             0
   0.30  1.873     11.5             1
   0.50  1.922     15.8             2

```

## Local refinement

The refinements run after the sweeps of every fit. The objective never rises with adjacent exchange or sifting; the min-max refinement lowers the largest per-element count (`refine.element_crossings`) and may raise the total a little.

```Python
print("refine     objective  worst element  time")
for [ref](https://docs.python.org/3/builtins/stdtypes.html#str) in (None, "adjacent", "sifting", "max"):
    [t0](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)()
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(refine=[ref](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).fit([twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [dt](https://docs.python.org/3/builtins/functions.html#float) = [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter)() - [t0](https://docs.python.org/3/builtins/functions.html#float)
    [ec](https://docs.python.org/3/builtins/stdtypes.html#dict) = [refine.element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)([twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=True)
    [worst](https://docs.python.org/3/builtins/functions.html#float) = max(float(v.max()) for v in [ec](https://docs.python.org/3/builtins/stdtypes.html#dict).values())
    print(f"{[ref](https://docs.python.org/3/builtins/stdtypes.html#str)!s:9s}  {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):9.3f}  {[worst](https://docs.python.org/3/builtins/functions.html#float):13.4f}  {[dt](https://docs.python.org/3/builtins/functions.html#float):4.2f}")

```

```
refine     objective  worst element  time
None           1.745         0.0930  0.58
adjacent       1.713         0.0917  0.60
sifting        1.701         0.0938  0.62
max            1.709         0.0894  7.57

```

## One multilevel step by hand

`order.coarsen` merges runs of consecutive elements of the spectral order into groups and sums the tables over the groups; the coarse schema is co-ordered, and `order.expand_orders` lists the groups in their coarse order with the members in their fine order. A few sweeps on the full schema would finish the job, as `CoCross(multilevel=...)` does.

```Python
[start](https://docs.python.org/3/builtins/stdtypes.html#dict) = [order.spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders)([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[coarse](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [groups](https://docs.python.org/3/builtins/stdtypes.html#dict) = [order.coarsen](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html#cocross.order.coarsen)([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [start](https://docs.python.org/3/builtins/stdtypes.html#dict), max_size=10)
print([coarse](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[cm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([coarse](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[fine](https://docs.python.org/3/builtins/stdtypes.html#dict) = [order.expand_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html#cocross.order.expand_orders)([cm.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict), [groups](https://docs.python.org/3/builtins/stdtypes.html#dict), [start](https://docs.python.org/3/builtins/stdtypes.html#dict))
print("contiguity after expanding:", round(contig([fine](https://docs.python.org/3/builtins/stdtypes.html#dict), [ct](https://docs.python.org/3/builtins/stdtypes.html#dict)), 2))
[ml](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(multilevel=10, n_init=1, random_state=0).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("multilevel fit:", round([ml.objective_](https://docs.python.org/3/builtins/functions.html#float), 3))

```

```
Schema(sets=[A(10), B(10), C(10), D(10)], relations=[A-B[core], B-C[core], C-D[core]], kind='chain')
contiguity after expanding: 0.22
multilevel fit: 1.367

```

## The co-ordered chain

With 160 elements and several thousand links a layered drawing is a tangle, so the chain view lays the three tables out as a staircase of heat maps: each set keeps one order, and the planted blocks run down the diagonal of every table. The chain of four sets co-ordered with the default settings, drawn as a staircase of its three tables.

```Python
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html#cocross.viz.chain)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), list([chain.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)), title="", figsize=(5.0, 3.6))

```

![, A-B   ratio 0.47, B-C   ratio 0.47, C-D   ratio 0.44](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch06b_chain_cycle_001.png)

## Convergence with and without damping

Objective after every sweep on the twisted cycle without damping and with damping 0.3 and 0.6, from the same random start.

```Python
[runs](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(
        init="random",
        n_init=1,
        damping=[d](https://docs.python.org/3/builtins/functions.html#float),
        max_iter=25,
        patience=25,
        random_state=3,
    ).fit([twist](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    for [d](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.3, 0.6)
]
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html#cocross.viz.convergence)(
    [runs](https://docs.python.org/3/builtins/stdtypes.html#list), names=["damping 0", "damping 0.3", "damping 0.6"], title=""
)
[fig.set_size_inches](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.set_size_inches.html#matplotlib.figure.Figure.set_size_inches)(5.0, 2.4)

```

![ch06b chain cycle](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch06b_chain_cycle_002.png)

## What to do next

On a twisted cycle a better optimiser cannot remove the conflict, only move it. Deciding which relation may carry the crossings is a targeted choice: give that relation the context role or a smaller weight ([Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html)), and the fit puts the crossings there.

**Total running time of the script:** (0 minutes 16.534 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
