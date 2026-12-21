> Authors write papers, papers use concepts, concepts belong to journals and journals are where authors publish: the schema graph closes a cycle. In a tree every relation can be made block diagonal at once;

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/05_cyclic_schema.html

# Cyclic schemas: when the tables close a loop

Authors write papers, papers use concepts, concepts belong to journals and journals are where authors publish: the schema graph closes a cycle. In a tree every relation can be made block diagonal at once; in a cycle this is possible only when the block structures agree all the way round. The example builds a consistent cycle and a *frustrated* one, whose closing relation pairs every block with its opposite, and shows what the method does when no order can satisfy every table.

Run: python examples/05_cyclic_schema.py [–plot]

In the book

[Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), *Co-ordering many tables*, explains the method. Its worked examples, [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.context import [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")
[NAMES](https://docs.python.org/3/builtins/stdtypes.html#tuple) = ("author", "paper", "concept", "journal")

```

## A consistent and a frustrated cycle

Four sets, four blocks, each relation links block b to block b, except the closing journal-author relation of the frustrated cycle, which links block b to block 3 - b.

```Python
[consistent](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [t1](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)((30, 40, 30, 20), n_blocks=4, random_state=0, names=[NAMES](https://docs.python.org/3/builtins/stdtypes.html#tuple))
[frustrated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [t2](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html#cocross.datasets.make_cycle)((30, 40, 30, 20), n_blocks=4, twist=True, random_state=0, names=[NAMES](https://docs.python.org/3/builtins/stdtypes.html#tuple))
print([consistent](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))

```

```
Schema(sets=[author(30), paper(40), concept(30), journal(20)], relations=[author-paper[core], paper-concept[core], concept-journal[core], journal-author[core]], kind='cycle')

```

## The fit and the tension

In the frustrated cycle every relation is worse off, and the tension does not single out the twisted journal-author relation: the frustration is spread round the loop.

```Python
print("\ncycle        relation         ratio  tension")
[fits](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in (("consistent", [consistent](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), ("frustrated", [frustrated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=8).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[[label](https://docs.python.org/3/builtins/stdtypes.html#str)] = [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
    [ten](https://docs.python.org/3/builtins/stdtypes.html#dict) = [tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
    for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
        print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):11s}  {[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):15s}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)]:5.3f}  {[ten](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)]:7.2f}")

```

```
cycle        relation         ratio  tension
consistent   author-paper     0.324     0.94
consistent   paper-concept    0.409     1.18
consistent   concept-journal  0.293     0.85
consistent   journal-author   0.355     1.03
frustrated   author-paper     0.351     0.84
frustrated   paper-concept    0.470     1.12
frustrated   concept-journal  0.495     1.18
frustrated   journal-author   0.363     0.87

```

## Where the frustration goes

The list after every set is the sequence of planted blocks along its order. The consistent cycle puts the four blocks in the same sequence in every set (which sequence does not matter). With a twist no orders can make all four relations diagonal, and the fit finds a way out: it pairs every block with its mirror partner, 1 with 2 and 0 with 3. At the level of these two super-blocks the twisted relation is consistent too, and inside them several sets interleave the two partners.

```Python
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) in (("consistent", [t1](https://docs.python.org/3/builtins/stdtypes.html#dict)), ("frustrated", [t2](https://docs.python.org/3/builtins/stdtypes.html#dict))):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[[label](https://docs.python.org/3/builtins/stdtypes.html#str)]
    print(f"\n{[label](https://docs.python.org/3/builtins/stdtypes.html#str)}")
    for [name](https://docs.python.org/3/builtins/stdtypes.html#str) in [NAMES](https://docs.python.org/3/builtins/stdtypes.html#tuple):
        [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][[name](https://docs.python.org/3/builtins/stdtypes.html#str)][[m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)]]
        [runs](https://docs.python.org/3/builtins/stdtypes.html#list) = [int([z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0])] + [int(v) for a, v in zip([z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:-1], [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[1:]) if v != a]
        print(
            f"  {[name](https://docs.python.org/3/builtins/stdtypes.html#str):8s} contiguity {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels'][[name](https://docs.python.org/3/builtins/stdtypes.html#str)]):.2f}  blocks {[runs](https://docs.python.org/3/builtins/stdtypes.html#list)}"
        )

```

```
consistent
  author   contiguity 1.00  blocks [0, 2, 3, 1]
  paper    contiguity 0.60  blocks [0, 2, 3, 2, 3, 1]
  concept  contiguity 1.00  blocks [0, 2, 3, 1]
  journal  contiguity 1.00  blocks [0, 2, 3, 1]

frustrated
  author   contiguity 0.60  blocks [2, 1, 3, 1, 3, 0]
  paper    contiguity 1.00  blocks [2, 1, 3, 0]
  concept  contiguity 0.33  blocks [2, 1, 2, 1, 2, 1, 2, 1, 3, 0]
  journal  contiguity 0.43  blocks [1, 2, 1, 2, 3, 0, 3, 0]

```

## Opening the cycle

Dropping the closing relation turns the cycle into a chain, which can always be made consistent. Comparing the objective of the chain with that of the cycle (on the three shared relations) measures the price of closing the loop: small for the consistent cycle, large for the frustrated one.

```Python
print("\ncycle        objective on the open chain: open fit  closed fit")
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in (("consistent", [consistent](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), ("frustrated", [frustrated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))):
    [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[:-1]:
        [chain.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)([r.source](https://docs.python.org/3/builtins/stdtypes.html#str), [r.target](https://docs.python.org/3/builtins/stdtypes.html#str), [r.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [name](https://docs.python.org/3/builtins/stdtypes.html#str)=[r.name](https://docs.python.org/3/builtins/stdtypes.html#str))
    [mo](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [closed](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([[fits](https://docs.python.org/3/builtins/stdtypes.html#dict)[[label](https://docs.python.org/3/builtins/stdtypes.html#str)].crossing_ratios_[[r.name](https://docs.python.org/3/builtins/stdtypes.html#str)] for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[:-1]])
    print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):11s}  {' ':28s}{[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(list([mo](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.values())):8.3f}  {[closed](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):10.3f}")

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html#cocross.viz.radial)([fits](https://docs.python.org/3/builtins/stdtypes.html#dict)["consistent"]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "05_radial_consistent.png", dpi=150)
    [viz.radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html#cocross.viz.radial)([fits](https://docs.python.org/3/builtins/stdtypes.html#dict)["frustrated"]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "05_radial_frustrated.png", dpi=150)
    print("\nSaved 05_radial_consistent.png and 05_radial_frustrated.png")

```

- ![Radial layout of a cycle schema with 4 sets](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_05_cyclic_schema_001.png)- ![Radial layout of a cycle schema with 4 sets](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_05_cyclic_schema_002.png)```
cycle        objective on the open chain: open fit  closed fit
consistent                                  0.326       0.342
frustrated                                  0.326       0.439

Saved 05_radial_consistent.png and 05_radial_frustrated.png

```**Total running time of the script:** (0 minutes 2.210 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
